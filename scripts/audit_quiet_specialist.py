"""Quiet-state specialist of the unchanged recipes routed by the causal SGAS state (config/quiet-specialist-v1.json).

One pooled refit of the unchanged recipes per year (refit_unchanged) and one fit of the same recipes on the training-role
windows in state causal_quiet only (quiet_specialist), calibrated on the causal_quiet windows of the prior year. The specialist
scores causal_quiet calibration and evaluation windows; every other window keeps the pooled refit. The causal SGAS state of
config/activity-history-v1.json selects rows and routes windows; it is never a model input. The control is the stored pipeline.

Run once from the repository root:
    OMP_NUM_THREADS=3 python -m scripts.audit_quiet_specialist --config config/quiet-specialist-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>
"""
import argparse
import gc
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from helio24.data import FEATURE_COLUMNS
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from scripts.audit_activity_history import THREE
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap, precision_at_recall
from scripts.audit_alarm_persistence import sha
from scripts.audit_alert_cooldown import assert_development_period
from scripts.audit_alert_fp_activity import check_source_period
from scripts.audit_causal_onset import ALL_STATES, load_sgas_products
from scripts.audit_cycle25 import decomposition
from scripts.audit_cycle25_relabelled import alert_false_positive_origin
from scripts.audit_near_miss_weighting import blind, entry, fit_weighted
from scripts.audit_quiet_state_threshold import POPULATION_CHECKED, run_rows, state_rows, window_states
from scripts.audit_region_context_sources import SAFETY, load_mapping
from scripts.audit_two_tier import point
from scripts.rebuild_walk_forward_v2 import select_thresholds

KEY = ['harp', 'forecast_time']
TIERS = ['watch', 'alert']
META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
CONTROL = 'control'
REFIT, SPECIALIST = 'refit_unchanged', 'quiet_specialist'
CANDIDATES = [REFIT, SPECIALIST]
QUIET, ACTIVE, NO_HISTORY = 'causal_quiet', 'causal_active', 'no_history'
CONSTITUENTS = 2
MAX_CONSTITUENT_FITS = 24
CYCLE25 = [2022, 2023]
PRECISION_MARGIN = -0.02
BOOTSTRAP = {'draws': 1000, 'seed': 24, 'cluster': 'harp', 'quantiles': [0.025, 0.975]}
RESERVED = '2024-01-01'
RESERVED_START = pd.Timestamp(RESERVED, tz='UTC')
READINGS = ['Q1_specialist_helps', 'Q2_one_cycle25_year', 'Q3_no_gain']
OUTCOME = {'Q1_specialist_helps': 'result:goal-met', 'Q2_one_cycle25_year': 'result:partial', 'Q3_no_gain': 'result:no-gain'}
SPECIALIST_FALLBACKS = ['no_quiet_calibration_positive', 'no_quiet_calibration_negative']
STATE_COUNTS = [f'train_{state}_{kind}' for state in ALL_STATES for kind in ['rows', 'positives', 'harps', 'flaring_harps']]
PROTOCOL_FILES = ['pipeline_protocol', 'base_protocol', 'operating_point', 'history_protocol', 'acceptance_source',
                  'state_protocol', 'sibling_protocol', 'refit_protocol']


def check_protocol(config):
    """Refuse anything but the frozen candidates, state, specialist rule, margin, budget and development years."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if config['control']['id'] != CONTROL or [c['id'] for c in config['candidates']] != CANDIDATES:
        raise ValueError('Control or candidate set differs from the frozen one')
    state = config['causal_state']
    if state['bins'] != [QUIET, ACTIVE, NO_HISTORY] or state['routed_bin'] != QUIET:
        raise ValueError('Causal bins differ from the frozen protocol')
    if pd.Timedelta(hours=state['window_span_hours']) != THREE or pd.Timedelta(minutes=state['safety_minutes']) != SAFETY:
        raise ValueError('Causal span or safety margin differs from config/activity-history-v1.json')
    if config['specialist_rule']['fallback_reasons'] != SPECIALIST_FALLBACKS:
        raise ValueError('Specialist fallback rule differs from the frozen protocol')
    goal = config['specialist_goal']
    if goal['precision_difference_lower_above'] != PRECISION_MARGIN or goal['years'] != CYCLE25 or goal['bootstrap'] != BOOTSTRAP:
        raise ValueError('Specialist goal differs from the frozen protocol')
    if [key for key in config['reading'] if key != 'exclusive'] != READINGS:
        raise ValueError('Readings differ from the frozen protocol')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years):
        raise ValueError('Only development years before the reserved test are allowed')
    if not set(CYCLE25) <= set(years):
        raise ValueError('The reading needs 2022 and 2023')
    budget = config['budget']
    fits = budget['constituent_fits']
    if fits != len(years)*len(CANDIDATES)*CONSTITUENTS or fits > MAX_CONSTITUENT_FITS:
        raise ValueError('Fit budget differs from 2 fits x constituents x years or exceeds 24')
    if budget['hyperparameter_search'] != 0 or budget['downloads'] != 0:
        raise ValueError('No search and no download')
    if config['sgas_issue_dates_before'] != RESERVED:
        raise ValueError('SGAS must be read only with issue dates before 2024-01-01')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')
    if not isinstance(config['minimum_train_quiet_positives'], int) or config['minimum_train_quiet_positives'] < 1:
        raise ValueError('The training feasibility floor must be a positive integer')


def training_state_counts(train, state):
    """Training rows, positives, HARPs and flaring HARPs per causal state; input counts only."""
    positive = train.target.eq(1).to_numpy()
    out = {}
    for name in ALL_STATES:
        part = np.asarray(state) == name
        out.update({f'train_{name}_rows': int(part.sum()), f'train_{name}_positives': int((part & positive).sum()),
                    f'train_{name}_harps': int(train.harp[part].nunique()),
                    f'train_{name}_flaring_harps': int(train.harp[part & positive].nunique())})
    return out


def specialist_fallback(y_cal, state):
    """Reason the specialist cannot be calibrated on the causal_quiet calibration windows, or None."""
    quiet = np.asarray(y_cal)[np.asarray(state) == QUIET]
    if not (quiet == 1).any():
        return SPECIALIST_FALLBACKS[0]
    if not (quiet == 0).any():
        return SPECIALIST_FALLBACKS[1]
    return None


def route(pooled, specialist, state):
    """quiet_specialist probability: the specialist on causal_quiet windows, the pooled refit everywhere else."""
    pooled, state = np.asarray(pooled, dtype=float), np.asarray(state)
    out = pooled.copy()
    quiet = state == QUIET
    out[quiet] = np.asarray(specialist, dtype=float)[quiet]
    return out


def fit_phase(config, base, pipeline, meta, features, control_folds, control_thresholds, states, fit=fit_weighted):
    """Phase 1: causal states, fits and thresholds. Labels at or after each evaluation year are hidden before the fold is built."""
    budget = config['budget']['constituent_fits']
    floor = config['minimum_train_quiet_positives']
    if budget != len(config['years'])*len(CANDIDATES)*CONSTITUENTS or budget > MAX_CONSTITUENT_FITS:
        raise RuntimeError('Fit budget differs from 2 fits x constituents x years or exceeds 24')
    thresholds, probabilities, calibration_rows, fits, expected_fits = {}, {}, [], 0, 0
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
        # States come from window keys only; the state function never sees a label.
        train_state = states(train[KEY]).causal_state.to_numpy()
        cal_state = states(calibration[KEY])
        eval_state = states(evaluation[KEY])
        state_counts = training_state_counts(train, train_state)
        if any(state_counts[k] != expected[k] for k in STATE_COUNTS):
            raise ValueError(f'Training state counts differ from the protocol: {year}')
        if state_counts[f'train_{QUIET}_positives'] < floor or state_counts[f'train_{QUIET}_rows'] == state_counts[f'train_{QUIET}_positives']:
            raise ValueError(f'Too few causal_quiet training windows to fit the specialist: {year}')
        x = {role: features[group.index.to_numpy()] for role, group in [('train', train), ('calibration', calibration), ('evaluation', evaluation)]}
        y_train, y_cal = train.target.to_numpy(dtype=np.int8), calibration.target.to_numpy(dtype=np.int8)
        cal_quiet = cal_state.causal_state.to_numpy() == QUIET
        eval_quiet = eval_state.causal_state.to_numpy() == QUIET
        reason = specialist_fallback(y_cal, cal_state.causal_state.to_numpy())
        expected_fits += CONSTITUENTS*(1 if reason else 2)
        if expected_fits > budget:
            raise RuntimeError('Fit budget of the protocol would be exceeded')
        p_cal, p_eval, used = fit(base, x, y_train, y_cal, np.ones(len(y_train)))
        fits += used
        if reason is None:
            train_quiet = train_state == QUIET
            subset = {'train': x['train'][train_quiet], 'calibration': x['calibration'][cal_quiet], 'evaluation': x['evaluation']}
            s_cal, s_eval, used = fit(base, subset, y_train[train_quiet], y_cal[cal_quiet], np.ones(int(train_quiet.sum())))
            fits += used
            specialist_cal = np.zeros(len(y_cal))
            specialist_cal[cal_quiet] = s_cal
            q_cal, q_eval = route(p_cal, specialist_cal, cal_state.causal_state), route(p_eval, s_eval, eval_state.causal_state)
        else:
            q_cal, q_eval = p_cal.copy(), p_eval.copy()
        if fits > budget:
            raise RuntimeError('Fit budget of the protocol would be exceeded')
        pooled = select_thresholds(pipeline, y_cal, p_cal)
        combined = select_thresholds(pipeline, y_cal, q_cal)
        thresholds[str(year)] = {CONTROL: control_thresholds[year], REFIT: pooled, SPECIALIST: combined}
        record = dict(year=year, specialist_fallback=reason is not None, specialist_fallback_reason=reason,
                      specialist_train_rows=state_counts[f'train_{QUIET}_rows'],
                      specialist_train_positives=state_counts[f'train_{QUIET}_positives'])
        for name in ALL_STATES:
            part = cal_state.causal_state.to_numpy() == name
            record[f'calibration_{name}_windows'] = int(part.sum())
            record[f'calibration_{name}_positives'] = int(y_cal[part].sum())
        for arm, chosen in [(REFIT, pooled), (SPECIALIST, combined)]:
            for tier in TIERS:
                record[f'{arm}_{tier}_threshold'] = chosen[tier]['threshold']
            record[f'{arm}_alert_fallback'] = bool(chosen['alert']['fallback'])
        calibration_rows.append(record)
        frame = evaluation[KEY].reset_index(drop=True)
        frame[REFIT] = p_eval
        frame[SPECIALIST] = q_eval
        for column in ['history_available', 'reg_mx_3d', 'causal_state']:
            frame[column] = eval_state[column].to_numpy()
        if not np.array_equal(frame[SPECIALIST].to_numpy()[~eval_quiet], frame[REFIT].to_numpy()[~eval_quiet]):
            raise RuntimeError(f'quiet_specialist differs from the pooled refit outside causal_quiet: {year}')
        probabilities[year] = frame
        print(f'{year}: pooled alert {pooled["alert"]["threshold"]:.4f}, specialist alert {combined["alert"]["threshold"]:.4f} '
              f'({reason or "specialist fitted"})', flush=True)
        del split, x
        gc.collect()
    if fits != expected_fits:
        raise RuntimeError('Constituent fits differ from the expected count')
    return thresholds, probabilities, calibration_rows, fits


def freeze_phase(output, thresholds, probabilities, calibration_rows):
    """Write thresholds, calibration state records and evaluation probabilities and states, and hash them."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2, default=float)+'\n')
    pd.DataFrame(calibration_rows).to_csv(output/'calibration_states.csv', index=False)
    for year, frame in probabilities.items():
        frame.to_parquet(output/f'probabilities_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir())}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def read(goal):
    """Q1, Q2 or Q3 from the specialist goal of 2022 and 2023; every result falls in exactly one."""
    met = [year for year in CYCLE25 if goal.get(year, False)]
    reading = READINGS[0] if len(met) == len(CYCLE25) else READINGS[1] if met else READINGS[2]
    return dict(reading=reading, specialist_goal_cycle25_years=met, specialist_goal_both_cycle25_years=int(reading == READINGS[0]),
                outcome_label=OUTCOME[reading])


def within_state_ap(frame, year, names):
    """Average precision of each arm's probability inside each causal state (descriptive); None without both classes."""
    out = []
    for name in names:
        for state in ALL_STATES:
            part = frame[frame.causal_state.eq(state)]
            both = part.target.nunique() == 2
            out.append(dict(year=year, candidate=name, causal_state=state, windows=len(part), positive_windows=int(part.target.sum()),
                            average_precision=float(average_precision_score(part.target, part[name])) if both else None))
    return out


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels are read only here, after phase 1 was written and hashed."""
    tolerance = config['acceptance']['per_year_primary']['window_recall_drop_at_most']
    names = [CONTROL, *CANDIDATES]
    rows, intervals, state_out, run_out, ap_out, goals = [], [], [], [], [], {}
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
        alarms = {name: frame[name].ge(chosen[name]['alert']['threshold']).to_numpy() for name in names}
        year_rows = {}
        for name in names:
            scored = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=frame[name])
            parts = decomposition(scored, chosen[name]['watch']['threshold'])
            for tier in TIERS:
                row = point(scored, tier, chosen[name][tier], year)
                row.update(candidate=name, average_precision=parts['overall_ap'], within_flaring_ap=parts['within_flaring_ap'],
                           region_ap=parts['region_ap'])
                if tier == 'alert':
                    origin = alert_false_positive_origin(scored, chosen[name][tier]['threshold'])
                    row.update(alert_fp_share_never_flaring_harps=origin['alert_fp_share_never_flaring_harps'],
                               alert_fp_share_within_72h_of_positive=origin['alert_fp_share_within_72h_of_positive'])
                year_rows[(name, tier)] = row
        control = year_rows[(CONTROL, 'alert')]
        control['precision_at_control_recall'] = control['precision']
        for name in CANDIDATES:
            row = year_rows[(name, 'alert')]
            row['precision_at_control_recall'] = precision_at_recall(frame.target.to_numpy(), frame[name].to_numpy(), control['recall'])
            flags = acceptance(row, control, tolerance)
            row.update(flags)
            row['primary_met'] = bool(all(flags.values()))
            interval = paired_precision_bootstrap(frame, alarms[CONTROL], alarms[name], BOOTSTRAP['draws'], BOOTSTRAP['seed'])
            intervals.append(dict(year=year, candidate=name, reference=CONTROL, metric='alert_precision_difference', **interval))
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'])
        special, refit = year_rows[(SPECIALIST, 'alert')], year_rows[(REFIT, 'alert')]
        interval = paired_precision_bootstrap(frame, alarms[REFIT], alarms[SPECIALIST], BOOTSTRAP['draws'], BOOTSTRAP['seed'])
        intervals.append(dict(year=year, candidate=SPECIALIST, reference=REFIT, metric='alert_precision_difference', **interval))
        fewer = bool(special['missed_positive_runs'] < refit['missed_positive_runs'])
        within = bool(interval['lower'] is not None and interval['lower'] > PRECISION_MARGIN)
        special.update(fewer_missed_runs_than_refit=fewer, precision_difference_to_refit_lower=interval['lower'],
                       precision_difference_to_refit_upper=interval['upper'], precision_within_margin_of_refit=within,
                       specialist_goal_met=fewer and within)
        goals[year] = fewer and within
        state_out.extend(state_rows(frame, year, alarms))
        run_out.extend(run_rows(frame, year, alarms, year_rows))
        ap_out.extend(within_state_ap(frame, year, names))
        rows.extend(year_rows.values())
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    pd.DataFrame(state_out).to_csv(output/'states.csv', index=False)
    pd.DataFrame(run_out).to_csv(output/'runs_by_state.csv', index=False)
    pd.DataFrame(ap_out).to_csv(output/'state_ap.csv', index=False)
    alert = table[table.tier.eq('alert')]
    summary = {name: entry(alert[alert.candidate.eq(name)].set_index('year'), CONTROL if name in CANDIDATES else None) for name in names}
    summary[SPECIALIST].update(specialist_goal_years=[int(y) for y in config['years'] if goals[y]])
    return table, summary, goals


def check_inputs(config, years):
    evidence = config['evidence']
    control_dir = Path(evidence['control'])
    sgas_dir, mapping_dir = Path(evidence['sgas_directory']), Path(evidence['mapping_directory'])
    checks = [(Path(evidence['table'])/'report.json', evidence['table_report_sha256']),
              (control_dir/'report.json', evidence['control_report_sha256']),
              (sgas_dir/'manifest.json', evidence['sgas_manifest_sha256']),
              (mapping_dir/'manifest.json', evidence['mapping_manifest_sha256'])]
    checks.extend((Path(evidence[name]), evidence[f'{name}_sha256']) for name in PROTOCOL_FILES)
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
              'specialist': {str(r['year']): {k: r[k] for k in ['specialist_fallback', 'specialist_fallback_reason',
                                                                 'specialist_train_rows', 'specialist_train_positives']}
                             for r in calibration_rows},
              'specialist_goal_by_year': {str(y): bool(goals[y]) for y in years},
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
    print(json.dumps({'decision': result['decision'], 'specialist': result['specialist']}, indent=1))
