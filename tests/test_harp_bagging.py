"""Synthetic tests of config/harp-bagging-v1.json and its runner; no project data or evidence is read."""
import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.run_harp_bagging as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.harp_bootstrap import counts_sha256, harp_draw_counts, resample_rows
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold
from scripts.rebuild_walk_forward_v2 import select_thresholds

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/harp-bagging-v1.json'
YEARS = [2022, 2023]
FITS = len(YEARS)*(1+len(runner.SEEDS))*runner.CONSTITUENTS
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
    table = pd.concat([table.drop(columns='flaring'), pd.DataFrame(values, columns=FEATURE_COLUMNS)], axis=1)
    year = table.forecast_time.dt.year
    table['role'] = np.where(year <= 2021, 'train', np.where(year == 2022, 'calibration', 'validation'))
    return table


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
        calls.append(dict(x={role: values.copy() for role, values in x.items()}, y_train=y_train.copy(), y_cal=y_cal.copy(),
                          weight=weight.copy()))
        scale = 1+len(y_train)/(1+y_train.sum())/100
        return 1/(1+np.exp(-scale*x['calibration'][:, 0])), 1/(1+np.exp(-scale*x['evaluation'][:, 0])), 2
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


def phase(inputs, meta=None, config=None, fit=None):
    base_config, pipeline, base_meta, features, folds, thresholds = inputs
    return runner.fit_phase(config or base_config, {}, pipeline, base_meta if meta is None else meta, features, folds, thresholds,
                            fit=fit or stub_fit([]))


def single(config):
    return dict(config, years=[2023], budget={'constituent_fits': FITS//2})


def test_harp_draws_are_fixed_by_seed_and_the_set_of_harps_only():
    harps = np.array([7, 3, 3, 11, 5, 7, 7, 2, 13, 17])
    unique, counts = harp_draw_counts(harps, 1)
    assert list(unique) == [2, 3, 5, 7, 11, 13, 17] and counts.sum() == len(unique) and (counts >= 0).all()
    expected = np.bincount(np.random.default_rng(1).integers(0, 7, size=7), minlength=7)
    assert np.array_equal(counts, expected)
    # Order and repetition of the windows do not matter: only the set of HARP numbers enters the draw.
    again = harp_draw_counts(np.array([17, 13, 2, 7, 5, 11, 3]), 1)
    assert np.array_equal(again[0], unique) and np.array_equal(again[1], counts)
    assert counts_sha256(*again) == counts_sha256(unique, counts)
    others = [harp_draw_counts(np.arange(200), seed)[1] for seed in [1, 2, 3]]
    assert not np.array_equal(others[0], others[1]) and not np.array_equal(others[1], others[2])
    for seed in [-1, 1.5, True, None]:
        with pytest.raises(ValueError):
            harp_draw_counts(harps, seed)
    with pytest.raises(ValueError):
        harp_draw_counts(np.array([]), 1)


def test_resample_keeps_whole_harps_and_never_draws_single_windows():
    train = pd.concat([harp_windows(h, '2015-03-01', range(10+h), range(3, 6) if h % 2 else ()) for h in range(1, 21)],
                      ignore_index=True).assign(role='train')
    for seed in runner.SEEDS:
        rows, unique, counts = resample_rows(train, seed)
        assert np.all(np.diff(rows) >= 0)
        drawn = train.iloc[rows]
        for harp, count in zip(unique, counts):
            windows = train.harp.eq(harp).sum()
            # A drawn HARP keeps every window, count times; an undrawn HARP keeps none.
            assert drawn.harp.eq(harp).sum() == count*windows
            assert drawn[drawn.harp.eq(harp)].groupby('forecast_time').size().eq(count).all() or count == 0
        assert len(rows) == int((counts[np.searchsorted(unique, train.harp)]).sum())
        assert (counts == 0).any() and (counts > 1).any()
    # Labels, times and features never change the draw.
    flipped = train.assign(target=1-train.target, forecast_time=train.forecast_time+pd.Timedelta(days=40))
    assert np.array_equal(resample_rows(flipped, 2)[0], resample_rows(train, 2)[0])
    with pytest.raises(ValueError):
        resample_rows(pd.concat([train, train.tail(3).assign(role='calibration', harp=99)]), 1)
    with pytest.raises(ValueError):
        resample_rows(pd.concat([train, train.head(1)]), 1)


def test_blind_hides_every_label_from_the_evaluation_year_on(development):
    meta = development[runner.META]
    hidden = runner.blind(meta, 2022)
    late = meta.forecast_time.ge(pd.Timestamp('2022-01-01', tz='UTC'))
    assert meta.target[late].sum() > 0 and hidden.target[late].sum() == 0 and set(hidden.label_status[late]) == {'hidden'}


def test_phase_one_is_identical_whatever_the_evaluation_labels_are(phase_inputs):
    config, _, meta, _, _, _ = phase_inputs
    flipped = meta.assign(target=meta.target.where(meta.forecast_time.dt.year < 2023, 1-meta.target))
    first, second = phase(phase_inputs, config=single(config)), phase(phase_inputs, meta=flipped, config=single(config))
    assert json.dumps(first[0], sort_keys=True) == json.dumps(second[0], sort_keys=True)
    assert first[1][2023].equals(second[1][2023]) and first[2] == second[2] and first[3].equals(second[3])
    assert list(first[1][2023].columns) == ['harp', 'forecast_time', *runner.ARMS]


def test_phase_one_resamples_only_training_harps_and_bags_by_the_mean(phase_inputs):
    config, pipeline, meta, features, _, _ = phase_inputs
    calls = []
    thresholds, probabilities, resamples, draws, fits = phase(phase_inputs, config=single(config), fit=stub_fit(calls))
    split, _ = annual_fold(runner.blind(meta, 2023), 2023)
    train = split['train']
    assert fits == FITS//2 and len(calls) == 1+len(runner.SEEDS)
    refit, members = calls[0], calls[1:]
    assert np.array_equal(refit['x']['train'], features[train.index.to_numpy()]) and (refit['weight'] == 1).all()
    for call, seed, record in zip(members, runner.SEEDS, resamples):
        rows, unique, counts = resample_rows(train, seed)
        # Only the training role is resampled; calibration and evaluation keep their populations and labels.
        assert np.array_equal(call['x']['train'], features[train.index.to_numpy()][rows])
        assert np.array_equal(call['y_train'], train.target.to_numpy()[rows]) and (call['weight'] == 1).all()
        assert all(np.array_equal(call['x'][role], refit['x'][role]) for role in ['calibration', 'evaluation'])
        assert np.array_equal(call['y_cal'], refit['y_cal'])
        assert all(values.shape[1] == len(FEATURE_COLUMNS) for values in call['x'].values())
        assert record['seed'] == seed and record['bootstrap_rows'] == len(rows) and record['draw_counts_sha256'] == counts_sha256(unique, counts)
        assert record['drawn_distinct_harps']+record['out_of_bag_harps'] == record['train_harps'] == train.harp.nunique()
        part = draws[draws.member.eq(f'bag3_member_{seed}')]
        assert np.array_equal(part.harp, unique) and np.array_equal(part.draw_count, counts)
    frame = probabilities[2023]
    assert np.allclose(frame.bag3, frame[runner.MEMBERS].mean(axis=1))
    y_cal = refit['y_cal']
    p_cal = [stub_fit([])({}, c['x'], c['y_train'], c['y_cal'], c['weight'])[0] for c in members]
    assert thresholds['2023']['bag3'] == select_thresholds(pipeline, y_cal, np.mean(p_cal, axis=0))
    assert set(thresholds['2023']) == {'control', *runner.ARMS}


def test_resamples_do_not_depend_on_any_label(phase_inputs):
    config, _, meta, _, _, _ = phase_inputs
    # Flipping every training and calibration label changes no draw.
    flipped = meta.assign(target=1-meta.target)
    folds = {2023: annual_fold(flipped, 2023)[1]}
    flipped_config = single(dict(config, population={'2023': population(flipped, [2023])['2023']}))
    base_config, pipeline, _, features, _, thresholds = phase_inputs
    first = phase(phase_inputs, config=single(config))
    second = runner.fit_phase(flipped_config, {}, pipeline, flipped, features, folds, thresholds, fit=stub_fit([]))
    assert first[3].equals(second[3])
    assert [r['draw_counts_sha256'] for r in first[2]] == [r['draw_counts_sha256'] for r in second[2]]


def test_phase_one_stops_on_budget_population_fold_or_class_changes(phase_inputs, monkeypatch):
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
        runner.fit_phase(config, {}, pipeline, meta, features, other, thresholds, fit=stub_fit([]))
    reserved = meta.assign(prediction_end=meta.prediction_end+pd.Timedelta(days=800))
    with pytest.raises(ValueError):
        phase(phase_inputs, meta=reserved)

    def negatives_only(train, seed):
        rows, unique, counts = resample_rows(train, seed)
        return rows[train.target.to_numpy()[rows] == 0], unique, counts
    monkeypatch.setattr(runner, 'resample_rows', negatives_only)
    calls = []
    with pytest.raises(ValueError, match='lacks a training class'):
        phase(phase_inputs, fit=stub_fit(calls))
    assert len(calls) == 1


def test_every_result_falls_into_exactly_one_reading():
    keys = ['all_year_primary', 'cycle25_primary', 'cycle25_bootstrap_lower_above_zero']
    seen = set()
    for values in itertools.product([False, True], repeat=8):
        bag = dict(zip(keys, values[:3]), beats_refit_all_years=values[3], beats_refit_cycle25=values[4])
        refit = dict(zip(keys, values[5:]))
        if (bag['all_year_primary'] and not bag['cycle25_primary']) or (refit['all_year_primary'] and not refit['cycle25_primary']) \
                or (bag['beats_refit_all_years'] and not bag['beats_refit_cycle25']):
            continue
        decision = runner.read({'bag3': bag, 'refit_unchanged': refit})
        specific = (bag['all_year_primary'] and bag['beats_refit_all_years']) or (
            bag['cycle25_primary'] and bag['cycle25_bootstrap_lower_above_zero'] and bag['beats_refit_cycle25'])
        goal = {'refit_unchanged': runner.meets_goal(refit), 'bag3': runner.meets_goal(bag)}
        expected = 'B1_bagging_helps' if specific else 'B2_refit_only' if any(goal.values()) else 'B3_no_gain'
        assert decision['reading'] == expected and decision['reading'] in runner.READINGS
        assert decision['bag3_goal_met_and_beats_refit'] == int(decision['reading'] == 'B1_bagging_helps')
        assert decision['candidates_meeting_goal_against_control'] == [c for c in runner.CANDIDATES if goal[c]]
        seen.add(decision['reading'])
    assert seen == set(runner.READINGS)
    passing = dict(zip(keys, [False, True, True]))
    failing = dict(zip(keys, [False, True, False]))
    beats, loses = dict(beats_refit_all_years=False, beats_refit_cycle25=True), dict(beats_refit_all_years=False, beats_refit_cycle25=False)
    assert runner.read({'bag3': {**passing, **beats}, 'refit_unchanged': passing})['outcome_label'] == 'result:goal-met'
    assert runner.read({'bag3': {**passing, **loses}, 'refit_unchanged': failing})['outcome_label'] == 'result:partial'
    assert runner.read({'bag3': {**failing, **beats}, 'refit_unchanged': passing})['outcome_label'] == 'result:partial'
    assert runner.read({'bag3': {**failing, **beats}, 'refit_unchanged': failing})['outcome_label'] == 'result:no-gain'


def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    text = CONFIG.read_text()
    config = json.loads(text)
    v2 = json.loads((ROOT/'config/activity-history-v2.json').read_text())
    goes = json.loads((ROOT/'config/goes-scale-harmonization-v1.json').read_text())
    runner.check_protocol(config)
    assert config['id'] == 'harp-bagging-v1' and config['status'] == 'frozen_before_any_candidate_result'
    assert config['reserved_test_accessed'] is False and not {chr(0x2013), chr(0x2014)} & set(text)
    assert config['years'] == v2['years'] == [2014, 2015, 2016, 2017, 2022, 2023] and config['alert_fallback_years'] == [2022]
    assert [c['id'] for c in config['candidates']] == runner.CANDIDATES and config['control']['id'] == 'control'
    assert config['bagging']['seeds'] == [1, 2, 3] and config['bagging']['members'] == 3 and config['bagging']['unit'] == 'harp'
    budget = config['budget']
    assert budget['constituent_fits'] == 48 <= runner.MAX_CONSTITUENT_FITS and budget['hyperparameter_search'] == 0 and budget['downloads'] == 0
    evidence = config['evidence']
    assert evidence['table'] == 'artifacts/relabelled_development_20261111_r1' and evidence['control'] == 'artifacts/walk_forward_v2_20261112_r1'
    assert evidence['table_report_sha256'] == v2['evidence']['table_report_sha256']
    assert evidence['control_report_sha256'] == v2['evidence']['control_report_sha256']
    for key in ['pipeline_protocol', 'base_protocol', 'operating_point', 'acceptance_source']:
        assert sha256(ROOT/evidence[key]) == evidence[f'{key}_sha256']
    assert config['acceptance']['per_year_primary'] == v2['acceptance']['per_year_primary']
    assert set(config['reading']) == {*runner.READINGS, 'exclusive'}
    assert config['acceptance_rule'] == {**config['acceptance_rule'], 'metric_path': 'decision.bag3_goal_met_and_beats_refit',
                                         'op': '>=', 'value': 1}
    assert set(config['population'])-{'source'} == {str(year) for year in config['years']}
    for year in config['years']:
        counts = config['population'][str(year)]
        assert counts['train_rows'] == counts['train_positives']+counts['train_negatives']
        assert 0 < counts['flaring_train_harps'] < counts['train_harps'] < counts['train_rows']
        # The same folds as the GOES scale protocol on the same table.
        assert all(counts[k] == goes['population'][str(year)][k] for k in
                   ['train_rows', 'train_positives', 'train_negatives', 'calibration_rows', 'calibration_positives', 'evaluation_rows'])
    assert not any(str(year) in config['population'] for year in [2024, 2025])


@pytest.mark.parametrize('change', [
    lambda c: c['candidates'].append({'id': 'bag5'}),
    lambda c: c['candidates'].reverse(),
    lambda c: c['bagging'].update(members=5),
    lambda c: c['bagging'].update(seeds=[1, 2, 4]),
    lambda c: c['bagging'].update(unit='window'),
    lambda c: c['bagging'].update(aggregation='median'),
    lambda c: c['years'].append(2024),
    lambda c: c['years'].remove(2022),
    lambda c: c['budget'].update(constituent_fits=56),
    lambda c: c.update(years=[2013, 2014, 2015, 2016, 2017, 2022, 2023], budget={'constituent_fits': 56}),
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
    """A materialized table, a stored control and a protocol copy that point at synthetic files only."""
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
    base = json.loads((ROOT/'config/walk-forward-v1.json').read_text())
    base['candidates']['xgboost']['n_estimators'] = 8
    (directory/'base.json').write_text(json.dumps(base))
    config = json.loads(CONFIG.read_text())
    config.update(years=YEARS, population=population(meta, YEARS))
    config['budget']['constituent_fits'] = FITS
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
                              control_report_sha256=sha256(control_dir/'report.json'), base_protocol=str(directory/'base.json'),
                              base_protocol_sha256=sha256(directory/'base.json'),
                              pipeline_protocol=str(ROOT/'config/walk-forward-v2.json'))
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture(scope='module')
def executed(tmp_path_factory, development):
    directory = tmp_path_factory.mktemp('harp_bagging')
    config_path = write_inputs(directory, development)
    result, table = runner.run(config_path, directory/'output')
    return directory, config_path, result, table


def test_run_on_synthetic_inputs_freezes_phase_one_before_labels(executed):
    directory, config_path, result, _ = executed
    output = directory/'output'
    phase1 = json.loads((output/'phase1.json').read_text())
    assert set(phase1) == {'thresholds.json', 'resamples.csv', 'draws.parquet', 'probabilities_2022.parquet', 'probabilities_2023.parquet'}
    assert all(sha256(output/name) == value for name, value in phase1.items())
    assert result['phase1_sha256'] == sha256(output/'phase1.json') and result['thresholds_sha256'] == phase1['thresholds.json']
    assert result['config_sha256'] == sha256(config_path) and result['constituent_fits'] == FITS
    for year in YEARS:
        frame = pd.read_parquet(output/f'probabilities_{year}.parquet')
        assert list(frame.columns) == ['harp', 'forecast_time', *runner.ARMS]
        assert np.allclose(frame.bag3, frame[runner.MEMBERS].mean(axis=1))
    thresholds = json.loads((output/'thresholds.json').read_text())
    assert all(set(thresholds[str(year)]) == {'control', *runner.ARMS} for year in YEARS)
    assert all(thresholds[str(year)]['control'] == stored_thresholds(year) for year in YEARS)
    assert result['reserved_test_accessed'] is False and result['model_promoted'] is False and result['threshold_adopted'] is False
    assert result['alert_fallback_years_control'] == [2022]
    assert result['artifact_hashes'].keys() >= {'results.csv', 'intervals.csv', 'noise_band.csv', 'phase1.json', 'predictions_2022.parquet'}


def test_run_reports_every_arm_the_noise_band_and_one_reading(executed):
    _, _, result, table = executed
    assert set(zip(table.year, table.candidate, table.tier)) == set(itertools.product(YEARS, ['control', *runner.ARMS], ['watch', 'alert']))
    alert = table[table.tier.eq('alert')].set_index(['year', 'candidate'])
    assert bool(alert.loc[(2022, 'control'), 'fallback']) and not bool(alert.loc[(2023, 'control'), 'fallback'])
    assert alert.loc[(2022, 'control'), 'threshold'] == 0.6
    assert alert.missed_positive_runs.notna().all() and alert.alert_fp_share_within_72h_of_positive.dropna().between(0, 1).all()
    shares = alert[[f'alert_fp_share_{name}' for name in ['early', 'lingering', 'between', 'flaring_harp_other', 'never_flaring_harp']]]
    assert np.allclose(shares.dropna().sum(axis=1), 1) and 'median_alert_delay_hours' in alert
    decision = result['decision']
    assert result['reading'] == decision['reading'] and decision['reading'] in runner.READINGS
    assert decision['bag3_goal_met_and_beats_refit'] == int(decision['reading'] == 'B1_bagging_helps')
    assert set(result['acceptance']) == {'control', *runner.ARMS}
    assert {'beats_refit_all_years', 'beats_refit_cycle25', 'all_year_primary', 'cycle25_primary'} <= set(result['acceptance']['bag3'])
    assert 'all_year_primary' not in result['acceptance']['bag3_member_1']
    band = pd.DataFrame(result['noise_band'])
    assert list(band.year) == YEARS and band.alert_disagreement_share.between(0, 1).all()
    assert (band.alert_precision_min.astype(float) <= band.alert_precision_max.astype(float)).all()
    assert [(r['year'], r['member']) for r in result['bagging']['per_member']] == list(itertools.product(YEARS, runner.MEMBERS))


def test_run_refuses_an_existing_output_and_changed_inputs(executed, tmp_path):
    directory, config_path, _, _ = executed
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
    refused(lambda c: c['evidence'].update(table_report_sha256='0'*64), 'table_hash')
    refused(lambda c: c['evidence'].update(base_protocol_sha256='0'*64), 'recipes_hash')
    refused(lambda c: c['evidence'].update(pipeline_protocol_sha256='0'*64), 'pipeline_hash')
    refused(lambda c: c.update(alert_fallback_years=[2023]), 'fallback')
    refused(lambda c: c['years'].append(2024), 'reserved')
    refused(lambda c: c['bagging'].update(seeds=[4, 5, 6]), 'seeds')
    assert not any((tmp_path/f'{name}_output').exists() for name in ['control_hash', 'table_hash', 'reserved', 'seeds'])


def test_run_refuses_changed_control_files_and_labels(tmp_path, development):
    config_path = write_inputs(tmp_path, development)
    thresholds = tmp_path/'control/2023/thresholds.json'
    original = thresholds.read_text()
    thresholds.write_text(original.replace('0.6', '0.7'))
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
        runner.run(config_path, tmp_path/'changed_labels', fit=stub_fit([]))
