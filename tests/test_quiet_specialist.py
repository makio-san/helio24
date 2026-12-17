"""Synthetic tests of config/quiet-specialist-v1.json and its runner; no project data or evidence is read."""
import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.audit_quiet_specialist as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold
from scripts.rebuild_walk_forward_v2 import select_thresholds

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/quiet-specialist-v1.json'
YEARS = [2022, 2023]
FITS = len(YEARS)*len(runner.CANDIDATES)*runner.CONSTITUENTS
HOUR = pd.Timedelta(hours=1)
STATE_OF_HARP = {0: runner.QUIET, 1: runner.ACTIVE, 2: runner.NO_HISTORY}


def harp_windows(harp, start, hours, positive_hours=()):
    frame = pd.DataFrame({'harp': harp, 'forecast_time': [pd.Timestamp(start, tz='UTC')+int(h)*HOUR for h in hours]})
    frame['target'] = [int(h in set(positive_hours)) for h in hours]
    frame['observation_start'] = frame.forecast_time-12*HOUR
    frame['prediction_end'] = frame.forecast_time+24*HOUR
    frame['label_status'] = np.where(frame.target.eq(1), 'positive', 'negative')
    frame['missing_fraction'] = 0.0
    return frame


def synthetic_development(seed=24):
    """Eight HARPs a year from 2018 to 2023, 240 hourly windows each; every second HARP has one positive day."""
    rng = np.random.default_rng(seed)
    parts, harp = [], 0
    for year in range(2018, 2024):
        for k in range(8):
            harp += 1
            start = pd.Timestamp(f'{year}-02-01')+pd.Timedelta(days=30*k)
            part = harp_windows(harp, start, range(240), range(100, 124) if k % 2 == 0 else ())
            part['flaring'] = int(k % 2 == 0)
            parts.append(part)
    table = pd.concat(parts, ignore_index=True)
    values = rng.normal(size=(len(table), len(FEATURE_COLUMNS))).astype(np.float32)
    values[:, 0] += 2*table.target.to_numpy()+table.flaring.to_numpy()
    table = pd.concat([table.drop(columns='flaring'), pd.DataFrame(values, columns=FEATURE_COLUMNS)], axis=1)
    year = table.forecast_time.dt.year
    table['role'] = np.where(year <= 2021, 'train', np.where(year == 2022, 'calibration', 'validation'))
    return table


def stub_states(frame):
    """Label-free synthetic causal state from the HARP number only."""
    state = np.array([STATE_OF_HARP[h % 3] for h in frame.harp])
    return pd.DataFrame({'history_available': (state != runner.NO_HISTORY).astype(float),
                         'reg_mx_3d': np.where(state == runner.ACTIVE, 1.0, np.where(state == runner.QUIET, 0.0, np.nan)),
                         'causal_state': state}, index=frame.index)


def population(meta, years):
    out = {}
    for year in years:
        split, _ = annual_fold(runner.blind(meta, year), year)
        train, calibration = split['train'], split['calibration']
        positive = train.target.eq(1)
        out[str(year)] = dict(train_rows=len(train), train_positives=int(positive.sum()), train_negatives=int((~positive).sum()),
                              train_harps=int(train.harp.nunique()), flaring_train_harps=int(train.harp[positive].nunique()),
                              calibration_rows=len(calibration), calibration_positives=int(calibration.target.sum()),
                              evaluation_rows=len(split['evaluation']),
                              **runner.training_state_counts(train, stub_states(train).causal_state.to_numpy()))
    return out


def stored_thresholds(year):
    return {'watch': {'threshold': 0.2}, 'comparison_recall_0.95': {'threshold': 0.1},
            'alert': {'threshold': 0.6, 'calibration_recall': 0.5, 'calibration_precision': 0.4, 'fallback': year == 2022}}


def stub_fit(calls):
    """Pooled calls score feature 0; specialist calls (fewer training rows) score feature 0 shifted by one."""
    def fit(base, x, y_train, y_cal, weight):
        calls.append(dict(y_train=y_train.copy(), y_cal=y_cal.copy(), weight=weight.copy(),
                          x={role: values.copy() for role, values in x.items()}))
        shift = 0.0 if len(calls) % 2 else 1.0
        return 1/(1+np.exp(-x['calibration'][:, 0]-shift)), 1/(1+np.exp(-x['evaluation'][:, 0]-shift)), 2
    return fit


@pytest.fixture(scope='module')
def development():
    return synthetic_development()


@pytest.fixture(scope='module')
def phase_inputs(development):
    meta = development[runner.META].copy()
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    config = {'years': YEARS, 'budget': {'constituent_fits': FITS}, 'population': population(meta, YEARS),
              'minimum_train_quiet_positives': 1}
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    folds = {year: annual_fold(meta, year)[1] for year in YEARS}
    return config, pipeline, meta, features, folds, {year: stored_thresholds(year) for year in YEARS}


def phase(inputs, meta=None, config=None, fit=None, states=stub_states):
    base_config, pipeline, base_meta, features, folds, thresholds = inputs
    return runner.fit_phase(config or base_config, {}, pipeline, base_meta if meta is None else meta, features, folds, thresholds,
                            states, fit=fit or stub_fit([]))


def test_route_replaces_only_causal_quiet_windows():
    pooled = np.array([.1, .2, .3, .4, .5, .6])
    specialist = np.array([.9, .9, .9, .9, .9, .9])
    state = np.array(['causal_quiet', 'causal_active', 'no_history']*2)
    assert runner.route(pooled, specialist, state).tolist() == [.9, .2, .3, .9, .5, .6]
    # A no_history window is never routed to the specialist: absence of history is not quiet.
    assert runner.route(pooled, specialist, np.array(['no_history']*6)).tolist() == pooled.tolist()


@pytest.mark.parametrize('y, state, reason', [
    ([0, 0, 1, 1], ['causal_quiet', 'causal_quiet', 'causal_active', 'no_history'], 'no_quiet_calibration_positive'),
    ([1, 1, 0, 0], ['causal_quiet', 'causal_quiet', 'causal_active', 'no_history'], 'no_quiet_calibration_negative'),
    ([1, 0, 1, 0], ['causal_active', 'causal_active', 'no_history', 'no_history'], 'no_quiet_calibration_positive'),
    ([1, 0, 1, 0], ['causal_quiet', 'causal_quiet', 'no_history', 'no_history'], None),
])
def test_specialist_fallback_needs_both_classes_in_quiet_calibration(y, state, reason):
    assert runner.specialist_fallback(np.array(y), np.array(state)) == reason
    assert reason is None or reason in runner.SPECIALIST_FALLBACKS


def test_training_state_counts_cover_every_training_row(development):
    train = development[development.forecast_time.dt.year <= 2021]
    counts = runner.training_state_counts(train, stub_states(train).causal_state.to_numpy())
    assert set(counts) == set(runner.STATE_COUNTS)
    assert sum(counts[f'train_{s}_rows'] for s in runner.ALL_STATES) == len(train)
    assert sum(counts[f'train_{s}_positives'] for s in runner.ALL_STATES) == int(train.target.sum())


def test_phase_one_is_identical_whatever_the_evaluation_labels_are(phase_inputs):
    config, _, meta, _, _, _ = phase_inputs
    flipped = meta.assign(target=meta.target.where(meta.forecast_time.dt.year < 2023, 1-meta.target))
    single = dict(config, years=[2023], budget={'constituent_fits': FITS//2})
    first, second = phase(phase_inputs, config=single), phase(phase_inputs, meta=flipped, config=single)
    assert json.dumps(first[0], sort_keys=True, default=float) == json.dumps(second[0], sort_keys=True, default=float)
    assert first[1][2023].equals(second[1][2023]) and first[2] == second[2]
    assert list(first[1][2023].columns) == ['harp', 'forecast_time', 'refit_unchanged', 'quiet_specialist', 'history_available',
                                            'reg_mx_3d', 'causal_state']


def test_specialist_trains_on_causal_quiet_rows_selected_without_labels(phase_inputs):
    config, pipeline, meta, features, _, _ = phase_inputs
    calls, seen = [], []

    def states(frame):
        seen.append(frame.copy())
        return stub_states(frame)
    thresholds, probabilities, rows, fits = phase(phase_inputs, fit=stub_fit(calls), states=states)
    assert fits == FITS and len(calls) == 2*len(YEARS) and all((c['weight'] == 1).all() for c in calls)
    # The state function sees keys only, never a label, for training, calibration and evaluation windows of each year.
    assert len(seen) == 3*len(YEARS) and all(list(frame.columns) == runner.KEY for frame in seen)
    for index, year in enumerate(YEARS):
        pooled_call, specialist_call = calls[2*index], calls[2*index+1]
        split, _ = annual_fold(runner.blind(meta, year), year)
        train, calibration, evaluation = split['train'], split['calibration'], split['evaluation']
        quiet_train = stub_states(train).causal_state.to_numpy() == runner.QUIET
        quiet_cal = stub_states(calibration).causal_state.to_numpy() == runner.QUIET
        quiet_eval = stub_states(evaluation).causal_state.to_numpy() == runner.QUIET
        assert np.array_equal(pooled_call['x']['train'], features[train.index.to_numpy()])
        assert np.array_equal(specialist_call['x']['train'], features[train.index.to_numpy()][quiet_train])
        assert np.array_equal(specialist_call['y_train'], train.target.to_numpy()[quiet_train])
        assert np.array_equal(specialist_call['x']['calibration'], features[calibration.index.to_numpy()][quiet_cal])
        assert np.array_equal(specialist_call['y_cal'], calibration.target.to_numpy()[quiet_cal])
        assert len(specialist_call['x']['evaluation']) == len(evaluation)
        frame = probabilities[year]
        p_eval = 1/(1+np.exp(-features[evaluation.index.to_numpy()][:, 0]))
        assert np.allclose(frame.refit_unchanged, p_eval)
        assert np.allclose(frame.quiet_specialist[quiet_eval], 1/(1+np.exp(-features[evaluation.index.to_numpy()][quiet_eval, 0]-1)))
        assert np.array_equal(frame.quiet_specialist[~quiet_eval], frame.refit_unchanged[~quiet_eval])
        # Thresholds of both arms come from calibration-year probabilities and labels only.
        p_cal = 1/(1+np.exp(-features[calibration.index.to_numpy()][:, 0]))
        q_cal = np.where(quiet_cal, 1/(1+np.exp(-features[calibration.index.to_numpy()][:, 0]-1)), p_cal)
        y_cal = calibration.target.to_numpy()
        chosen = thresholds[str(year)]
        assert chosen['refit_unchanged'] == select_thresholds(pipeline, y_cal, p_cal)
        assert chosen['quiet_specialist'] == select_thresholds(pipeline, y_cal, q_cal)
        assert chosen['control'] == stored_thresholds(year)
        assert rows[index]['specialist_fallback'] is False and rows[index]['specialist_fallback_reason'] is None
    # Flipping training labels never changes which rows the specialist trains on.
    flipped = meta.assign(target=meta.target.where(meta.forecast_time.dt.year >= 2021, 1-meta.target))
    single = dict(config, years=[2023], budget={'constituent_fits': FITS//2},
                  population={'2023': population(flipped, [2023])['2023']})
    other_calls = []
    runner.fit_phase(single, {}, pipeline, flipped, features, {2023: annual_fold(flipped, 2023)[1]},
                     {2023: stored_thresholds(2023)}, stub_states, fit=stub_fit(other_calls))
    assert np.array_equal(other_calls[1]['x']['train'], calls[3]['x']['train'])
    assert not np.array_equal(other_calls[1]['y_train'], calls[3]['y_train'])


def test_specialist_fallback_keeps_the_pooled_refit_and_lowers_the_fit_count(phase_inputs):
    config, pipeline, meta, features, _, _ = phase_inputs
    # No positive in the causal_quiet calibration windows of 2022 (the 2023 calibration year).
    quiet_2022 = meta.forecast_time.dt.year.eq(2022) & meta.harp.mod(3).eq(0)
    changed = meta.assign(target=meta.target.where(~quiet_2022, 0))
    single = dict(config, years=[2023], budget={'constituent_fits': FITS//2},
                  population={'2023': population(changed, [2023])['2023']})
    calls = []
    thresholds, probabilities, rows, fits = runner.fit_phase(single, {}, pipeline, changed, features,
                                                             {2023: annual_fold(changed, 2023)[1]}, {2023: stored_thresholds(2023)},
                                                             stub_states, fit=stub_fit(calls))
    assert fits == runner.CONSTITUENTS and len(calls) == 1
    assert rows[0]['specialist_fallback'] and rows[0]['specialist_fallback_reason'] == 'no_quiet_calibration_positive'
    assert probabilities[2023].quiet_specialist.equals(probabilities[2023].refit_unchanged)
    assert thresholds['2023']['quiet_specialist'] == thresholds['2023']['refit_unchanged']


def test_phase_one_stops_on_budget_population_states_floor_fold_or_reserved_period(phase_inputs):
    config, pipeline, meta, features, folds, thresholds = phase_inputs
    with pytest.raises(RuntimeError):
        phase(phase_inputs, config=dict(config, budget={'constituent_fits': FITS-2}))
    with pytest.raises(RuntimeError):
        phase(phase_inputs, config=dict(config, budget={'constituent_fits': FITS+2}))
    for key in [*runner.POPULATION_CHECKED, *runner.STATE_COUNTS]:
        changed = copy.deepcopy(config)
        changed['population']['2022'][key] += 1
        with pytest.raises(ValueError):
            phase(phase_inputs, config=changed)
    floor = config['population']['2022']['train_causal_quiet_positives']+1
    with pytest.raises(ValueError, match='Too few causal_quiet'):
        phase(phase_inputs, config=dict(config, minimum_train_quiet_positives=floor))
    other = copy.deepcopy(folds)
    other[2022][0]['rows'] += 1
    with pytest.raises(ValueError):
        runner.fit_phase(config, {}, pipeline, meta, features, other, thresholds, stub_states, fit=stub_fit([]))
    with pytest.raises(ValueError):
        phase(phase_inputs, meta=meta.assign(prediction_end=meta.prediction_end+pd.Timedelta(days=800)))


def test_every_result_falls_into_exactly_one_reading():
    seen = set()
    for first in [False, True]:
        for second in [False, True]:
            for early in [False, True]:
                decision = runner.read({2014: early, 2022: first, 2023: second})
                expected = ('Q1_specialist_helps' if first and second else 'Q2_one_cycle25_year' if first or second
                            else 'Q3_no_gain')
                assert decision['reading'] == expected and decision['outcome_label'] == runner.OUTCOME[expected]
                assert decision['specialist_goal_both_cycle25_years'] == int(expected == 'Q1_specialist_helps')
                assert decision['specialist_goal_cycle25_years'] == [y for y, v in [(2022, first), (2023, second)] if v]
                seen.add(expected)
    assert seen == set(runner.READINGS)
    assert runner.read({})['reading'] == 'Q3_no_gain'


def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    text = CONFIG.read_text()
    config = json.loads(text)
    v2 = json.loads((ROOT/'config/activity-history-v2.json').read_text())
    sibling = json.loads((ROOT/'config/quiet-state-threshold-v1.json').read_text())
    runner.check_protocol(config)
    assert config['id'] == 'quiet-specialist-v1' and config['status'] == 'frozen_before_any_candidate_result'
    assert config['reserved_test_accessed'] is False and not {chr(0x2013), chr(0x2014)} & set(text)
    assert config['years'] == v2['years'] == [2014, 2015, 2016, 2017, 2022, 2023] and config['alert_fallback_years'] == [2022]
    assert [c['id'] for c in config['candidates']] == runner.CANDIDATES and config['control']['id'] == 'control'
    assert config['candidates'][0] == sibling['candidates'][0]
    budget = config['budget']
    assert budget['constituent_fits'] == 24 < 50 and budget['hyperparameter_search'] == 0 and budget['downloads'] == 0
    evidence = config['evidence']
    assert evidence['table'] == 'artifacts/relabelled_development_20261111_r1' and evidence['control'] == 'artifacts/walk_forward_v2_20261112_r1'
    for key in ['table_report_sha256', 'control_report_sha256', 'sgas_manifest_sha256', 'mapping_manifest_sha256']:
        assert evidence[key] == v2['evidence'][key]
    for key in runner.PROTOCOL_FILES:
        assert sha256(ROOT/evidence[key]) == evidence[f'{key}_sha256']
    assert config['acceptance']['per_year_primary'] == v2['acceptance']['per_year_primary']
    goal = config['specialist_goal']
    assert goal['precision_difference_lower_above'] == -0.02 and goal['years'] == [2022, 2023]
    assert goal['bootstrap'] == sibling['split_goal']['bootstrap']
    assert set(config['reading']) == {*runner.READINGS, 'exclusive'}
    assert config['acceptance_rule'] == {**config['acceptance_rule'], 'metric_path': 'decision.specialist_goal_both_cycle25_years',
                                         'op': '>=', 'value': 1}
    assert config['sgas_issue_dates_before'] == '2024-01-01'
    state = config['causal_state']
    assert {k: state[k] for k in ['bins', 'routed_bin', 'window_span_hours', 'safety_minutes']} == \
        {k: sibling['causal_state'][k] for k in ['bins', 'routed_bin', 'window_span_hours', 'safety_minutes']}
    for year, row in config['population'].items():
        if year == 'source':
            continue
        assert {k: row[k] for k in runner.POPULATION_CHECKED} == {k: sibling['population'][year][k] for k in runner.POPULATION_CHECKED}
        assert sum(row[f'train_{s}_rows'] for s in runner.ALL_STATES) == row['train_rows']
        assert sum(row[f'train_{s}_positives'] for s in runner.ALL_STATES) == row['train_positives']
        assert row['train_causal_quiet_positives'] >= config['minimum_train_quiet_positives']
    assert not any(str(year) in config['population'] for year in [2024, 2025])


@pytest.mark.parametrize('change', [
    lambda c: c['candidates'].append({'id': 'quiet_blend'}),
    lambda c: c['candidates'].reverse(),
    lambda c: c['control'].update(id='refit_control'),
    lambda c: c['causal_state'].update(bins=['causal_quiet', 'causal_active']),
    lambda c: c['causal_state'].update(routed_bin='causal_active'),
    lambda c: c['causal_state'].update(window_span_hours=72),
    lambda c: c['causal_state'].update(safety_minutes=0),
    lambda c: c['specialist_rule'].update(fallback_reasons=['no_quiet_calibration_positive']),
    lambda c: c['specialist_goal'].update(precision_difference_lower_above=-0.05),
    lambda c: c['specialist_goal'].update(years=[2023]),
    lambda c: c['specialist_goal']['bootstrap'].update(draws=200),
    lambda c: c['reading'].pop('Q2_one_cycle25_year'),
    lambda c: c['years'].append(2024),
    lambda c: c['years'].remove(2022),
    lambda c: c['budget'].update(constituent_fits=28),
    lambda c: c['budget'].update(hyperparameter_search=1),
    lambda c: c['budget'].update(downloads=1),
    lambda c: c.update(years=[2013, 2014, 2015, 2016, 2017, 2022, 2023], budget={**c['budget'], 'constituent_fits': 28}),
    lambda c: c.update(sgas_issue_dates_before='2026-01-01'),
    lambda c: c.update(reserved_test_accessed=True),
    lambda c: c.update(status='design_proposed'),
    lambda c: c.update(alert_fallback_years=[2021]),
    lambda c: c.update(minimum_train_quiet_positives=0),
])
def test_runner_refuses_a_changed_protocol(change):
    config = json.loads(CONFIG.read_text())
    change(config)
    with pytest.raises(ValueError):
        runner.check_protocol(config)


def write_inputs(directory, development):
    """A materialized table, a stored control, empty SGAS and mapping manifests and a protocol copy, all synthetic."""
    table_dir, control_dir = directory/'table', directory/'control'
    (table_dir/'shards').mkdir(parents=True)
    shard = table_dir/'shards/part-0.parquet'
    development[[*METADATA, *FEATURE_COLUMNS]].to_parquet(shard, index=False)
    roles = development.groupby('role').target
    (table_dir/'report.json').write_text(json.dumps({
        'shards': [{'file': shard.name, 'bytes': shard.stat().st_size, 'sha256': sha256(shard)}],
        'rows': {k: int(v) for k, v in roles.size().items()}, 'positives': {k: int(v) for k, v in roles.sum().items()}}))
    meta = development[runner.META]
    folds, hashes = [], {}
    for year in YEARS:
        split, audit = annual_fold(meta, year)
        (control_dir/str(year)).mkdir(parents=True)
        evaluation = split['evaluation']
        score = development.loc[evaluation.index, FEATURE_COLUMNS[0]].to_numpy(dtype=float)
        evaluation[['harp', 'forecast_time', 'target']].assign(ensemble=1/(1+np.exp(-score))).to_parquet(
            control_dir/str(year)/'predictions.parquet', index=False)
        (control_dir/str(year)/'thresholds.json').write_text(json.dumps(stored_thresholds(year)))
        folds.append({'year': year, 'audit': audit, 'status': 'complete'})
        hashes.update({f'{year}/{name}': sha256(control_dir/str(year)/name) for name in ['predictions.parquet', 'thresholds.json']})
    (control_dir/'report.json').write_text(json.dumps({'folds': folds, 'artifact_hashes': hashes}))
    for name in ['sgas', 'mapping']:
        (directory/name).mkdir()
        (directory/name/'manifest.json').write_text(json.dumps({'period': ['2017-01-01', '2023-12-31'], 'records': []}))
    base = json.loads((ROOT/'config/walk-forward-v1.json').read_text())
    base['candidates']['xgboost']['n_estimators'] = 8
    (directory/'base.json').write_text(json.dumps(base))
    config = json.loads(CONFIG.read_text())
    config.update(years=YEARS, population=population(meta, YEARS), minimum_train_quiet_positives=1)
    config['budget']['constituent_fits'] = FITS
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
                              control_report_sha256=sha256(control_dir/'report.json'), base_protocol=str(directory/'base.json'),
                              base_protocol_sha256=sha256(directory/'base.json'),
                              sgas_directory=str(directory/'sgas'), sgas_manifest_sha256=sha256(directory/'sgas/manifest.json'),
                              mapping_directory=str(directory/'mapping'),
                              mapping_manifest_sha256=sha256(directory/'mapping/manifest.json'),
                              **{key: str(ROOT/config['evidence'][key]) for key in runner.PROTOCOL_FILES if key != 'base_protocol'})
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture
def synthetic_sources(monkeypatch):
    """Empty SGAS and mapping sources and the label-free synthetic state; the real state code is tested in
    tests/test_quiet_state_threshold.py, whose window_states this runner imports unchanged."""
    empty = pd.DataFrame({'issued_utc': pd.to_datetime([], utc=True), 'background': []})
    monkeypatch.setattr(runner, 'load_sgas_products', lambda directory: (empty, pd.DataFrame(columns=['issued_utc', 'noaa', 'logflux']),
                                                                         {'skipped_reserved': 0}))
    monkeypatch.setattr(runner, 'load_mapping', lambda directory: (pd.DataFrame({'harp': [], 'date': [], 'noaa': []}), {}, []))
    monkeypatch.setattr(runner, 'window_states', lambda frame, mapping, reports, events: stub_states(frame))


@pytest.fixture
def executed(tmp_path, development, synthetic_sources):
    config_path = write_inputs(tmp_path, development)
    result, table = runner.run(config_path, tmp_path/'output')
    return tmp_path, config_path, result, table


def test_run_on_synthetic_inputs_freezes_phase_one_and_reports_every_arm(executed):
    directory, config_path, result, table = executed
    output = directory/'output'
    phase1 = json.loads((output/'phase1.json').read_text())
    assert set(phase1) == {'thresholds.json', 'calibration_states.csv', 'probabilities_2022.parquet', 'probabilities_2023.parquet'}
    assert all(sha256(output/name) == value for name, value in phase1.items())
    assert result['phase1_sha256'] == sha256(output/'phase1.json') and result['thresholds_sha256'] == phase1['thresholds.json']
    assert result['protocol_sha256'] == sha256(config_path) and result['constituent_fits'] == FITS
    assert result['reserved_test_accessed'] is False and result['threshold_adopted'] is False and result['sgas_used_as_feature'] is False
    assert result['alert_fallback_years_control'] == [2022]
    assert set(zip(table.year, table.candidate, table.tier)) == {(y, c, t) for y in YEARS for c in ['control', *runner.CANDIDATES]
                                                                 for t in runner.TIERS}
    alert = table[table.tier.eq('alert')].set_index(['year', 'candidate'])
    for year in YEARS:
        row = alert.loc[(year, 'quiet_specialist')]
        assert bool(row.specialist_goal_met) == result['specialist_goal_by_year'][str(year)]
        assert not result['specialist'][str(year)]['specialist_fallback']
    assert bool(alert.loc[(2022, 'control'), 'fallback']) and alert.loc[(2022, 'control'), 'threshold'] == 0.6
    decision = result['decision']
    assert result['reading'] == decision['reading'] in runner.READINGS
    assert decision['specialist_goal_both_cycle25_years'] == int(decision['reading'] == 'Q1_specialist_helps')
    assert {'all_year_primary', 'cycle25_primary', 'specialist_goal_years'} <= set(result['acceptance']['quiet_specialist'])
    states = pd.read_csv(output/'states.csv')
    assert set(states.causal_state) == set(runner.ALL_STATES)
    for (year, name), part in states.groupby(['year', 'candidate']):
        assert part.alert_windows.sum() == alert.loc[(year, name), 'alarm_windows']
    runs = pd.read_csv(output/'runs_by_state.csv')
    for (year, name), part in runs.groupby(['year', 'candidate']):
        assert part.missed_positive_runs.sum() == alert.loc[(year, name), 'missed_positive_runs']
    ap = pd.read_csv(output/'state_ap.csv')
    assert set(zip(ap.year, ap.candidate, ap.causal_state)) == {(y, c, s) for y in YEARS for c in ['control', *runner.CANDIDATES]
                                                               for s in runner.ALL_STATES}
    intervals = pd.read_csv(output/'intervals.csv')
    assert set(zip(intervals.candidate, intervals.reference)) == {('refit_unchanged', 'control'), ('quiet_specialist', 'control'),
                                                                  ('quiet_specialist', 'refit_unchanged')}
    for year in YEARS:
        frame = pd.read_parquet(output/f'predictions_{year}.parquet')
        outside = frame.causal_state.ne(runner.QUIET)
        assert frame.quiet_specialist[outside].equals(frame.refit_unchanged[outside])


def test_run_refuses_an_existing_output_and_changed_inputs(executed, tmp_path_factory):
    directory, config_path, _, _ = executed
    before = {p.name: sha256(p) for p in (directory/'output').iterdir()}
    with pytest.raises(FileExistsError):
        runner.run(config_path, directory/'output')
    assert before == {p.name: sha256(p) for p in (directory/'output').iterdir()}
    config = json.loads(config_path.read_text())
    scratch = tmp_path_factory.mktemp('refused')

    def refused(change, name):
        changed = copy.deepcopy(config)
        change(changed)
        path = scratch/f'{name}.json'
        path.write_text(json.dumps(changed))
        with pytest.raises(ValueError):
            runner.run(path, scratch/f'{name}_output')
        assert not (scratch/f'{name}_output').exists()

    for key in ['control_report_sha256', 'table_report_sha256', 'sgas_manifest_sha256', 'mapping_manifest_sha256',
                *[f'{name}_sha256' for name in runner.PROTOCOL_FILES]]:
        refused(lambda c, key=key: c['evidence'].update({key: '0'*64}), key)
    refused(lambda c: c.update(alert_fallback_years=[2023]), 'fallback')
    refused(lambda c: c['years'].append(2024), 'reserved')
    refused(lambda c: c['specialist_goal'].update(precision_difference_lower_above=-0.1), 'margin')
    manifest = directory/'sgas/manifest.json'
    manifest.write_text(json.dumps({'period': ['2017-01-01', '2024-06-30'], 'records': []}))
    refused(lambda c: c['evidence'].update(sgas_manifest_sha256=sha256(manifest)), 'sgas_reserved')


def test_run_refuses_changed_control_labels(tmp_path, development, synthetic_sources):
    config_path = write_inputs(tmp_path, development)
    predictions = tmp_path/'control/2023/predictions.parquet'
    frame = pd.read_parquet(predictions)
    frame['target'] = 1-frame.target
    frame.to_parquet(predictions, index=False)
    report_path = tmp_path/'control/report.json'
    report = json.loads(report_path.read_text())
    report['artifact_hashes']['2023/predictions.parquet'] = sha256(predictions)
    report_path.write_text(json.dumps(report))
    config = json.loads(config_path.read_text())
    config['evidence']['control_report_sha256'] = sha256(report_path)
    config_path.write_text(json.dumps(config))
    with pytest.raises(ValueError, match='Stored control labels differ'):
        runner.run(config_path, tmp_path/'changed_labels', fit=stub_fit([]))
