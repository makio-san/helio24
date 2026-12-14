"""Label-free causal prior-shift correction of the stored alert probabilities (config/label-shift-prior-v1.json).

Run once from the repository root:
    python -m scripts.audit_label_shift_prior --config config/label-shift-prior-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>

No model is fitted, no threshold is selected, nothing is downloaded and no timestamp of 2024 or later is read.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.calibration import cluster_intervals
from helio24.label_shift import (ESTIMATORS, KEY, MAX_ITERATIONS, RATE_FLOOR, RESERVED_START, SPAN, STEP, TOLERANCE, WARM_UP,
                                 apply_estimates, weekly_estimates)
from helio24.reference_forecasts import beats
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from scripts.audit_activity_history_relabelled import paired_precision_bootstrap
from scripts.audit_alarm_persistence import positive_run_stats, sha
from scripts.audit_near_miss_weighting import blind
from scripts.audit_two_tier import point as two_tier_point

META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
CANDIDATES = list(ESTIMATORS)
ARMS = ['control', *CANDIDATES]
YEARS = [2014, 2015, 2016, 2017, 2022, 2023]
CYCLE25 = [2022, 2023]
READINGS = ['P1_em_prior_gain', 'P2_mean_prior_gain', 'P3_no_gain']
OUTCOME = {'P1_em_prior_gain': 'result:goal-met', 'P2_mean_prior_gain': 'result:partial', 'P3_no_gain': 'result:no-gain'}
FROZEN = dict(span_days=90, step_days=7, warm_up_days=30, em_tolerance=1e-10, em_max_iterations=1000, rate_floor=1e-6)
PHASE1_COLUMNS = [*KEY, 'ensemble']


def point(frame, tier, chosen, year):
    """The two-tier alert point of one rule and year, also for a rule that raises no alarm.

    A rule with at least one alert window goes through `scripts.audit_two_tier.point` unchanged. The shared
    alarm episode evaluation behind it fails on an empty episode table, so a rule without any alert window
    is counted here: 0 TP, 0 FP, 0 episodes, every positive window and positive run missed, no precision.
    """
    if frame.probability.ge(chosen['threshold']).any():
        return two_tier_point(frame, tier, chosen, year)
    windows = frame.sort_values(['harp', 'forecast_time']).reset_index(drop=True).assign(alarm=False)
    if windows.duplicated(['harp', 'forecast_time']).any():
        raise ValueError('Duplicate forecast key')
    positives = int(windows.target.eq(1).sum())
    negatives = len(windows)-positives
    runs, _, _ = positive_run_stats(windows)
    interval = cluster_intervals(frame.target.to_numpy(), frame.probability.to_numpy(), frame.harp.to_numpy(),
                                 chosen['threshold'])
    row = dict(year=year, tier=tier, threshold=chosen['threshold'],
               calibration_recall=chosen.get('calibration_recall'), calibration_precision=chosen.get('calibration_precision'),
               fallback=chosen.get('fallback', False))
    row.update(tp=0, fp=0, fn=positives, tn=negatives, recall=0.0 if positives else None, precision=None, alarm_windows=0,
               episodes=0, episode_precision=None, positive_runs=runs, positive_runs_alarmed=0)
    row.update(missed_positive_runs=runs, accuracy=negatives/len(windows), always_negative_accuracy=negatives/len(windows),
               precision_lower=interval['precision']['lower'], precision_upper=interval['precision']['upper'],
               recall_lower=interval['recall']['lower'], recall_upper=interval['recall']['upper'])
    return row


def check_protocol(config):
    """Refuse anything but the frozen candidates, years, correction constants and zero-fit, zero-threshold budget."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if [c['id'] for c in config['candidates']] != CANDIDATES or config['control']['id'] != 'control':
        raise ValueError('Candidate set differs from the frozen one')
    rules = config['correction']
    if any(rules.get(k) != v for k, v in FROZEN.items()):
        raise ValueError('Span, step, warm-up, tolerance, iteration cap or rate floor differs from the frozen one')
    if (pd.Timedelta(days=rules['span_days']) != SPAN or pd.Timedelta(days=rules['step_days']) != STEP
            or pd.Timedelta(days=rules['warm_up_days']) != WARM_UP or rules['em_tolerance'] != TOLERANCE
            or rules['em_max_iterations'] != MAX_ITERATIONS or rules['rate_floor'] != RATE_FLOOR):
        raise ValueError('Frozen constants of helio24.label_shift changed')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years) or not set(CYCLE25) <= set(years):
        raise ValueError('Only development years before the reserved test, including 2022 and 2023, are allowed')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')
    budget = config['budget']
    if (budget.get('model_fits') != 0 or budget.get('new_thresholds') != 0 or budget.get('downloads') != 0
            or budget.get('candidates') != len(CANDIDATES)):
        raise ValueError('The protocol fits no model, selects no threshold, downloads nothing and has two candidates')


def check_audit(audit, stored, year, with_evaluation_positives):
    """The fold of the relabelled table must equal the stored control fold (evaluation positives only once labels are read)."""
    if audit[:2] != stored[:2] or any(audit[2][k] != stored[2][k] for k in audit[2]
                                      if with_evaluation_positives or k != 'positives'):
        raise ValueError(f'Annual populations changed: {year}')


def correction_phase(config, meta, control_dir, control_folds):
    """Phase 1: base rate from the calibration year, weekly label-free estimates and corrected probabilities.

    Every label at or after the evaluation year is hidden before the fold is built, and only the key and ensemble
    columns of the stored predictions are read.
    """
    thresholds, corrected, priors = {}, {}, []
    for year in config['years']:
        hidden = blind(meta, year)
        split, audit = annual_fold(hidden, year)
        check_audit(audit, control_folds[year], year, with_evaluation_positives=False)
        evaluation, calibration = split['evaluation'], split['calibration']
        if evaluation.target.any() or max(g.prediction_end.max() for g in split.values()) > RESERVED_START:
            raise ValueError(f'Evaluation labels or reserved period reached phase 1: {year}')
        base_rate = float(calibration.target.mean())
        if not 0 < base_rate < 1:
            raise ValueError(f'Calibration year lacks both classes: {year}')
        scores = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=PHASE1_COLUMNS)
        if len(scores) != len(evaluation) or len(scores.merge(evaluation[KEY], on=KEY)) != len(evaluation):
            raise ValueError(f'Stored control evaluation keys differ from the fold: {year}')
        if scores.forecast_time.max() >= RESERVED_START:
            raise ValueError('Reserved period reached phase 1')
        estimates = weekly_estimates(scores, year, base_rate)
        corrected[year] = apply_estimates(scores, estimates, base_rate).sort_values(KEY).reset_index(drop=True)
        priors.append(estimates)
        stored = json.loads((control_dir/str(year)/'thresholds.json').read_text())
        thresholds[str(year)] = {'control': stored, **{c: {'alert': dict(stored['alert'])} for c in CANDIDATES},
                                 'calibration_base_rate': base_rate, 'calibration_windows': int(len(calibration)),
                                 'corrected_windows': int(corrected[year].corrected.sum()),
                                 'active_updates': int(estimates.active.sum()),
                                 'em_not_converged_updates': int(estimates.em_converged.eq(False).sum())}
        print(f'{year}: {int(estimates.active.sum())} active updates, {int(corrected[year].corrected.sum())} corrected windows',
              flush=True)
    return thresholds, corrected, pd.concat(priors, ignore_index=True)


def freeze_phase(output, thresholds, corrected, priors):
    """Write thresholds, weekly estimates and corrected probabilities, and hash every phase 1 file."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2)+'\n')
    priors.to_csv(output/'priors.csv', index=False)
    for year, frame in corrected.items():
        frame.to_parquet(output/f'corrected_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir()) if p.is_file()}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def below_zero(interval):
    """The paired interval lies entirely below 0; no usable interval counts as below 0."""
    return interval.get('upper') is None or interval['upper'] < 0


def meets_gain(alert, intervals, candidate, years):
    """Helps in both 2022 and 2023, and no evaluated year with the paired interval entirely below 0."""
    helps = all(beats(alert[(candidate, y)], alert[('control', y)]) for y in CYCLE25)
    return bool(helps and not any(below_zero(intervals[(candidate, y)]) for y in years))


def decide(alert, intervals, years):
    """P1, P2 or P3, tried in this order; the first that holds is the reading.

    alert maps (arm, year) to a dict with precision and missed_positive_runs; intervals maps (candidate, year) to a dict
    with lower and upper.
    """
    gain = {c: meets_gain(alert, intervals, c, years) for c in CANDIDATES}
    reading = READINGS[0] if gain['em_prior'] else READINGS[1] if gain['mean_prior'] else READINGS[2]
    return dict(reading=reading, outcome_label=OUTCOME[reading], em_prior_meets_gain=int(gain['em_prior']),
                mean_prior_meets_gain=int(gain['mean_prior']),
                em_step_attributed=bool(gain['em_prior'] and not gain['mean_prior']),
                helps={c: [int(y) for y in years if beats(alert[(c, y)], alert[('control', y)])] for c in CANDIDATES},
                interval_below_zero={c: [int(y) for y in years if below_zero(intervals[(c, y)])] for c in CANDIDATES},
                em_beats_mean=[int(y) for y in years if beats(alert[('em_prior', y)], alert[('mean_prior', y)])],
                needs_human_issue=bool(reading == READINGS[0]))


def realised_rates(frame, priors, year):
    """Descriptive, after phase 2: the realised positive window rate of each update's trailing span and following week."""
    rows = []
    times, target = frame.forecast_time, frame.target
    for row in priors[priors.year.eq(year)].itertuples(index=False):
        trailing = target[times.ge(row.update-SPAN) & times.lt(row.update)]
        week = target[times.ge(row.update) & times.lt(row.update+STEP)]
        rows.append(dict(year=year, update=row.update, active=row.active, base_rate=row.base_rate, em_rate=row.em_rate,
                         mean_rate=row.mean_rate, trailing_windows=int(len(trailing)),
                         trailing_realised_rate=float(trailing.mean()) if len(trailing) else None,
                         week_windows=int(len(week)), week_realised_rate=float(week.mean()) if len(week) else None))
    return rows


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels are read only here, after phase 1 was written and hashed."""
    priors = pd.read_csv(output/'priors.csv', parse_dates=['update'])
    rows, interval_rows, realised, alert, intervals = [], [], [], {}, {}
    for year in config['years']:
        split, audit = annual_fold(meta, year)
        check_audit(audit, control_folds[year], year, with_evaluation_positives=True)
        labels = split['evaluation'][[*KEY, 'target', 'missing_fraction']]
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'ensemble', 'alert_alarm'])
        corrected = pd.read_parquet(output/f'corrected_{year}.parquet')
        frame = labels.merge(stored.rename(columns={'target': 'stored_target'}), on=KEY, how='inner')
        frame = frame.merge(corrected, on=KEY, how='inner')
        if not len(frame) == len(labels) == len(stored) == len(corrected):
            raise ValueError(f'Evaluation keys do not match: {year}')
        if not frame.target.eq(frame.stored_target).all():
            raise ValueError(f'Stored control labels differ from the relabelled table: {year}')
        if not np.array_equal(frame.ensemble.to_numpy(), frame.control.to_numpy()):
            raise ValueError(f'Corrected file does not carry the stored probabilities: {year}')
        chosen = thresholds[str(year)]
        if not frame.alert_alarm.eq(frame.ensemble.ge(chosen['control']['alert']['threshold'])).all():
            raise ValueError(f'Stored alert alarms differ from the stored threshold: {year}')
        if frame.forecast_time.max() >= RESERVED_START:
            raise ValueError('Reserved period reached the evaluation')
        frame = frame.drop(columns=['stored_target', 'ensemble', 'alert_alarm']).sort_values(KEY).reset_index(drop=True)
        alarms = {}
        for arm in ARMS:
            tier = chosen[arm]['alert']
            scored = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=frame[arm].to_numpy(dtype=float))
            alarms[arm] = scored.probability.ge(tier['threshold']).to_numpy()
            row = point(scored, 'alert', tier, year)
            row.update(candidate=arm, corrected_windows=int(frame.corrected.sum()) if arm != 'control' else 0,
                       calibration_base_rate=chosen['calibration_base_rate'])
            rows.append(row)
            alert[(arm, year)] = row
        for candidate in CANDIDATES:
            interval = paired_precision_bootstrap(frame, alarms['control'], alarms[candidate])
            intervals[(candidate, year)] = interval
            interval_rows.append(dict(year=year, candidate=candidate, reference='control', metric='alert_precision_difference',
                                      **interval))
            row = alert[(candidate, year)]
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'],
                       helps=beats(row, alert[('control', year)]), interval_below_zero=below_zero(interval))
        alert[('em_prior', year)]['beats_mean_prior'] = beats(alert[('em_prior', year)], alert[('mean_prior', year)])
        realised.extend(realised_rates(frame, priors, year))
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(interval_rows).to_csv(output/'intervals.csv', index=False)
    pd.DataFrame(realised).to_csv(output/'priors_realised.csv', index=False)
    return table, decide(alert, intervals, config['years'])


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
                           (Path(evidence['operating_point']), evidence['operating_point_sha256'])]:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    control_report = json.loads((control_dir/'report.json').read_text())
    control_folds = {f['year']: f['audit'] for f in control_report['folds'] if f['year'] in config['years']}
    if sorted(control_folds) != config['years']:
        raise ValueError('The control report lacks an evaluated year')
    fallback = []
    for year in config['years']:
        for name in ['thresholds.json', 'predictions.parquet']:
            if sha(control_dir/str(year)/name) != control_report['artifact_hashes'][f'{year}/{name}']:
                raise ValueError(f'Stored control file changed: {year}/{name}')
        if json.loads((control_dir/str(year)/'thresholds.json').read_text())['alert']['fallback']:
            fallback.append(year)
    if fallback != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    groups, _ = load_development(Path(evidence['table']), evidence['table_report_sha256'])
    meta = pd.concat([g[META] for g in groups.values()], ignore_index=True)
    del groups
    if meta.forecast_time.max() >= RESERVED_START:
        raise ValueError('Reserved period in the development table')
    output.mkdir(parents=True)
    thresholds, corrected, priors = correction_phase(config, meta, control_dir, control_folds)
    phase1 = freeze_phase(output, thresholds, corrected, priors)
    del corrected
    phase1_sha = sha(output/'phase1.json')
    table, decision = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    result = {'config_sha256': sha(config_path), 'phase1_sha256': phase1_sha, 'thresholds_sha256': phase1['thresholds.json'],
              'priors_sha256': phase1['priors.csv'], 'years': config['years'], 'alert_fallback_years_control': fallback,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'base_rates': {y: thresholds[y]['calibration_base_rate'] for y in thresholds},
              'em_not_converged_updates': {y: thresholds[y]['em_not_converged_updates'] for y in thresholds},
              'decision': decision, 'reading': decision['reading'], 'model_fits': 0, 'new_thresholds': 0,
              'reserved_test_accessed': False, 'model_promoted': False, 'threshold_adopted': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir()) if p.is_file()}}
    (output/'report.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    return result, table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table[['year', 'candidate', 'threshold', 'fallback', 'tp', 'fp', 'recall', 'precision', 'alarm_windows',
                 'missed_positive_runs', 'positive_runs', 'corrected_windows']].round(4).to_string(index=False))
    print(json.dumps(result['decision'], indent=1))
