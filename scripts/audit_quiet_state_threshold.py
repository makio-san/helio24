"""Separate prior-year alert threshold for windows in a causal SGAS quiet state (config/quiet-state-threshold-v1.json).

One refit of the unchanged recipes per year (refit_unchanged, pooled thresholds) and, on the same probabilities, a state-split
alert threshold whose causal_quiet value is chosen on the calibration year only (state_split). The causal SGAS state of
config/activity-history-v1.json routes the threshold; it is never a model input. The control is the stored pipeline.

Run once from the repository root:
    OMP_NUM_THREADS=3 python -m scripts.audit_quiet_state_threshold --config config/quiet-state-threshold-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>
"""
import argparse
import gc
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.data import FEATURE_COLUMNS
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from scripts.audit_activity_history import THREE, attach_history
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap, precision_at_recall
from scripts.audit_alarm_persistence import sha
from scripts.audit_alert_cooldown import assert_development_period, tier_row
from scripts.audit_alert_fp_activity import check_source_period
from scripts.audit_causal_onset import ALL_STATES, causal_state, load_sgas_products
from scripts.audit_cycle25 import decomposition
from scripts.audit_cycle25_relabelled import alert_false_positive_origin
from scripts.audit_missed_runs import alert_episode_start, positive_runs
from scripts.audit_near_miss_weighting import blind, entry, fit_weighted
from scripts.audit_region_context_sources import SAFETY, load_mapping
from scripts.audit_two_tier import point
from scripts.rebuild_walk_forward_v2 import select_thresholds

ROOT = Path(__file__).resolve().parents[1]
KEY = ['harp', 'forecast_time']
TIERS = ['watch', 'alert']
META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
CONTROL = 'control'
CANDIDATES = ['refit_unchanged', 'state_split']
QUIET, ACTIVE, NO_HISTORY = 'causal_quiet', 'causal_active', 'no_history'
CONSTITUENTS = 2
MAX_CONSTITUENT_FITS = 12
CYCLE25 = [2022, 2023]
PRECISION_MARGIN = -0.02
RECALL_TOLERANCE = 1e-12
BOOTSTRAP = {'draws': 1000, 'seed': 24, 'cluster': 'harp', 'quantiles': [0.025, 0.975]}
RESERVED = '2024-01-01'
RESERVED_START = pd.Timestamp(RESERVED, tz='UTC')
READINGS = ['S1_split_helps', 'S2_one_cycle25_year', 'S3_no_gain']
OUTCOME = {'S1_split_helps': 'result:goal-met', 'S2_one_cycle25_year': 'result:partial', 'S3_no_gain': 'result:no-gain'}
POPULATION_CHECKED = ['train_rows', 'train_positives', 'train_negatives', 'train_harps', 'flaring_train_harps',
                      'calibration_rows', 'calibration_positives', 'evaluation_rows']
QUIET_FALLBACKS = ['no_active_positive', 'zero_active_recall', 'no_quiet_positive']


def check_protocol(config):
    """Refuse anything but the frozen candidates, state, threshold rule, margin, budget and development years."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if config['control']['id'] != CONTROL or [c['id'] for c in config['candidates']] != CANDIDATES:
        raise ValueError('Control or candidate set differs from the frozen one')
    state = config['causal_state']
    if state['bins'] != [QUIET, ACTIVE, NO_HISTORY] or state['routed_bin'] != QUIET:
        raise ValueError('Causal bins differ from the frozen protocol')
    if pd.Timedelta(hours=state['window_span_hours']) != THREE or pd.Timedelta(minutes=state['safety_minutes']) != SAFETY:
        raise ValueError('Causal span or safety margin differs from config/activity-history-v1.json')
    rule = config['quiet_threshold_rule']
    if rule['recall_tolerance'] != RECALL_TOLERANCE or rule['fallback_reasons'] != QUIET_FALLBACKS or rule['tier'] != 'alert':
        raise ValueError('Quiet threshold rule differs from the frozen protocol')
    split = config['split_goal']
    if split['precision_difference_lower_above'] != PRECISION_MARGIN or split['years'] != CYCLE25 or split['bootstrap'] != BOOTSTRAP:
        raise ValueError('Split goal differs from the frozen protocol')
    if [key for key in config['reading'] if key != 'exclusive'] != READINGS:
        raise ValueError('Readings differ from the frozen protocol')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years):
        raise ValueError('Only development years before the reserved test are allowed')
    if not set(CYCLE25) <= set(years):
        raise ValueError('The reading needs 2022 and 2023')
    budget = config['budget']
    fits = budget['constituent_fits']
    if fits != len(years)*CONSTITUENTS or fits > MAX_CONSTITUENT_FITS:
        raise ValueError('Fit budget differs from 1 refit x constituents x years or exceeds 12')
    if budget['hyperparameter_search'] != 0 or budget['downloads'] != 0:
        raise ValueError('No search and no download')
    if config['sgas_issue_dates_before'] != RESERVED:
        raise ValueError('SGAS must be read only with issue dates before 2024-01-01')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')


def window_states(frame, mapping, reports, events):
    """Causal SGAS state of each window from products issued at or before t - 30 min; never a label."""
    history = attach_history(frame[KEY], mapping, reports, events)
    return pd.DataFrame({'history_available': history.history_available.to_numpy(), 'reg_mx_3d': history.reg_mx_3d.to_numpy(),
                         'causal_state': causal_state(history)}, index=frame.index)


def quiet_threshold(y_cal, p_cal, state, pooled):
    """Highest threshold at which calibration causal_quiet window recall is at least the calibration causal_active window
    recall of the pooled alert threshold; the pooled threshold when the target is undefined or zero or no quiet positive exists."""
    y = np.asarray(y_cal) == 1
    p = np.asarray(p_cal, dtype=float)
    state = np.asarray(state)
    record = {'pooled_threshold': float(pooled)}
    for name in ALL_STATES:
        part = state == name
        positives = p[part & y]
        record[f'calibration_{name}_windows'] = int(part.sum())
        record[f'calibration_{name}_positives'] = int(len(positives))
        record[f'calibration_{name}_recall_at_pooled'] = float((positives >= pooled).mean()) if len(positives) else None
    target = record[f'calibration_{ACTIVE}_recall_at_pooled']
    quiet = np.sort(p[(state == QUIET) & y])
    reason = None
    if target is None:
        reason = 'no_active_positive'
    elif target == 0:
        reason = 'zero_active_recall'
    elif not len(quiet):
        reason = 'no_quiet_positive'
    if reason is None:
        values = np.unique(quiet)
        recall = (len(quiet)-np.searchsorted(quiet, values, side='left'))/len(quiet)
        threshold = float(values[recall >= target-RECALL_TOLERANCE].max())
    else:
        threshold = float(pooled)
    part = state == QUIET
    alarmed = part & (p >= threshold)
    record.update(target_recall=target, quiet_threshold=threshold, fallback=reason is not None, fallback_reason=reason,
                  direction='equal' if threshold == pooled else 'lower' if threshold < pooled else 'higher',
                  calibration_quiet_recall_at_quiet_threshold=float((quiet >= threshold).mean()) if len(quiet) else None,
                  calibration_quiet_alert_windows=int(alarmed.sum()),
                  calibration_quiet_precision_at_quiet_threshold=float(y[alarmed].mean()) if alarmed.any() else None)
    return record


def split_alarm(probability, state, pooled, quiet):
    """state_split alert: the quiet threshold on causal_quiet windows, the pooled threshold everywhere else."""
    probability, state = np.asarray(probability, dtype=float), np.asarray(state)
    return np.where(state == QUIET, probability >= quiet, probability >= pooled)


def fit_phase(config, base, pipeline, meta, features, control_folds, control_thresholds, states, fit=fit_weighted):
    """Phase 1: fits, causal states and thresholds. Labels at or after each evaluation year are hidden before the fold is built."""
    budget = config['budget']['constituent_fits']
    thresholds, probabilities, calibration_rows, fits = {}, {}, [], 0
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
        if fits+CONSTITUENTS > budget:
            raise RuntimeError('Fit budget of the protocol would be exceeded')
        p_cal, p_eval, used = fit(base, x, y_train, y_cal, np.ones(len(y_train)))
        fits += used
        pooled = select_thresholds(pipeline, y_cal, p_cal)
        cal_state = states(calibration[KEY])
        eval_state = states(evaluation[KEY])
        rule = quiet_threshold(y_cal, p_cal, cal_state.causal_state.to_numpy(), pooled['alert']['threshold'])
        by_state = {QUIET: rule['quiet_threshold'], ACTIVE: pooled['alert']['threshold'], NO_HISTORY: pooled['alert']['threshold']}
        thresholds[str(year)] = {CONTROL: control_thresholds[year], 'refit_unchanged': pooled,
                                 'state_split': {**pooled, 'alert_by_state': by_state, 'quiet_rule': rule}}
        calibration_rows.append(dict(year=year, **rule))
        frame = evaluation[KEY].reset_index(drop=True)
        frame['refit_unchanged'] = p_eval
        for column in ['history_available', 'reg_mx_3d', 'causal_state']:
            frame[column] = eval_state[column].to_numpy()
        frame['state_split_alert'] = split_alarm(p_eval, frame.causal_state, pooled['alert']['threshold'], rule['quiet_threshold'])
        probabilities[year] = frame
        print(f'{year}: pooled alert {pooled["alert"]["threshold"]:.4f}, quiet alert {rule["quiet_threshold"]:.4f} '
              f'({rule["fallback_reason"] or rule["direction"]})', flush=True)
        del split, x
        gc.collect()
    if fits != budget:
        raise RuntimeError('Constituent fits differ from the protocol budget')
    return thresholds, probabilities, calibration_rows, fits


def freeze_phase(output, thresholds, probabilities, calibration_rows):
    """Write thresholds, calibration state records and evaluation probabilities and states, and hash them."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2)+'\n')
    pd.DataFrame(calibration_rows).to_csv(output/'calibration_states.csv', index=False)
    for year, frame in probabilities.items():
        frame.to_parquet(output/f'probabilities_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir())}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def read(split_goal):
    """S1, S2 or S3 from the split goal of 2022 and 2023; every result falls in exactly one."""
    met = [year for year in CYCLE25 if split_goal.get(year, False)]
    reading = READINGS[0] if len(met) == len(CYCLE25) else READINGS[1] if met else READINGS[2]
    return dict(reading=reading, split_goal_cycle25_years=met, split_goal_both_cycle25_years=int(reading == READINGS[0]),
                outcome_label=OUTCOME[reading])


def state_rows(frame, year, alarms):
    """Per arm and causal state: evaluation windows, alert windows, TP, FP and share of the arm's alert windows (descriptive)."""
    out = []
    target = frame.target.eq(1).to_numpy()
    for name, alarm in alarms.items():
        total = int(alarm.sum())
        for state in ALL_STATES:
            part = frame.causal_state.eq(state).to_numpy()
            out.append(dict(year=year, candidate=name, causal_state=state, windows=int(part.sum()),
                            positive_windows=int((part & target).sum()), alert_windows=int((part & alarm).sum()),
                            alert_tp=int((part & alarm & target).sum()), alert_fp=int((part & alarm & ~target).sum()),
                            share_of_alert_windows=float((part & alarm).sum()/total) if total else None))
    return out


def run_rows(frame, year, alarms, rows):
    """Positive runs per arm by causal state at the first window of the run; totals must equal the tier rows."""
    states = frame.set_index(KEY).causal_state
    out = []
    for name, alarm in alarms.items():
        scored = frame[[*KEY, 'target']].assign(alert_alarm=alarm)
        scored['alert_episode_start'] = alert_episode_start(scored)
        runs = positive_runs(scored)
        runs['causal_state'] = states.reindex(pd.MultiIndex.from_arrays([runs.harp, runs.run_start])).to_numpy()
        if int((~runs.alarmed).sum()) != rows[(name, 'alert')]['missed_positive_runs']:
            raise ValueError(f'Positive runs disagree with the tier measures: {year} {name}')
        for state in ALL_STATES:
            part = runs[runs.causal_state.eq(state)]
            out.append(dict(year=year, candidate=name, causal_state=state, positive_runs=len(part),
                            missed_positive_runs=int((~part.alarmed).sum())))
    return out


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels are read only here, after phase 1 was written and hashed."""
    tolerance = config['acceptance']['per_year_primary']['window_recall_drop_at_most']
    names = [CONTROL, *CANDIDATES]
    rows, intervals, state_out, run_out, goals = [], [], [], [], {}
    for year in config['years']:
        split, audit = annual_fold(meta, year)
        if audit != control_folds[year]:
            raise ValueError(f'Annual populations changed: {year}')
        labels = split['evaluation'][[*KEY, 'target', 'missing_fraction']]
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'ensemble'])
        arms = pd.read_parquet(output/f'probabilities_{year}.parquet')
        frame = labels.merge(stored.rename(columns={'ensemble': CONTROL, 'target': 'stored_target'}), on=KEY, how='inner')
        frame = frame.merge(arms, on=KEY, how='inner')
        if not len(frame) == len(labels) == len(stored) == len(arms):
            raise ValueError(f'Evaluation keys do not match: {year}')
        if not frame.target.eq(frame.stored_target).all():
            raise ValueError(f'Stored control labels differ from the relabelled table: {year}')
        if frame.forecast_time.max() >= RESERVED_START:
            raise ValueError('Reserved period reached the evaluation')
        frame = frame.drop(columns='stored_target').sort_values(KEY).reset_index(drop=True)
        chosen = thresholds[str(year)]
        pooled = chosen['refit_unchanged']['alert']['threshold']
        alarms = {CONTROL: frame[CONTROL].ge(chosen[CONTROL]['alert']['threshold']).to_numpy(),
                  'refit_unchanged': frame.refit_unchanged.ge(pooled).to_numpy(),
                  'state_split': frame.state_split_alert.to_numpy(dtype=bool)}
        outside = frame.causal_state.ne(QUIET).to_numpy()
        if not np.array_equal(alarms['state_split'][outside], alarms['refit_unchanged'][outside]):
            raise ValueError(f'state_split differs from the pooled threshold outside causal_quiet: {year}')
        year_rows = {}
        for name in names:
            source = 'refit_unchanged' if name == 'state_split' else name
            scored = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=frame[source])
            parts = decomposition(scored, chosen[name]['watch']['threshold'])
            for tier in TIERS:
                if name == 'state_split' and tier == 'alert':
                    row = tier_row(frame, alarms[name], tier, chosen[name][tier], year, name)
                    quiet = chosen[name]['quiet_rule']
                    row.update(quiet_threshold=quiet['quiet_threshold'], quiet_rule_fallback=quiet['fallback'],
                               quiet_rule_fallback_reason=quiet['fallback_reason'])
                    binary = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=alarms[name].astype(float))
                    origin = alert_false_positive_origin(binary, .5)
                else:
                    row = point(scored, tier, chosen[name][tier], year)
                    origin = alert_false_positive_origin(scored, chosen[name][tier]['threshold']) if tier == 'alert' else None
                row.update(candidate=name, average_precision=parts['overall_ap'], within_flaring_ap=parts['within_flaring_ap'],
                           region_ap=parts['region_ap'])
                if origin is not None:
                    row.update(alert_fp_share_never_flaring_harps=origin['alert_fp_share_never_flaring_harps'],
                               alert_fp_share_within_72h_of_positive=origin['alert_fp_share_within_72h_of_positive'])
                year_rows[(name, tier)] = row
        control = year_rows[(CONTROL, 'alert')]
        control['precision_at_control_recall'] = control['precision']
        year_rows[('refit_unchanged', 'alert')]['precision_at_control_recall'] = precision_at_recall(
            frame.target.to_numpy(), frame.refit_unchanged.to_numpy(), control['recall'])
        year_rows[('state_split', 'alert')]['precision_at_control_recall'] = None
        for name in CANDIDATES:
            row = year_rows[(name, 'alert')]
            flags = acceptance(row, control, tolerance)
            row.update(flags)
            row['primary_met'] = bool(all(flags.values()))
            interval = paired_precision_bootstrap(frame, alarms[CONTROL], alarms[name], BOOTSTRAP['draws'], BOOTSTRAP['seed'])
            intervals.append(dict(year=year, candidate=name, reference=CONTROL, metric='alert_precision_difference', **interval))
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'])
        split_row, refit_row = year_rows[('state_split', 'alert')], year_rows[('refit_unchanged', 'alert')]
        interval = paired_precision_bootstrap(frame, alarms['refit_unchanged'], alarms['state_split'], BOOTSTRAP['draws'], BOOTSTRAP['seed'])
        intervals.append(dict(year=year, candidate='state_split', reference='refit_unchanged', metric='alert_precision_difference', **interval))
        fewer = bool(split_row['missed_positive_runs'] < refit_row['missed_positive_runs'])
        within = bool(interval['lower'] is not None and interval['lower'] > PRECISION_MARGIN)
        split_row.update(fewer_missed_runs_than_refit=fewer, precision_difference_to_refit_lower=interval['lower'],
                         precision_difference_to_refit_upper=interval['upper'], precision_within_margin_of_refit=within,
                         split_goal_met=fewer and within)
        goals[year] = fewer and within
        state_out.extend(state_rows(frame, year, alarms))
        run_out.extend(run_rows(frame, year, alarms, year_rows))
        rows.extend(year_rows.values())
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    pd.DataFrame(state_out).to_csv(output/'states.csv', index=False)
    pd.DataFrame(run_out).to_csv(output/'runs_by_state.csv', index=False)
    alert = table[table.tier.eq('alert')]
    summary = {name: entry(alert[alert.candidate.eq(name)].set_index('year'), CONTROL if name in CANDIDATES else None) for name in names}
    summary['state_split'].update(split_goal_years=[int(y) for y in config['years'] if goals[y]])
    return table, summary, goals


def check_inputs(config, years):
    evidence = config['evidence']
    control_dir = Path(evidence['control'])
    sgas_dir, mapping_dir = Path(evidence['sgas_directory']), Path(evidence['mapping_directory'])
    checks = [(Path(evidence['table'])/'report.json', evidence['table_report_sha256']),
              (control_dir/'report.json', evidence['control_report_sha256']),
              (sgas_dir/'manifest.json', evidence['sgas_manifest_sha256']),
              (mapping_dir/'manifest.json', evidence['mapping_manifest_sha256'])]
    for name in ['pipeline_protocol', 'base_protocol', 'operating_point', 'history_protocol', 'acceptance_source']:
        checks.append((Path(evidence[name]), evidence[f'{name}_sha256']))
    for path, expected in checks:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    control_report = json.loads((control_dir/'report.json').read_text())
    control_thresholds = {}
    for year in years:
        for name in ['thresholds.json', 'predictions.parquet']:
            if sha(control_dir/str(year)/name) != control_report['artifact_hashes'][f'{year}/{name}']:
                raise ValueError(f'Stored control file changed: {year}/{name}')
        control_thresholds[year] = json.loads((control_dir/str(year)/'thresholds.json').read_text())
    check_source_period(sgas_dir, 'date')
    check_source_period(mapping_dir, 'month')
    control_folds = {f['year']: f['audit'] for f in control_report['folds'] if f['year'] in years}
    return control_folds, control_thresholds


def run(config_path, output, fit=fit_weighted):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    years = config['years']
    evidence = config['evidence']
    control_dir = Path(evidence['control'])
    control_folds, control_thresholds = check_inputs(config, years)
    fallback = [year for year in years if control_thresholds[year]['alert']['fallback']]
    if fallback != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    pipeline = json.loads(Path(evidence['pipeline_protocol']).read_text())
    base = json.loads(Path(evidence['base_protocol']).read_text())
    reports, events, problems = load_sgas_products(Path(evidence['sgas_directory']))
    mapping, _, _ = load_mapping(Path(evidence['mapping_directory']))
    assert_development_period(pd.to_datetime(pd.Series(mapping.date.astype(str)), utc=True))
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

    def states(frame):
        return window_states(frame, mapping, reports, events)

    thresholds, probabilities, calibration_rows, fits = fit_phase(config, base, pipeline, meta, features, control_folds,
                                                                  control_thresholds, states, fit)
    del features
    phase1 = freeze_phase(output, thresholds, probabilities, calibration_rows)
    del probabilities
    phase1_sha = sha(output/'phase1.json')
    table, summary, goals = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    decision = read(goals)
    protocol_sha = sha(config_path)
    result = {'protocol': config['id'], 'protocol_sha256': protocol_sha, 'config_sha256': protocol_sha,
              'phase1_sha256': phase1_sha, 'thresholds_sha256': phase1['thresholds.json'], 'years': years,
              'alert_fallback_years_control': fallback, 'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'quiet_rule': {str(r['year']): {k: r[k] for k in ['pooled_threshold', 'quiet_threshold', 'direction', 'fallback',
                                                                 'fallback_reason', 'target_recall']} for r in calibration_rows},
              'split_goal_by_year': {str(y): bool(goals[y]) for y in years},
              'sgas_products_read': len(reports), 'sgas_event_rows': len(events), 'sgas_problems': problems,
              'acceptance': summary, 'decision': decision, 'reading': decision['reading'], 'outcome_label': decision['outcome_label'],
              'constituent_fits': fits, 'sgas_used_as_feature': False, 'reserved_test_accessed': False, 'model_promoted': False,
              'threshold_adopted': False, 'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2, default=float)+'\n')
    return result, table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table[['year', 'candidate', 'tier', 'fallback', 'tp', 'fp', 'recall', 'precision', 'missed_positive_runs',
                 'positive_runs']].round(4).to_string(index=False))
    print(json.dumps({'decision': result['decision'], 'quiet_rule': result['quiet_rule']}, indent=1))
