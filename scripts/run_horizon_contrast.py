"""A 72-hour model score stacked with the 24-hour control as a horizon contrast, at the alert tier (config/horizon-contrast-v1.json).

Run once from the repository root:
    OMP_NUM_THREADS=3 python -m scripts.run_horizon_contrast --config config/horizon-contrast-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>
"""
import argparse
import gc
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.data import FEATURE_COLUMNS
from helio24.horizon_contrast import HORIZON_HOURS, clipped_logit, fit_m72
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from helio24.within_harp import fit_stack
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap, precision_at_recall
from scripts.audit_alarm_persistence import evaluate, sha
from scripts.audit_cycle25 import decomposition
from scripts.audit_cycle25_relabelled import alert_false_positive_origin
from scripts.audit_horizon_72h import extend_labels
from scripts.audit_two_tier import point
from scripts.audit_within_harp_ranking import blind, direction_shares, fit_control, meets_goal, same_thresholds
from scripts.rebuild_walk_forward_v2 import select_thresholds

KEY = ['harp', 'forecast_time']
TIERS = ['watch', 'alert']
META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
CONTROL = 'control'
RESTACK = 'restack_control'
CONTRAST = 'horizon_contrast'
CANDIDATES = [RESTACK, CONTRAST]
STACK_INPUTS = {RESTACK: ['control_logit'], CONTRAST: ['control_logit', 'm72_logit']}
CYCLE25 = [2022, 2023]
CONSTITUENTS_PER_YEAR = 4
STACKS_PER_YEAR = 2
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
READINGS = ['H1_horizon_contrast_helps', 'H2_restack_or_unattributed', 'H3_no_gain']
OUTCOME = {'H1_horizon_contrast_helps': 'result:goal-met', 'H2_restack_or_unattributed': 'result:partial', 'H3_no_gain': 'result:no-gain'}
STACK_LOGISTIC = {'C': 1.0, 'solver': 'lbfgs', 'max_iter': 2000, 'random_state': 24}
POPULATION_CHECKED = ['train_rows', 'train_positives', 'calibration_rows', 'calibration_positives', 'evaluation_rows',
                      'm72_train_rows', 'm72_train_positives', 'm72_calibration_rows', 'm72_calibration_positives',
                      'm72_stored_evaluation_rows']


def check_protocol(config):
    """Refuse anything but the frozen candidates, stack, horizon, budget and development years."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if [c['id'] for c in config['candidates']] != CANDIDATES or config['control']['id'] != CONTROL:
        raise ValueError('Candidate set differs from the frozen one')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years):
        raise ValueError('Only development years before the reserved test are allowed')
    if not set(CYCLE25) <= set(years):
        raise ValueError('The reading needs 2022 and 2023')
    budget = config['budget']
    if budget['constituent_fits'] != len(years)*CONSTITUENTS_PER_YEAR or budget['stack_fits'] != len(years)*STACKS_PER_YEAR:
        raise ValueError('Fit budget differs from years x (2 control refits + 2 m72 constituents) and years x 2 stacks')
    if budget['m72_fits'] != len(years)*2 or budget['hyperparameter_search'] != 0 or budget['downloads'] != 0:
        raise ValueError('m72 budget, search or download differ from the frozen ones')
    m72 = config['m72']
    if m72['horizon_hours'] != HORIZON_HOURS or m72['purge_hours'] != HORIZON_HOURS:
        raise ValueError('m72 uses the 72-hour label and the 72-hour purge only')
    if config['stack']['inputs'] != STACK_INPUTS or config['stack']['logistic'] != STACK_LOGISTIC:
        raise ValueError('Stack inputs or settings differ from the frozen ones')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')


def horizon_table(blinded):
    """The 72-hour table of config/horizon-72h-v1.json built from the blinded table; `row` points into it.

    Labels at or after the evaluation year are hidden in `blinded`. The 72-hour label of a training or
    calibration window that survives the 72-hour purge of annual_fold only uses windows before the next role,
    so hiding cannot change it; which windows are knowable never depends on a label.
    """
    frame = blinded[META].assign(row=np.arange(len(blinded)))
    table = extend_labels(frame, horizon=HORIZON_HOURS)
    if not table.prediction_end.eq(table.forecast_time+pd.Timedelta(hours=HORIZON_HOURS)).all():
        raise ValueError('The 72-hour purge needs prediction_end = forecast_time + 72 hours')
    return table


def fit_phase(config, base, pipeline, meta, features, control_dir, control_folds, control_thresholds, stored_m72):
    """Phase 1: fits, stacks and thresholds. Labels at or after each evaluation year are hidden before any fold is built."""
    budget, tolerance = config['budget'], config['control_refit']['max_abs_difference']
    m72_tolerance = config['m72']['reproduction']['max_abs_difference']
    stack_params = config['stack']['logistic']
    thresholds, probabilities, stacks, population, reproduction = {}, {}, {}, [], []
    fits = m72_fits = stack_fits = 0
    if not meta.index.equals(pd.RangeIndex(len(meta))) or len(meta) != len(features):
        raise ValueError('Table rows and feature rows must be aligned by position')
    for year in config['years']:
        blinded = blind(meta, year)
        split, audit = annual_fold(blinded, year)
        stored = control_folds[year]
        # The evaluation positives of the stored audit are a label count; they are compared in phase 2 only.
        if audit[:2] != stored[:2] or any(audit[2][k] != stored[2][k] for k in audit[2] if k != 'positives'):
            raise ValueError(f'Annual populations changed: {year}')
        if split['evaluation'].target.any() or max(g.prediction_end.max() for g in split.values()) > RESERVED_START:
            raise ValueError(f'Evaluation labels or reserved period reached phase 1: {year}')
        split72, _ = annual_fold(horizon_table(blinded), year)
        calibration_start, evaluation_start = pd.Timestamp(f'{year-1}-01-01', tz='UTC'), pd.Timestamp(f'{year}-01-01', tz='UTC')
        if split72['train'].prediction_end.max() > calibration_start or split72['calibration'].prediction_end.max() > evaluation_start:
            raise ValueError(f'A 72-hour horizon reaches the next role: {year}')
        train, calibration = split['train'], split['calibration']
        evaluation = split['evaluation'].drop(columns=['target', 'label_status'])
        train72, calibration72 = split72['train'], split72['calibration']
        evaluation72 = split72['evaluation'].drop(columns=['target', 'target24', 'label_status'])
        row = dict(year=year, train_rows=len(train), train_positives=int(train.target.sum()), calibration_rows=len(calibration),
                   calibration_positives=int(calibration.target.sum()), evaluation_rows=len(evaluation),
                   m72_train_rows=len(train72), m72_train_positives=int(train72.target.sum()),
                   m72_calibration_rows=len(calibration72), m72_calibration_positives=int(calibration72.target.sum()),
                   m72_stored_evaluation_rows=len(evaluation72))
        expected = config['population'][str(year)]
        if any(row[k] != expected[k] for k in POPULATION_CHECKED):
            raise ValueError(f'Training, calibration or 72-hour populations differ from the protocol: {year}')
        population.append(row)
        positions = {'train': train.index, 'calibration': calibration.index, 'evaluation': evaluation.index,
                     'train72': train72.row, 'calibration72': calibration72.row, 'evaluation72': evaluation72.row}
        x = {role: features[np.asarray(index)] for role, index in positions.items()}
        y_train, y_cal = train.target.to_numpy(dtype=np.int8), calibration.target.to_numpy(dtype=np.int8)
        if fits+CONSTITUENTS_PER_YEAR > budget['constituent_fits'] or stack_fits+STACKS_PER_YEAR > budget['stack_fits']:
            raise RuntimeError('Fit budget of the protocol would be exceeded')
        p_cal, p_eval, used = fit_control(base, x, y_train, y_cal)
        fits += used
        stored_eval = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'ensemble'])
        merged = evaluation[KEY].assign(refit=p_eval).merge(stored_eval, on=KEY, how='inner')
        if len(merged) != len(evaluation) or len(stored_eval) != len(evaluation) \
                or float(np.max(np.abs(merged.refit-merged.ensemble))) > tolerance:
            raise ValueError(f'The control refit does not reproduce the stored control probabilities: {year}')
        if not same_thresholds(select_thresholds(pipeline, y_cal, p_cal), control_thresholds[year], config['control_refit']['threshold_tolerance']):
            raise ValueError(f'The control refit does not reproduce the stored thresholds: {year}')
        m72, used = fit_m72(base, x['train72'], train72.target.to_numpy(dtype=np.int8), x['calibration72'],
                            calibration72.target.to_numpy(dtype=np.int8),
                            {'calibration': x['calibration'], 'evaluation': x['evaluation'], 'stored': x['evaluation72']})
        fits += used
        m72_fits += used
        # m72 must be the m72 candidate of config/horizon-72h-v1.json: compare with its stored evaluation probabilities.
        check = evaluation72[KEY].assign(refit=m72['stored']).merge(stored_m72[year], on=KEY, how='inner')
        if len(check) != len(evaluation72) or len(stored_m72[year]) != len(evaluation72):
            raise ValueError(f'm72 evaluation windows differ from the stored horizon run: {year}')
        difference = float(np.max(np.abs(check.refit-check.m72)))
        reproduction.append(dict(year=year, windows=len(check), max_abs_difference=difference))
        if difference > m72_tolerance:
            raise ValueError(f'The m72 refit does not reproduce the stored horizon run: {year}')
        z = {role: {'control_logit': clipped_logit(p), 'm72_logit': clipped_logit(m72[role])}
             for role, p in [('calibration', p_cal), ('evaluation', p_eval)]}
        chosen, coefficients = {CONTROL: control_thresholds[year]}, {}
        frame = evaluation[KEY].reset_index(drop=True)
        for column in ['control_logit', 'm72_logit']:
            frame[column] = z['evaluation'][column]
        for candidate in CANDIDATES:
            inputs = config['stack']['inputs'][candidate]
            s_cal, s_eval, coefficients[candidate] = fit_stack(
                stack_params, np.column_stack([z['calibration'][c] for c in inputs]), y_cal,
                np.column_stack([z['evaluation'][c] for c in inputs]))
            stack_fits += 1
            coefficients[candidate]['inputs'] = inputs
            chosen[candidate] = select_thresholds(pipeline, y_cal, s_cal)
            frame[candidate] = s_eval
        thresholds[str(year)], stacks[str(year)], probabilities[year] = chosen, coefficients, frame
        print(f'{year}: alert thresholds ' + ', '.join(f'{c}={v["alert"]["threshold"]:.4f}' for c, v in chosen.items()), flush=True)
        del split, split72, x, blinded
        gc.collect()
    if fits != budget['constituent_fits'] or m72_fits != budget['m72_fits'] or stack_fits != budget['stack_fits']:
        raise RuntimeError('Fits differ from the protocol budget')
    return thresholds, probabilities, stacks, population, reproduction, fits, stack_fits


def freeze_phase(output, thresholds, probabilities, stacks, population, reproduction):
    """Write thresholds, stacks, populations, the m72 reproduction and candidate scores and hash them."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2)+'\n')
    (output/'stacks.json').write_text(json.dumps(stacks, indent=2)+'\n')
    pd.DataFrame(population).to_csv(output/'population.csv', index=False)
    pd.DataFrame(reproduction).to_csv(output/'m72_reproduction.csv', index=False)
    for year, frame in probabilities.items():
        frame.to_parquet(output/f'probabilities_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir())}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def entry(part, judged=False, contrast=False):
    """Per-candidate summary of the alert rows indexed by year."""
    out = {'years_precision_at_least_0.50': [int(y) for y in part.index if pd.notna(part.precision[y]) and part.precision[y] >= 0.5],
           'alert_fallback_years': [int(y) for y in part.index if part.fallback[y]]}
    if judged:
        met = part.primary_met.astype(bool)
        lower = part.loc[CYCLE25, 'precision_difference_lower']
        out.update(met_years=[int(y) for y in part.index[met]], all_year_primary=bool(met.all()),
                   cycle25_primary=bool(met[CYCLE25].all()),
                   cycle25_bootstrap_lower_above_zero=bool(all(pd.notna(v) and float(v) > 0 for v in lower)))
        out['goal_met'] = meets_goal(out)
    if contrast:
        beats = part.beats_restack.astype(bool)
        out.update(beats_restack_years=[int(y) for y in part.index[beats]], beats_restack_all_years=bool(beats.all()),
                   beats_restack_cycle25=bool(beats[CYCLE25].all()))
    return out


def specific_goal(summary):
    """Goal against control by a path, and beats restack_control in every year of that same path."""
    return bool((summary['all_year_primary'] and summary['beats_restack_all_years'])
                or (summary['cycle25_primary'] and summary['cycle25_bootstrap_lower_above_zero'] and summary['beats_restack_cycle25']))


def read(summary):
    """H1, H2 or H3, tried in this order; the first that holds is the reading."""
    specific = specific_goal(summary[CONTRAST])
    meeting = [c for c in CANDIDATES if meets_goal(summary[c])]
    reading = READINGS[0] if specific else READINGS[1] if meeting else READINGS[2]
    return dict(reading=reading, horizon_contrast_specific_goal_met=int(specific),
                candidates_meeting_goal_against_control=meeting, outcome_label=OUTCOME[reading])


def m72_coefficients(stacks):
    """Stack coefficient of the m72 logit per year (standardized input); a timing signal needs it negative."""
    out = {}
    for year, entries in stacks.items():
        fitted = entries[CONTRAST]
        out[year] = float(fitted['coefficients'][fitted['inputs'].index('m72_logit')])
    return out


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels are read only here, after phase 1 was written and hashed."""
    tolerance = config['acceptance']['per_year_primary']['window_recall_drop_at_most']
    names = [CONTROL, *CANDIDATES]
    rows, intervals = [], []
    for year in config['years']:
        split, audit = annual_fold(meta, year)
        if audit != control_folds[year]:
            raise ValueError(f'Annual populations changed: {year}')
        labels = split['evaluation'][[*KEY, 'target', 'missing_fraction']]
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'ensemble'])
        candidate = pd.read_parquet(output/f'probabilities_{year}.parquet')
        frame = labels.merge(stored.rename(columns={'ensemble': CONTROL, 'target': 'stored_target'}), on=KEY, how='inner')
        frame = frame.merge(candidate, on=KEY, how='inner')
        if not len(frame) == len(labels) == len(stored) == len(candidate):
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
            alarms[name] = frame[name].ge(chosen['alert']['threshold']).to_numpy()
            for tier in TIERS:
                row = point(scored, tier, chosen[tier], year)
                values, _ = evaluate(scored, 'probability', chosen[tier]['threshold'], 1)
                row.update(candidate=name, average_precision=parts['overall_ap'], within_flaring_ap=parts['within_flaring_ap'],
                           region_ap=parts['region_ap'], hit_episodes=values['hit_episodes'],
                           median_alarm_delay_hours=values['median_alarm_delay_hours'])
                if tier == 'alert':
                    origin = alert_false_positive_origin(scored, chosen['alert']['threshold'])
                    row.update(alert_fp_share_never_flaring_harps=origin['alert_fp_share_never_flaring_harps'],
                               alert_fp_share_within_72h_of_positive=origin['alert_fp_share_within_72h_of_positive'],
                               **direction_shares(scored, chosen['alert']['threshold']))
                    if name == CONTRAST:
                        raw = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=frame['m72_logit'])
                        m72_parts = decomposition(raw, np.inf)
                        row.update(m72_average_precision=m72_parts['overall_ap'], m72_within_flaring_ap=m72_parts['within_flaring_ap'])
                year_rows[(name, tier)] = row
        control = year_rows[(CONTROL, 'alert')]
        control['precision_at_control_recall'] = control['precision']
        for name in CANDIDATES:
            row = year_rows[(name, 'alert')]
            flags = acceptance(row, control, tolerance)
            row.update(flags)
            row['primary_met'] = bool(all(flags.values()))
            row['alert_windows_differing_from_control'] = int((alarms[name] != alarms[CONTROL]).sum())
            row['precision_at_control_recall'] = precision_at_recall(frame.target.to_numpy(), frame[name].to_numpy(), control['recall'])
            interval = paired_precision_bootstrap(frame, alarms[CONTROL], alarms[name])
            intervals.append(dict(year=year, candidate=name, reference=CONTROL, metric='alert_precision_difference', **interval))
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'])
        restack, row = year_rows[(RESTACK, 'alert')], year_rows[(CONTRAST, 'alert')]
        row['beats_restack'] = bool(all(acceptance(row, restack, tolerance).values()))
        interval = paired_precision_bootstrap(frame, alarms[RESTACK], alarms[CONTRAST])
        intervals.append(dict(year=year, candidate=CONTRAST, reference=RESTACK, metric='alert_precision_difference', **interval))
        row.update(precision_difference_to_restack_lower=interval['lower'], precision_difference_to_restack_upper=interval['upper'])
        rows.extend(year_rows.values())
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    alert = table[table.tier.eq('alert')]
    summary = {name: entry(alert[alert.candidate.eq(name)].set_index('year'), name != CONTROL, name == CONTRAST) for name in names}
    return table, summary


def run(config_path, output):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir, horizon_dir = Path(evidence['control']), Path(evidence['m72_reference'])
    for path, expected in [(Path(evidence['table'])/'report.json', evidence['table_report_sha256']),
                           (control_dir/'report.json', evidence['control_report_sha256']),
                           (horizon_dir/'report.json', evidence['m72_reference_report_sha256']),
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
    horizon_hashes = json.loads((horizon_dir/'report.json').read_text())['artifact_hashes']
    stored_m72 = {}
    for year in config['years']:
        name = f'predictions_{year}.parquet'
        if sha(horizon_dir/name) != horizon_hashes[name]:
            raise ValueError(f'Stored m72 file changed: {name}')
        # Only keys and the m72 probability are read; the stored 72-hour labels are never opened.
        stored_m72[year] = pd.read_parquet(horizon_dir/name, columns=[*KEY, 'm72'])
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
    thresholds, probabilities, stacks, population, reproduction, fits, stack_fits = fit_phase(
        config, base, pipeline, meta, features, control_dir, control_folds, control_thresholds, stored_m72)
    del features
    phase1 = freeze_phase(output, thresholds, probabilities, stacks, population, reproduction)
    del probabilities
    phase1_sha = sha(output/'phase1.json')
    table, summary = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    coefficients = m72_coefficients(stacks)
    summary['descriptive'] = {'m72_stack_coefficient': coefficients,
                              'm72_coefficient_negative_years': [int(y) for y, v in coefficients.items() if v < 0],
                              'm72_reproduction_max_abs_difference': {str(r['year']): r['max_abs_difference'] for r in reproduction}}
    decision = read(summary)
    result = {'config_sha256': sha(config_path), 'phase1_sha256': phase1_sha, 'thresholds_sha256': phase1['thresholds.json'],
              'years': config['years'], 'alert_fallback_years_control': fallback,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'population': population, 'stacks': stacks, 'acceptance': summary, 'decision': decision, 'reading': decision['reading'],
              'constituent_fits': fits, 'stack_fits': stack_fits, 'reserved_test_accessed': False, 'model_promoted': False,
              'threshold_adopted': False, 'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2)+'\n')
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
