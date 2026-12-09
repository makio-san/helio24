"""Bag HARP-bootstrap refits of the unchanged recipes against a single-refit noise arm, at the alert tier (config/harp-bagging-v1.json).

Run once from the repository root:
    OMP_NUM_THREADS=3 python -m scripts.run_harp_bagging --config config/harp-bagging-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>
"""
import argparse
import gc
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.data import FEATURE_COLUMNS
from helio24.harp_bootstrap import counts_sha256, resample_rows
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap, precision_at_recall
from scripts.audit_alarm_persistence import evaluate, sha
from scripts.audit_alert_cooldown import CLASSES, direction_classes
from scripts.audit_cycle25 import decomposition
from scripts.audit_cycle25_relabelled import alert_false_positive_origin
from scripts.audit_near_miss_weighting import blind, entry, fit_weighted, meets_goal
from scripts.audit_two_tier import point
from scripts.rebuild_walk_forward_v2 import select_thresholds

KEY = ['harp', 'forecast_time']
TIERS = ['watch', 'alert']
META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
CANDIDATES = ['refit_unchanged', 'bag3']
SEEDS = [1, 2, 3]
MEMBERS = [f'bag3_member_{seed}' for seed in SEEDS]
ARMS = [*CANDIDATES, *MEMBERS]
CONSTITUENTS = 2
MAX_CONSTITUENT_FITS = 50
CYCLE25 = [2022, 2023]
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
READINGS = ['B1_bagging_helps', 'B2_refit_only', 'B3_no_gain']
POPULATION_CHECKED = ['train_rows', 'train_positives', 'train_negatives', 'train_harps', 'flaring_train_harps',
                      'calibration_rows', 'calibration_positives', 'evaluation_rows']


def check_protocol(config):
    """Refuse anything but the frozen candidates, resampling, seeds, budget and development years."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if [c['id'] for c in config['candidates']] != CANDIDATES:
        raise ValueError('Candidate set differs from the frozen one')
    bagging = config['bagging']
    if bagging['members'] != len(SEEDS) or bagging['seeds'] != SEEDS or bagging['unit'] != 'harp' or bagging['aggregation'] != 'mean':
        raise ValueError('Bagging is fixed at 3 HARP-bootstrap members, seeds 1, 2, 3, aggregated by the mean')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years):
        raise ValueError('Only development years before the reserved test are allowed')
    if not set(CYCLE25) <= set(years):
        raise ValueError('The reading needs 2022 and 2023')
    fits = config['budget']['constituent_fits']
    if fits != len(years)*(1+len(SEEDS))*CONSTITUENTS or fits > MAX_CONSTITUENT_FITS:
        raise ValueError('Fit budget differs from (1 + members) x constituents x years or exceeds 50')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')


def fit_phase(config, base, pipeline, meta, features, control_folds, control_thresholds, fit=fit_weighted):
    """Phase 1: resamples, fits and thresholds. Labels at or after each evaluation year are hidden before the fold is built."""
    budget = config['budget']['constituent_fits']
    thresholds, probabilities, resamples, draws, fits = {}, {}, [], [], 0
    for year in config['years']:
        split, audit = annual_fold(blind(meta, year), year)
        stored = control_folds[year]
        # The evaluation positives of the stored audit are a label count; they are compared in phase 2 only.
        if audit[:2] != stored[:2] or any(audit[2][k] != stored[2][k] for k in audit[2] if k != 'positives'):
            raise ValueError(f'Annual populations changed: {year}')
        if split['evaluation'].target.any() or max(g.prediction_end.max() for g in split.values()) > RESERVED_START:
            raise ValueError(f'Evaluation labels or reserved period reached phase 1: {year}')
        train, calibration = split['train'], split['calibration']
        evaluation = split['evaluation'].drop(columns=['target', 'label_status'])
        positive = train.target.eq(1).to_numpy()
        counts = dict(train_rows=len(train), train_positives=int(positive.sum()), train_negatives=int((~positive).sum()),
                      train_harps=int(train.harp.nunique()), flaring_train_harps=int(train.harp[positive].nunique()),
                      calibration_rows=len(calibration), calibration_positives=int(calibration.target.sum()),
                      evaluation_rows=len(evaluation))
        expected = config['population'][str(year)]
        if any(counts[k] != expected[k] for k in POPULATION_CHECKED):
            raise ValueError(f'Annual population differs from the protocol: {year}')
        x = {role: features[group.index.to_numpy()] for role, group in [('train', train), ('calibration', calibration), ('evaluation', evaluation)]}
        y_train, y_cal = train.target.to_numpy(dtype=np.int8), calibration.target.to_numpy(dtype=np.int8)
        chosen = {'control': control_thresholds[year]}
        frame = evaluation[KEY].reset_index(drop=True)
        if fits+CONSTITUENTS > budget:
            raise RuntimeError('Fit budget of the protocol would be exceeded')
        p_cal, p_eval, used = fit(base, x, y_train, y_cal, np.ones(len(y_train)))
        fits += used
        chosen['refit_unchanged'] = select_thresholds(pipeline, y_cal, p_cal)
        frame['refit_unchanged'] = p_eval
        member_cal, member_eval = [], []
        for seed, member in zip(SEEDS, MEMBERS):
            rows, unique, drawn = resample_rows(train, seed)
            y_member = y_train[rows]
            if not (y_member == 1).any() or not (y_member == 0).any():
                raise ValueError(f'A bootstrap resample lacks a training class: {year} seed {seed}')
            if fits+CONSTITUENTS > budget:
                raise RuntimeError('Fit budget of the protocol would be exceeded')
            # Only the training role is resampled; calibration and evaluation keep their populations.
            p_cal, p_eval, used = fit(base, {**x, 'train': x['train'][rows]}, y_member, y_cal, np.ones(len(rows)))
            fits += used
            member_cal.append(p_cal)
            member_eval.append(p_eval)
            chosen[member] = select_thresholds(pipeline, y_cal, p_cal)
            frame[member] = p_eval
            flaring = np.isin(unique, train.harp[positive].unique())
            resamples.append(dict(year=year, member=member, seed=seed, train_harps=len(unique), drawn_distinct_harps=int((drawn > 0).sum()),
                                  out_of_bag_harps=int((drawn == 0).sum()), flaring_harps_drawn=int(((drawn > 0) & flaring).sum()),
                                  max_draw_count=int(drawn.max()), bootstrap_rows=len(rows), bootstrap_positives=int((y_member == 1).sum()),
                                  bootstrap_negatives=int((y_member == 0).sum()), draw_counts_sha256=counts_sha256(unique, drawn)))
            draws.append(pd.DataFrame({'year': year, 'member': member, 'harp': unique, 'draw_count': drawn}))
            del rows, y_member
            gc.collect()
        bag_cal, bag_eval = np.mean(member_cal, axis=0), np.mean(member_eval, axis=0)
        chosen['bag3'] = select_thresholds(pipeline, y_cal, bag_cal)
        frame['bag3'] = bag_eval
        thresholds[str(year)], probabilities[year] = chosen, frame[[*KEY, *ARMS]]
        print(f'{year}: alert thresholds ' + ', '.join(f'{c}={v["alert"]["threshold"]:.4f}' for c, v in chosen.items()), flush=True)
        del split, x
        gc.collect()
    if fits != budget:
        raise RuntimeError('Constituent fits differ from the protocol budget')
    return thresholds, probabilities, resamples, pd.concat(draws, ignore_index=True), fits


def freeze_phase(output, thresholds, probabilities, resamples, draws):
    """Write thresholds, resamples and arm probabilities and hash them; nothing after this may change them."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2)+'\n')
    pd.DataFrame(resamples).to_csv(output/'resamples.csv', index=False)
    draws.to_parquet(output/'draws.parquet', index=False)
    for year, frame in probabilities.items():
        frame.to_parquet(output/f'probabilities_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir())}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def read(summary):
    """B1, B2 or B3, tried in this order; the first that holds is the reading."""
    bag, refit = summary['bag3'], summary['refit_unchanged']
    specific = bool((bag['all_year_primary'] and bag['beats_refit_all_years'])
                    or (bag['cycle25_primary'] and bag['cycle25_bootstrap_lower_above_zero'] and bag['beats_refit_cycle25']))
    meeting = [c for c in CANDIDATES if meets_goal(summary[c])]
    reading = READINGS[0] if specific else READINGS[1] if meeting else READINGS[2]
    return dict(reading=reading, bag3_goal_met_and_beats_refit=int(specific), candidates_meeting_goal_against_control=meeting,
                outcome_label={'B1_bagging_helps': 'result:goal-met', 'B2_refit_only': 'result:partial',
                               'B3_no_gain': 'result:no-gain'}[reading])


def descriptive_alert(scored, threshold):
    """Alert FP direction shares and alert delay: use evaluation labels, descriptive only, never a selection input."""
    alarm = scored.probability.ge(threshold).to_numpy()
    fp = direction_classes(scored, alarm)
    out = {f'alert_fp_share_{name}': (float(fp.direction.eq(name).mean()) if len(fp) else None) for name in CLASSES}
    values, _ = evaluate(scored, 'probability', threshold, 1)
    out.update(median_alert_delay_hours=values['median_alarm_delay_hours'], max_alert_delay_hours=values['max_alarm_delay_hours'])
    return out


def noise_band(year, frame, thresholds, year_rows):
    """Refit-noise band: alert precision of refit_unchanged and the three members, and their alert disagreement (descriptive)."""
    arms = ['refit_unchanged', *MEMBERS]
    alarms = np.column_stack([frame[a].ge(thresholds[a]['alert']['threshold']).to_numpy() for a in arms])
    precision = [year_rows[(a, 'alert')]['precision'] for a in arms]
    defined = [p for p in precision if pd.notna(p)]
    member_values = frame[MEMBERS].to_numpy()
    return dict(year=year, **{f'alert_precision_{a}': p for a, p in zip(arms, precision)},
                alert_precision_min=min(defined) if defined else None, alert_precision_max=max(defined) if defined else None,
                alert_precision_bag3=year_rows[('bag3', 'alert')]['precision'],
                alert_precision_control=year_rows[('control', 'alert')]['precision'],
                alert_disagreement_share=float((alarms.any(axis=1) & ~alarms.all(axis=1)).mean()),
                member_probability_mean_abs_deviation=float(np.abs(member_values-member_values.mean(axis=1, keepdims=True)).mean()))


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels are read only here, after phase 1 was written and hashed."""
    tolerance = config['acceptance']['per_year_primary']['window_recall_drop_at_most']
    names = ['control', *ARMS]
    rows, intervals, band = [], [], []
    for year in config['years']:
        split, audit = annual_fold(meta, year)
        if audit != control_folds[year]:
            raise ValueError(f'Annual populations changed: {year}')
        labels = split['evaluation'][[*KEY, 'target', 'missing_fraction']]
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'ensemble'])
        arms = pd.read_parquet(output/f'probabilities_{year}.parquet')
        frame = labels.merge(stored.rename(columns={'ensemble': 'control', 'target': 'stored_target'}), on=KEY, how='inner')
        frame = frame.merge(arms, on=KEY, how='inner')
        if not len(frame) == len(labels) == len(stored) == len(arms):
            raise ValueError(f'Evaluation keys do not match: {year}')
        if not frame.target.eq(frame.stored_target).all():
            raise ValueError(f'Stored control labels differ from the relabelled table: {year}')
        if frame.forecast_time.max() >= RESERVED_START:
            raise ValueError('Reserved period reached the evaluation')
        frame = frame.drop(columns='stored_target').sort_values(KEY).reset_index(drop=True)
        year_rows, alarms = {}, {}
        for name in names:
            scored = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=frame[name])
            chosen = thresholds[str(year)][name]
            parts = decomposition(scored, chosen['watch']['threshold'])
            origin = alert_false_positive_origin(scored, chosen['alert']['threshold'])
            alarms[name] = frame[name].ge(chosen['alert']['threshold']).to_numpy()
            for tier in TIERS:
                row = point(scored, tier, chosen[tier], year)
                row.update(candidate=name, average_precision=parts['overall_ap'], within_flaring_ap=parts['within_flaring_ap'],
                           region_ap=parts['region_ap'])
                if tier == 'alert':
                    row.update(alert_fp_share_never_flaring_harps=origin['alert_fp_share_never_flaring_harps'],
                               alert_fp_share_within_72h_of_positive=origin['alert_fp_share_within_72h_of_positive'],
                               **descriptive_alert(scored, chosen['alert']['threshold']))
                year_rows[(name, tier)] = row
        control = year_rows[('control', 'alert')]
        control['precision_at_control_recall'] = control['precision']
        for name in ARMS:
            row = year_rows[(name, 'alert')]
            row['precision_at_control_recall'] = precision_at_recall(frame.target.to_numpy(), frame[name].to_numpy(), control['recall'])
        for name in CANDIDATES:
            row = year_rows[(name, 'alert')]
            flags = acceptance(row, control, tolerance)
            row.update(flags)
            row['primary_met'] = bool(all(flags.values()))
            interval = paired_precision_bootstrap(frame, alarms['control'], alarms[name])
            intervals.append(dict(year=year, candidate=name, reference='control', metric='alert_precision_difference', **interval))
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'])
        bag = year_rows[('bag3', 'alert')]
        bag['beats_refit'] = bool(all(acceptance(bag, year_rows[('refit_unchanged', 'alert')], tolerance).values()))
        interval = paired_precision_bootstrap(frame, alarms['refit_unchanged'], alarms['bag3'])
        intervals.append(dict(year=year, candidate='bag3', reference='refit_unchanged', metric='alert_precision_difference', **interval))
        bag.update(precision_difference_to_refit_lower=interval['lower'], precision_difference_to_refit_upper=interval['upper'])
        band.append(noise_band(year, frame, thresholds[str(year)], year_rows))
        rows.extend(year_rows.values())
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    pd.DataFrame(band).to_csv(output/'noise_band.csv', index=False)
    alert = table[table.tier.eq('alert')]
    summary = {name: entry(alert[alert.candidate.eq(name)].set_index('year'), 'control' if name in CANDIDATES else None) for name in names}
    beats = alert[alert.candidate.eq('bag3')].set_index('year').beats_refit.astype(bool)
    summary['bag3'].update(beats_refit_years=[int(y) for y in beats.index[beats]], beats_refit_all_years=bool(beats.all()),
                           beats_refit_cycle25=bool(beats[CYCLE25].all()))
    return table, summary, band


def run(config_path, output, fit=fit_weighted):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir = Path(evidence['control'])
    for path, expected in [(Path(evidence['table'])/'report.json', evidence['table_report_sha256']),
                           (control_dir/'report.json', evidence['control_report_sha256']),
                           (Path(evidence['pipeline_protocol']), evidence['pipeline_protocol_sha256']),
                           (Path(evidence['base_protocol']), evidence['base_protocol_sha256'])]:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    control_report = json.loads((control_dir/'report.json').read_text())
    control_folds = {f['year']: f['audit'] for f in control_report['folds'] if f['year'] in config['years']}
    control_thresholds = {}
    for year in config['years']:
        for name in ['thresholds.json', 'predictions.parquet']:
            if sha(control_dir/str(year)/name) != control_report['artifact_hashes'][f'{year}/{name}']:
                raise ValueError(f'Stored control file changed: {year}/{name}')
        control_thresholds[year] = json.loads((control_dir/str(year)/'thresholds.json').read_text())
    fallback = [year for year in config['years'] if control_thresholds[year]['alert']['fallback']]
    if fallback != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    pipeline = json.loads(Path(evidence['pipeline_protocol']).read_text())
    base = json.loads(Path(evidence['base_protocol']).read_text())
    groups, _ = load_development(Path(evidence['table']), evidence['table_report_sha256'])
    development = pd.concat(groups.values(), ignore_index=True)
    del groups
    if development.forecast_time.max() >= RESERVED_START:
        raise ValueError('Reserved period in the development table')
    meta = development[META].copy()
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    del development
    gc.collect()
    output.mkdir(parents=True)
    thresholds, probabilities, resamples, draws, fits = fit_phase(config, base, pipeline, meta, features, control_folds, control_thresholds, fit)
    del features
    phase1 = freeze_phase(output, thresholds, probabilities, resamples, draws)
    del probabilities
    phase1_sha = sha(output/'phase1.json')
    table, summary, band = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    decision = read(summary)
    result = {'config_sha256': sha(config_path), 'phase1_sha256': phase1_sha, 'thresholds_sha256': phase1['thresholds.json'],
              'years': config['years'], 'alert_fallback_years_control': fallback,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'bagging': {'members': len(SEEDS), 'seeds': SEEDS, 'unit': 'harp', 'aggregation': 'mean', 'per_member': resamples},
              'noise_band': band, 'acceptance': summary, 'decision': decision, 'reading': decision['reading'], 'constituent_fits': fits,
              'reserved_test_accessed': False, 'model_promoted': False, 'threshold_adopted': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2, default=float)+'\n')
    return result, table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table[['year', 'candidate', 'tier', 'fallback', 'tp', 'fp', 'recall', 'precision', 'accuracy', 'always_negative_accuracy',
                 'missed_positive_runs', 'positive_runs', 'average_precision', 'within_flaring_ap']].round(4).to_string(index=False))
    print(json.dumps({'acceptance': result['acceptance'], 'decision': result['decision']}, indent=1))
