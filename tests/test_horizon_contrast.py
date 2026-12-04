"""Synthetic tests of config/horizon-contrast-v1.json and its runner; no project data or evidence is read."""
import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.run_horizon_contrast as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.horizon_contrast import clipped_logit, fit_m72
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold
from scripts.audit_within_harp_ranking import fit_control
from scripts.rebuild_walk_forward_v2 import select_thresholds

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/horizon-contrast-v1.json'
YEARS = [2022, 2023]
HOUR = pd.Timedelta(hours=1)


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
    values[:, 1] += 0.02*((table.forecast_time-table.groupby('harp').forecast_time.transform('min'))/HOUR).to_numpy()
    table = pd.concat([table.drop(columns='flaring'), pd.DataFrame(values, columns=FEATURE_COLUMNS)], axis=1)
    year = table.forecast_time.dt.year
    table['role'] = np.where(year <= 2021, 'train', np.where(year == 2022, 'calibration', 'validation'))
    return table


def small_base():
    base = json.loads((ROOT/'config/walk-forward-v1.json').read_text())
    base['candidates']['xgboost']['n_estimators'] = 8
    return base


def population(meta, years):
    out = {}
    for year in years:
        blinded = runner.blind(meta, year)
        split, _ = annual_fold(blinded, year)
        split72, _ = annual_fold(runner.horizon_table(blinded), year)
        out[str(year)] = dict(
            train_rows=len(split['train']), train_positives=int(split['train'].target.sum()),
            calibration_rows=len(split['calibration']), calibration_positives=int(split['calibration'].target.sum()),
            evaluation_rows=len(split['evaluation']), m72_train_rows=len(split72['train']),
            m72_train_positives=int(split72['train'].target.sum()), m72_calibration_rows=len(split72['calibration']),
            m72_calibration_positives=int(split72['calibration'].target.sum()), m72_stored_evaluation_rows=len(split72['evaluation']))
    return out


def stored_control(development, year, base):
    """What the stored pipeline would hold: the refit's evaluation ensemble and its prior-year thresholds."""
    meta = development[runner.META]
    split, _ = annual_fold(meta, year)
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    x = {role: features[group.index.to_numpy()] for role, group in split.items()}
    p_cal, p_eval, _ = fit_control(base, x, split['train'].target.to_numpy(dtype=np.int8),
                                   split['calibration'].target.to_numpy(dtype=np.int8))
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    thresholds = select_thresholds(pipeline, split['calibration'].target.to_numpy(dtype=np.int8), p_cal)
    predictions = split['evaluation'][['harp', 'forecast_time', 'target']].assign(ensemble=p_eval)
    return predictions, json.loads(json.dumps(thresholds))


def stored_horizon(development, year, base):
    """What artifacts/horizon_72h_20261116_r1 would hold for m72: built from the full table, labels not hidden."""
    table72 = runner.extend_labels(development[runner.META].assign(row=np.arange(len(development))))
    split, _ = annual_fold(table72, year)
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    x = {role: features[group.row.to_numpy()] for role, group in split.items()}
    p, _ = fit_m72(base, x['train'], split['train'].target, x['calibration'], split['calibration'].target, {'evaluation': x['evaluation']})
    return split['evaluation'][['harp', 'forecast_time', 'target', 'missing_fraction']].assign(m24=0.5, m72=p['evaluation'])


@pytest.fixture(scope='module')
def development():
    return synthetic_development()


# The 72-hour table, its purge and m72

def test_horizon_table_is_the_or_of_the_next_48_hours_with_a_72_hour_horizon():
    table = harp_windows(1, '2015-03-01', range(300), range(100, 124))
    extended = runner.horizon_table(table)
    hours = ((extended.forecast_time-pd.Timestamp('2015-03-01', tz='UTC'))//HOUR).to_numpy()
    assert set(hours[extended.target.eq(1)]) == set(range(52, 124)) and len(extended) == 300-48
    assert extended.prediction_end.eq(extended.forecast_time+72*HOUR).all()
    assert extended.target24.equals(table.target.iloc[extended.row.to_numpy()].reset_index(drop=True))


def test_m72_training_and_calibration_never_see_a_label_of_the_next_role():
    # The HARP flares on the first days of the calibration year: no m72 training window may become positive.
    table = harp_windows(5, '2020-12-25', range(24*12), range(24*8, 24*9))
    split72, _ = annual_fold(runner.horizon_table(table), 2022)
    boundary = pd.Timestamp('2021-01-01', tz='UTC')
    assert len(split72['train']) and not split72['train'].target.any()
    assert split72['train'].prediction_end.le(boundary).all()
    # A flare in the evaluation year never makes an m72 calibration window positive.
    late = harp_windows(6, '2021-12-25', range(24*12), range(24*8, 24*9))
    split72, _ = annual_fold(runner.horizon_table(late), 2022)
    assert len(split72['calibration']) and not split72['calibration'].target.any()
    assert split72['calibration'].prediction_end.le(pd.Timestamp('2022-01-01', tz='UTC')).all()


def test_hidden_evaluation_labels_do_not_change_the_72_hour_training_or_calibration_labels(development):
    meta = development[runner.META]
    blinded = runner.blind(meta, 2023)
    full, _ = annual_fold(runner.horizon_table(meta), 2023)
    hidden, _ = annual_fold(runner.horizon_table(blinded), 2023)
    for role in ['train', 'calibration']:
        assert full[role][['harp', 'forecast_time', 'target']].equals(hidden[role][['harp', 'forecast_time', 'target']])
    assert full['evaluation'][['harp', 'forecast_time']].equals(hidden['evaluation'][['harp', 'forecast_time']])
    assert hidden['evaluation'].target.sum() == 0 < full['evaluation'].target.sum()


def test_fit_m72_applies_one_fitted_ensemble_and_needs_both_classes(development):
    rng = np.random.default_rng(3)
    x = rng.normal(size=(600, len(FEATURE_COLUMNS))).astype(np.float32)
    y = (x[:, 0]+rng.normal(size=600) > 1).astype(int)
    first, fits = fit_m72(small_base(), x[:400], y[:400], x[400:], y[400:], {'a': x[:50], 'b': x[50:80]})
    second, _ = fit_m72(small_base(), x[:400], y[:400], x[400:], y[400:], {'a': x[:50]})
    assert fits == 2 and set(first) == {'a', 'b'} and len(first['b']) == 30 and np.array_equal(first['a'], second['a'])
    assert ((first['a'] > 0) & (first['a'] < 1)).all()
    with pytest.raises(ValueError, match='both classes'):
        fit_m72(small_base(), x[:400], np.zeros(400, dtype=int), x[400:], y[400:], {'a': x})
    with pytest.raises(ValueError, match='both classes'):
        fit_m72(small_base(), x[:400], y[:400], x[400:], np.ones(200, dtype=int), {'a': x})
    with pytest.raises(ValueError, match='length'):
        fit_m72(small_base(), x[:400], y[:300], x[400:], y[400:], {'a': x})
    assert np.allclose(clipped_logit([0.5, 1.0]), [0.0, np.log((1-1e-9)/1e-9)])


# Phase 1

@pytest.fixture(scope='module')
def phase_setup(development, tmp_path_factory):
    base = small_base()
    meta = development[runner.META].copy()
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    control_dir = tmp_path_factory.mktemp('control')
    thresholds, stored_m72 = {}, {}
    for year in YEARS:
        (control_dir/str(year)).mkdir()
        predictions, thresholds[year] = stored_control(development, year, base)
        predictions.to_parquet(control_dir/str(year)/'predictions.parquet', index=False)
        stored_m72[year] = stored_horizon(development, year, base)[['harp', 'forecast_time', 'm72']]
    config = json.loads(CONFIG.read_text())
    config.update(years=YEARS, population=population(meta, YEARS))
    config['budget'].update(constituent_fits=8, m72_fits=4, stack_fits=4)
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    folds = {year: annual_fold(meta, year)[1] for year in YEARS}
    return dict(config=config, base=base, pipeline=pipeline, meta=meta, features=features, control_dir=control_dir,
                folds=folds, thresholds=thresholds, stored_m72=stored_m72)


def phase(setup, **changes):
    s = {**setup, **changes}
    return runner.fit_phase(s['config'], s['base'], s['pipeline'], s['meta'], s['features'], s['control_dir'], s['folds'],
                            s['thresholds'], s['stored_m72'])


def single(config, year=2023):
    return dict(config, years=[year], budget=dict(config['budget'], constituent_fits=4, m72_fits=2, stack_fits=2))


def test_phase_one_is_identical_whatever_the_evaluation_labels_are(phase_setup):
    meta = phase_setup['meta']
    flipped = meta.assign(target=meta.target.where(meta.forecast_time.dt.year < 2023, 1-meta.target))
    config = single(phase_setup['config'])
    first, second = phase(phase_setup, config=config), phase(phase_setup, config=config, meta=flipped)
    assert json.dumps(first[0], sort_keys=True) == json.dumps(second[0], sort_keys=True)
    assert first[1][2023].equals(second[1][2023]) and first[2] == second[2] and first[3] == second[3] and first[4] == second[4]
    assert list(first[1][2023].columns) == ['harp', 'forecast_time', 'control_logit', 'm72_logit', *runner.CANDIDATES]
    assert first[5:] == (4, 2)


def test_m72_sees_only_72_hour_training_rows_and_stacks_only_calibration_rows(phase_setup, monkeypatch):
    seen = {}
    m72, stack = runner.fit_m72, runner.fit_stack

    def spy_m72(base, x_train, y_train, x_cal, y_cal, apply):
        seen['m72'] = (len(x_train), int(y_train.sum()), len(x_cal), int(y_cal.sum()), {k: len(v) for k, v in apply.items()})
        return m72(base, x_train, y_train, x_cal, y_cal, apply)

    def spy_stack(params, z_cal, y_cal, z_eval):
        seen.setdefault('stack', []).append((z_cal.shape, len(y_cal), z_eval.shape))
        return stack(params, z_cal, y_cal, z_eval)

    monkeypatch.setattr(runner, 'fit_m72', spy_m72)
    monkeypatch.setattr(runner, 'fit_stack', spy_stack)
    _, probabilities, stacks, rows, reproduction, _, _ = phase(phase_setup, config=single(phase_setup['config']))
    row = rows[0]
    assert seen['m72'] == (row['m72_train_rows'], row['m72_train_positives'], row['m72_calibration_rows'], row['m72_calibration_positives'],
                           {'calibration': row['calibration_rows'], 'evaluation': row['evaluation_rows'],
                            'stored': row['m72_stored_evaluation_rows']})
    assert [s[0][1] for s in seen['stack']] == [1, 2]
    assert all(s[0][0] == s[1] == row['calibration_rows'] and s[2][0] == row['evaluation_rows'] for s in seen['stack'])
    assert [stacks['2023'][c]['inputs'] for c in runner.CANDIDATES] == [['control_logit'], ['control_logit', 'm72_logit']]
    assert all(probabilities[2023][c].between(0, 1).all() for c in runner.CANDIDATES)
    assert reproduction[0]['year'] == 2023 and reproduction[0]['max_abs_difference'] <= 1e-9
    assert reproduction[0]['windows'] == row['m72_stored_evaluation_rows']


def test_phase_one_stops_on_budget_population_or_fold_changes(phase_setup):
    config = phase_setup['config']
    for key, value in [('constituent_fits', 6), ('stack_fits', 3), ('m72_fits', 2)]:
        with pytest.raises(RuntimeError):
            phase(phase_setup, config=dict(config, budget=dict(config['budget'], **{key: value})))
    with pytest.raises(RuntimeError):
        # One year run against a two-year budget: fewer fits than frozen also stops the run.
        phase(phase_setup, config=dict(config, years=[2023]))
    for key in runner.POPULATION_CHECKED:
        changed = copy.deepcopy(config)
        changed['population']['2022'][key] += 1
        with pytest.raises(ValueError, match='differ from the protocol'):
            phase(phase_setup, config=changed)
    other = copy.deepcopy(phase_setup['folds'])
    other[2022][0]['rows'] += 1
    with pytest.raises(ValueError, match='Annual populations'):
        phase(phase_setup, folds=other)
    with pytest.raises(ValueError, match='aligned by position'):
        phase(phase_setup, meta=phase_setup['meta'].iloc[::-1])


def test_phase_one_stops_when_a_refit_does_not_reproduce_the_stored_runs(phase_setup, tmp_path):
    config = single(phase_setup['config'])
    (tmp_path/'2023').mkdir()
    stored = pd.read_parquet(phase_setup['control_dir']/'2023/predictions.parquet')
    stored.assign(ensemble=stored.ensemble+1e-6).to_parquet(tmp_path/'2023/predictions.parquet', index=False)
    with pytest.raises(ValueError, match='stored control probabilities'):
        phase(phase_setup, config=config, control_dir=tmp_path)
    for change in [lambda t: t['alert'].update(threshold=t['alert']['threshold']+1e-6),
                   lambda t: t['alert'].update(fallback=not t['alert']['fallback'])]:
        moved = copy.deepcopy(phase_setup['thresholds'])
        change(moved[2023])
        with pytest.raises(ValueError, match='stored thresholds'):
            phase(phase_setup, config=config, thresholds=moved)
    m72 = phase_setup['stored_m72']
    with pytest.raises(ValueError, match='stored horizon run'):
        phase(phase_setup, config=config, stored_m72={2023: m72[2023].assign(m72=m72[2023].m72+1e-6)})
    with pytest.raises(ValueError, match='m72 evaluation windows differ'):
        phase(phase_setup, config=config, stored_m72={2023: m72[2023].iloc[1:]})


# Reading

def test_every_result_falls_into_exactly_one_reading():
    keys = ['all_year_primary', 'cycle25_primary', 'cycle25_bootstrap_lower_above_zero']
    seen = set()
    for values in itertools.product([False, True], repeat=8):
        restack = dict(zip(keys, values[:3]))
        contrast = dict(zip(keys, values[3:6]), beats_restack_all_years=values[6], beats_restack_cycle25=values[7])
        if any(e['all_year_primary'] and not e['cycle25_primary'] for e in [restack, contrast]) \
                or (contrast['beats_restack_all_years'] and not contrast['beats_restack_cycle25']):
            continue
        decision = runner.read({'restack_control': restack, 'horizon_contrast': contrast})
        specific = bool((contrast['all_year_primary'] and contrast['beats_restack_all_years'])
                        or (contrast['cycle25_primary'] and contrast['cycle25_bootstrap_lower_above_zero'] and contrast['beats_restack_cycle25']))
        goal = [runner.meets_goal(e) for e in [restack, contrast]]
        expected = 'H1_horizon_contrast_helps' if specific else 'H2_restack_or_unattributed' if any(goal) else 'H3_no_gain'
        assert decision['reading'] == expected and decision['horizon_contrast_specific_goal_met'] == int(specific)
        assert (decision['horizon_contrast_specific_goal_met'] >= 1) == (decision['reading'] == 'H1_horizon_contrast_helps')
        assert decision['candidates_meeting_goal_against_control'] == [c for c, g in zip(runner.CANDIDATES, goal) if g]
        assert decision['outcome_label'] == runner.OUTCOME[expected]
        seen.add(decision['reading'])
    assert seen == set(runner.READINGS)


def test_a_contrast_that_does_not_beat_the_restack_is_not_attributed():
    passing = dict(all_year_primary=False, cycle25_primary=True, cycle25_bootstrap_lower_above_zero=True)
    failing = dict(passing, cycle25_bootstrap_lower_above_zero=False)
    loses = dict(beats_restack_all_years=False, beats_restack_cycle25=False)
    beats = dict(beats_restack_all_years=False, beats_restack_cycle25=True)
    assert runner.read({'restack_control': passing, 'horizon_contrast': {**passing, **loses}})['outcome_label'] == 'result:partial'
    assert runner.read({'restack_control': failing, 'horizon_contrast': {**failing, **beats}})['outcome_label'] == 'result:no-gain'
    assert runner.read({'restack_control': passing, 'horizon_contrast': {**passing, **beats}})['outcome_label'] == 'result:goal-met'


def test_m72_coefficient_is_read_by_input_name():
    stacks = {'2022': {'horizon_contrast': {'coefficients': [1.0, -0.5], 'inputs': ['control_logit', 'm72_logit']}},
              '2023': {'horizon_contrast': {'coefficients': [0.3, 0.7], 'inputs': ['control_logit', 'm72_logit']}}}
    assert runner.m72_coefficients(stacks) == {'2022': -0.5, '2023': 0.7}


# The frozen protocol

def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    text = CONFIG.read_text()
    config = json.loads(text)
    v2 = json.loads((ROOT/'config/activity-history-v2.json').read_text())
    within = json.loads((ROOT/'config/within-harp-ranking-v1.json').read_text())
    horizon = json.loads((ROOT/'config/horizon-72h-v1.json').read_text())
    runner.check_protocol(config)
    assert config['id'] == 'horizon-contrast-v1' and config['status'] == 'frozen_before_any_candidate_result'
    assert config['reserved_test_accessed'] is False and not {chr(0x2013), chr(0x2014)} & set(text)
    assert config['years'] == v2['years'] == horizon['years'] == [2014, 2015, 2016, 2017, 2022, 2023]
    assert config['alert_fallback_years'] == [2022]
    assert [c['id'] for c in config['candidates']] == ['restack_control', 'horizon_contrast']
    assert config['budget']['constituent_fits'] == 24 and config['budget']['m72_fits'] == 12 and config['budget']['stack_fits'] == 12
    assert config['budget']['hyperparameter_search'] == 0 and config['budget']['downloads'] == 0
    evidence = config['evidence']
    assert evidence['table'] == 'artifacts/relabelled_development_20261111_r1' and evidence['control'] == 'artifacts/walk_forward_v2_20261112_r1'
    assert evidence['m72_reference'] == 'artifacts/horizon_72h_20261116_r1'
    assert evidence['table_report_sha256'] == v2['evidence']['table_report_sha256'] == horizon['evidence']['table_report_sha256']
    assert evidence['control_report_sha256'] == v2['evidence']['control_report_sha256']
    for name in ['pipeline_protocol', 'base_protocol', 'operating_point', 'label_construction_source', 'acceptance_source']:
        assert sha256(ROOT/evidence[name]) == evidence[f'{name}_sha256']
    assert config['acceptance']['per_year_primary'] == v2['acceptance']['per_year_primary']
    assert config['stack']['logistic'] == within['stack']['logistic']
    assert all(config['control_refit'][k] == within['control_refit'][k] for k in ['max_abs_difference', 'threshold_tolerance', 'checks'])
    assert set(config['reading']) == {*runner.READINGS, 'exclusive'}
    assert config['acceptance_rule'] == {**config['acceptance_rule'], 'metric_path': 'decision.horizon_contrast_specific_goal_met',
                                         'op': '>=', 'value': 1}
    assert set(config['population'])-{'source'} == {str(year) for year in config['years']}
    for year in config['years']:
        counts, other = config['population'][str(year)], within['population'][str(year)]
        assert all(counts[k] == other[k] for k in ['train_rows', 'train_positives', 'calibration_rows', 'calibration_positives', 'evaluation_rows'])
        assert counts['m72_train_positives'] == other['timing_rows'] and counts['m72_train_rows'] < counts['train_rows']
        assert counts['m72_calibration_rows'] < counts['calibration_rows']
    # The 72-hour calibration windows of a year are the stored m72 evaluation windows of the year before.
    population = config['population']
    assert all(population[str(y)]['m72_calibration_rows'] == population[str(y-1)]['m72_stored_evaluation_rows'] for y in [2015, 2016, 2017, 2023])
    assert 'models.joblib is never opened' in evidence['stored_files']


@pytest.mark.parametrize('change', [
    lambda c: c['candidates'].append({'id': 'm72_alone'}),
    lambda c: c['candidates'].reverse(),
    lambda c: c['control'].update(id='refit'),
    lambda c: c['stack']['inputs'].update(horizon_contrast=['m72_logit']),
    lambda c: c['stack']['logistic'].update(C=0.1),
    lambda c: c['m72'].update(horizon_hours=48),
    lambda c: c['m72'].update(purge_hours=24),
    lambda c: c['years'].append(2024),
    lambda c: c['years'].remove(2022),
    lambda c: c['budget'].update(constituent_fits=36),
    lambda c: c['budget'].update(m72_fits=24),
    lambda c: c['budget'].update(stack_fits=18),
    lambda c: c['budget'].update(hyperparameter_search=1),
    lambda c: c['budget'].update(downloads=1),
    lambda c: c.update(reserved_test_accessed=True),
    lambda c: c.update(status='design_proposed'),
    lambda c: c.update(alert_fallback_years=[2021]),
])
def test_runner_refuses_a_changed_protocol(change):
    config = json.loads(CONFIG.read_text())
    change(config)
    with pytest.raises(ValueError):
        runner.check_protocol(config)


# End to end on synthetic inputs

def write_inputs(directory, development):
    """A materialized table, a stored control, a stored m72 run and a protocol copy that point at synthetic files only."""
    table_dir, control_dir, horizon_dir = directory/'table', directory/'control', directory/'horizon'
    (table_dir/'shards').mkdir(parents=True)
    horizon_dir.mkdir()
    shard = table_dir/'shards/part-0.parquet'
    development[[*METADATA, *FEATURE_COLUMNS]].to_parquet(shard, index=False)
    roles = development.groupby('role').target
    (table_dir/'report.json').write_text(json.dumps({
        'shards': [{'file': shard.name, 'bytes': shard.stat().st_size, 'sha256': sha256(shard)}],
        'rows': {k: int(v) for k, v in roles.size().items()}, 'positives': {k: int(v) for k, v in roles.sum().items()}}))
    meta = development[runner.META]
    base = small_base()
    folds, hashes, horizon_hashes, fallback = [], {}, {}, []
    for year in YEARS:
        _, audit = annual_fold(meta, year)
        (control_dir/str(year)).mkdir(parents=True)
        predictions, thresholds = stored_control(development, year, base)
        predictions.to_parquet(control_dir/str(year)/'predictions.parquet', index=False)
        (control_dir/str(year)/'thresholds.json').write_text(json.dumps(thresholds))
        # Not a model file: the run fails if anything tries to load it.
        (control_dir/str(year)/'models.joblib').write_bytes(b'not a pickle')
        if thresholds['alert']['fallback']:
            fallback.append(year)
        folds.append({'year': year, 'audit': audit, 'status': 'complete'})
        hashes.update({f'{year}/{name}': sha256(control_dir/str(year)/name) for name in ['predictions.parquet', 'thresholds.json']})
        name = f'predictions_{year}.parquet'
        stored_horizon(development, year, base).to_parquet(horizon_dir/name, index=False)
        horizon_hashes[name] = sha256(horizon_dir/name)
    (control_dir/'report.json').write_text(json.dumps({'folds': folds, 'artifact_hashes': hashes}))
    (horizon_dir/'report.json').write_text(json.dumps({'artifact_hashes': horizon_hashes}))
    (directory/'base.json').write_text(json.dumps(base))
    config = json.loads(CONFIG.read_text())
    config.update(years=YEARS, population=population(meta, YEARS), alert_fallback_years=fallback)
    config['budget'].update(constituent_fits=8, m72_fits=4, stack_fits=4)
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
                              control_report_sha256=sha256(control_dir/'report.json'), m72_reference=str(horizon_dir),
                              m72_reference_report_sha256=sha256(horizon_dir/'report.json'), base_protocol=str(directory/'base.json'),
                              base_protocol_sha256=sha256(directory/'base.json'),
                              pipeline_protocol=str(ROOT/'config/walk-forward-v2.json'))
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture(scope='module')
def executed(tmp_path_factory, development):
    directory = tmp_path_factory.mktemp('horizon_contrast')
    config_path = write_inputs(directory, development)
    read = pd.read_parquet
    columns = []

    def spy(path, *args, **kwargs):
        columns.append((Path(path).parent.name, kwargs.get('columns')))
        return read(path, *args, **kwargs)

    runner.pd.read_parquet = spy
    try:
        result, table = runner.run(config_path, directory/'output')
    finally:
        runner.pd.read_parquet = read
    return directory, config_path, result, table, columns


def test_run_never_reads_the_stored_72_hour_labels(executed):
    *_, columns = executed
    horizon = [c for parent, c in columns if parent == 'horizon']
    assert horizon and all(c == ['harp', 'forecast_time', 'm72'] for c in horizon)


def test_run_on_synthetic_inputs_freezes_phase_one_before_labels(executed):
    directory, config_path, result, table, _ = executed
    output = directory/'output'
    phase1 = json.loads((output/'phase1.json').read_text())
    assert set(phase1) == {'thresholds.json', 'stacks.json', 'population.csv', 'm72_reproduction.csv',
                           'probabilities_2022.parquet', 'probabilities_2023.parquet'}
    assert all(sha256(output/name) == value for name, value in phase1.items())
    assert result['phase1_sha256'] == sha256(output/'phase1.json') and result['thresholds_sha256'] == phase1['thresholds.json']
    assert result['config_sha256'] == sha256(config_path) and result['constituent_fits'] == 8 and result['stack_fits'] == 4
    for year in YEARS:
        columns = list(pd.read_parquet(output/f'probabilities_{year}.parquet').columns)
        assert 'target' not in columns and columns[-2:] == runner.CANDIDATES
    thresholds = json.loads((output/'thresholds.json').read_text())
    stored = {year: json.loads((directory/f'control/{year}/thresholds.json').read_text()) for year in YEARS}
    assert all(set(thresholds[str(year)]) == {'control', *runner.CANDIDATES} for year in YEARS)
    assert all(thresholds[str(year)]['control'] == stored[year] for year in YEARS)
    assert result['reserved_test_accessed'] is False and result['model_promoted'] is False and result['threshold_adopted'] is False
    assert result['artifact_hashes'].keys() >= {'results.csv', 'intervals.csv', 'phase1.json', 'predictions_2022.parquet'}


def test_run_reports_every_candidate_and_one_reading(executed):
    _, _, result, table, _ = executed
    names = ['control', *runner.CANDIDATES]
    assert set(zip(table.year, table.candidate, table.tier)) == set(itertools.product(YEARS, names, ['watch', 'alert']))
    alert = table[table.tier.eq('alert')]
    assert alert.missed_positive_runs.notna().all() and alert.within_flaring_ap.notna().all()
    assert {'alert_fp_share_lingering', 'alert_fp_share_early', 'alert_fp_share_between', 'median_alarm_delay_hours',
            'hit_episodes', 'episodes', 'm72_within_flaring_ap', 'm72_average_precision', 'alert_windows_differing_from_control',
            'precision_difference_to_restack_lower', 'precision_at_control_recall'} <= set(table.columns)
    contrast = alert[alert.candidate.eq('horizon_contrast')]
    assert contrast.m72_within_flaring_ap.notna().all() and contrast.beats_restack.notna().all()
    decision = result['decision']
    assert result['reading'] == decision['reading'] and decision['reading'] in runner.READINGS
    assert set(result['acceptance']) == {*names, 'descriptive'}
    assert 'goal_met' not in result['acceptance']['control']
    assert {'beats_restack_all_years', 'beats_restack_cycle25'} <= set(result['acceptance']['horizon_contrast'])
    descriptive = result['acceptance']['descriptive']
    assert set(descriptive['m72_stack_coefficient']) == {str(y) for y in YEARS}
    assert all(v <= 1e-9 for v in descriptive['m72_reproduction_max_abs_difference'].values())
    assert [row['year'] for row in result['population']] == YEARS


def test_run_refuses_an_existing_output_and_changed_inputs(executed, tmp_path):
    directory, config_path, *_ = executed
    before = {p.name: sha256(p) for p in (directory/'output').iterdir()}
    with pytest.raises(FileExistsError):
        runner.run(config_path, directory/'output')
    assert before == {p.name: sha256(p) for p in (directory/'output').iterdir()}
    config = json.loads(config_path.read_text())

    def refused(change, name):
        changed = copy.deepcopy(config)
        change(changed)
        path = tmp_path/f'{name}.json'
        path.write_text(json.dumps(changed))
        with pytest.raises(ValueError):
            runner.run(path, tmp_path/f'{name}_output')

    refused(lambda c: c['evidence'].update(control_report_sha256='0'*64), 'control_hash')
    refused(lambda c: c['evidence'].update(m72_reference_report_sha256='0'*64), 'm72_hash')
    refused(lambda c: c['evidence'].update(table_report_sha256='0'*64), 'table_hash')
    refused(lambda c: c['evidence'].update(base_protocol_sha256='0'*64), 'recipes_hash')
    refused(lambda c: c['evidence'].update(pipeline_protocol_sha256='0'*64), 'pipeline_hash')
    refused(lambda c: c.update(alert_fallback_years=[] if c['alert_fallback_years'] else [2023]), 'fallback')
    refused(lambda c: c['years'].append(2024), 'reserved')
    assert not (tmp_path/'control_hash_output').exists() and not (tmp_path/'reserved_output').exists()


def test_run_refuses_changed_stored_files_and_labels(tmp_path, development):
    config_path = write_inputs(tmp_path, development)
    stored = tmp_path/'horizon/predictions_2023.parquet'
    original = stored.read_bytes()
    pd.read_parquet(stored).assign(m72=0.5).to_parquet(stored, index=False)
    with pytest.raises(ValueError, match='Stored m72 file changed'):
        runner.run(config_path, tmp_path/'changed_m72')
    stored.write_bytes(original)
    thresholds = tmp_path/'control/2023/thresholds.json'
    original = thresholds.read_text()
    thresholds.write_text(original+' ')
    with pytest.raises(ValueError, match='Stored control file changed'):
        runner.run(config_path, tmp_path/'changed_thresholds')
    thresholds.write_text(original)
    # A control whose stored labels differ from the table is refused, even with consistent hashes.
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
        runner.run(config_path, tmp_path/'changed_labels')
