"""Synthetic tests of config/refit-vote-v1.json and its runner; no project data or evidence is read."""
import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.audit_refit_vote as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.refit_vote import align_members, count_distribution, strict_majority, vote_count
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/refit-vote-v1.json'
YEARS = [2022, 2023]
HOUR = pd.Timedelta(hours=1)
KEY = ['harp', 'forecast_time']


def synthetic_development(seed=43):
    """Eight HARPs a year from 2020 to 2023, 120 hourly windows each; every second HARP has one positive day."""
    rng = np.random.default_rng(seed)
    parts, harp = [], 0
    for year in range(2020, 2024):
        for k in range(8):
            harp += 1
            start = pd.Timestamp(f'{year}-02-01', tz='UTC')+pd.Timedelta(days=30*k)
            frame = pd.DataFrame({'harp': harp, 'forecast_time': [start+h*HOUR for h in range(120)]})
            frame['target'] = [int(k % 2 == 0 and 50 <= h < 74) for h in range(120)]
            parts.append(frame)
    table = pd.concat(parts, ignore_index=True)
    table['observation_start'] = table.forecast_time-12*HOUR
    table['prediction_end'] = table.forecast_time+24*HOUR
    table['label_status'] = np.where(table.target.eq(1), 'positive', 'negative')
    table['missing_fraction'] = 0.0
    year = table.forecast_time.dt.year
    table['role'] = np.where(year <= 2021, 'train', np.where(year == 2022, 'calibration', 'validation'))
    values = rng.normal(size=(len(table), len(FEATURE_COLUMNS))).astype(np.float32)
    values[:, 0] += 2*table.target.to_numpy()
    return pd.concat([table, pd.DataFrame(values, columns=FEATURE_COLUMNS)], axis=1)


def thresholds_of(year, shift=0.0, fallback=None):
    return {'watch': {'threshold': 0.3+shift}, 'comparison_recall_0.95': {'threshold': 0.1},
            'alert': {'threshold': 0.6+shift, 'calibration_recall': 0.5, 'calibration_precision': 0.5,
                      'fallback': year == 2022 if fallback is None else fallback}}


def member_shift(member):
    return 0.0 if member == 'control' else (runner.MEMBERS.index(member)-6)/100


def write_inputs(directory, development):
    """A materialized table, a stored control, five stored sources and a protocol copy that point at synthetic files only."""
    rng = np.random.default_rng(7)
    table_dir, control_dir = directory/'table', directory/'control'
    (table_dir/'shards').mkdir(parents=True)
    shard = table_dir/'shards/part-0.parquet'
    development[[*METADATA, *FEATURE_COLUMNS]].to_parquet(shard, index=False)
    roles = development.groupby('role').target
    (table_dir/'report.json').write_text(json.dumps({
        'shards': [{'file': shard.name, 'bytes': shard.stat().st_size, 'sha256': sha256(shard)}],
        'rows': {k: int(v) for k, v in roles.size().items()}, 'positives': {k: int(v) for k, v in roles.sum().items()}}))
    meta = development[runner.META]
    folds, hashes, evaluation = [], {}, {}
    for year in YEARS:
        split, audit = annual_fold(meta, year)
        (control_dir/str(year)).mkdir(parents=True)
        part = split['evaluation']
        score = development.loc[part.index, FEATURE_COLUMNS[0]].to_numpy(dtype=float)
        evaluation[year] = (part[KEY].reset_index(drop=True), score)
        part[[*KEY, 'target']].assign(ensemble=1/(1+np.exp(-score))).to_parquet(control_dir/str(year)/'predictions.parquet', index=False)
        (control_dir/str(year)/'thresholds.json').write_text(json.dumps(thresholds_of(year)))
        folds.append({'year': year, 'audit': audit, 'status': 'complete'})
        hashes.update({f'{year}/{name}': sha256(control_dir/str(year)/name) for name in ['predictions.parquet', 'thresholds.json']})
    (control_dir/'report.json').write_text(json.dumps({'folds': folds, 'artifact_hashes': hashes}))
    config = json.loads(CONFIG.read_text())
    sources = {}
    for key in config['evidence']['sources']:
        members = [m for m, s in runner.SOURCE_OF.items() if s == key]
        source_dir = directory/key
        source_dir.mkdir()
        stored = {}
        for year in YEARS:
            keys, score = evaluation[year]
            frame = keys.copy()
            for member in members:
                frame[member] = 1/(1+np.exp(-(score+rng.normal(scale=0.5, size=len(score)))))
            # Every source also stores a label column beside its probabilities; the runner must never read it.
            frame.sample(frac=1, random_state=year).assign(target=-1).to_parquet(source_dir/f'probabilities_{year}.parquet', index=False)
            stored[str(year)] = {'control': thresholds_of(year), **{m: thresholds_of(year, member_shift(m)) for m in members}}
        (source_dir/'thresholds.json').write_text(json.dumps(stored))
        manifest = {p.name: sha256(p) for p in sorted(source_dir.iterdir())}
        (source_dir/'phase1.json').write_text(json.dumps(manifest))
        (source_dir/'report.json').write_text(json.dumps({'phase1_sha256': sha256(source_dir/'phase1.json'),
                                                          'thresholds_sha256': manifest['thresholds.json']}))
        sources[key] = dict(config['evidence']['sources'][key], artifact=str(source_dir), report_sha256=sha256(source_dir/'report.json'),
                            phase1_sha256=sha256(source_dir/'phase1.json'), thresholds_sha256=manifest['thresholds.json'])
    config.update(years=YEARS, population={str(y): {'evaluation_rows': len(evaluation[y][0])} for y in YEARS},
                  frozen_thresholds={str(y): {m: runner.stored_threshold(thresholds_of(y, member_shift(m))) for m in runner.MEMBERS}
                                     for y in YEARS})
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
                              control_report_sha256=sha256(control_dir/'report.json'), sources=sources)
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture(scope='module')
def development():
    return synthetic_development()


@pytest.fixture(scope='module')
def executed(tmp_path_factory, development):
    directory = tmp_path_factory.mktemp('refit_vote')
    config_path = write_inputs(directory, development)
    result, table = runner.run(config_path, directory/'output')
    return directory, config_path, result, table


def test_strict_majority_is_fixed_by_the_member_count():
    assert strict_majority(list('abcde')) == 3 and strict_majority([str(i) for i in range(13)]) == 7
    for members in [list('ab'), list('abcd'), list('abcda')]:
        with pytest.raises(ValueError):
            strict_majority(members)


def test_vote_counts_each_member_at_its_own_threshold_with_the_boundary_included():
    frame = pd.DataFrame({'a': [0.5, 0.49, 0.9], 'b': [0.2, 0.2, 0.19], 'c': [0.7, 0.7, 0.7]})
    chosen = {'a': {'alert': {'threshold': 0.5}}, 'b': {'alert': {'threshold': 0.2}}, 'c': {'alert': {'threshold': 0.8}}}
    assert vote_count(frame, ['a', 'b', 'c'], chosen, 'alert').tolist() == [2, 1, 1]
    assert count_distribution([0, 2, 2, 3], [True, True, False, True], 3).tolist() == [1, 0, 1, 1]


def test_members_must_share_identical_keys_and_carry_no_label():
    times = pd.date_range('2022-01-01', periods=4, freq='h', tz='UTC')
    control = pd.DataFrame({'harp': 1, 'forecast_time': times, 'control': [0.1, 0.2, 0.3, 0.4]})
    member = control.rename(columns={'control': 'm'}).sample(frac=1, random_state=1)
    out = align_members(control, {'m': member})
    assert out.m.tolist() == [0.1, 0.2, 0.3, 0.4] and list(out.columns) == [*KEY, 'control', 'm']
    with pytest.raises(ValueError, match='keys differ'):
        align_members(control, {'m': member.iloc[1:]})
    with pytest.raises(ValueError, match='keys differ'):
        align_members(control, {'m': member.assign(harp=2)})
    with pytest.raises(ValueError, match='only the keys'):
        align_members(control, {'m': member.assign(target=1)})
    with pytest.raises(ValueError, match='invalid probability'):
        align_members(control, {'m': member.assign(m=[0.1, np.nan, 0.2, 0.3])})
    with pytest.raises(ValueError, match='Duplicate'):
        align_members(control, {'m': pd.concat([member, member.head(1)])})


def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    config = json.loads(CONFIG.read_text())
    runner.check_protocol(config)
    assert config['reserved_test_accessed'] is False and config['status'].startswith('frozen_before_any')
    assert config['years'] == [2014, 2015, 2016, 2017, 2022, 2023] and config['alert_fallback_years'] == [2022]
    votes = {v['id']: v for v in config['votes']}
    assert votes['vote_summaries']['members'] == runner.SUMMARIES and votes['vote_summaries']['majority'] == 3
    assert votes['vote_all']['members'] == runner.MEMBERS and len(runner.MEMBERS) == 13 and votes['vote_all']['majority'] == 7
    assert config['budget']['fits'] == 0 and config['budget']['new_thresholds'] == 0
    assert set(config['evidence']['sources']) == set(runner.SOURCE_OF.values())-{'control'}
    assert sorted(m for s in config['evidence']['sources'].values() for m in s['members']) == sorted(runner.MEMBERS[1:])
    noaa = {m['id'] for m in config['members'] if m['uses_noaa_ars_association']}
    assert noaa == {'srs_flag', 'disk_position', 'both', 'srs_static', 'srs_evolution'} and not noaa & set(runner.SUMMARIES)
    for year in config['years']:
        frozen = config['frozen_thresholds'][str(year)]
        assert all(0 < frozen[m]['watch'] < frozen[m]['alert'] < 1 for m in runner.MEMBERS)
        assert frozen['control']['alert_fallback'] == (year == 2022)
    source = json.loads((ROOT/config['evidence']['acceptance_source']).read_text())
    assert config['acceptance']['per_year_primary'] == source['acceptance']['per_year_primary']
    assert config['acceptance_rule'] == {'description': config['acceptance_rule']['description'],
                                         'metric_path': 'decision.vote_summaries_goal_met', 'op': '>=', 'value': 1}
    assert list(config['reading'])[:3] == runner.READINGS
    assert 'adaptive' in config['adaptive_evidence'] and 'never an independent test' in config['adaptive_evidence']
    text = CONFIG.read_text()
    assert chr(0x2013) not in text and chr(0x2014) not in text


@pytest.mark.parametrize('change', [
    lambda c: c['members'].pop(),
    lambda c: c['members'].reverse(),
    lambda c: c['votes'][0].update(majority=4),
    lambda c: c['votes'][1]['members'].remove('life_phase'),
    lambda c: c['budget'].update(fits=12),
    lambda c: c['budget'].update(new_thresholds=1),
    lambda c: c['years'].append(2024),
    lambda c: c.update(reserved_test_accessed=True),
    lambda c: c.update(status='design_proposed'),
    lambda c: c['frozen_thresholds']['2014'].pop('both'),
])
def test_runner_refuses_a_changed_protocol(change):
    config = json.loads(CONFIG.read_text())
    change(config)
    with pytest.raises(ValueError):
        runner.check_protocol(config)


def test_every_result_falls_into_exactly_one_reading():
    seen = set()
    for flags in itertools.product([False, True], repeat=6):
        summary = {}
        for name, (all_year, cycle, lower) in zip(['vote_summaries', 'vote_all'], [flags[:3], flags[3:]]):
            summary[name] = dict(all_year_primary=all_year, cycle25_primary=cycle, cycle25_bootstrap_lower_above_zero=lower)
        decision = runner.read(summary)
        met = [runner.meets_goal(summary[v]) for v in ['vote_summaries', 'vote_all']]
        expected = runner.READINGS[0] if met[0] else runner.READINGS[1] if met[1] else runner.READINGS[2]
        assert decision['reading'] == expected and decision['vote_summaries_goal_met'] == int(met[0])
        assert decision['outcome_label'] in {'result:goal-met', 'result:partial', 'result:no-gain'}
        seen.add(decision['reading'])
    assert seen == set(runner.READINGS)


def test_run_on_synthetic_inputs_freezes_phase_one_before_labels(executed):
    directory, config_path, result, _ = executed
    output = directory/'output'
    phase1 = json.loads((output/'phase1.json').read_text())
    assert set(phase1) == {'members.json', 'member_alerts.csv', 'votes_2022.parquet', 'votes_2023.parquet'}
    assert all(sha256(output/name) == value for name, value in phase1.items())
    assert result['phase1_sha256'] == sha256(output/'phase1.json') and result['config_sha256'] == sha256(config_path)
    for year in YEARS:
        votes = pd.read_parquet(output/f'votes_{year}.parquet')
        assert 'target' not in votes and 'label_status' not in votes
        assert list(votes.columns[:2+len(runner.MEMBERS)]) == [*KEY, *runner.MEMBERS]
        counts = votes[[f'alert_votes_{v}' for v in runner.VOTES]]
        assert counts.ge(0).all().all() and counts['alert_votes_vote_summaries'].le(5).all() and counts['alert_votes_vote_all'].le(13).all()
    members = json.loads((output/'members.json').read_text())
    assert members['votes']['vote_all']['majority'] == 7 and members['votes']['vote_summaries']['majority'] == 3
    assert result['fits'] == 0 and result['new_thresholds'] == 0 and result['adaptive_evidence'] is True
    assert result['reserved_test_accessed'] is False and result['model_promoted'] is False and result['threshold_adopted'] is False


def test_run_reports_every_vote_and_one_reading(executed):
    directory, _, result, table = executed
    names = ['control', *runner.VOTES]
    assert set(zip(table.year, table.candidate, table.tier)) == set(itertools.product(YEARS, names, ['watch', 'alert']))
    alert = table[table.tier.eq('alert')].set_index(['year', 'candidate'])
    assert bool(alert.loc[(2022, 'control'), 'fallback']) and not bool(alert.loc[(2023, 'control'), 'fallback'])
    assert alert.loc[(2022, 'vote_all'), 'fallback_members'] == 13 and alert.loc[(2023, 'vote_all'), 'fallback_members'] == 0
    assert alert.loc[(2022, 'vote_all'), 'threshold'] == 7 and alert.loc[(2023, 'vote_summaries'), 'threshold'] == 3
    assert alert.missed_positive_runs.notna().all()
    votes = alert.drop(index='control', level='candidate')
    assert (votes.control_alert_windows_dropped+votes.alert_windows_added_to_control == votes.alert_windows_differing_from_control).all()
    # The judged counts follow from the stored vote counts and the frozen majorities alone.
    for year in YEARS:
        frame = pd.read_parquet(directory/'output'/f'votes_{year}.parquet')
        assert alert.loc[(year, 'vote_all'), 'alarm_windows'] == int(frame.alert_votes_vote_all.ge(7).sum())
    distribution = pd.read_csv(directory/'output'/'vote_distribution.csv')
    control_alerts = distribution[distribution.subset.isin(['control_alert_tp', 'control_alert_fp'])].groupby(['year', 'vote']).windows.sum()
    for year in YEARS:
        assert control_alerts[(year, 'vote_all')] == alert.loc[(year, 'control'), 'alarm_windows']
    # The control is a member, so on its own alert windows at least one member alerts.
    on_control = distribution[distribution.subset.ne('control_no_alert_positive') & distribution.alerting_members.eq(0)]
    assert on_control.windows.eq(0).all()
    decision = result['decision']
    assert result['reading'] == decision['reading'] and decision['reading'] in runner.READINGS
    assert decision['vote_summaries_goal_met'] == int(decision['reading'] == 'V1_summaries_vote_helps')
    assert set(result['acceptance']) == {'control', *runner.VOTES}


def test_labels_are_loaded_only_after_phase_one_is_written(tmp_path, development, monkeypatch):
    config_path = write_inputs(tmp_path, development)
    seen = []
    original = runner.load_development

    def watched(*args, **kwargs):
        seen.append((tmp_path/'output'/'phase1.json').exists())
        return original(*args, **kwargs)

    monkeypatch.setattr(runner, 'load_development', watched)
    runner.run(config_path, tmp_path/'output')
    assert seen == [True]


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
        assert not (tmp_path/f'{name}_output').exists()

    refused(lambda c: c['evidence'].update(control_report_sha256='0'*64), 'control_hash')
    refused(lambda c: c['evidence'].update(table_report_sha256='0'*64), 'table_hash')
    refused(lambda c: c['evidence']['sources']['life_phase'].update(report_sha256='0'*64), 'source_hash')
    refused(lambda c: c['evidence']['sources']['near_miss'].update(phase1_sha256='0'*64), 'phase1_hash')
    refused(lambda c: c['evidence']['sources']['orbital_disk'].update(thresholds_sha256='0'*64), 'thresholds_hash')
    refused(lambda c: c['frozen_thresholds']['2023']['srs_flag'].update(alert=0.5), 'frozen_threshold')
    refused(lambda c: c['frozen_thresholds']['2022']['both'].update(alert_fallback=False), 'frozen_fallback')
    refused(lambda c: c.update(alert_fallback_years=[2023]), 'fallback')
    refused(lambda c: c['population']['2023'].update(evaluation_rows=1), 'population')


def rehash_source(tmp_path, config_path, key):
    """Rewrite a source's manifests after a change so that only the content checks can catch it."""
    source_dir = tmp_path/key
    manifest = {p.name: sha256(p) for p in sorted(source_dir.iterdir()) if p.name not in {'phase1.json', 'report.json'}}
    (source_dir/'phase1.json').write_text(json.dumps(manifest))
    (source_dir/'report.json').write_text(json.dumps({'phase1_sha256': sha256(source_dir/'phase1.json'),
                                                      'thresholds_sha256': manifest['thresholds.json']}))
    config = json.loads(config_path.read_text())
    config['evidence']['sources'][key].update(report_sha256=sha256(source_dir/'report.json'),
                                              phase1_sha256=sha256(source_dir/'phase1.json'),
                                              thresholds_sha256=manifest['thresholds.json'])
    config_path.write_text(json.dumps(config))


def test_run_refuses_changed_member_files_and_keys(tmp_path, development):
    config_path = write_inputs(tmp_path, development)
    probabilities = tmp_path/'srs_evolution'/'probabilities_2023.parquet'
    original = probabilities.read_bytes()
    frame = pd.read_parquet(probabilities)
    frame.assign(srs_static=np.where(np.arange(len(frame)) < 5, 0.9, frame.srs_static)).to_parquet(probabilities, index=False)
    with pytest.raises(ValueError, match='Stored probabilities changed'):
        runner.run(config_path, tmp_path/'changed_probabilities')
    # A member that misses one evaluation window is refused even with consistent hashes.
    frame.iloc[1:].to_parquet(probabilities, index=False)
    rehash_source(tmp_path, config_path, 'srs_evolution')
    with pytest.raises(ValueError, match='keys differ'):
        runner.run(config_path, tmp_path/'missing_window')
    probabilities.write_bytes(original)
    rehash_source(tmp_path, config_path, 'srs_evolution')
    # A source whose stored control thresholds differ from the stored control is refused.
    thresholds = tmp_path/'life_phase'/'thresholds.json'
    stored = json.loads(thresholds.read_text())
    stored['2023']['control']['alert']['threshold'] = 0.61
    thresholds.write_text(json.dumps(stored))
    rehash_source(tmp_path, config_path, 'life_phase')
    with pytest.raises(ValueError, match='Control thresholds of life_phase differ'):
        runner.run(config_path, tmp_path/'changed_control_thresholds')
    assert not any((tmp_path/name).exists() for name in ['changed_probabilities', 'changed_control_thresholds'])


def test_run_refuses_control_labels_that_differ_from_the_table(tmp_path, development):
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
        runner.run(config_path, tmp_path/'changed_labels')


def test_runner_never_opens_models_or_fits():
    source = (ROOT/'scripts/audit_refit_vote.py').read_text()+(ROOT/'helio24/refit_vote.py').read_text()
    for forbidden in ['joblib', 'sklearn', 'xgboost', '.fit(', 'select_thresholds', 'predictions_{year}']:
        assert forbidden not in source
