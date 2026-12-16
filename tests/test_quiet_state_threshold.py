"""Synthetic tests of config/quiet-state-threshold-v1.json and its runner; no project data or evidence is read."""
import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.audit_quiet_state_threshold as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold
from scripts.rebuild_walk_forward_v2 import select_thresholds

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/quiet-state-threshold-v1.json'
YEARS = [2022, 2023]
FITS = len(YEARS)*runner.CONSTITUENTS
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
                              evaluation_rows=len(split['evaluation']))
    return out


def stored_thresholds(year):
    return {'watch': {'threshold': 0.2}, 'comparison_recall_0.95': {'threshold': 0.1},
            'alert': {'threshold': 0.6, 'calibration_recall': 0.5, 'calibration_precision': 0.4, 'fallback': year == 2022}}


def stub_fit(calls):
    def fit(base, x, y_train, y_cal, weight):
        calls.append(dict(y_cal=y_cal.copy(), weight=weight.copy(), x={role: values.copy() for role, values in x.items()}))
        return 1/(1+np.exp(-x['calibration'][:, 0])), 1/(1+np.exp(-x['evaluation'][:, 0])), 2
    return fit


@pytest.fixture(scope='module')
def development():
    return synthetic_development()


@pytest.fixture(scope='module')
def phase_inputs(development):
    meta = development[runner.META].copy()
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    config = {'years': YEARS, 'budget': {'constituent_fits': FITS}, 'population': population(meta, YEARS)}
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    folds = {year: annual_fold(meta, year)[1] for year in YEARS}
    return config, pipeline, meta, features, folds, {year: stored_thresholds(year) for year in YEARS}


def phase(inputs, meta=None, config=None, fit=None, states=stub_states):
    base_config, pipeline, base_meta, features, folds, thresholds = inputs
    return runner.fit_phase(config or base_config, {}, pipeline, base_meta if meta is None else meta, features, folds, thresholds,
                            states, fit=fit or stub_fit([]))


def test_quiet_threshold_is_the_highest_value_matching_active_recall():
    pooled = 0.5
    # Active positives: 2 of 4 at or above the pooled threshold, so the target recall is 0.5.
    p = np.array([.9, .6, .3, .2, .8, .7, .4, .35, .1, .05, .95, .45])
    y = np.array([1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0])
    state = np.array(['causal_active']*4+['causal_quiet']*4+['causal_quiet', 'causal_active', 'no_history', 'causal_quiet'])
    rule = runner.quiet_threshold(y, p, state, pooled)
    assert rule['target_recall'] == 0.5 and not rule['fallback'] and rule['fallback_reason'] is None
    # Quiet positives are .8, .7, .4, .35: recall 0.5 is reached at .7 and not at any higher value.
    assert rule['quiet_threshold'] == 0.7 and rule['direction'] == 'higher'
    assert rule['calibration_quiet_recall_at_quiet_threshold'] == 0.5
    assert rule['calibration_causal_quiet_positives'] == 4 and rule['calibration_causal_quiet_windows'] == 6
    assert rule['calibration_no_history_windows'] == 1 and rule['calibration_no_history_positives'] == 0
    assert rule['calibration_quiet_alert_windows'] == 2 and rule['calibration_quiet_precision_at_quiet_threshold'] == 1.0
    lower = runner.quiet_threshold(y, np.where(state == 'causal_quiet', p/4, p), state, pooled)
    assert lower['quiet_threshold'] == pytest.approx(0.175) and lower['direction'] == 'lower'
    # Ties: equal quiet scores count together, and the recall target is met with the tolerance only.
    tied = runner.quiet_threshold(np.ones(6), np.array([.9, .1, .3, .3, .3, .2]), np.array(['causal_active']*2+['causal_quiet']*4), .5)
    assert tied['target_recall'] == 0.5 and tied['quiet_threshold'] == 0.3


@pytest.mark.parametrize('y, state, reason', [
    ([1, 1, 0, 0], ['causal_quiet', 'causal_quiet', 'causal_active', 'causal_active'], 'no_active_positive'),
    ([1, 1, 1, 0], ['causal_quiet', 'causal_quiet', 'causal_active', 'causal_quiet'], 'zero_active_recall'),
    ([1, 1, 0, 0], ['causal_active', 'causal_active', 'causal_quiet', 'no_history'], 'no_quiet_positive'),
    ([1, 1, 1, 1], ['causal_active', 'causal_active', 'no_history', 'no_history'], 'no_quiet_positive'),
])
def test_quiet_threshold_falls_back_to_the_pooled_threshold(y, state, reason):
    p = np.array([.8, .7, .2, .1])
    rule = runner.quiet_threshold(np.array(y), p, np.array(state), .5 if reason != 'zero_active_recall' else .25)
    assert rule['fallback'] and rule['fallback_reason'] == reason and reason in runner.QUIET_FALLBACKS
    assert rule['quiet_threshold'] == rule['pooled_threshold'] and rule['direction'] == 'equal'


def test_no_history_is_never_quiet_and_split_alarm_moves_only_quiet_windows():
    probability = np.array([.30, .30, .30, .70, .70, .70])
    state = np.array(['causal_quiet', 'causal_active', 'no_history']*2)
    alarm = runner.split_alarm(probability, state, pooled=.5, quiet=.25)
    assert alarm.tolist() == [True, False, False, True, True, True]
    assert runner.split_alarm(probability, state, pooled=.5, quiet=.8).tolist() == [False, False, False, False, True, True]
    # A no_history window with more quiet-looking context than any quiet window still keeps the pooled threshold.
    rule = runner.quiet_threshold(np.array([1, 1, 1, 1]), np.array([.9, .1, .2, .05]),
                                  np.array(['causal_active', 'causal_active', 'causal_quiet', 'no_history']), .5)
    assert rule['calibration_causal_quiet_positives'] == 1 and rule['quiet_threshold'] == 0.2


def sgas_inputs():
    reports = pd.DataFrame({'issued_utc': pd.to_datetime(['2022-03-01 00:30', '2022-03-02 00:30', '2022-03-03 00:30'], utc=True),
                            'background': [-6.0, -6.0, -6.0]})
    events = pd.DataFrame({'issued_utc': pd.to_datetime(['2022-03-02 00:30'], utc=True), 'noaa': [12950.0], 'logflux': [-4.7]})
    mapping = pd.DataFrame({'harp': [1, 1, 1], 'date': pd.to_datetime(['2022-03-01', '2022-03-02', '2022-03-03']).date,
                            'noaa': [12950, 12950, 12950]})
    return mapping, reports, events


def test_window_state_uses_only_sgas_issued_at_least_30_minutes_before_forecast_time():
    mapping, reports, events = sgas_inputs()
    times = pd.to_datetime(['2022-03-02 00:59', '2022-03-02 01:00', '2022-03-02 12:00', '2022-03-02 12:00',
                            '2022-03-12 12:00'], utc=True)
    frame = pd.DataFrame({'harp': [1, 1, 1, 2, 1], 'forecast_time': times})
    states = runner.window_states(frame, mapping, reports, events)
    # The M event issued at 00:30 is visible only from 01:00 on; before that the HARP is quiet with history.
    assert states.causal_state.tolist()[:3] == ['causal_quiet', 'causal_active', 'causal_active']
    # A HARP without a NOAA number and a window without any SGAS in the last 75 hours have no history; never quiet.
    assert states.causal_state.tolist()[3:] == ['no_history', 'no_history']
    assert states.history_available.tolist() == [1, 1, 1, 0, 0]
    # A product issued after the cutoff never changes an earlier state.
    later = pd.concat([events, pd.DataFrame({'issued_utc': pd.to_datetime(['2022-03-02 00:45'], utc=True), 'noaa': [12950.0],
                                             'logflux': [-4.0]})], ignore_index=True)
    assert runner.window_states(frame.head(1), mapping, reports, later).causal_state.tolist() == ['causal_quiet']


def test_sgas_products_from_the_reserved_period_are_never_opened(tmp_path):
    directory = tmp_path/'sgas'
    directory.mkdir()
    text = ':Issued: 2023 Dec 31 0030 UTC\nA.  Energetic Events:\nBegin  Max  End  Rgn   Loc   Xray  Op 245MHz 10cm   Sweep\nNone\n'
    (directory/'ok.txt').write_text(text)
    records = [{'date': '2023-12-31', 'file': 'ok.txt', 'status': 'ok', 'sha256': sha256(directory/'ok.txt'),
                'issued_utc': '2023-12-31T00:30:00+00:00'},
               {'date': '2024-01-01', 'file': 'missing_reserved.txt', 'status': 'ok', 'sha256': '0'*64,
                'issued_utc': '2024-01-01T00:30:00+00:00'}]
    (directory/'manifest.json').write_text(json.dumps({'period': ['2023-12-31', '2023-12-31'], 'records': records}))
    reports, _, problems = runner.load_sgas_products(directory)
    assert problems['skipped_reserved'] == 1 and len(reports) <= 1
    (directory/'manifest.json').write_text(json.dumps({'period': ['2023-12-31', '2024-01-01'], 'records': records}))
    with pytest.raises(ValueError):
        runner.check_source_period(directory, 'date')


def test_phase_one_is_identical_whatever_the_evaluation_labels_are(phase_inputs):
    config, _, meta, _, _, _ = phase_inputs
    flipped = meta.assign(target=meta.target.where(meta.forecast_time.dt.year < 2023, 1-meta.target))
    single = dict(config, years=[2023], budget={'constituent_fits': FITS//2})
    first, second = phase(phase_inputs, config=single), phase(phase_inputs, meta=flipped, config=single)
    assert json.dumps(first[0], sort_keys=True) == json.dumps(second[0], sort_keys=True)
    assert first[1][2023].equals(second[1][2023]) and first[2] == second[2]
    assert list(first[1][2023].columns) == ['harp', 'forecast_time', 'refit_unchanged', 'history_available', 'reg_mx_3d',
                                            'causal_state', 'state_split_alert']


def test_phase_one_chooses_both_thresholds_on_the_calibration_year_only(phase_inputs):
    config, pipeline, meta, features, _, _ = phase_inputs
    calls = []
    seen = []

    def states(frame):
        seen.append(frame.copy())
        return stub_states(frame)
    thresholds, probabilities, rows, fits = phase(phase_inputs, fit=stub_fit(calls), states=states)
    assert fits == FITS and len(calls) == len(YEARS) and all((c['weight'] == 1).all() for c in calls)
    # The state function sees keys only, never a label, for calibration and evaluation windows of each year.
    assert len(seen) == 2*len(YEARS) and all(list(frame.columns) == runner.KEY for frame in seen)
    for year, call, row in zip(YEARS, calls, rows):
        split, _ = annual_fold(runner.blind(meta, year), year)
        calibration = split['calibration']
        p_cal = 1/(1+np.exp(-features[calibration.index.to_numpy()][:, 0]))
        pooled = select_thresholds(pipeline, calibration.target.to_numpy(), p_cal)
        chosen = thresholds[str(year)]
        assert chosen['refit_unchanged'] == pooled and chosen['control'] == stored_thresholds(year)
        assert chosen['state_split']['watch'] == pooled['watch'] and chosen['state_split']['alert'] == pooled['alert']
        expected = runner.quiet_threshold(calibration.target.to_numpy(), p_cal, stub_states(calibration).causal_state.to_numpy(),
                                          pooled['alert']['threshold'])
        assert chosen['state_split']['quiet_rule'] == expected and row == dict(year=year, **expected)
        by_state = chosen['state_split']['alert_by_state']
        assert by_state == {runner.QUIET: expected['quiet_threshold'], runner.ACTIVE: pooled['alert']['threshold'],
                            runner.NO_HISTORY: pooled['alert']['threshold']}
        frame = probabilities[year]
        assert np.array_equal(frame.state_split_alert, runner.split_alarm(frame.refit_unchanged, frame.causal_state,
                                                                          pooled['alert']['threshold'], expected['quiet_threshold']))
    # Flipping calibration labels changes the quiet rule input: thresholds depend on calibration labels.
    flipped = meta.assign(target=meta.target.where(meta.forecast_time.dt.year != 2022, 1-meta.target))
    single = dict(config, years=[2023], budget={'constituent_fits': FITS//2},
                  population={'2023': population(flipped, [2023])['2023']})
    other = runner.fit_phase(single, {}, pipeline, flipped, features, {2023: annual_fold(flipped, 2023)[1]},
                             {2023: stored_thresholds(2023)}, stub_states, fit=stub_fit([]))
    assert other[0]['2023']['state_split']['quiet_rule'] != thresholds['2023']['state_split']['quiet_rule']


def test_phase_one_stops_on_budget_population_fold_or_reserved_period(phase_inputs):
    config, pipeline, meta, features, folds, thresholds = phase_inputs
    with pytest.raises(RuntimeError):
        phase(phase_inputs, config=dict(config, budget={'constituent_fits': FITS-2}))
    with pytest.raises(RuntimeError):
        phase(phase_inputs, config=dict(config, budget={'constituent_fits': FITS+2}))
    for key in runner.POPULATION_CHECKED:
        changed = copy.deepcopy(config)
        changed['population']['2022'][key] += 1
        with pytest.raises(ValueError):
            phase(phase_inputs, config=changed)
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
                expected = 'S1_split_helps' if first and second else 'S2_one_cycle25_year' if first or second else 'S3_no_gain'
                assert decision['reading'] == expected and decision['outcome_label'] == runner.OUTCOME[expected]
                assert decision['split_goal_both_cycle25_years'] == int(expected == 'S1_split_helps')
                assert decision['split_goal_cycle25_years'] == [y for y, v in [(2022, first), (2023, second)] if v]
                seen.add(expected)
    assert seen == set(runner.READINGS)
    assert runner.read({})['reading'] == 'S3_no_gain'


def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    text = CONFIG.read_text()
    config = json.loads(text)
    v2 = json.loads((ROOT/'config/activity-history-v2.json').read_text())
    bagging = json.loads((ROOT/'config/harp-bagging-v1.json').read_text())
    runner.check_protocol(config)
    assert config['id'] == 'quiet-state-threshold-v1' and config['status'] == 'frozen_before_any_candidate_result'
    assert config['reserved_test_accessed'] is False and not {chr(0x2013), chr(0x2014)} & set(text)
    assert config['years'] == v2['years'] == [2014, 2015, 2016, 2017, 2022, 2023] and config['alert_fallback_years'] == [2022]
    assert [c['id'] for c in config['candidates']] == runner.CANDIDATES and config['control']['id'] == 'control'
    budget = config['budget']
    assert budget['constituent_fits'] == 12 and budget['hyperparameter_search'] == 0 and budget['downloads'] == 0
    evidence = config['evidence']
    assert evidence['table'] == 'artifacts/relabelled_development_20261111_r1' and evidence['control'] == 'artifacts/walk_forward_v2_20261112_r1'
    for key in ['table_report_sha256', 'control_report_sha256', 'sgas_manifest_sha256', 'mapping_manifest_sha256']:
        assert evidence[key] == v2['evidence'][key]
    for key in ['pipeline_protocol', 'base_protocol', 'operating_point', 'history_protocol', 'acceptance_source']:
        assert sha256(ROOT/evidence[key]) == evidence[f'{key}_sha256']
    assert config['acceptance']['per_year_primary'] == v2['acceptance']['per_year_primary']
    assert config['split_goal']['precision_difference_lower_above'] == -0.02 and config['split_goal']['years'] == [2022, 2023]
    assert set(config['reading']) == {*runner.READINGS, 'exclusive'}
    assert config['acceptance_rule'] == {**config['acceptance_rule'], 'metric_path': 'decision.split_goal_both_cycle25_years',
                                         'op': '>=', 'value': 1}
    assert config['sgas_issue_dates_before'] == '2024-01-01'
    assert {k: v for k, v in config['population'].items() if k != 'source'} == {k: v for k, v in bagging['population'].items() if k != 'source'}
    assert not any(str(year) in config['population'] for year in [2024, 2025])


@pytest.mark.parametrize('change', [
    lambda c: c['candidates'].append({'id': 'state_split_watch'}),
    lambda c: c['candidates'].reverse(),
    lambda c: c['control'].update(id='refit_control'),
    lambda c: c['causal_state'].update(bins=['causal_quiet', 'causal_active']),
    lambda c: c['causal_state'].update(routed_bin='causal_active'),
    lambda c: c['causal_state'].update(window_span_hours=72),
    lambda c: c['causal_state'].update(safety_minutes=0),
    lambda c: c['quiet_threshold_rule'].update(recall_tolerance=0.01),
    lambda c: c['quiet_threshold_rule'].update(fallback_reasons=['no_quiet_positive']),
    lambda c: c['quiet_threshold_rule'].update(tier='watch'),
    lambda c: c['split_goal'].update(precision_difference_lower_above=-0.05),
    lambda c: c['split_goal'].update(years=[2023]),
    lambda c: c['split_goal']['bootstrap'].update(draws=200),
    lambda c: c['reading'].pop('S2_one_cycle25_year'),
    lambda c: c['years'].append(2024),
    lambda c: c['years'].remove(2022),
    lambda c: c['budget'].update(constituent_fits=14),
    lambda c: c['budget'].update(hyperparameter_search=1),
    lambda c: c['budget'].update(downloads=1),
    lambda c: c.update(years=[2013, 2014, 2015, 2016, 2017, 2022, 2023], budget={**c['budget'], 'constituent_fits': 14}),
    lambda c: c.update(sgas_issue_dates_before='2026-01-01'),
    lambda c: c.update(reserved_test_accessed=True),
    lambda c: c.update(status='design_proposed'),
    lambda c: c.update(alert_fallback_years=[2021]),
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
    config.update(years=YEARS, population=population(meta, YEARS))
    config['budget']['constituent_fits'] = FITS
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
                              control_report_sha256=sha256(control_dir/'report.json'), base_protocol=str(directory/'base.json'),
                              base_protocol_sha256=sha256(directory/'base.json'),
                              sgas_directory=str(directory/'sgas'), sgas_manifest_sha256=sha256(directory/'sgas/manifest.json'),
                              mapping_directory=str(directory/'mapping'),
                              mapping_manifest_sha256=sha256(directory/'mapping/manifest.json'),
                              **{key: str(ROOT/config['evidence'][key]) for key in
                                 ['pipeline_protocol', 'operating_point', 'history_protocol', 'acceptance_source']})
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture
def synthetic_sources(monkeypatch):
    """Empty SGAS and mapping sources and the label-free synthetic state; the real state code is tested above."""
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
    watch = table[table.tier.eq('watch')].set_index(['year', 'candidate'])
    for year in YEARS:
        # The watch tier stays pooled: state_split and refit_unchanged are identical there.
        assert watch.loc[(year, 'state_split'), 'tp'] == watch.loc[(year, 'refit_unchanged'), 'tp']
        assert watch.loc[(year, 'state_split'), 'fp'] == watch.loc[(year, 'refit_unchanged'), 'fp']
        split = alert.loc[(year, 'state_split')]
        assert split.quiet_threshold == result['quiet_rule'][str(year)]['quiet_threshold']
        assert split.threshold == result['quiet_rule'][str(year)]['pooled_threshold']
        assert bool(split.split_goal_met) == result['split_goal_by_year'][str(year)]
    assert bool(alert.loc[(2022, 'control'), 'fallback']) and alert.loc[(2022, 'control'), 'threshold'] == 0.6
    decision = result['decision']
    assert result['reading'] == decision['reading'] in runner.READINGS
    assert decision['split_goal_both_cycle25_years'] == int(decision['reading'] == 'S1_split_helps')
    assert {'all_year_primary', 'cycle25_primary', 'split_goal_years'} <= set(result['acceptance']['state_split'])
    states = pd.read_csv(output/'states.csv')
    assert set(states.causal_state) == set(runner.ALL_STATES)
    for (year, name), part in states.groupby(['year', 'candidate']):
        assert part.alert_windows.sum() == alert.loc[(year, name), 'alarm_windows']
        assert part.windows.sum() == alert.loc[(year, name), ['tp', 'fp', 'fn', 'tn']].sum()
    runs = pd.read_csv(output/'runs_by_state.csv')
    for (year, name), part in runs.groupby(['year', 'candidate']):
        assert part.missed_positive_runs.sum() == alert.loc[(year, name), 'missed_positive_runs']
        assert part.positive_runs.sum() == alert.loc[(year, name), 'positive_runs']
    intervals = pd.read_csv(output/'intervals.csv')
    assert set(zip(intervals.candidate, intervals.reference)) == {('refit_unchanged', 'control'), ('state_split', 'control'),
                                                                  ('state_split', 'refit_unchanged')}
    # Outside causal_quiet the state_split alert state equals the pooled one.
    for year in YEARS:
        frame = pd.read_parquet(output/f'predictions_{year}.parquet')
        pooled = result['quiet_rule'][str(year)]['pooled_threshold']
        outside = frame.causal_state.ne(runner.QUIET)
        assert frame.state_split_alert[outside].equals(frame.refit_unchanged[outside].ge(pooled))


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
                'base_protocol_sha256', 'pipeline_protocol_sha256', 'history_protocol_sha256', 'operating_point_sha256',
                'acceptance_source_sha256']:
        refused(lambda c, key=key: c['evidence'].update({key: '0'*64}), key)
    refused(lambda c: c.update(alert_fallback_years=[2023]), 'fallback')
    refused(lambda c: c['years'].append(2024), 'reserved')
    refused(lambda c: c['split_goal'].update(precision_difference_lower_above=-0.1), 'margin')
    # A source manifest that reaches the reserved period is refused before anything is read.
    manifest = directory/'sgas/manifest.json'
    manifest.write_text(json.dumps({'period': ['2017-01-01', '2024-06-30'], 'records': []}))
    refused(lambda c: c['evidence'].update(sgas_manifest_sha256=sha256(manifest)), 'sgas_reserved')


def test_run_refuses_changed_control_files_and_labels(tmp_path, development, synthetic_sources):
    config_path = write_inputs(tmp_path, development)
    thresholds = tmp_path/'control/2023/thresholds.json'
    original = thresholds.read_text()
    thresholds.write_text(original.replace('0.6', '0.7'))
    with pytest.raises(ValueError, match='Stored control file changed'):
        runner.run(config_path, tmp_path/'changed_thresholds')
    thresholds.write_text(original)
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
