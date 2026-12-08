"""Synthetic tests of config/prior-fold-trend-stack-v1.json and its runner; no project data or evidence is read."""
import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.special import expit

import scripts.audit_trend_stack as runner
from helio24.full_data import sha256
from helio24.score_trend import STACK_INPUTS, clipped_logit, stack_inputs
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold
from scripts.rebuild_walk_forward_v2 import select_thresholds

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/prior-fold-trend-stack-v1.json'
HOUR = pd.Timedelta(hours=1)
STORED_YEARS = [2014, 2015, 2016, 2017, 2022, 2023]


def frozen():
    return json.loads(CONFIG.read_text())


def scores(harps, times, logistic=0.2, xgboost=0.3):
    frame = pd.DataFrame({'harp': harps, 'forecast_time': pd.to_datetime(times, utc=True)})
    frame['logistic'], frame['xgboost'] = logistic, xgboost
    frame['ensemble'] = 0.45*frame.logistic+0.55*frame.xgboost
    return frame


# ---- protocol -------------------------------------------------------------------------------------------------------

def test_frozen_protocol_is_accepted_and_has_no_result():
    config = frozen()
    runner.check_protocol(config)
    assert config['reserved_test_accessed'] is False
    assert config['years'] == [2015, 2016, 2017, 2023]
    assert config['feasibility']['evaluable_years'] == config['years']
    assert set(config['feasibility']['not_evaluable']) == {'2014', '2022'}
    assert config['budget']['stack_fits'] == 12 and config['budget']['recipe_fits'] == 0
    assert set(config['reading']) - {'exclusive'} == set(runner.READINGS)
    rule = config['acceptance_rule']
    assert rule['metric_path'] == 'decision.specific_candidates_meeting_goal' and rule['op'] == '>=' and rule['value'] == 1
    text = json.dumps(config)
    assert '\u2013' not in text and '\u2014' not in text


@pytest.mark.parametrize('change', [
    lambda c: c['candidates'].pop(),
    lambda c: c.__setitem__('years', [2015, 2016, 2017, 2023, 2024]),
    lambda c: c.__setitem__('years', [2015, 2016, 2017, 2022, 2023]),
    lambda c: c.__setitem__('reserved_test_accessed', True),
    lambda c: c.__setitem__('status', 'design_proposed'),
    lambda c: c['budget'].__setitem__('stack_fits', 13),
    lambda c: c['budget'].__setitem__('recipe_fits', 2),
    lambda c: c['budget'].__setitem__('hyperparameter_search', 1),
    lambda c: c['stack']['inputs']['trend_stack'].append('control_logit'),
    lambda c: c['stack']['logistic'].__setitem__('C', 0.1),
    lambda c: c['feasibility']['stack_training_year'].__setitem__('2023', 2021),
    lambda c: c.__setitem__('alert_fallback_years', [2022]),
])
def test_changed_protocol_is_refused(change):
    config = frozen()
    change(config)
    with pytest.raises(ValueError):
        runner.check_protocol(config)


def test_reading_is_exclusive_and_needs_the_restack():
    flags = ['all_year_primary', 'cycle25_primary', 'cycle25_bootstrap_lower_above_zero', 'beats_restack_all_years', 'beats_restack_cycle25']
    seen = set()
    for values in itertools.product([False, True], repeat=len(flags)):
        new = dict(zip(flags, values))
        summary = {runner.RESTACK: {k: False for k in flags[:3]}, 'restack_constituents': new, 'trend_stack': {k: False for k in flags}}
        decision = runner.read(summary)
        assert decision['reading'] in runner.READINGS
        seen.add(decision['reading'])
        if decision['reading'] == 'T1_stack_helps':
            assert decision['specific_candidates_meeting_goal'] == 1
            assert (new['all_year_primary'] and new['beats_restack_all_years']) or (
                new['cycle25_primary'] and new['cycle25_bootstrap_lower_above_zero'] and new['beats_restack_cycle25'])
        else:
            assert decision['specific_candidates_meeting_goal'] == 0
    assert seen == set(runner.READINGS)
    only_restack = {runner.RESTACK: dict(all_year_primary=True, cycle25_primary=True, cycle25_bootstrap_lower_above_zero=True),
                    'restack_constituents': {k: False for k in flags}, 'trend_stack': {k: False for k in flags}}
    assert runner.read(only_restack)['reading'] == 'T2_restack_or_unattributed'


# ---- score trend ----------------------------------------------------------------------------------------------------

def test_trend_is_causal_within_harp_and_marks_missing_windows():
    hours = [0, 1, 2, 6, 7, 24, 30]
    times = [pd.Timestamp('2016-03-01', tz='UTC')+h*HOUR for h in hours]
    frame = scores([5]*len(hours), times, logistic=np.linspace(.1, .7, len(hours)), xgboost=np.linspace(.2, .8, len(hours)))
    other = scores([6]*2, [times[0]-6*HOUR+6*HOUR, times[3]], logistic=.9, xgboost=.9)
    both = pd.concat([frame, other], ignore_index=True).sample(frac=1, random_state=1)
    z = stack_inputs(both).loc[frame.index]
    control = clipped_logit(frame.ensemble)
    by_hour = dict(zip(hours, control))
    for i, h in enumerate(hours):
        row = z.iloc[i]
        assert row.missing_d6 == (0.0 if h-6 in by_hour else 1.0)
        assert row.missing_d24 == (0.0 if h-24 in by_hour else 1.0)
        assert row.d6 == pytest.approx(by_hour[h]-by_hour[h-6] if h-6 in by_hour else 0.0)
        assert row.d24 == pytest.approx(by_hour[h]-by_hour[h-24] if h-24 in by_hour else 0.0)
    # HARP 6 has windows at the same times as HARP 5 but never lends them its score.
    assert z.loc[frame.index[3], 'd6'] == pytest.approx(control[3]-control[0])


def test_trend_refuses_labels_and_other_years():
    frame = scores([1, 1], ['2016-12-31 22:00', '2016-12-31 23:00'])
    with pytest.raises(ValueError):
        stack_inputs(frame.assign(target=[0, 1]))
    with pytest.raises(ValueError):
        stack_inputs(scores([1, 1], ['2016-12-31 23:00', '2017-01-01 05:00']))
    with pytest.raises(ValueError):
        stack_inputs(pd.concat([frame, frame]))


def test_logit_is_clipped():
    values = clipped_logit([0.0, 1.0, 0.5])
    assert np.isfinite(values).all() and values[0] == pytest.approx(-values[1]) and values[2] == 0
    assert values[1] == pytest.approx(np.log((1-1e-6)/1e-6))


def test_stack_input_sets_are_the_frozen_ones():
    assert frozen()['stack']['inputs'] == STACK_INPUTS
    assert 'control_logit' not in STACK_INPUTS['trend_stack'] and STACK_INPUTS['restack_control'] == ['control_logit']


# ---- end to end on a synthetic evidence store ------------------------------------------------------------------------

def synthetic_table(seed=24):
    """Six HARPs a year from 2013 to 2023 with 120 hourly windows each; every second HARP has one positive run."""
    rng = np.random.default_rng(seed)
    parts, harp = [], 0
    for year in range(2013, 2024):
        for k in range(6):
            harp += 1
            start = pd.Timestamp(f'{year}-02-01', tz='UTC')+pd.Timedelta(days=50*k)
            time = start+np.arange(120)*HOUR
            target = ((np.arange(120) >= 60) & (np.arange(120) < 80) & (k % 2 == 0)).astype(int)
            parts.append(pd.DataFrame({'harp': harp, 'forecast_time': time, 'target': target}))
    table = pd.concat(parts, ignore_index=True)
    table['forecast_time'] = table.forecast_time.astype('datetime64[ns, UTC]')
    table['observation_start'] = table.forecast_time-12*HOUR
    table['prediction_end'] = table.forecast_time+24*HOUR
    table['missing_fraction'] = 0.0
    table['label_status'] = np.where(table.target.eq(1), 'positive', 'negative')
    table['role'] = 'train'
    signal = 1.5*table.target+rng.normal(size=len(table))
    table['logistic'] = expit(signal-2+0.3*rng.normal(size=len(table)))
    table['xgboost'] = expit(signal-2.5+0.3*rng.normal(size=len(table)))
    return table


def materialize(table, root):
    directory = root/'table'
    (directory/'shards').mkdir(parents=True)
    path = directory/'shards'/'part-0.parquet'
    table[METADATA].to_parquet(path, index=False)
    (directory/'report.json').write_text(json.dumps({'shards': [{'file': path.name, 'bytes': path.stat().st_size, 'sha256': sha256(path)}]}))
    return directory


def store_control(table, root, pipeline):
    """What the stored pipeline holds: per-year predictions with the fixed blend, prior-year thresholds and hashes."""
    directory = root/'control'
    meta = table[METADATA]
    hashes, folds = {}, []
    predictions = {}
    for year in STORED_YEARS:
        split, audit = annual_fold(meta, year)
        evaluation = split['evaluation'][['harp', 'forecast_time', 'target']].merge(
            table[['harp', 'forecast_time', 'logistic', 'xgboost']], on=['harp', 'forecast_time'])
        evaluation['ensemble'] = 0.45*evaluation.logistic+0.55*evaluation.xgboost
        predictions[year] = evaluation
        (directory/str(year)).mkdir(parents=True)
        evaluation.to_parquet(directory/str(year)/'predictions.parquet', index=False)
        hashes[f'{year}/predictions.parquet'] = sha256(directory/str(year)/'predictions.parquet')
        folds.append({'year': year, 'audit': audit, 'status': 'complete'})
    for year in runner.YEARS:
        calibration = annual_fold(meta, year)[0]['calibration'].merge(predictions[year-1][['harp', 'forecast_time', 'ensemble']])
        chosen = select_thresholds(pipeline, calibration.target.to_numpy(), calibration.ensemble.to_numpy())
        chosen.pop('comparison_recall_0.95')
        (directory/str(year)/'thresholds.json').write_text(json.dumps(chosen))
        hashes[f'{year}/thresholds.json'] = sha256(directory/str(year)/'thresholds.json')
    (directory/'report.json').write_text(json.dumps({'folds': folds, 'artifact_hashes': hashes}))
    return directory


@pytest.fixture
def setup(tmp_path):
    table = synthetic_table()
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    table_dir, control_dir = materialize(table, tmp_path), store_control(table, tmp_path, pipeline)
    config = frozen()
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'),
                              control=str(control_dir), control_report_sha256=sha256(control_dir/'report.json'),
                              pipeline_protocol=str(ROOT/'config/walk-forward-v2.json'),
                              pipeline_protocol_sha256=sha256(ROOT/'config/walk-forward-v2.json'),
                              base_protocol=str(ROOT/'config/walk-forward-v1.json'),
                              base_protocol_sha256=sha256(ROOT/'config/walk-forward-v1.json'))
    config['alert_fallback_years'] = [y for y in runner.YEARS
                                      if json.loads((control_dir/str(y)/'thresholds.json').read_text())['alert']['fallback']]
    for year in runner.YEARS:
        prior = runner.read_stored(control_dir, year-1, True)
        current = runner.read_stored(control_dir, year, False)
        row = runner.population_row(year, prior, stack_inputs(prior.drop(columns='target')), current, stack_inputs(current))
        config['population'][str(year)] = {k: row[k] for k in runner.POPULATION_FIELDS}
    path = tmp_path/'protocol.json'
    path.write_text(json.dumps(config))
    return dict(path=path, config=config, table=table, table_dir=table_dir, control_dir=control_dir, root=tmp_path)


def test_run_writes_a_reading_and_refuses_an_existing_output(setup):
    output = setup['root']/'out'
    result, table = runner.run(setup['path'], output)
    assert result['reading'] in runner.READINGS and result['decision']['outcome_label'] == runner.OUTCOME[result['reading']]
    assert result['stack_fits'] == 12 and result['recipe_fits'] == 0 and result['reserved_test_accessed'] is False
    assert result['stack_training_years'] == {'2015': 2014, '2016': 2015, '2017': 2016, '2023': 2022}
    assert set(table.candidate) == {'control', *runner.CANDIDATES} and set(table.year) == set(runner.YEARS)
    for year in runner.YEARS:
        frame = pd.read_parquet(output/f'probabilities_{year}.parquet')
        assert 'target' not in frame.columns and 'label_status' not in frame.columns
        assert set(result['stacks'][str(year)]) == set(runner.CANDIDATES)
    thresholds = json.loads((output/'thresholds.json').read_text())
    for year in runner.YEARS:
        assert thresholds[str(year)]['control'] == json.loads((setup['control_dir']/str(year)/'thresholds.json').read_text())
    with pytest.raises(FileExistsError):
        runner.run(setup['path'], output)


def test_phase1_reads_only_prior_year_labels(setup, monkeypatch):
    calls = []
    original = runner.read_stored
    monkeypatch.setattr(runner, 'read_stored', lambda d, y, with_target: calls.append((y, with_target)) or original(d, y, with_target))
    frozen_at = []
    freeze = runner.freeze_phase
    monkeypatch.setattr(runner, 'freeze_phase', lambda *a: frozen_at.append(len(calls)) or freeze(*a))
    runner.run(setup['path'], setup['root']/'out')
    phase1 = calls[:frozen_at[0]]
    assert phase1 == [c for y in runner.YEARS for c in [(y-1, True), (y, False)]]
    assert calls[frozen_at[0]:] == [(y, True) for y in runner.YEARS]


def test_stack_never_sees_the_evaluation_year_labels(setup):
    """Flipping every evaluation-year label leaves phase 1 (thresholds and candidate scores) unchanged."""
    first = setup['root']/'first'
    runner.run(setup['path'], first)
    table = setup['table'].copy()
    evaluation_2023 = table.forecast_time.dt.year.eq(2023)
    table.loc[evaluation_2023, 'target'] = 1-table.loc[evaluation_2023, 'target']
    table['label_status'] = np.where(table.target.eq(1), 'positive', 'negative')
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    other = setup['root']/'other'
    other.mkdir()
    table_dir = materialize(table, other)
    config = copy.deepcopy(setup['config'])
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'))
    meta = runner.load_meta(table_dir, config['evidence']['table_report_sha256'])
    control_dir = setup['control_dir']
    report = json.loads((control_dir/'report.json').read_text())
    folds = {f['year']: f['audit'] for f in report['folds']}
    stored_thresholds = {y: json.loads((control_dir/str(y)/'thresholds.json').read_text()) for y in runner.YEARS}
    base = json.loads((ROOT/'config/walk-forward-v1.json').read_text())
    thresholds, probabilities, _, _, _ = runner.fit_phase(config, pipeline, base, meta, control_dir, folds, stored_thresholds)
    assert thresholds['2023'] == json.loads((first/'thresholds.json').read_text())['2023']
    pd.testing.assert_frame_equal(probabilities[2023], pd.read_parquet(first/'probabilities_2023.parquet'), check_dtype=False)


def test_changed_stored_predictions_stop_the_run(setup):
    path = setup['control_dir']/'2022'/'predictions.parquet'
    frame = pd.read_parquet(path)
    frame.loc[0, 'logistic'] = 0.5
    frame.to_parquet(path, index=False)
    with pytest.raises(ValueError, match='Stored control file changed'):
        runner.run(setup['path'], setup['root']/'out')


def test_stored_labels_that_differ_from_the_table_stop_the_run(setup):
    table = setup['table'].copy()
    flip = table.index[table.forecast_time.dt.year.eq(2022)][0]
    table.loc[flip, 'target'] = 1-table.loc[flip, 'target']
    table.loc[flip, 'label_status'] = 'positive' if table.loc[flip, 'target'] else 'negative'
    other = setup['root']/'other'
    other.mkdir()
    table_dir = materialize(table, other)
    config = copy.deepcopy(setup['config'])
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'))
    path = setup['root']/'changed.json'
    path.write_text(json.dumps(config))
    with pytest.raises(ValueError):
        runner.run(path, setup['root']/'out')


def test_population_mismatch_stops_the_run(setup):
    config = copy.deepcopy(setup['config'])
    config['population']['2023']['training_d24_available'] += 1
    path = setup['root']/'changed.json'
    path.write_text(json.dumps(config))
    with pytest.raises(ValueError, match='Population differs'):
        runner.run(path, setup['root']/'out')


def test_broken_blend_stops_the_run(setup, monkeypatch):
    original = runner.read_stored
    monkeypatch.setattr(runner, 'read_stored', lambda d, y, with_target: original(d, y, with_target).assign(ensemble=lambda f: f.ensemble+1e-6))
    with pytest.raises(ValueError, match='fixed blend'):
        runner.run(setup['path'], setup['root']/'out')


def test_reserved_period_in_the_table_is_refused(setup):
    table = setup['table'].copy()
    late = table.iloc[[0]].copy()
    late['forecast_time'] = pd.Timestamp('2024-02-01', tz='UTC')
    late['observation_start'] = late.forecast_time-12*HOUR
    late['prediction_end'] = late.forecast_time+24*HOUR
    late['harp'] = 99999
    other = setup['root']/'other'
    other.mkdir()
    table_dir = materialize(pd.concat([table, late], ignore_index=True), other)
    with pytest.raises(ValueError, match='Reserved'):
        runner.load_meta(table_dir, sha256(table_dir/'report.json'))
