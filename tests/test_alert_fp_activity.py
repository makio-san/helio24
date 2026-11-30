import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.audit_alert_fp_activity import (CATEGORIES, OUTCOME, UNMAPPED, activity_categories, background_terciles, check_protocol,
                                             decision, load_sgas_before_reserved, read, run, share_bootstrap, tercile_of)

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/alert-fp-activity-v1.json'
YEARS = [2014, 2015, 2016, 2017, 2022, 2023]
T = pd.Timestamp('2022-03-01 00:11:23', tz='UTC')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def windows(harp, hours, start=T):
    times = [start+pd.Timedelta(hours=int(h)) for h in hours]
    return pd.DataFrame({'harp': harp, 'forecast_time': times, 'prediction_end': [t+pd.Timedelta(hours=24) for t in times]})


def events(*rows):
    """Rows of (event time, NOAA number or None, log10 flux or nan)."""
    return pd.DataFrame([{'event_time': pd.Timestamp(t), 'noaa': n, 'logflux': f} for t, n, f in rows],
                        columns=['event_time', 'noaa', 'logflux'])


def mapping(pairs, days):
    return pd.DataFrame([{'harp': h, 'date': d, 'noaa': n} for h, n in pairs for d in days])


DAYS = {(T+pd.Timedelta(days=d)).date() for d in range(-3, 6)}
MAP = mapping([(1, 12001)], sorted(DAYS))
C7, C5, C49, C2, M1, M2 = -6+np.log10(7.0), -6+np.log10(5.0), -6+np.log10(4.9), -6+np.log10(2.0), -5.0, -5+np.log10(2.0)


def one(ev, frame=None, mapping_=MAP, days=DAYS):
    frame = windows(1, [0]) if frame is None else frame
    return activity_categories(frame, mapping_, ev, days).iloc[0]


def test_categories_follow_the_frozen_first_match_order():
    at = T+pd.Timedelta(hours=5)
    assert one(events((at, 12001, C7), (at, 12099, M2))).category == 'class_near_miss'
    assert one(events((at, 12099, M2), (at, 12001, C2))).category == 'other_region_mx'
    assert one(events((at, 12001, C2))).category == 'weak_activity'
    assert one(events((at, 12001, np.nan))).category == 'weak_activity'
    assert one(events((at, 12099, C7))).category == 'none'
    assert one(events()).category == 'none'
    # Class bounds: C5.0 is a near miss, C4.9 is weak, a same-region M1.0 is only a flag.
    assert one(events((at, 12001, C5))).category == 'class_near_miss'
    assert one(events((at, 12001, C49))).category == 'weak_activity'
    row = one(events((at, 12001, M1)))
    assert row.category == 'none' and row.same_region_mx_events == 1 and row.other_region_mx_events == 0
    # An M/X event without a NOAA number is never another region's event; it is only counted.
    row = one(events((at, None, M2)))
    assert row.category == 'none' and row.unnumbered_mx_events == 1
    assert set(activity_categories(windows(1, range(0, 30)), MAP, events((at, 12001, C7)), DAYS).category) <= {*CATEGORIES, UNMAPPED}


def test_the_interval_is_half_open_and_edges_are_flagged():
    end = T+pd.Timedelta(hours=24)
    assert one(events((T, 12001, C7))).category == 'class_near_miss'
    assert one(events((end, 12001, C7))).category == 'none'
    assert one(events((T-pd.Timedelta(minutes=1), 12001, C7))).category == 'none'
    assert bool(one(events((T+pd.Timedelta(minutes=30), 12001, C7))).edge_only)
    assert bool(one(events((end-pd.Timedelta(minutes=30), 12001, C7))).edge_only)
    assert not bool(one(events((T+pd.Timedelta(hours=1), 12001, C7))).edge_only)
    # One event away from the edges is enough to make the category not edge-only.
    assert not bool(one(events((T+pd.Timedelta(minutes=5), 12001, C7), (T+pd.Timedelta(hours=12), 12001, C7))).edge_only)
    assert bool(one(events((T+pd.Timedelta(minutes=5), 12099, M2))).edge_only)


def test_unmapped_windows_form_their_own_row():
    at = T+pd.Timedelta(hours=5)
    row = one(events((at, 12001, C7)), frame=windows(2, [0]))
    assert row.category == UNMAPPED and row.unmapped_reason == 'no_region'
    missing_day = DAYS-{(T+pd.Timedelta(hours=23)).date()}
    row = one(events((at, 12001, C7)), days=missing_day)
    assert row.category == UNMAPPED and row.unmapped_reason == 'no_sgas'
    row = one(events((at, 12001, C7)), frame=windows(2, [0]), days=missing_day)
    assert row.unmapped_reason == 'no_region_no_sgas'
    # A region mapped only on the date of the end of the interval counts.
    late = mapping([(1, 12001)], [(T+pd.Timedelta(hours=23)).date()])
    assert one(events((at, 12001, C7)), mapping_=late).category == 'class_near_miss'


def test_categories_never_use_labels_or_probabilities_and_reject_other_interval_lengths():
    frame = windows(1, range(0, 40))
    ev = events((T+pd.Timedelta(hours=20), 12001, C7), (T+pd.Timedelta(hours=30), 12077, M2))
    plain = activity_categories(frame, MAP, ev, DAYS)
    noisy = activity_categories(frame.assign(target=1, ensemble=.9, alert_alarm=True), MAP, ev, DAYS)
    assert plain.equals(noisy)
    shuffled = frame.sample(frac=1, random_state=4)
    assert activity_categories(shuffled, MAP, ev, DAYS).sort_index().equals(plain)
    with pytest.raises(ValueError, match='24 hours'):
        activity_categories(frame.assign(prediction_end=frame.forecast_time+pd.Timedelta(hours=48)), MAP, ev, DAYS)
    with pytest.raises(ValueError, match='reserved'):
        activity_categories(windows(1, [0], start=pd.Timestamp('2023-12-31 12:00', tz='UTC')), MAP, ev, DAYS)


def test_background_terciles_and_missing_row():
    values = pd.Series([1, 2, 3, 4, 5, 6, np.nan], dtype=float)
    edges = background_terciles(values)
    assert tercile_of(values, edges).tolist() == ['low', 'low', 'middle', 'middle', 'high', 'high', 'missing']
    assert background_terciles(pd.Series([np.nan])) is None
    assert tercile_of(pd.Series([np.nan, 1.0]), None).tolist() == ['missing', 'missing']


def test_share_bootstrap_is_harp_clustered_and_seeded():
    harp = np.repeat(np.arange(10), 10)
    fp = np.zeros(100, dtype=bool)
    fp[np.arange(100) % 10 < 4] = True
    tn = ~fp
    hit = fp.copy()
    first = share_bootstrap(harp, fp, tn, hit)
    assert first == share_bootstrap(harp, fp, tn, hit) and first['lower'] == first['upper'] == 1.0
    assert share_bootstrap(harp, fp, tn, np.zeros(100, dtype=bool))['upper'] == 0.0
    noisy = np.random.default_rng(1).random(100) < .3
    interval = share_bootstrap(harp, fp, tn, noisy)
    assert interval['lower'] <= interval['upper'] and interval['draws_used'] == 1000
    assert share_bootstrap(harp, np.zeros(100, dtype=bool), tn, hit) == dict(lower=None, upper=None, draws_used=0)


def test_any_result_falls_in_exactly_one_reading_and_the_acceptance_rule_agrees():
    config = json.loads(CONFIG.read_text())
    rule = config['acceptance_rule']
    assert set(rule) == {'description', 'metric_path', 'op', 'value'} and rule['op'] == '>=' and rule['value'] == 2
    assert rule['metric_path'] == 'decision.cycle25_years_meeting_class_condition'
    readings = set(config['reading'])-{'exclusive'}
    assert readings == set(OUTCOME) == {'K1_class_route', 'K2_partial', 'K3_timing_stands'}
    seen = set()
    for flags in itertools.product([False, True], repeat=len(YEARS)):
        met = dict(zip(YEARS, flags))
        reading = read(met, YEARS)
        seen.add(reading)
        node = decision(met, YEARS)
        assert (node[rule['metric_path'].split('.')[1]] >= rule['value']) == (reading == 'K1_class_route')
        cycle = met[2022] + met[2023]
        expected = 'K1_class_route' if cycle == 2 else 'K2_partial' if cycle == 1 or sum(flags) >= 3 else 'K3_timing_stands'
        assert reading == expected
    assert seen == readings
    assert read({2014: True, 2015: True, 2016: True}, YEARS) == 'K2_partial'
    assert read({2014: True, 2015: True}, YEARS) == 'K3_timing_stands'


def test_frozen_protocol():
    config = json.loads(CONFIG.read_text())
    cooldown = json.loads((ROOT/'config/alert-cooldown-v1.json').read_text())
    assert config['id'] == 'alert-fp-activity-v1' and config['status'].startswith('frozen_before_any')
    assert config['reserved_test_accessed'] is False and config['sgas_issue_dates_before'] == '2024-01-01'
    assert config['years'] == cooldown['years'] == YEARS and config['alert_fallback_years'] == [2022]
    assert config['population']['windows'] == cooldown['population']['windows']
    assert config['population']['positive_windows'] == cooldown['population']['positive_windows']
    for key in ['control', 'control_report_sha256', 'table', 'table_report_sha256']:
        assert config['evidence'][key] == cooldown['evidence'][key]
    latency = json.loads((ROOT/'config/history-latency-ceiling-v1.json').read_text())['evidence']
    for key in ['sgas_directory', 'sgas_manifest_sha256', 'mapping_directory', 'mapping_manifest_sha256']:
        assert config['evidence'][key] == latency[key]
    assert config['categories']['order'] == CATEGORIES and config['categories']['unmapped_row'] == UNMAPPED
    assert config['reading_parameters']['near_miss_share_bound'] == 0.25
    assert config['bootstrap'] == {'draws': 1000, 'seed': 24, 'cluster': 'harp', 'quantiles': [0.025, 0.975]}
    assert all(value == 0 for value in config['budget'].values())
    check_protocol(config)
    for path in [CONFIG, ROOT/'scripts/audit_alert_fp_activity.py', Path(__file__)]:
        assert not set(path.read_text()) & {chr(0x2013), chr(0x2014)}


def sgas_text(issued, rows, background):
    """One synthetic SGAS product in the fixed-width layout; rows are (begin, max, end, region, xray)."""
    lines = [':Product: SGAS.txt', f':Issued: {issued:%Y %b %d %H%M} UTC', 'A.  Energetic Events',
             'Begin  Max  End  Rgn   Loc   Xray  Op 245MHz 10cm   Sweep']
    lines += [f' {b} {m} {e}  {r:>4} S15E40 {x:<4}  Sf' for b, m, e, r, x in rows] or ['None']
    lines += ['B.  Proton Events:  None', f'E.  Daily Indices: 10 cm 135  SSN 108  Afr/Ap 004/004   X-ray Background {background}']
    return '\n'.join(lines)+'\n'


def synthetic_year(year):
    """HARP 1 flares (NOAA 12001), early alerts before it with a C7.0 near miss; HARP 2 has no NOAA number and false alerts;
    HARP 3 (NOAA 12003) flares unalerted. Another region (12099) has an M2.0 event."""
    start = pd.Timestamp(f'{year}-03-01 00:11:23', tz='UTC')
    parts = []
    for harp, hours, alert, positive in [(1, range(0, 100), range(20, 51), range(40, 64)), (2, range(0, 60), range(0, 5), ()),
                                         (3, range(0, 100), (), range(70, 81))]:
        frame = windows(harp, hours, start)
        frame['target'] = [int(h in positive) for h in hours]
        frame['ensemble'] = [.9 if h in alert else .1 for h in hours]
        parts.append(frame)
    frame = pd.concat(parts, ignore_index=True)
    frame['alert_alarm'] = frame.ensemble.ge(.5)
    frame['missing_fraction'] = 0.0
    return frame


def build(tmp_path, years=(2022, 2023), fallback=(2022,)):
    control, table, sgas, mapdir = tmp_path/'control', tmp_path/'table', tmp_path/'sgas', tmp_path/'map'
    for directory in [table/'shards', sgas, mapdir]:
        directory.mkdir(parents=True)
    hashes, frames, records, map_records = {}, {}, [], []
    for year in years:
        (control/str(year)).mkdir(parents=True)
        frames[year] = synthetic_year(year)
        frames[year].to_parquet(control/str(year)/'predictions.parquet', index=False)
        thresholds = {'watch': {'threshold': .05}, 'alert': {'threshold': .5, 'fallback': year in fallback}}
        (control/str(year)/'thresholds.json').write_text(json.dumps(thresholds))
        for name in ['predictions.parquet', 'thresholds.json']:
            hashes[f'{year}/{name}'] = digest(control/str(year)/name)
        for offset in range(-2, 12):
            day = pd.Timestamp(f'{year}-03-01', tz='UTC')+pd.Timedelta(days=offset)
            issued = day+pd.Timedelta(days=1, hours=2, minutes=45)
            rows = {0: [('1150', '1155', '1200', '2099', 'M2.0')], 2: [('0220', '0225', '0230', '2001', 'C7.0')]}.get(offset, [])
            name = f'{issued:%Y%m%d}SGAS.txt'
            (sgas/name).write_text(sgas_text(issued, rows, ['B1.0', 'B5.0', 'C1.0'][offset % 3]))
            records.append({'date': f'{issued:%Y-%m-%d}', 'file': name, 'status': 'ok', 'sha256': digest(sgas/name),
                            'issued_utc': issued.isoformat()})
        days = [pd.Timestamp(f'{year}-03-01')+pd.Timedelta(days=d) for d in range(0, 8)]
        keywords = [{'name': 'HARPNUM', 'values': [str(h) for h in (1, 3) for _ in days]},
                    {'name': 'T_REC', 'values': [f'{d:%Y.%m.%d}_00:00:00_TAI' for _ in (1, 3) for d in days]},
                    {'name': 'NOAA_ARS', 'values': [n for n in ('12001', '12003') for _ in days]}]
        (mapdir/f'{year}03.json').write_text(json.dumps({'keywords': keywords}))
        map_records.append({'month': f'{year}-03', 'file': f'{year}03.json', 'status': 'ok', 'sha256': digest(mapdir/f'{year}03.json')})
    (control/'report.json').write_text(json.dumps({'artifact_hashes': hashes}))
    (sgas/'manifest.json').write_text(json.dumps({'period': ['2010-05-01', '2023-12-31'], 'records': records}))
    (mapdir/'manifest.json').write_text(json.dumps({'period': ['2010-05-01', '2023-12-31'], 'records': map_records,
                                                    'http_fallback_months': 0}))
    pd.concat(frames.values(), ignore_index=True)[['harp', 'forecast_time', 'target']].to_parquet(table/'shards/a.parquet', index=False)
    shard = table/'shards/a.parquet'
    (table/'report.json').write_text(json.dumps({'shards': [{'file': 'a.parquet', 'bytes': shard.stat().st_size, 'sha256': digest(shard)}]}))
    config = json.loads(CONFIG.read_text())
    config['evidence'].update(control=str(control), control_report_sha256=digest(control/'report.json'), table=str(table),
                              table_report_sha256=digest(table/'report.json'), sgas_directory=str(sgas),
                              sgas_manifest_sha256=digest(sgas/'manifest.json'), mapping_directory=str(mapdir),
                              mapping_manifest_sha256=digest(mapdir/'manifest.json'))
    config.update(years=list(years), alert_fallback_years=list(fallback))
    config['population'].update(windows={str(y): len(f) for y, f in frames.items()},
                                positive_windows={str(y): int(f.target.sum()) for y, f in frames.items()})
    path = tmp_path/'config.json'
    path.write_text(json.dumps(config))
    return path, config, control, table, sgas


def rewrite(path, config):
    path.write_text(json.dumps(config))
    return path


def test_synthetic_run_counts_categories_and_writes_the_reading(tmp_path):
    path, config, control, _, _ = build(tmp_path)
    assert not list(control.rglob('models.joblib'))
    result, differences = run(path, tmp_path/'out')
    counts = pd.read_csv(tmp_path/'out/categories.csv').set_index(['year', 'population', 'category'])
    # HARP 1 false alerts at hours 20 to 39: the C7.0 event at hour 50 (02:30) reaches hours 27 to 39; HARP 2 is unmapped.
    assert counts.loc[(2022, 'alert_fp'), 'windows'].to_dict() == {'class_near_miss': 13, 'other_region_mx': 0, 'weak_activity': 0,
                                                                   'none': 7, 'unmapped': 5}
    assert counts.loc[(2022, 'alert_fp', 'class_near_miss'), 'share_of_classified'] == pytest.approx(13/20)
    assert counts.loc[(2022, 'alert_fp', 'class_near_miss'), 'share_of_population'] == pytest.approx(13/25)
    assert counts.loc[(2022, 'alert_fp', 'class_near_miss'), 'edge_only_windows'] == 1
    assert counts.loc[(2022, 'alert_fp', 'unmapped'), 'no_region_windows'] == 5
    # True negatives of the two flaring HARPs: hours 0 to 11 see the other region's M2.0 event at 12:00 on day 0.
    assert counts.loc[(2022, 'tn_flaring_harp'), 'windows'].to_dict() == {'class_near_miss': 0, 'other_region_mx': 24,
                                                                          'weak_activity': 0, 'none': 121, 'unmapped': 0}
    near = differences.set_index(['year', 'category']).loc[(2022, 'class_near_miss')]
    assert near.alert_fp_classified == 20 and near.tn_classified == 145 and near.difference == pytest.approx(13/20)
    assert near.lower > 0
    directions = pd.read_csv(tmp_path/'out/directions.csv').set_index(['year', 'direction', 'category'])
    assert directions.loc[(2022, 'early', 'class_near_miss'), 'windows'] == 13
    assert directions.loc[(2022, 'never_flaring_harp', 'unmapped'), 'windows'] == 5
    terciles = pd.read_csv(tmp_path/'out/background_terciles.csv')
    assert terciles[terciles.year.eq(2022)].alert_fp.sum() == 25 and terciles[terciles.year.eq(2022)].windows.sum() == 260
    assert result['reading'] == 'K1_class_route' and result['outcome_label'] == 'result:goal-met'
    assert result['decision']['cycle25_years_meeting_class_condition'] == 2 and result['alert_fallback_years'] == [2022]
    assert result['model_fits'] == 0 and result['downloads'] == 0 and result['reserved_test_accessed'] is False
    assert result['sgas_used_as_feature'] is False
    assert result['protocol_sha256'] == digest(path) and result['selections_sha256'] == digest(tmp_path/'out/selections.json')
    stored = json.loads((tmp_path/'out/report.json').read_text())
    node = stored
    for part in config['acceptance_rule']['metric_path'].split('.'):
        node = node[part]
    assert isinstance(node, int) and not isinstance(node, bool)
    assert stored['artifact_hashes']['selections.json'] == stored['selections_sha256']
    with pytest.raises(FileExistsError):
        run(path, tmp_path/'out')


def test_categories_are_fixed_before_labels_and_do_not_depend_on_them(tmp_path):
    path, _, _, _, _ = build(tmp_path/'a')
    run(path, tmp_path/'first')
    path2, config2, control2, _, _ = build(tmp_path/'b')
    for year in [2022, 2023]:
        file = control2/str(year)/'predictions.parquet'
        frame = pd.read_parquet(file)
        frame['target'] = 0
        frame.to_parquet(file, index=False)
    hashes = {f'{y}/{n}': digest(control2/str(y)/n) for y in [2022, 2023] for n in ['predictions.parquet', 'thresholds.json']}
    (control2/'report.json').write_text(json.dumps({'artifact_hashes': hashes}))
    config2['evidence']['control_report_sha256'] = digest(control2/'report.json')
    with pytest.raises(ValueError, match='do not match the relabelled table'):
        run(rewrite(path2, config2), tmp_path/'second')
    for year in [2022, 2023]:
        first = pd.read_parquet(tmp_path/f'first/categories_{year}.parquet')
        assert first.equals(pd.read_parquet(tmp_path/f'second/categories_{year}.parquet'))
        assert 'target' not in first.columns and 'ensemble' not in first.columns
    assert not (tmp_path/'second/report.json').exists()


def test_changed_inputs_and_changed_protocol_are_refused(tmp_path):
    path, config, control, table, sgas = build(tmp_path)
    for change in [lambda c: c['categories']['order'].reverse(),
                   lambda c: c['categories'].update(unmapped_row='none'),
                   lambda c: c['reading_parameters'].update(near_miss_share_bound=0.2),
                   lambda c: c['bootstrap'].update(draws=500),
                   lambda c: c['budget'].update(model_fits=1),
                   lambda c: c.update(sgas_issue_dates_before='2025-01-01'),
                   lambda c: c.update(reserved_test_accessed=True)]:
        changed = json.loads(path.read_text())
        change(changed)
        with pytest.raises(ValueError):
            run(rewrite(tmp_path/'changed.json', changed), tmp_path/'never')
        assert not (tmp_path/'never').exists()
    wrong = json.loads(path.read_text())
    wrong['alert_fallback_years'] = []
    with pytest.raises(ValueError, match='fallback'):
        run(rewrite(tmp_path/'fallback.json', wrong), tmp_path/'fallback')
    first = sorted(sgas.glob('*SGAS.txt'))[0]
    first.write_text(first.read_text()+'x')
    with pytest.raises(ValueError, match='SGAS file changed'):
        run(path, tmp_path/'sgas_out')
    (control/'2023/thresholds.json').write_text(json.dumps({'watch': {'threshold': .05}, 'alert': {'threshold': .4, 'fallback': False}}))
    with pytest.raises(ValueError, match='Input changed'):
        run(path, tmp_path/'retuned')
    assert not (tmp_path/'retuned').exists()


def test_sgas_records_from_the_reserved_period_are_never_opened(tmp_path):
    _, _, _, _, sgas = build(tmp_path)
    manifest = json.loads((sgas/'manifest.json').read_text())
    # The reserved record points at a file that does not exist: opening it would fail.
    manifest['records'].append({'date': '2024-01-01', 'file': '20240101SGAS.txt', 'status': 'ok', 'sha256': '0',
                                'issued_utc': '2024-01-01T02:45:00+00:00'})
    manifest['records'].append({'date': '2023-12-31', 'file': 'late.txt', 'status': 'ok', 'sha256': '0',
                                'issued_utc': '2024-01-01T02:45:00+00:00'})
    (sgas/'manifest.json').write_text(json.dumps(manifest))
    products, ev, days, problems = load_sgas_before_reserved(sgas)
    assert problems['skipped_reserved'] == 2 and len(products) == 28
    assert ev.event_time.max() < pd.Timestamp('2024-01-01', tz='UTC') and len(ev) == 4
    # A product whose text claims a reserved issue time stops the run.
    bad = sorted(sgas.glob('*SGAS.txt'))[0]
    bad.write_text(sgas_text(pd.Timestamp('2024-01-02 02:45', tz='UTC'), [], 'B1.0'))
    manifest['records'][0]['sha256'] = digest(bad)
    (sgas/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='reserved'):
        load_sgas_before_reserved(sgas)


def test_reserved_years_and_sources_are_refused(tmp_path):
    path, config, _, _, sgas = build(tmp_path)
    for years in [[2022, 2023, 2024], [2025]]:
        config['years'] = years
        with pytest.raises(ValueError, match='reserved'):
            run(rewrite(tmp_path/'reserved.json', config), tmp_path/'reserved')
        assert not (tmp_path/'reserved').exists()
    path, config, _, _, sgas = build(tmp_path/'b')
    manifest = json.loads((sgas/'manifest.json').read_text())
    manifest['period'][1] = '2024-12-31'
    (sgas/'manifest.json').write_text(json.dumps(manifest))
    config['evidence']['sgas_manifest_sha256'] = digest(sgas/'manifest.json')
    with pytest.raises(ValueError, match='reserved'):
        run(rewrite(tmp_path/'b/reserved.json', config), tmp_path/'b/out')
    assert not (tmp_path/'b/out').exists()
