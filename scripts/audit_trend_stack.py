"""Prior-fold logistic stack of the stored constituent logits and the causal control score trend (config/prior-fold-trend-stack-v1.json).

Run once from the repository root:
    python -m scripts.audit_trend_stack --config config/prior-fold-trend-stack-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.full_data import sha256
from helio24.score_trend import KEY, SCORES, STACK_INPUTS, stack_inputs
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold
from helio24.within_harp import fit_stack
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap, precision_at_recall
from scripts.audit_alarm_persistence import evaluate, sha
from scripts.audit_alert_cooldown import CLASSES, direction_classes
from scripts.audit_cycle25 import decomposition
from scripts.audit_cycle25_relabelled import alert_false_positive_origin
from scripts.audit_two_tier import point
from scripts.rebuild_walk_forward_v2 import select_thresholds
from scripts.audit_within_harp_ranking import blind

TIERS = ['watch', 'alert']
CONTROL = 'control'
RESTACK = 'restack_control'
NEW_STACKS = ['restack_constituents', 'trend_stack']
CANDIDATES = [RESTACK, *NEW_STACKS]
YEARS = [2015, 2016, 2017, 2023]
CYCLE25 = [2023]
STACKS_PER_YEAR = 3
ENSEMBLE_TOLERANCE = 1e-12
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
READINGS = ['T1_stack_helps', 'T2_restack_or_unattributed', 'T3_no_gain']
OUTCOME = {'T1_stack_helps': 'result:goal-met', 'T2_restack_or_unattributed': 'result:partial', 'T3_no_gain': 'result:no-gain'}
STACK_LOGISTIC = {'C': 1.0, 'solver': 'lbfgs', 'max_iter': 2000, 'random_state': 24}
POPULATION_FIELDS = ['training_year', 'training_rows', 'training_positives', 'training_harps', 'training_d6_available',
                     'training_d24_available', 'evaluation_rows', 'evaluation_harps', 'evaluation_d6_available',
                     'evaluation_d24_available', 'shared_harps']


def check_protocol(config):
    """Refuse anything but the frozen candidates, stack inputs, budget and evaluable development years."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if [c['id'] for c in config['candidates']] != CANDIDATES or config['control']['id'] != CONTROL:
        raise ValueError('Candidate set differs from the frozen one')
    years = config['years']
    if any(not 2012 <= year <= 2023 for year in years):
        raise ValueError('Only development years before the reserved test are allowed')
    if years != YEARS:
        raise ValueError('Evaluable years differ from the frozen ones')
    if config['feasibility']['stack_training_year'] != {str(y): y-1 for y in years}:
        raise ValueError('Every stack is trained on the previous year only')
    budget = config['budget']
    if budget['stack_fits'] != len(years)*STACKS_PER_YEAR or budget['recipe_fits'] != 0 or budget['control_refits'] != 0:
        raise ValueError('Fit budget differs from years x 3 stacks and no recipe fit')
    if budget['hyperparameter_search'] != 0 or budget['downloads'] != 0:
        raise ValueError('No search and no download')
    stack = config['stack']
    if stack['inputs'] != STACK_INPUTS or stack['logistic'] != STACK_LOGISTIC or stack['clip'] != 1e-6:
        raise ValueError('Stack inputs or settings differ from the frozen ones')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')


def load_meta(directory, expected):
    """Metadata columns of the relabelled development table; every shard is checked against the table report."""
    if sha256(directory/'report.json') != expected:
        raise ValueError(f'Input changed: {directory/"report.json"}')
    report = json.loads((directory/'report.json').read_text())
    frames = []
    for item in report['shards']:
        path = directory/'shards'/item['file']
        if path.stat().st_size != item['bytes'] or sha256(path) != item['sha256']:
            raise ValueError(f'Materialized shard changed: {item["file"]}')
        frames.append(pd.read_parquet(path, columns=METADATA))
    meta = pd.concat(frames, ignore_index=True)
    for column in ['observation_start', 'forecast_time', 'prediction_end']:
        meta[column] = pd.to_datetime(meta[column], utc=True).astype('datetime64[ns, UTC]')
    if meta.forecast_time.max() >= RESERVED_START or meta.prediction_end.max() > RESERVED_START:
        raise ValueError('Reserved period in the development table')
    if meta.duplicated(KEY).any() or not meta.label_status.isin(['positive', 'negative']).all():
        raise ValueError('Duplicate key or excluded label in the development table')
    return meta


def read_stored(control_dir, year, with_target):
    """Stored keys and scores of one year; the target column is read only when asked for."""
    columns = [*KEY, *SCORES, *(['target'] if with_target else [])]
    frame = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=columns)
    frame['forecast_time'] = pd.to_datetime(frame.forecast_time, utc=True).astype('datetime64[ns, UTC]')
    if frame.forecast_time.max() >= RESERVED_START:
        raise ValueError('Reserved period in stored predictions')
    return frame.sort_values(KEY).reset_index(drop=True)


def same_keys(a, b):
    a, b = a[KEY].sort_values(KEY).reset_index(drop=True), b[KEY].sort_values(KEY).reset_index(drop=True)
    return len(a) == len(b) and a.harp.eq(b.harp).all() and a.forecast_time.eq(b.forecast_time).all()


def check_ensemble(frame, weights, year):
    blend = weights['logistic_weight']*frame.logistic+weights['xgboost_weight']*frame.xgboost
    if float(np.max(np.abs(frame.ensemble-blend))) > ENSEMBLE_TOLERANCE:
        raise ValueError(f'Stored ensemble is not the fixed blend of the stored constituents: {year}')


def population_row(year, prior, prior_inputs, current, current_inputs):
    """Counts of the protocol's population block; the only label used is the stored target of the stack training year."""
    return dict(year=year, training_year=year-1, training_rows=len(prior), training_positives=int(prior.target.sum()),
                training_harps=int(prior.harp.nunique()), training_d6_available=int((prior_inputs.missing_d6 == 0).sum()),
                training_d24_available=int((prior_inputs.missing_d24 == 0).sum()), evaluation_rows=len(current),
                evaluation_harps=int(current.harp.nunique()), evaluation_d6_available=int((current_inputs.missing_d6 == 0).sum()),
                evaluation_d24_available=int((current_inputs.missing_d24 == 0).sum()),
                shared_harps=len(set(prior.harp) & set(current.harp)))


def fit_phase(config, pipeline, base, meta, control_dir, control_folds, control_thresholds):
    """Phase 1: stacks and thresholds from the previous year only. Labels at or after each evaluation year are hidden."""
    budget, params = config['budget'], config['stack']['logistic']
    thresholds, probabilities, stacks, population = {}, {}, {}, []
    stack_fits = 0
    for year in config['years']:
        split, audit = annual_fold(blind(meta, year), year)
        stored = control_folds[year]
        # The evaluation positives of the stored audit are a label count; they are compared in phase 2 only.
        if audit[:2] != stored[:2] or any(audit[2][k] != stored[2][k] for k in audit[2] if k != 'positives'):
            raise ValueError(f'Annual populations changed: {year}')
        if split['evaluation'].target.any():
            raise ValueError(f'Evaluation labels reached phase 1: {year}')
        calibration = split['calibration'].sort_values(KEY).reset_index(drop=True)
        prior = read_stored(control_dir, year-1, with_target=True)
        current = read_stored(control_dir, year, with_target=False)
        if not same_keys(prior, calibration) or not prior.target.eq(calibration.target).all():
            raise ValueError(f'Stored {year-1} predictions are not the calibration windows and labels of fold {year}')
        if not same_keys(current, split['evaluation']):
            raise ValueError(f'Stored {year} predictions are not the evaluation windows of fold {year}')
        if set(prior.harp) & set(current.harp):
            raise ValueError(f'Stack training and evaluation years share a HARP: {year}')
        for frame, which in [(prior, year-1), (current, year)]:
            check_ensemble(frame, base['ensemble'], which)
        z_prior, z_current = stack_inputs(prior.drop(columns='target')), stack_inputs(current)
        row = population_row(year, prior, z_prior, current, z_current)
        expected = config['population'][str(year)]
        if any(row[k] != expected[k] for k in POPULATION_FIELDS):
            raise ValueError(f'Population differs from the protocol: {year}')
        population.append(row)
        if stack_fits+STACKS_PER_YEAR > budget['stack_fits']:
            raise RuntimeError('Fit budget of the protocol would be exceeded')
        y_prior = prior.target.to_numpy(dtype=np.int8)
        chosen, coefficients = {CONTROL: control_thresholds[year]}, {}
        frame = z_current.reset_index(drop=True).copy()
        for candidate in CANDIDATES:
            inputs = config['stack']['inputs'][candidate]
            s_prior, s_current, coefficients[candidate] = fit_stack(
                params, z_prior[inputs].to_numpy(), y_prior, z_current[inputs].to_numpy())
            stack_fits += 1
            coefficients[candidate]['inputs'] = inputs
            chosen[candidate] = select_thresholds(pipeline, y_prior, s_prior)
            frame[candidate] = s_current
        thresholds[str(year)], stacks[str(year)], probabilities[year] = chosen, coefficients, frame
        print(f'{year}: alert thresholds ' + ', '.join(f'{c}={v["alert"]["threshold"]:.4f}' for c, v in chosen.items()), flush=True)
    if stack_fits != budget['stack_fits']:
        raise RuntimeError('Stack fits differ from the protocol budget')
    return thresholds, probabilities, stacks, population, stack_fits


def freeze_phase(output, thresholds, probabilities, stacks, population):
    """Write thresholds, stacks, populations and candidate scores and hash them; nothing after this may change them."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2)+'\n')
    (output/'stacks.json').write_text(json.dumps(stacks, indent=2)+'\n')
    pd.DataFrame(population).to_csv(output/'population.csv', index=False)
    for year, frame in probabilities.items():
        if {'target', 'label_status'} & set(frame.columns):
            raise ValueError('Phase 1 files never hold a label')
        frame.to_parquet(output/f'probabilities_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir())}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def direction_shares(scored, threshold):
    """Shares of alert FP windows by the direction classes of docs/alert-cooldown-20261125.md; descriptive only."""
    fp = direction_classes(scored, scored.probability.ge(threshold).to_numpy())
    return {f'alert_fp_share_{name}': (float(fp.direction.eq(name).mean()) if len(fp) else None) for name in CLASSES}


def meets_goal(summary):
    return bool(summary['all_year_primary'] or (summary['cycle25_primary'] and summary['cycle25_bootstrap_lower_above_zero']))


def specific_goal(summary):
    """Goal against control by a path, and beats restack_control in every year of that same path."""
    return bool((summary['all_year_primary'] and summary['beats_restack_all_years'])
                or (summary['cycle25_primary'] and summary['cycle25_bootstrap_lower_above_zero'] and summary['beats_restack_cycle25']))


def entry(part, judged=False, new_stack=False):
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
    if new_stack:
        beats = part.beats_restack.astype(bool)
        out.update(beats_restack_years=[int(y) for y in part.index[beats]], beats_restack_all_years=bool(beats.all()),
                   beats_restack_cycle25=bool(beats[CYCLE25].all()))
    return out


def read(summary):
    """T1, T2 or T3, tried in this order; the first that holds is the reading."""
    specific = [c for c in NEW_STACKS if specific_goal(summary[c])]
    meeting = [c for c in CANDIDATES if meets_goal(summary[c])]
    reading = READINGS[0] if specific else READINGS[1] if meeting else READINGS[2]
    return dict(reading=reading, specific_candidates_meeting_goal=len(specific), specific_candidates=specific,
                candidates_meeting_goal_against_control=meeting, outcome_label=OUTCOME[reading])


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
        stored = read_stored(control_dir, year, with_target=True)[[*KEY, 'target', 'ensemble']]
        candidate = pd.read_parquet(output/f'probabilities_{year}.parquet')
        candidate['forecast_time'] = pd.to_datetime(candidate.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        frame = labels.merge(stored.rename(columns={'ensemble': CONTROL, 'target': 'stored_target'}), on=KEY, how='inner')
        frame = frame.merge(candidate[[*KEY, *CANDIDATES]], on=KEY, how='inner')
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
        restack = year_rows[(RESTACK, 'alert')]
        for name in NEW_STACKS:
            row = year_rows[(name, 'alert')]
            row['beats_restack'] = bool(all(acceptance(row, restack, tolerance).values()))
            interval = paired_precision_bootstrap(frame, alarms[RESTACK], alarms[name])
            intervals.append(dict(year=year, candidate=name, reference=RESTACK, metric='alert_precision_difference', **interval))
            row.update(precision_difference_to_restack_lower=interval['lower'], precision_difference_to_restack_upper=interval['upper'])
        trend = year_rows[('trend_stack', 'alert')]
        trend['beats_constituents'] = bool(all(acceptance(trend, year_rows[('restack_constituents', 'alert')], tolerance).values()))
        interval = paired_precision_bootstrap(frame, alarms['restack_constituents'], alarms['trend_stack'])
        intervals.append(dict(year=year, candidate='trend_stack', reference='restack_constituents',
                              metric='alert_precision_difference', **interval))
        rows.extend(year_rows.values())
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    alert = table[table.tier.eq('alert')]
    summary = {name: entry(alert[alert.candidate.eq(name)].set_index('year'), name != CONTROL, name in NEW_STACKS) for name in names}
    trend = alert[alert.candidate.eq('trend_stack')].set_index('year')
    summary['descriptive'] = {'trend_beats_constituents_years': [int(y) for y in trend.index[trend.beats_constituents.astype(bool)]]}
    return table, summary


def run(config_path, output):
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
    stored_years = sorted({*config['years'], *(y-1 for y in config['years'])})
    for year in stored_years:
        names = ['predictions.parquet', *(['thresholds.json'] if year in config['years'] else [])]
        for name in names:
            if sha(control_dir/str(year)/name) != control_report['artifact_hashes'].get(f'{year}/{name}'):
                raise ValueError(f'Stored control file changed or missing: {year}/{name}')
    control_thresholds = {year: json.loads((control_dir/str(year)/'thresholds.json').read_text()) for year in config['years']}
    fallback = [year for year in config['years'] if control_thresholds[year]['alert']['fallback']]
    if fallback != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    pipeline = json.loads(Path(evidence['pipeline_protocol']).read_text())
    base = json.loads(Path(evidence['base_protocol']).read_text())
    meta = load_meta(Path(evidence['table']), evidence['table_report_sha256'])
    output.mkdir(parents=True)
    thresholds, probabilities, stacks, population, stack_fits = fit_phase(
        config, pipeline, base, meta, control_dir, control_folds, control_thresholds)
    phase1 = freeze_phase(output, thresholds, probabilities, stacks, population)
    del probabilities
    phase1_sha = sha(output/'phase1.json')
    table, summary = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    decision = read(summary)
    result = {'config_sha256': sha(config_path), 'phase1_sha256': phase1_sha, 'thresholds_sha256': phase1['thresholds.json'],
              'years': config['years'], 'stack_training_years': {str(y): y-1 for y in config['years']},
              'alert_fallback_years_control': fallback,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'population': population, 'stacks': stacks, 'acceptance': summary, 'decision': decision, 'reading': decision['reading'],
              'recipe_fits': 0, 'stack_fits': stack_fits, 'reserved_test_accessed': False, 'model_promoted': False,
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
