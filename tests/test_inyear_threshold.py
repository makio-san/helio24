import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.audit_inyear_threshold import (CANDIDATES, FROZEN, LAG, OUTCOME, PRIOR_SHIFT, ROLLING, LabelVault, apply_week,
                                            count_positive_runs, decision, read, run, select_year, shifted, update_times,
                                            week_of, weekly_record)

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/inyear-threshold-v1.json'
STORED = .5


def synthetic_year(year, seed=7, harps=3):
    """Hourly windows of a few HARPs over the whole year; a 6-hour positive run roughly every five days."""
    rng = np.random.default_rng(seed+year)
    start = pd.Timestamp(f'{year}-01-01 00:23:23', tz='UTC')
    hours = pd.date_range(start, pd.Timestamp(f'{year}-12-30 00:23:23', tz='UTC'), freq='h')
    frames = []
    for harp in range(1, harps+1):
        target = np.zeros(len(hours), dtype=int)
        for begin in rng.choice(np.arange(0, len(hours)-6, 24), size=len(hours)//(120*harps), replace=False):
            target[begin:begin+6] = 1
        probability = np.where(target == 1, rng.uniform(.3, .95, len(hours)), rng.uniform(0, .6, len(hours)))
        frames.append(pd.DataFrame({'harp': harp, 'forecast_time': hours, 'target': target, 'ensemble': probability}))
    frame = pd.concat(frames, ignore_index=True)
    frame['prediction_end'] = frame.forecast_time+pd.Timedelta(hours=24)
    frame['missing_fraction'] = 0.0
    frame['alert_alarm'] = frame.ensemble.ge(STORED)
    return frame


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(tmp_path, years=(2022, 2023), fallback=(2022,)):
    control, table = tmp_path/'control', tmp_path/'table'
    (table/'shards').mkdir(parents=True)
    hashes, frames, calibration = {}, {}, {}
    for year in years:
        (control/str(year)).mkdir(parents=True)
        frames[year] = synthetic_year(year)
        frames[year].to_parquet(control/str(year)/'predictions.parquet', index=False)
        thresholds = {'watch': {'threshold': .05}, 'alert': {'threshold': STORED, 'calibration_recall': .2,
                                                              'calibration_precision': .5, 'fallback': year in fallback}}
        (control/str(year)/'thresholds.json').write_text(json.dumps(thresholds))
        calibration[str(year)] = [20000, 400]
        split = {'year': year, 'audit': [{'role': 'calibration', 'rows': 20000, 'positives': 400},
                                         {'role': 'evaluation', 'rows': len(frames[year]), 'positives': int(frames[year].target.sum())}]}
        (control/str(year)/'split.json').write_text(json.dumps(split))
        for name in ['predictions.parquet', 'thresholds.json', 'split.json']:
            hashes[f'{year}/{name}'] = digest(control/str(year)/name)
    (control/'report.json').write_text(json.dumps({'artifact_hashes': hashes}))
    pd.concat(frames.values(), ignore_index=True)[['harp', 'forecast_time', 'target']].to_parquet(table/'shards/a.parquet', index=False)
    shard = table/'shards/a.parquet'
    (table/'report.json').write_text(json.dumps({'shards': [{'file': 'a.parquet', 'bytes': shard.stat().st_size, 'sha256': digest(shard)}]}))
    config = json.loads(CONFIG.read_text())
    config['evidence'].update(control=str(control), control_report_sha256=digest(control/'report.json'),
                              table=str(table), table_report_sha256=digest(table/'report.json'))
    config.update(years=list(years), alert_fallback_years=list(fallback))
    config['population'].update(windows={str(y): len(f) for y, f in frames.items()},
                                positive_windows={str(y): int(f.target.sum()) for y, f in frames.items()}, calibration=calibration)
    path = tmp_path/'config.json'
    path.write_text(json.dumps(config))
    return path, config, control, table, frames


def rewrite(path, config):
    path.write_text(json.dumps(config))
    return path


def test_updates_are_the_mondays_of_the_year_and_days_before_the_first_monday_keep_the_stored_threshold():
    updates = update_times(2022)
    assert updates[0] == pd.Timestamp('2022-01-03', tz='UTC') and all(u.weekday() == 0 and u.hour == 0 for u in updates)
    assert len(updates) == 52 and updates[-1] == pd.Timestamp('2022-12-26', tz='UTC')
    assert len(update_times(2018)) == 53 and update_times(2018)[0] == pd.Timestamp('2018-01-01', tz='UTC')
    times = pd.to_datetime(['2022-01-02 23:59', '2022-01-03 00:00', '2022-01-09 23:59', '2022-01-10 00:00', '2022-12-31 22:00'], utc=True)
    assert week_of(times, updates).tolist() == [-1, 0, 0, 1, 51]
    before = apply_week([.4, .6], None, .5)
    assert list(before) == CANDIDATES and all(list(v) == [False, True] for v in before.values())


def test_positive_runs_count_consecutive_hours_of_one_harp():
    start = pd.Timestamp('2022-05-01 00:23:23', tz='UTC')
    frame = pd.DataFrame({'harp': [1, 1, 1, 1, 2, 2], 'forecast_time': [start+pd.Timedelta(hours=h) for h in [0, 1, 3, 4, 1, 2]],
                          'target': [1, 1, 1, 0, 1, 1]})
    assert count_positive_runs(frame) == 3
    assert count_positive_runs(frame.assign(target=0)) == 0


def test_the_vault_releases_only_matured_labels_in_order_and_after_each_commit(tmp_path):
    frame = synthetic_year(2022)
    frame.to_parquet(tmp_path/'p.parquet', index=False)
    vault = LabelVault(tmp_path/'p.parquet', 2022, 'ensemble', tmp_path/'log.jsonl')
    update = pd.Timestamp('2022-03-07', tz='UTC')
    matured = vault.reveal(update)
    expected = frame[frame.prediction_end.le(update-LAG)]
    assert len(matured) == len(expected) and matured.prediction_end.max() <= update-LAG
    assert set(matured.columns) == {'harp', 'forecast_time', 'prediction_end', 'probability', 'target'}
    with pytest.raises(ValueError, match='not committed'):
        vault.reveal(update+pd.Timedelta(days=7))
    with pytest.raises(ValueError, match='Commit does not match'):
        vault.commit(update+pd.Timedelta(days=7), {})
    vault.commit(update, {'a': 1})
    with pytest.raises(ValueError, match='forward'):
        vault.reveal(update)
    with pytest.raises(ValueError, match='outside the evaluation year'):
        vault.reveal(pd.Timestamp('2023-01-02', tz='UTC'))
    # A weekly log changed on disk stops the next reveal.
    (tmp_path/'log.jsonl').write_text((tmp_path/'log.jsonl').read_text().replace('"a": 1', '"a": 2'))
    with pytest.raises(ValueError, match='changed on disk'):
        vault.reveal(update+pd.Timedelta(days=7))
    with pytest.raises(FileExistsError):
        LabelVault(tmp_path/'p.parquet', 2022, 'ensemble', tmp_path/'log.jsonl')


def test_the_maturity_lag_is_exactly_48_hours():
    update = pd.Timestamp('2022-06-06', tz='UTC')
    start = update-pd.Timedelta(days=30)
    hours = [start+pd.Timedelta(hours=h) for h in range(0, 30*24)]
    frame = pd.DataFrame({'harp': 1, 'forecast_time': hours, 'probability': .1, 'target': 0})
    frame['prediction_end'] = frame.forecast_time+pd.Timedelta(hours=24)
    matured = frame[frame.prediction_end.le(update-LAG)]
    assert matured.prediction_end.max() == update-LAG
    record = weekly_record(matured, update, STORED, .02)
    assert record['latest_prediction_end_used'] == (update-LAG).isoformat() and record['label_cutoff'] == (update-LAG).isoformat()
    with pytest.raises(ValueError, match='Immature'):
        weekly_record(frame[frame.prediction_end.le(update-LAG+pd.Timedelta(hours=1))], update, STORED, .02)


def runs_frame(update, runs, negatives_high=False):
    """Matured windows inside the trailing span with `runs` separate 3-hour positive runs on HARP 1."""
    start = update-pd.Timedelta(days=60)
    hours = [start+pd.Timedelta(hours=h) for h in range(0, 50*24)]
    frame = pd.DataFrame({'harp': 1, 'forecast_time': hours})
    frame['target'] = 0
    for r in range(runs):
        frame.loc[r*100:r*100+2, 'target'] = 1
    frame['probability'] = np.where(frame.target.eq(1), .8, .9 if negatives_high else .1)
    frame['prediction_end'] = frame.forecast_time+pd.Timedelta(hours=24)
    return frame


def test_fewer_than_five_positive_runs_or_a_falling_back_rule_keep_the_stored_threshold():
    update = pd.Timestamp('2022-06-06', tz='UTC')
    few = weekly_record(runs_frame(update, 4), update, STORED, .02)
    assert few['matured_positive_runs'] == 4
    assert few[ROLLING]['source'] == few[PRIOR_SHIFT]['source'] == 'stored_minimum_runs' and few[ROLLING]['threshold'] == STORED
    enough = weekly_record(runs_frame(update, 5), update, STORED, .02)
    assert enough[ROLLING]['source'] == 'reselected' and enough[ROLLING]['threshold'] == pytest.approx(.8)
    assert enough[PRIOR_SHIFT]['source'] == 'shifted' and enough[PRIOR_SHIFT]['threshold'] == STORED
    bad = weekly_record(runs_frame(update, 5, negatives_high=True), update, STORED, .02)
    assert bad[ROLLING]['source'] == 'stored_rule_fallback' and bad[ROLLING]['threshold'] == STORED
    # Windows older than 90 days are outside the trailing span.
    old = runs_frame(update-pd.Timedelta(days=40), 5)
    assert weekly_record(old, update, STORED, .02)['matured_positive_runs'] < 5


def test_prior_shift_is_the_identity_at_equal_rates_and_monotone():
    p = np.linspace(.01, .99, 50)
    assert np.allclose(shifted(p, .02, .02), p)
    up = shifted(p, .02, .05)
    assert (up > p).all() and (np.diff(up) > 0).all() and (shifted(p, .05, .02) < p).all()
    record = {ROLLING: {'threshold': .5}, PRIOR_SHIFT: {'source': 'shifted', 'prior_rate': .02, 'matured_rate': .03}}
    states = apply_week([.3, .45, .6], record, .5)
    assert list(states['control']) == [False, False, True] and list(states[PRIOR_SHIFT]) == [False, True, True]


def test_weekly_thresholds_never_depend_on_labels_that_had_not_matured(tmp_path):
    frame = synthetic_year(2022)
    frame.to_parquet(tmp_path/'a.parquet', index=False)
    (tmp_path/'oa').mkdir()
    _, alarms_a, records_a, vault = select_year(tmp_path/'a.parquet', 2022, 'ensemble', STORED, .02, tmp_path/'oa')
    assert all(r['latest_prediction_end_used'] is None or pd.Timestamp(r['latest_prediction_end_used']) <= pd.Timestamp(r['update'])-LAG
               for r in records_a)
    assert vault.max_label_time_read <= update_times(2022)[-1]-LAG
    assert any(r[ROLLING]['source'] == 'reselected' for r in records_a)
    assert any(r[PRIOR_SHIFT]['source'] == 'shifted' for r in records_a)
    k = 30
    cutoff = update_times(2022)[k]-LAG
    flipped = frame.copy()
    later = flipped.prediction_end.gt(cutoff)
    flipped.loc[later, 'target'] = 1-flipped.loc[later, 'target']
    flipped.to_parquet(tmp_path/'b.parquet', index=False)
    (tmp_path/'ob').mkdir()
    _, alarms_b, records_b, _ = select_year(tmp_path/'b.parquet', 2022, 'ensemble', STORED, .02, tmp_path/'ob')
    strip = lambda r: {key: value for key, value in r.items() if key != 'sha256'}
    assert [strip(r) for r in records_a[:k+1]] == [strip(r) for r in records_b[:k+1]]
    assert [r['sha256'] for r in records_a[:k+1]] == [r['sha256'] for r in records_b[:k+1]]
    assert strip(records_a[k+1]) != strip(records_b[k+1])
    early = alarms_a.week.le(k)
    assert alarms_a[early].equals(alarms_b[early])
    # The weekly log on disk is the hash chain of the records, in order.
    lines = [json.loads(line) for line in (tmp_path/'oa/weekly_2022.jsonl').read_text().splitlines()]
    assert [line['sha256'] for line in lines] == [r['sha256'] for r in records_a]
    assert all(lines[i]['previous_sha256'] == lines[i-1]['sha256'] for i in range(1, len(lines)))


def entry(cycle25, any25, no_loss):
    return dict(cycle25_primary=cycle25, cycle25_any_primary=any25, no_significant_loss=no_loss, goal_met=cycle25 and no_loss)


def test_any_result_falls_in_exactly_one_reading_and_the_acceptance_rule_agrees():
    config = json.loads(CONFIG.read_text())
    rule = config['acceptance_rule']
    assert set(rule) == {'description', 'metric_path', 'op', 'value'} and rule['op'] == '>=' and rule['value'] == 1
    assert rule['metric_path'] == 'decision.candidates_meeting_goal'
    readings = set(config['reading'])-{'exclusive'}
    assert readings == set(OUTCOME) == {'T1_goal_met', 'T2_partial', 'T3_no_gain'}
    states = [entry(c, a, n) for c, a, n in itertools.product([False, True], repeat=3) if a or not c]
    seen = set()
    for first, second in itertools.product(states, repeat=2):
        summary = {'control': {}, ROLLING: first, PRIOR_SHIFT: second}
        reading = read(summary)
        seen.add(reading)
        assert (decision(summary)['candidates_meeting_goal'] >= rule['value']) == (reading == 'T1_goal_met')
    assert seen == readings
    assert read({ROLLING: entry(True, True, False), PRIOR_SHIFT: entry(False, False, True)}) == 'T2_partial'
    assert read({ROLLING: entry(False, False, True), PRIOR_SHIFT: entry(False, False, True)}) == 'T3_no_gain'


def test_frozen_protocol():
    config = json.loads(CONFIG.read_text())
    v2 = json.loads((ROOT/'config/activity-history-v2.json').read_text())
    cooldown = json.loads((ROOT/'config/alert-cooldown-v1.json').read_text())
    assert config['id'] == 'inyear-threshold-v1' and config['status'].startswith('frozen_before_any')
    assert config['reserved_test_accessed'] is False
    assert config['years'] == v2['years'] == [2014, 2015, 2016, 2017, 2022, 2023] and config['alert_fallback_years'] == [2022]
    assert config['acceptance']['per_year_primary'] == v2['acceptance']['per_year_primary']
    for key in ['control', 'control_report_sha256', 'table', 'table_report_sha256']:
        assert config['evidence'][key] == v2['evidence'][key]
    assert config['population']['windows'] == cooldown['population']['windows']
    assert config['population']['positive_windows'] == cooldown['population']['positive_windows']
    assert [c['id'] for c in config['candidates']] == CANDIDATES == ['control', 'rolling_90d', 'prior_shift']
    assert config['update_rule'] == FROZEN and FROZEN['maturity_lag_hours'] == 48 and FROZEN['span_days'] == 90
    assert config['budget']['model_fits'] == config['budget']['constituent_fits'] == config['budget']['downloads'] == 0
    assert set(config['population']['calibration']) == {str(y) for y in config['years']}
    for path in [CONFIG, ROOT/'scripts/audit_inyear_threshold.py', Path(__file__)]:
        assert not set(path.read_text()) & {chr(0x2013), chr(0x2014)}


def test_synthetic_run_writes_hashed_weekly_thresholds_and_the_decision_without_models(tmp_path):
    path, config, control, _, frames = build(tmp_path)
    assert not list(control.rglob('models.joblib'))
    result, table = run(path, tmp_path/'out')
    alert = table[table.tier.eq('alert')].set_index(['year', 'candidate'])
    for year, frame in frames.items():
        control_row = alert.loc[(year, 'control')]
        assert control_row.tp == int((frame.alert_alarm & frame.target.eq(1)).sum())
        assert control_row.fp == int((frame.alert_alarm & frame.target.eq(0)).sum())
        assert 0 <= alert.loc[(year, ROLLING), 'weeks_on_stored_threshold'] <= alert.loc[(year, ROLLING), 'weeks']
    assert bool(alert.loc[(2022, 'control'), 'fallback']) and not bool(alert.loc[(2023, 'control'), 'fallback'])
    assert set(table[table.tier.eq('watch')].candidate) == {'control'}
    assert result['reading'] in OUTCOME and result['outcome_label'] == OUTCOME[result['reading']]
    assert result['model_fits'] == 0 and result['downloads'] == 0 and result['reserved_test_accessed'] is False
    assert result['protocol_sha256'] == digest(path) and result['selections_sha256'] == digest(tmp_path/'out/selections.json')
    selections = json.loads((tmp_path/'out/selections.json').read_text())
    for year in ['2022', '2023']:
        assert selections[year]['weekly_log_sha256'] == digest(tmp_path/f'out/weekly_{year}.jsonl')
        assert pd.Timestamp(selections[year]['max_label_time_read']) <= update_times(int(year))[-1]-LAG
        assert 'target' not in pd.read_parquet(tmp_path/f'out/alarms_{year}.parquet').columns
    weekly = pd.read_csv(tmp_path/'out/weekly.csv')
    assert len(weekly) == sum(len(update_times(y)) for y in (2022, 2023))
    node = json.loads((tmp_path/'out/report.json').read_text())
    for part in config['acceptance_rule']['metric_path'].split('.'):
        node = node[part]
    assert isinstance(node, int) and not isinstance(node, bool)
    with pytest.raises(FileExistsError):
        run(path, tmp_path/'out')


def test_full_labels_are_read_only_after_every_weekly_threshold_is_written(tmp_path):
    path, _, _, _, _ = build(tmp_path)
    run(path, tmp_path/'first')
    other = tmp_path/'other'
    other.mkdir()
    path2, config2, _, table2, frames2 = build(other)
    shard = table2/'shards/a.parquet'
    labels = pd.read_parquet(shard)
    labels['target'] = 1-labels['target']
    labels.to_parquet(shard, index=False)
    (table2/'report.json').write_text(json.dumps({'shards': [{'file': 'a.parquet', 'bytes': shard.stat().st_size, 'sha256': digest(shard)}]}))
    config2['evidence']['table_report_sha256'] = digest(table2/'report.json')
    with pytest.raises(ValueError, match='do not match the relabelled table'):
        run(rewrite(path2, config2), other/'out')
    for year in [2022, 2023]:
        assert (other/f'out/weekly_{year}.jsonl').read_bytes() == (tmp_path/f'first/weekly_{year}.jsonl').read_bytes()
        assert pd.read_parquet(other/f'out/alarms_{year}.parquet').equals(pd.read_parquet(tmp_path/f'first/alarms_{year}.parquet'))
    assert (other/'out/selections.json').exists() and not (other/'out/report.json').exists()


def test_changed_inputs_and_changed_rules_are_refused(tmp_path):
    path, config, control, table, _ = build(tmp_path)
    (control/'2023/thresholds.json').write_text(json.dumps({'watch': {'threshold': .05}, 'alert': {'threshold': .4, 'fallback': False}}))
    with pytest.raises(ValueError, match='Input changed'):
        run(path, tmp_path/'retuned')
    assert not (tmp_path/'retuned').exists()
    path, config, control, table, _ = build(tmp_path/'b')
    for change in [lambda c: c['candidates'].append({'id': 'rolling_30d'}),
                   lambda c: c['update_rule'].update(maturity_lag_hours=24),
                   lambda c: c['update_rule'].update(span_days=60),
                   lambda c: c['update_rule'].update(minimum_positive_runs=3),
                   lambda c: c['update_rule'].update(precision_target=.6),
                   lambda c: c['budget'].update(model_fits=2),
                   lambda c: c.update(reserved_test_accessed=True)]:
        changed = json.loads(path.read_text())
        change(changed)
        with pytest.raises(ValueError):
            run(rewrite(tmp_path/'changed.json', changed), tmp_path/'never')
        assert not (tmp_path/'never').exists()
    wrong = json.loads(path.read_text())
    wrong['population']['calibration']['2022'] = [20000, 401]
    with pytest.raises(ValueError, match='Calibration counts'):
        run(rewrite(tmp_path/'calibration.json', wrong), tmp_path/'calibration')
    wrong = json.loads(path.read_text())
    wrong['alert_fallback_years'] = []
    with pytest.raises(ValueError, match='fallback'):
        run(rewrite(tmp_path/'fallback.json', wrong), tmp_path/'fallback')
    assert not (tmp_path/'fallback/report.json').exists()


def test_reserved_period_is_refused(tmp_path):
    frame = synthetic_year(2023)
    frame.to_parquet(tmp_path/'p.parquet', index=False)
    vault = LabelVault(tmp_path/'p.parquet', 2024, 'ensemble', tmp_path/'log.jsonl')
    with pytest.raises(ValueError, match='reserved'):
        vault.reveal(pd.Timestamp('2024-01-08', tz='UTC'))
    path, config, _, _, _ = build(tmp_path/'r')
    for years in [[2022, 2023, 2024], [2025]]:
        config['years'] = years
        with pytest.raises(ValueError, match='reserved'):
            run(rewrite(tmp_path/'reserved.json', config), tmp_path/'reserved')
        assert not (tmp_path/'reserved').exists()
