import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.audit_alarm_persistence import positive_run_stats
from scripts.audit_missed_runs import (FACTORS, OUTCOME, READINGS, alert_episode_start, attribute_events, check_protocol, class_bin,
                                       decision, difference_rows, lead_rows, load_sgas_events, parse_event_peaks, positive_runs, read,
                                       run, run_attributes)

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/missed-run-audit-v1.json'
YEARS = [2014, 2015, 2016, 2017, 2022, 2023]
T = pd.Timestamp('2022-03-02 00:00', tz='UTC')
H = pd.Timedelta('1h')
MISSED, ALARMED = range(100, 112), range(112, 124)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sgas_text(issued, rows):
    """One synthetic SGAS product in the fixed-width layout; rows are (begin, max, end, region, xray)."""
    lines = [':Product: SGAS.txt', f':Issued: {issued:%Y %b %d %H%M} UTC', 'A.  Energetic Events',
             'Begin  Max  End  Rgn   Loc   Xray  Op 245MHz 10cm   Sweep']
    lines += [f' {b} {m} {e}  {r:>4} S15E40 {x:<4}  Sf' for b, m, e, r, x in rows] or ['None']
    lines += ['B.  Proton Events:  None', 'E.  Daily Indices: 10 cm 135  SSN 108  Afr/Ap 004/004   X-ray Background B5.0']
    return '\n'.join(lines)+'\n'


def srs_text(issued, rows):
    """One synthetic SRS product; rows are (four-digit number, location, area)."""
    valid = issued.normalize()-pd.Timedelta('1D')
    lines = [':Product: SRS.txt', f':Issued: {issued:%Y %b %d %H%M} UTC',
             f'I.  Regions with Sunspots.  Locations Valid at {valid:%d}/2400Z', 'Nmbr Location  Lo  Area  Z   LL   NN Mag Type']
    lines += [f'{n} {loc}   332  {area:04d} Hsx  01   01 Alpha' for n, loc, area in rows]
    lines += ['IA. H-alpha Plages without Spots.  Locations Valid at 01/2400Z', 'II. Regions Due to Return']
    return '\n'.join(lines)+'\n'


def clocks(peak):
    return tuple(f'{t:%H%M}' for t in (peak-pd.Timedelta('5min'), peak, peak+pd.Timedelta('5min')))


# ---------------------------------------------------------------- parsing, merging and attribution

def test_peaks_use_max_then_end_then_begin_and_keep_only_m_and_x():
    issued = pd.Timestamp('2022-03-03 02:45', tz='UTC')
    rows, skipped = parse_event_peaks(sgas_text(issued, [('1150', '1155', '1200', '2001', 'M1.3'), ('2350', '0005', '0010', '2002', 'X1.0'),
                                                         ('1300', '    ', '1310', '2003', 'M5.0'), ('1400', '    ', '    ', '', 'M2.0'),
                                                         ('1500', '1505', '1510', '2004', 'C9.9'), ('    ', '1605', '1610', '2005', 'M3.0')]))
    day = pd.Timestamp('2022-03-02', tz='UTC')
    assert [(r['peak_time'], r['peak_source'], r['noaa'], r['xray']) for r in rows] == [
        (day+pd.Timedelta('11h55min'), 'max', 12001, 'M1.3'), (day+pd.Timedelta('24h5min'), 'max', 12002, 'X1.0'),
        (day+pd.Timedelta('13h10min'), 'end', 12003, 'M5.0'), (day+pd.Timedelta('14h'), 'begin', None, 'M2.0')]
    assert skipped == 1
    assert parse_event_peaks('no issue line') == ([], 0)


def write_sgas(directory, products):
    """products: {issue day: rows}; returns the manifest records."""
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    for day, rows in sorted(products.items()):
        issued = pd.Timestamp(day, tz='UTC')+pd.Timedelta('2h45min')
        name = f'{issued:%Y%m%d}SGAS.txt'
        (directory/name).write_text(sgas_text(issued, rows))
        records.append({'date': f'{issued:%Y-%m-%d}', 'file': name, 'status': 'ok', 'sha256': digest(directory/name),
                        'issued_utc': issued.isoformat()})
    (directory/'manifest.json').write_text(json.dumps({'period': ['2010-05-01', '2023-12-31'], 'records': records}))
    return records


def test_duplicate_rows_merge_into_one_event_and_reserved_records_are_never_opened(tmp_path):
    row = ('1150', '1155', '1200', '2001', 'M1.3')
    write_sgas(tmp_path, {'2022-03-03': [row, row, ('1150', '1155', '1200', '2001', 'M1.4')], '2022-03-04': []})
    manifest = json.loads((tmp_path/'manifest.json').read_text())
    # Records of the reserved period point at files that do not exist: opening one would fail.
    manifest['records'] += [{'date': '2024-01-01', 'file': 'missing.txt', 'status': 'ok', 'sha256': '0', 'issued_utc': '2024-01-01T02:45:00+00:00'},
                            {'date': '2023-12-31', 'file': 'late.txt', 'status': 'ok', 'sha256': '0', 'issued_utc': '2024-01-01T00:10:00+00:00'}]
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    events, days, problems, counts = load_sgas_events(tmp_path)
    assert problems['skipped_reserved'] == 2 and counts['products_read'] == 2
    assert counts['mx_rows'] == 3 and counts['merged_duplicate_rows'] == 1 and len(events) == 2
    assert days == {pd.Timestamp('2022-03-02').date(), pd.Timestamp('2022-03-03').date()}
    assert events.event_id.tolist() == [0, 1]
    bad = tmp_path/'20220304SGAS.txt'
    bad.write_text(sgas_text(pd.Timestamp('2024-01-02 02:45', tz='UTC'), []))
    manifest['records'][1]['sha256'] = digest(bad)
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='reserved'):
        load_sgas_events(tmp_path)
    bad.write_text('changed')
    with pytest.raises(ValueError, match='SGAS file changed'):
        load_sgas_events(tmp_path)


def event_frame(*rows):
    """Rows of (peak time, NOAA number or None, log10 flux)."""
    frame = pd.DataFrame([{'peak_time': t, 'noaa': n, 'logflux': f} for t, n, f in rows], columns=['peak_time', 'noaa', 'logflux'])
    frame['peak_time'] = pd.to_datetime(frame.peak_time, utc=True)
    frame['noaa'] = frame.noaa.astype('Int64')
    frame.insert(0, 'event_id', np.arange(len(frame), dtype=np.int64))
    return frame


def mapping(pairs, days):
    return pd.DataFrame([{'harp': h, 'date': d.date(), 'noaa': n} for h, n in pairs for d in days])


DAYS = [T+pd.Timedelta(days=d) for d in range(-4, 6)]
COVERED = {d.date() for d in DAYS}
M13, M19, M2, M49, M5, X1 = -5+np.log10(1.3), -5+np.log10(1.9), -5+np.log10(2.0), -5+np.log10(4.9), -5+np.log10(5.0), -4.0


def test_attribution_uses_noaa_ars_on_the_peak_date():
    late = mapping([(1, 12001)], [T+pd.Timedelta(days=1)])
    both = pd.concat([late, mapping([(2, 12001)], [T+pd.Timedelta(days=1)])])
    ev = event_frame((T+pd.Timedelta('30h'), 12001, M13), (T+pd.Timedelta('2h'), 12001, M13), (T, None, M13), (T+pd.Timedelta('30h'), 12009, M13))
    pairs, outcome = attribute_events(ev, late)
    assert pairs.values.tolist() == [[0, 1]] and outcome.tolist() == ['single', 'unmapped', 'no_region', 'unmapped']
    pairs, outcome = attribute_events(ev, both)
    assert pairs.values.tolist() == [[0, 1], [0, 2]] and outcome.tolist()[0] == 'multiple'


# ---------------------------------------------------------------- runs, episodes and matching

def windows(harp, hours, positive=(), alert=(), start=T):
    times = [start+pd.Timedelta(hours=int(h)) for h in hours]
    frame = pd.DataFrame({'harp': harp, 'forecast_time': pd.to_datetime(times, utc=True)})
    frame['target'] = [int(h in positive) for h in hours]
    frame['alert_alarm'] = [h in alert for h in hours]
    return frame


def test_positive_runs_reproduce_positive_run_stats_and_alert_episodes():
    rng = np.random.default_rng(3)
    parts = []
    for harp in range(1, 7):
        hours = sorted(set(rng.integers(0, 200, 150).tolist()))
        parts.append(windows(harp, hours, positive=[h for h in hours if rng.random() < .3], alert=[h for h in hours if rng.random() < .2]))
    frame = pd.concat(parts, ignore_index=True)
    frame['alert_episode_start'] = alert_episode_start(frame)
    runs = positive_runs(frame)
    runs_ref, alarmed_ref, delays = positive_run_stats(frame.assign(alarm=frame.alert_alarm))
    assert (len(runs), int(runs.alarmed.sum())) == (runs_ref, alarmed_ref)
    assert sorted((runs.first_alert_time-runs.run_start).dropna()/H) == sorted(delays)
    assert runs.windows.sum() == frame.target.sum()
    # Episodes may start before the run and break at a missing hour.
    one = windows(1, [0, 1, 2, 3, 5, 6], positive=[2, 3, 5], alert=[0, 1, 2, 5, 6])
    one['alert_episode_start'] = alert_episode_start(one)
    assert (one.alert_episode_start-T).div(H).tolist()[:3] == [0, 0, 0] and pd.isna(one.alert_episode_start[3])
    assert (one.alert_episode_start[4]-T)/H == 5
    runs = positive_runs(one)
    assert len(runs) == 2 and (runs.episode_start-T).div(H).tolist() == [0, 5]
    assert runs.windows.tolist() == [2, 1] and runs.status.tolist() == ['alarmed', 'alarmed']


def positions_for(frame, band='cmd_0_30'):
    out = frame[['harp', 'forecast_time']].copy()
    out['disk_band'], out['disk__abs_cmd_deg'], out['disk_side'] = band, 10.0, 'west'
    return out


def attributes(frame, ev, mapping_=None, days=COVERED):
    mapping_ = mapping([(1, 12001)], DAYS) if mapping_ is None else mapping_
    frame = frame.copy()
    frame['alert_episode_start'] = alert_episode_start(frame)
    pairs, _ = attribute_events(ev, mapping_)
    return run_attributes(positive_runs(frame), ev, pairs, mapping_, days, positions_for(frame))


RUN = windows(1, range(0, 100), positive=range(40, 52), alert=range(36, 46))  # run interval [40 h, 75 h)


def test_matching_interval_tolerance_and_largest_event():
    at = lambda hours: T+pd.Timedelta(hours=hours)
    row = attributes(RUN, event_frame((at(41), 12001, M13), (at(60), 12001, M5), (at(70), 12001, M5))).iloc[0]
    assert row['class'] == 'M5.0_plus' and row.event_id == 1 and row.matched_events == 3 and row.first_peak == at(41)
    assert not row.edge_match and row.unmatched_reason == ''
    # Half-open with a 5-minute tolerance on both sides.
    assert attributes(RUN, event_frame((at(40)-pd.Timedelta('5min'), 12001, M13))).iloc[0].edge_match
    assert attributes(RUN, event_frame((at(40)-pd.Timedelta('6min'), 12001, M13))).iloc[0]['class'] == 'unmatched'
    assert attributes(RUN, event_frame((at(75)+pd.Timedelta('4min'), 12001, M13))).iloc[0].edge_match
    assert attributes(RUN, event_frame((at(75)+pd.Timedelta('5min'), 12001, M13))).iloc[0]['class'] == 'unmatched'
    # Another region's event and an unnumbered event never match.
    assert attributes(RUN, event_frame((at(50), 12099, X1), (at(50), None, X1))).iloc[0]['class'] == 'unmatched'
    # Lead times: first alert in the run at 40 h, episode from 36 h, first peak at 41 h.
    assert (row.lead_hours, row.lead_from_episode_hours, row.delay_hours) == (1.0, 5.0, 0.0)
    late = attributes(windows(1, range(0, 100), positive=range(40, 52), alert=[45]), event_frame((at(41), 12001, M13))).iloc[0]
    assert late.lead_hours == -4.0 and late.delay_hours == 5.0
    missed = attributes(windows(1, range(0, 100), positive=range(40, 52)), event_frame((at(41), 12001, M13))).iloc[0]
    assert missed.status == 'missed' and pd.isna(missed.lead_hours) and pd.isna(missed.delay_hours)


def test_class_bins_follow_the_issued_class():
    assert class_bin([-5.0, M19, M2, M49, M5, X1, np.nan]).tolist() == ['M1.0_M1.9', 'M1.0_M1.9', 'M2.0_M4.9', 'M2.0_M4.9', 'M5.0_plus',
                                                                       'M5.0_plus', 'unmatched']


def test_unmatched_reasons_are_checked_in_order():
    at = T+pd.Timedelta(hours=50)
    assert attributes(RUN, event_frame(), mapping_=mapping([(2, 12002)], DAYS)).iloc[0].unmatched_reason == 'no_region'
    gap = COVERED-{(T+pd.Timedelta(hours=60)).date()}
    assert attributes(RUN, event_frame(), days=gap).iloc[0].unmatched_reason == 'no_sgas'
    assert attributes(RUN, event_frame(), mapping_=mapping([(2, 12002)], DAYS), days=gap).iloc[0].unmatched_reason == 'no_region'
    assert attributes(RUN, event_frame()).iloc[0].unmatched_reason == 'no_event'
    # A matched event wins over a missing SGAS day.
    assert attributes(RUN, event_frame((at, 12001, M13)), days=gap).iloc[0]['class'] == 'M1.0_M1.9'
    # A region mapped only on a later date of the run interval counts.
    late = mapping([(1, 12001)], [T+pd.Timedelta(days=3)])
    assert attributes(RUN, event_frame(), mapping_=late).iloc[0].unmatched_reason == 'no_event'


def test_onset_lookback_is_72_hours_and_ends_before_the_matching_tolerance():
    start = T+pd.Timedelta(hours=40)
    onset = lambda *rows, **kw: attributes(RUN, event_frame(*rows), **kw).iloc[0].onset
    assert onset() == 'first_event'
    assert onset((start-pd.Timedelta('72h'), 12001, M13)) == 'follow_up'
    assert onset((start-pd.Timedelta('72h')-pd.Timedelta('1min'), 12001, M13)) == 'first_event'
    assert onset((start-pd.Timedelta('6min'), 12001, M13)) == 'follow_up'
    assert onset((start-pd.Timedelta('5min'), 12001, M13)) == 'first_event'
    assert onset((start-pd.Timedelta('10h'), 12099, X1)) == 'first_event'
    gap = COVERED-{(start-pd.Timedelta('50h')).date()}
    assert onset(days=gap) == 'unknown'
    assert onset(mapping_=mapping([(2, 12002)], DAYS)) == 'unknown'
    row = attributes(RUN, event_frame((start-pd.Timedelta('100h'), 12001, M13))).iloc[0]
    assert row.onset == 'first_event' and row.hours_since_previous_mx == 100


def test_attributes_never_use_probabilities_and_need_a_disk_position():
    ev = event_frame((T+pd.Timedelta(hours=50), 12001, M13))
    plain = attributes(RUN, ev)
    noisy = attributes(RUN.assign(ensemble=.9), ev)
    assert plain.drop(columns=[]).equals(noisy)
    frame = RUN.copy()
    frame['alert_episode_start'] = alert_episode_start(frame)
    pairs, _ = attribute_events(ev, mapping([(1, 12001)], DAYS))
    with pytest.raises(ValueError, match='disk position'):
        run_attributes(positive_runs(frame), ev, pairs, mapping([(1, 12001)], DAYS), COVERED, positions_for(frame).iloc[:10])


# ---------------------------------------------------------------- differences, reading and protocol

def synthetic_runs(missed_focus, alarmed_focus, n_missed=12, n_alarmed=12):
    rows = []
    for i in range(n_missed+n_alarmed):
        missed = i < n_missed
        focus = (i < missed_focus) if missed else (i-n_missed < alarmed_focus)
        rows.append(dict(harp=i, status='missed' if missed else 'alarmed', windows=3, alarmed_windows=0 if missed else 1,
                         **{'class': 'M1.0_M1.9' if focus else 'M5.0_plus', 'onset': 'first_event' if focus else 'follow_up',
                            'disk': 'cmd_over_60' if focus else 'cmd_0_30'},
                         unmatched_reason='', lead_hours=np.nan if missed else 3.0, lead_from_episode_hours=np.nan if missed else 8.0,
                         delay_hours=np.nan if missed else 0.0))
    return pd.DataFrame(rows)


def test_difference_rows_need_the_minimum_and_a_positive_lower_bound():
    rows = {r['factor']: r for r in difference_rows(synthetic_runs(12, 0), 2022, True, 'true_goes16')}
    assert all(r['condition_met'] and r['difference'] == 1.0 and r['lower'] == 1.0 for r in rows.values())
    rows = {r['factor']: r for r in difference_rows(synthetic_runs(12, 0, n_missed=9), 2022, True, 'true_goes16')}
    assert all(not r['assessable'] and not r['condition_met'] for r in rows.values())
    rows = {r['factor']: r for r in difference_rows(synthetic_runs(6, 6), 2022, True, 'true_goes16')}
    assert all(not r['condition_met'] and r['difference'] == 0 for r in rows.values())
    excluded = synthetic_runs(12, 0).assign(**{'class': 'unmatched'})
    assert next(r for r in difference_rows(excluded, 2022, True, 'x') if r['factor'] == 'class')['missed_classified'] == 0
    leads = pd.DataFrame(lead_rows(synthetic_runs(12, 0), 2022, True, 'x')).set_index(['measure', 'group'])
    assert leads.loc[('lead_hours', 'all'), 'runs'] == 12 and leads.loc[('lead_hours', 'all'), '0_to_6'] == 12
    assert leads.loc[('lead_from_episode_hours', 'all'), '6_to_12'] == 12 and leads.loc[('delay_hours', 'all'), 'q050'] == 0


def test_any_result_falls_in_exactly_one_reading_and_the_acceptance_rule_agrees():
    config = json.loads(CONFIG.read_text())
    rule = config['acceptance_rule']
    assert set(rule) == {'description', 'metric_path', 'op', 'value'} and rule['op'] == '>=' and rule['value'] == 1
    assert [key for key in config['reading'] if key != 'exclusive'] == READINGS == list(OUTCOME)
    seen = set()
    cells = [(factor, year) for factor in FACTORS for year in (2022, 2023)]
    for old_years, flags in itertools.product([False, True], itertools.product([False, True], repeat=len(cells))):
        met = {factor: {year: old_years for year in YEARS} for factor in FACTORS}
        for (factor, year), flag in zip(cells, flags):
            met[factor][year] = flag
        reading = read(met)
        seen.add(reading)
        node = decision(met, YEARS)
        assert (node[rule['metric_path'].split('.')[1]] >= rule['value']) == (OUTCOME[reading] == 'result:goal-met')
        both = [f for f in FACTORS if met[f][2022] and met[f][2023]]
        one = [f for f in FACTORS if met[f][2022] != met[f][2023]]
        expected = {'class': 'E1_near_threshold', 'onset': 'E2_onset', 'disk': 'E3_limb'}[both[0]] if both else \
            'E4_partial' if one else 'E5_timing_stands'
        assert reading == expected
    assert seen == set(READINGS)
    only_old = {factor: {year: year < 2022 for year in YEARS} for factor in FACTORS}
    assert read(only_old) == 'E5_timing_stands'
    assert decision({'class': {2022: True, 2023: True}, 'disk': {2022: True, 2023: True}}, YEARS)['factors_met_in_both_cycle25_years'] == 2


def test_frozen_protocol():
    config = json.loads(CONFIG.read_text())
    fp = json.loads((ROOT/'config/alert-fp-activity-v1.json').read_text())
    disk = json.loads((ROOT/'config/orbital-disk-v1.json').read_text())
    assert config['id'] == 'missed-run-audit-v1' and config['status'].startswith('frozen_before_any')
    assert config['reserved_test_accessed'] is False and config['sgas_issue_dates_before'] == '2024-01-01'
    assert config['years'] == fp['years'] == YEARS and config['alert_fallback_years'] == [2022]
    assert config['population']['windows'] == fp['population']['windows']
    assert config['population']['positive_windows'] == fp['population']['positive_windows']
    for key in ['control', 'control_report_sha256', 'table', 'table_report_sha256', 'sgas_directory', 'sgas_manifest_sha256',
                'mapping_directory', 'mapping_manifest_sha256']:
        assert config['evidence'][key] == fp['evidence'][key]
    for key in ['srs_directory', 'srs_manifest_sha256', 'pipeline_protocol_sha256']:
        assert config['evidence'][key] == disk['evidence'][key]
    assert config['sources']['srs_counts'] == {'products': disk['sources']['counts']['srs_products'],
                                               'rows': disk['sources']['counts']['srs_rows']}
    assert config['factors']['disk']['bins']+[config['factors']['disk']['excluded_bin']] == disk['features']['disk']['bands']
    for name, path in [('pipeline_protocol', 'pipeline_protocol_sha256'), ('operating_point', 'operating_point_sha256')]:
        assert digest(ROOT/config['evidence'][name]) == config['evidence'][path]
    runs, alarmed = config['population']['positive_runs'], config['population']['alarmed_positive_runs']
    assert set(runs) == set(alarmed) == {str(y) for y in YEARS} and all(alarmed[y] <= runs[y] for y in runs)
    assert config['bootstrap'] == {'draws': 1000, 'seed': 24, 'cluster': 'harp', 'quantiles': [0.025, 0.975]}
    assert all(value == 0 for value in config['budget'].values())
    check_protocol(config)
    for path in [CONFIG, ROOT/'scripts/audit_missed_runs.py', Path(__file__)]:
        assert not set(path.read_text()) & {chr(0x2013), chr(0x2014)}


# ---------------------------------------------------------------- end to end on synthetic sources

def synthetic_year(year):
    """Twelve missed runs with M1.3 first events near the east limb, twelve alarmed runs with M6.0 follow-ups near the
    centre, one run of a HARP without a NOAA number, one without an SGAS event and one matched only within the tolerance."""
    start = pd.Timestamp(f'{year}-03-02', tz='UTC')
    parts = []
    for harp in [*MISSED, *ALARMED, 200, 201, 202]:
        alert = range(36, 46) if harp in ALARMED else ()
        parts.append(windows(harp, range(0, 100), positive=range(40, 52), alert=alert, start=start))
    frame = pd.concat(parts, ignore_index=True)
    frame['prediction_end'] = frame.forecast_time+pd.Timedelta('24h')
    frame['ensemble'] = np.where(frame.alert_alarm, .9, .1)
    return frame


def year_events(year):
    start = pd.Timestamp(f'{year}-03-02', tz='UTC')
    rows = [(start+pd.Timedelta(hours=60), harp-100+2100, 'M1.3') for harp in MISSED]
    rows += [(start+pd.Timedelta(hours=50), harp-100+2100, 'M6.0') for harp in ALARMED]
    rows += [(start+pd.Timedelta(hours=1), harp-100+2100, 'M1.0') for harp in ALARMED]
    rows += [(start+pd.Timedelta(hours=40)-pd.Timedelta('3min'), 2202, 'M2.0'), (start+pd.Timedelta(hours=50), None, 'X1.0')]
    products = {}
    for peak, region, xray in rows:
        products.setdefault(f'{peak.normalize()+pd.Timedelta("1D"):%Y-%m-%d}', []).append((*clocks(peak), '' if region is None else str(region), xray))
    for offset in range(-4, 6):
        products.setdefault(f'{start+pd.Timedelta(days=offset+1):%Y-%m-%d}', [])
    return products


def build(tmp_path, years=(2022, 2023), fallback=(2022,)):
    control, table, sgas, srs, mapdir = (tmp_path/name for name in ['control', 'table', 'sgas', 'srs', 'map'])
    for directory in [table/'shards', srs, mapdir]:
        directory.mkdir(parents=True)
    hashes, frames, products, srs_records, map_records, srs_rows = {}, {}, {}, [], [], 0
    for year in years:
        (control/str(year)).mkdir(parents=True)
        frames[year] = synthetic_year(year)
        frames[year].to_parquet(control/str(year)/'predictions.parquet', index=False)
        thresholds = {'watch': {'threshold': .05}, 'alert': {'threshold': .5, 'fallback': year in fallback}}
        (control/str(year)/'thresholds.json').write_text(json.dumps(thresholds))
        for name in ['predictions.parquet', 'thresholds.json']:
            hashes[f'{year}/{name}'] = digest(control/str(year)/name)
        products.update(year_events(year))
        start = pd.Timestamp(f'{year}-03-02', tz='UTC')
        days = [start+pd.Timedelta(days=d) for d in range(-4, 6)]
        for day in days:
            issued = day+pd.Timedelta('30min')
            rows = [(f'{h:04d}', 'N10E80', 100) for h in [harp-100+2100 for harp in MISSED]]
            rows += [(f'{h:04d}', 'N10E10', 100) for h in [harp-100+2100 for harp in ALARMED]]
            name = f'{issued:%Y%m%d}SRS.txt'
            (srs/name).write_text(srs_text(issued, rows))
            srs_rows += len(rows)
            srs_records.append({'date': f'{issued:%Y-%m-%d}', 'file': name, 'status': 'ok', 'sha256': digest(srs/name),
                                'issued_utc': issued.isoformat()})
        harps = [*MISSED, *ALARMED, 201, 202]
        keywords = [{'name': 'HARPNUM', 'values': [str(h) for h in harps for _ in days]},
                    {'name': 'T_REC', 'values': [f'{d:%Y.%m.%d}_00:00:00_TAI' for _ in harps for d in days]},
                    {'name': 'NOAA_ARS', 'values': [str(h-100+12100) for h in harps for _ in days]}]
        (mapdir/f'{year}03.json').write_text(json.dumps({'keywords': keywords}))
        map_records.append({'month': f'{year}-03', 'file': f'{year}03.json', 'status': 'ok', 'sha256': digest(mapdir/f'{year}03.json')})
    write_sgas(sgas, products)
    (control/'report.json').write_text(json.dumps({'artifact_hashes': hashes}))
    (srs/'manifest.json').write_text(json.dumps({'period': ['2010-05-01', '2023-12-31'], 'records': srs_records}))
    (mapdir/'manifest.json').write_text(json.dumps({'period': ['2010-05-01', '2023-12-31'], 'records': map_records,
                                                    'http_fallback_months': 0}))
    pd.concat(frames.values(), ignore_index=True)[['harp', 'forecast_time', 'target']].to_parquet(table/'shards/a.parquet', index=False)
    shard = table/'shards/a.parquet'
    (table/'report.json').write_text(json.dumps({'shards': [{'file': 'a.parquet', 'bytes': shard.stat().st_size, 'sha256': digest(shard)}]}))
    config = json.loads(CONFIG.read_text())
    config['evidence'].update(control=str(control), control_report_sha256=digest(control/'report.json'), table=str(table),
                              table_report_sha256=digest(table/'report.json'), sgas_directory=str(sgas),
                              sgas_manifest_sha256=digest(sgas/'manifest.json'), srs_directory=str(srs),
                              srs_manifest_sha256=digest(srs/'manifest.json'), mapping_directory=str(mapdir),
                              mapping_manifest_sha256=digest(mapdir/'manifest.json'))
    config['sources']['srs_counts'] = {'products': len(srs_records), 'rows': srs_rows}
    config.update(years=list(years), alert_fallback_years=list(fallback))
    config['population'].update(windows={str(y): len(f) for y, f in frames.items()},
                                positive_windows={str(y): int(f.target.sum()) for y, f in frames.items()},
                                positive_runs={str(y): 27 for y in years}, alarmed_positive_runs={str(y): 12 for y in years})
    path = tmp_path/'config.json'
    path.write_text(json.dumps(config))
    return path, config, control, sgas, srs


def rewrite(path, config):
    path.write_text(json.dumps(config))
    return path


def test_synthetic_run_matches_counts_and_writes_the_reading(tmp_path):
    path, config, control, _, _ = build(tmp_path)
    assert not list(control.rglob('models.joblib'))
    result, differences = run(path, tmp_path/'out')
    runs = pd.read_parquet(tmp_path/'out/runs_2022.parquet').set_index('harp')
    assert runs.loc[list(MISSED), 'class'].eq('M1.0_M1.9').all() and runs.loc[list(ALARMED), 'class'].eq('M5.0_plus').all()
    assert runs.loc[list(MISSED), 'onset'].eq('first_event').all() and runs.loc[list(ALARMED), 'onset'].eq('follow_up').all()
    assert runs.loc[list(MISSED), 'disk'].eq('cmd_over_60').all() and runs.loc[list(ALARMED), 'disk'].eq('cmd_0_30').all()
    # E80 at 00:00 rotated by 16 hours at 13.2 degrees per day.
    assert runs.loc[100, 'abs_cmd_deg'] == pytest.approx(80-13.2*16/24) and runs.loc[100, 'disk_side'] == 'east'
    assert runs.loc[200, 'unmatched_reason'] == 'no_region' and runs.loc[200, 'onset'] == 'unknown'
    assert runs.loc[201, 'unmatched_reason'] == 'no_event' and runs.loc[201, 'disk'] == 'no_srs_location'
    assert runs.loc[202, 'class'] == 'M2.0_M4.9' and runs.loc[202, 'edge_match']
    assert runs.loc[112, 'lead_hours'] == 10 and runs.loc[112, 'lead_from_episode_hours'] == 14 and runs.loc[112, 'delay_hours'] == 0
    bins = pd.read_csv(tmp_path/'out/bins.csv').set_index(['year', 'factor', 'bin', 'status'])
    assert bins.loc[(2022, 'class', 'M1.0_M1.9', 'missed'), 'runs'] == 12
    assert bins.loc[(2022, 'class', 'M1.0_M1.9', 'missed'), 'share_of_classified'] == pytest.approx(12/13)
    assert bins.loc[(2022, 'class', 'unmatched', 'missed'), 'runs'] == 2
    assert bins.loc[(2022, 'class', 'M1.0_M1.9', 'missed'), 'positive_windows'] == 144
    assert bins.loc[(2022, 'unmatched_reason', 'no_region', 'missed'), 'runs'] == 1
    assert bins.loc[(2022, 'class', 'M5.0_plus', 'alarmed'), 'alarmed_positive_windows'] == 12*6
    near = differences.set_index(['year', 'factor']).loc[(2022, 'class')]
    assert near.missed_classified == 13 and near.alarmed_classified == 12 and near.difference == pytest.approx(12/13)
    assert near.lower > 0 and near.condition_met and near.class_scale == 'true_goes16'
    leads = pd.read_csv(tmp_path/'out/lead_times.csv').set_index(['year', 'measure', 'group'])
    assert leads.loc[(2023, 'lead_hours', 'all'), 'runs'] == 12 and leads.loc[(2023, 'lead_hours', 'all'), '6_to_12'] == 12
    assert result['reading'] == 'E1_near_threshold' and result['outcome_label'] == 'result:goal-met'
    assert result['decision']['factors_met_in_both_cycle25_years'] == 3
    assert result['decision']['factors_met_in_both_cycle25_years_list'] == ['class', 'onset', 'disk']
    assert result['event_attribution'] == {'single': 74, 'multiple': 0, 'unmapped': 0, 'no_region': 2}
    assert result['runs']['2022'] == dict(positive_runs=27, alarmed=12, missed=15, matched=25, edge_matches=1, several_matched_events=0)
    assert result['model_fits'] == 0 and result['downloads'] == 0 and result['reserved_test_accessed'] is False
    assert result['sgas_used_as_feature'] is False and result['srs_used_as_feature'] is False
    assert result['protocol_sha256'] == digest(path) and result['selections_sha256'] == digest(tmp_path/'out/selections.json')
    stored = json.loads((tmp_path/'out/report.json').read_text())
    node = stored
    for part in config['acceptance_rule']['metric_path'].split('.'):
        node = node[part]
    assert isinstance(node, int) and not isinstance(node, bool)
    assert stored['artifact_hashes']['selections.json'] == stored['selections_sha256']
    with pytest.raises(FileExistsError):
        run(path, tmp_path/'out')


def test_phase_one_files_are_fixed_before_labels_and_do_not_depend_on_them(tmp_path):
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
    for name in ['events.parquet', 'event_harps.parquet', 'windows_2022.parquet', 'windows_2023.parquet']:
        first = pd.read_parquet(tmp_path/'first'/name)
        assert first.equals(pd.read_parquet(tmp_path/'second'/name))
        assert not {'target', 'ensemble'} & set(first.columns)
    assert not (tmp_path/'second/report.json').exists()


def test_changed_inputs_counts_and_protocol_are_refused(tmp_path):
    path, config, control, sgas, srs = build(tmp_path)
    for change in [lambda c: c['factors']['class']['bins'].reverse(),
                   lambda c: c['factors']['onset'].update(lookback_hours=48),
                   lambda c: c['factors']['disk'].update(focus_bin='cmd_30_60'),
                   lambda c: c['matching'].update(tolerance_minutes=10),
                   lambda c: c['reading_parameters'].update(minimum_classified_runs_per_status=5),
                   lambda c: c['lead_time'].update(bins=['below_0', 'above_0']),
                   lambda c: c['bootstrap'].update(draws=500),
                   lambda c: c['budget'].update(model_fits=1),
                   lambda c: c['budget'].update(new_thresholds=1),
                   lambda c: c.update(sgas_issue_dates_before='2025-01-01'),
                   lambda c: c.update(reserved_test_accessed=True),
                   lambda c: c.update(years=[2019, 2022, 2023])]:
        changed = json.loads(path.read_text())
        change(changed)
        with pytest.raises(ValueError):
            run(rewrite(tmp_path/'changed.json', changed), tmp_path/'never')
        assert not (tmp_path/'never').exists()
    for key, value in [('positive_runs', 26), ('alarmed_positive_runs', 13)]:
        wrong = json.loads(path.read_text())
        wrong['population'][key]['2023'] = value
        with pytest.raises(ValueError, match='Positive runs'):
            run(rewrite(tmp_path/'runs.json', wrong), tmp_path/f'runs_{key}')
        assert not (tmp_path/f'runs_{key}/report.json').exists()
    wrong = json.loads(path.read_text())
    wrong['alert_fallback_years'] = []
    with pytest.raises(ValueError, match='fallback'):
        run(rewrite(tmp_path/'fallback.json', wrong), tmp_path/'fallback')
    wrong = json.loads(path.read_text())
    wrong['sources']['srs_counts']['rows'] += 1
    with pytest.raises(ValueError, match='SRS'):
        run(rewrite(tmp_path/'srs.json', wrong), tmp_path/'srs_out')
    first = sorted(sgas.glob('*SGAS.txt'))[0]
    first.write_text(first.read_text()+'x')
    with pytest.raises(ValueError, match='SGAS file changed'):
        run(path, tmp_path/'sgas_out')
    (control/'2023/thresholds.json').write_text(json.dumps({'watch': {'threshold': .05}, 'alert': {'threshold': .4, 'fallback': False}}))
    with pytest.raises(ValueError, match='Input changed'):
        run(path, tmp_path/'retuned')
    assert not (tmp_path/'retuned').exists()


def test_reserved_years_and_sources_are_refused(tmp_path):
    path, config, _, sgas, srs = build(tmp_path)
    for years in [[2022, 2023, 2024], [2025]]:
        config['years'] = years
        with pytest.raises(ValueError, match='reserved'):
            run(rewrite(tmp_path/'reserved.json', config), tmp_path/'reserved')
        assert not (tmp_path/'reserved').exists()
    path, config, _, sgas, srs = build(tmp_path/'b')
    manifest = json.loads((srs/'manifest.json').read_text())
    manifest['records'].append({'date': '2024-01-02', 'file': 'missing.txt', 'status': 'ok', 'sha256': '0',
                                'issued_utc': '2024-01-02T00:30:00+00:00'})
    (srs/'manifest.json').write_text(json.dumps(manifest))
    config['evidence']['srs_manifest_sha256'] = digest(srs/'manifest.json')
    with pytest.raises(ValueError, match='2024-01-01'):
        run(rewrite(tmp_path/'b/reserved.json', config), tmp_path/'b/out')
    assert not (tmp_path/'b/out').exists()
    path, config, _, sgas, srs = build(tmp_path/'c')
    manifest = json.loads((sgas/'manifest.json').read_text())
    manifest['period'][1] = '2024-12-31'
    (sgas/'manifest.json').write_text(json.dumps(manifest))
    config['evidence']['sgas_manifest_sha256'] = digest(sgas/'manifest.json')
    with pytest.raises(ValueError, match='reserved'):
        run(rewrite(tmp_path/'c/reserved.json', config), tmp_path/'c/out')
    assert not (tmp_path/'c/out').exists()
