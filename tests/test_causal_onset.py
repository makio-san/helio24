import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.audit_causal_onset import (OUTCOME, READINGS, check_protocol, decision, difference_row, load_sgas_products, read,
                                        run, window_states)
from scripts.audit_missed_runs import alert_episode_start, positive_runs

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/causal-onset-audit-v1.json'
RUN_AUDIT = ROOT/'config/missed-run-audit-v1.json'
YEARS = [2014, 2015, 2016, 2017, 2022, 2023]
MISSED, ALARMED = range(100, 112), range(112, 124)
NO_MAP = 200
H = pd.Timedelta('1h')
WATCH, ALERT = .1, .4


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def noaa(harp):
    return harp-100+12100


def sgas_text(issued, rows):
    """One synthetic SGAS product in the fixed-width layout; rows are (begin, max, end, region, xray)."""
    lines = [':Product: SGAS.txt', f':Issued: {issued:%Y %b %d %H%M} UTC', 'A.  Energetic Events',
             'Begin  Max  End  Rgn   Loc   Xray  Op 245MHz 10cm   Sweep']
    lines += [f' {b} {m} {e}  {r:>4} S15E40 {x:<4}  Sf' for b, m, e, r, x in rows] or ['None']
    lines += ['B.  Proton Events:  None', 'E.  Daily Indices: 10 cm 135  SSN 108  Afr/Ap 004/004   X-ray Background B5.0']
    return '\n'.join(lines)+'\n'


def write_sgas(directory, products):
    """products: {issue time: rows}; returns the manifest records."""
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    for issued, rows in sorted(products.items()):
        name = f'{issued:%Y%m%d%H%M}SGAS.txt'
        (directory/name).write_text(sgas_text(issued, rows))
        records.append({'date': f'{issued:%Y-%m-%d}', 'file': name, 'status': 'ok', 'sha256': digest(directory/name),
                        'issued_utc': issued.isoformat()})
    (directory/'manifest.json').write_text(json.dumps({'period': ['2010-05-01', '2023-12-31'], 'records': records}))
    return records


def region(harp):
    return f'{noaa(harp)-10000:04d}'


# ---------------------------------------------------------------- causal state

def mapping_frame(harps, days):
    return pd.DataFrame([{'harp': h, 'date': d.date(), 'noaa': noaa(h)} for h in harps for d in days])


def test_causal_state_uses_only_products_issued_30_minutes_before_and_never_encodes_absence_as_quiet(tmp_path):
    t = pd.Timestamp('2022-03-05 03:00', tz='UTC')
    # 101: M event issued 20 minutes before t (not yet available); 102: M event issued 40 minutes before t;
    # 103: C event only; 104: M event issued 80 hours before t (outside the 75-hour span); 200: no NOAA number.
    products = {t-pd.Timedelta('20min'): [('0100', '0105', '0110', region(101), 'M2.0')],
                t-pd.Timedelta('40min'): [('0100', '0105', '0110', region(102), 'M1.0'), ('0200', '0205', '0210', region(103), 'C5.0')],
                t-pd.Timedelta('80h'): [('0100', '0105', '0110', region(104), 'X1.0')]}
    write_sgas(tmp_path, products)
    reports, events, problems = load_sgas_products(tmp_path)
    harps = [101, 102, 103, 104, NO_MAP]
    frame = pd.DataFrame({'harp': harps, 'forecast_time': [t]*5, 'ensemble': [.05, .2, .5, .05, .05],
                          'alert_alarm': [False, False, True, False, False]})
    days = [t-pd.Timedelta(days=d) for d in range(5)]
    chosen = {'watch': {'threshold': WATCH}, 'alert': {'threshold': ALERT}}
    states = window_states(frame, mapping_frame(harps[:4], days), reports, events, chosen)
    assert states.causal_state.tolist() == ['causal_quiet', 'causal_active', 'causal_quiet', 'causal_quiet', 'no_history']
    assert states.reg_mx_3d.isna().tolist() == [False, False, False, False, True]
    assert states.watch_on.tolist() == [False, True, True, False, False]
    assert states.alert_ratio.tolist() == pytest.approx([.125, .5, 1.25, .125, .125])
    assert not {'target', 'ensemble'} & set(states.columns)
    # Without a product in the last 75 hours the state is no_history, not quiet.
    later = frame.assign(forecast_time=t+pd.Timedelta('80h'))
    days = [t+pd.Timedelta(days=d) for d in range(5)]
    assert set(window_states(later, mapping_frame(harps[:4], days), reports, events, chosen).causal_state) == {'no_history'}


def test_reserved_sgas_records_are_never_opened(tmp_path):
    t = pd.Timestamp('2022-03-05 02:45', tz='UTC')
    write_sgas(tmp_path, {t: [('0100', '0105', '0110', region(101), 'M2.0')]})
    manifest = json.loads((tmp_path/'manifest.json').read_text())
    manifest['records'] += [{'date': '2024-01-01', 'file': 'missing.txt', 'status': 'ok', 'sha256': '0', 'issued_utc': '2024-01-01T02:45:00+00:00'},
                            {'date': '2023-12-31', 'file': 'late.txt', 'status': 'ok', 'sha256': '0', 'issued_utc': '2024-01-01T00:10:00+00:00'}]
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    reports, events, problems = load_sgas_products(tmp_path)
    assert problems['skipped_reserved'] == 2 and len(reports) == 1 and len(events) == 1
    bad = tmp_path/f'{t:%Y%m%d%H%M}SGAS.txt'
    bad.write_text(sgas_text(pd.Timestamp('2024-01-02 02:45', tz='UTC'), []))
    manifest['records'][0]['sha256'] = digest(bad)
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='reserved'):
        load_sgas_products(tmp_path)
    bad.write_text('changed')
    with pytest.raises(ValueError, match='SGAS file changed'):
        load_sgas_products(tmp_path)


# ---------------------------------------------------------------- shares, routes and readings

def synthetic_runs(quiet_missed, quiet_alarmed, reached, n=12):
    rows = []
    for i in range(n):
        rows.append(dict(harp=i, status='missed', causal_state='causal_quiet' if i < quiet_missed else 'causal_active',
                         watch_reached=i < reached, windows=1, alarmed_windows=0))
        rows.append(dict(harp=100+i, status='alarmed', causal_state='causal_quiet' if i < quiet_alarmed else 'causal_active',
                         watch_reached=True, windows=1, alarmed_windows=1))
    rows.append(dict(harp=500, status='missed', causal_state='no_history', watch_reached=False, windows=1, alarmed_windows=0))
    return pd.DataFrame(rows)


def test_difference_needs_the_minimum_and_a_positive_lower_bound_and_excludes_no_history():
    row = difference_row(synthetic_runs(12, 0, 6), 2022, True)
    assert row['missed_classified'] == 12 and row['difference'] == 1 and row['condition_met']
    assert row['missed_causal_quiet'] == 12 and row['watch_share'] == .5 and row['route'] == 'threshold'
    assert difference_row(synthetic_runs(12, 0, 5), 2022, True)['route'] == 'input'
    assert not difference_row(synthetic_runs(6, 6, 6), 2022, True)['condition_met']
    small = difference_row(synthetic_runs(9, 0, 9, n=9), 2022, True)
    assert not small['assessable'] and not small['condition_met']
    empty = difference_row(synthetic_runs(0, 0, 0), 2022, True)
    assert empty['watch_share'] is None and empty['route'] is None and not empty['condition_met']


def test_any_result_falls_in_exactly_one_reading_and_the_acceptance_rule_agrees():
    config = json.loads(CONFIG.read_text())
    assert list(OUTCOME) == READINGS == [key for key in config['reading'] if key != 'exclusive']
    seen = set()
    for m22, m23 in itertools.product([False, True], repeat=2):
        for r22, r23 in itertools.product(['threshold', 'input', None], repeat=2):
            met, routes = {2022: m22, 2023: m23}, {2022: r22, 2023: r23}
            reading = read(met, routes)
            assert reading in READINGS
            seen.add(reading)
            result = decision(met, routes, {}, YEARS)
            assert (result['causal_onset_with_agreed_route'] >= config['acceptance_rule']['value']) \
                == (OUTCOME[reading] == 'result:goal-met')
            if m22 and m23 and r22 == r23 == 'threshold':
                assert reading == 'Q1_threshold_route'
            elif m22 and m23 and r22 == r23 == 'input':
                assert reading == 'Q2_input_route'
            elif m22 and m23:
                assert reading == 'Q3_mixed_route'
            elif m22 != m23:
                assert reading == 'Q4_partial'
            else:
                assert reading == 'Q5_no_causal_onset'
    assert seen == set(READINGS)
    # Earlier years never decide the reading.
    assert read({2014: True, 2015: True, 2022: False, 2023: False}, {2014: 'threshold'}) == 'Q5_no_causal_onset'


def test_frozen_protocol():
    config = json.loads(CONFIG.read_text())
    audit = json.loads(RUN_AUDIT.read_text())
    history = json.loads((ROOT/'config/activity-history-v1.json').read_text())
    assert config['id'] == 'causal-onset-audit-v1' and config['status'].startswith('frozen_before_any')
    assert config['reserved_test_accessed'] is False and config['sgas_issue_dates_before'] == '2024-01-01'
    assert config['years'] == audit['years'] == YEARS and config['alert_fallback_years'] == audit['alert_fallback_years'] == [2022]
    for key in ['windows', 'positive_windows', 'positive_runs', 'alarmed_positive_runs']:
        assert config['population'][key] == audit['population'][key]
    for key in ['control', 'control_report_sha256', 'table', 'table_report_sha256', 'sgas_directory', 'sgas_manifest_sha256',
                'mapping_directory', 'mapping_manifest_sha256', 'pipeline_protocol', 'pipeline_protocol_sha256', 'operating_point',
                'operating_point_sha256', 'probability_column']:
        assert config['evidence'][key] == audit['evidence'][key]
    assert config['evidence']['sgas_directory'] == history['evidence']['sgas_directory']
    assert config['evidence']['mapping_directory'] == history['evidence']['mapping_directory']
    assert 't - 30 minutes' in history['availability_rule'] and '3d = 75 h' in history['availability_rule']
    for name in ['run_audit_protocol', 'history_protocol', 'pipeline_protocol', 'operating_point']:
        assert digest(ROOT/config['evidence'][name]) == config['evidence'][f'{name}_sha256']
    assert config['acceptance_rule']['metric_path'] == 'decision.causal_onset_with_agreed_route'
    assert config['acceptance_rule']['op'] == '>=' and config['acceptance_rule']['value'] == 1
    assert all(value == 0 for value in config['budget'].values())
    check_protocol(config)
    for path in [CONFIG, ROOT/'scripts/audit_causal_onset.py', Path(__file__)]:
        assert not set(path.read_text()) & {chr(0x2013), chr(0x2014)}
    text = (ROOT/'scripts/audit_causal_onset.py').read_text()
    assert 'models.joblib' not in text.replace("models.joblib is never", '') and 'm72' not in text


# ---------------------------------------------------------------- end to end on synthetic sources

REACH = {2022: 8, 2023: 8}


def synthetic_year(year, reach):
    """Twelve missed causal_quiet runs (the first `reach` reach the watch tier, one of them only in the 24 hours before the run),
    twelve alarmed causal_active runs and one missed run of a HARP without a NOAA number (no_history)."""
    start = pd.Timestamp(f'{year}-03-03 12:00', tz='UTC')
    parts = []
    for harp in [*MISSED, *ALARMED, NO_MAP]:
        hours = range(-48, 25)
        frame = pd.DataFrame({'harp': harp, 'forecast_time': [start+h*H for h in hours]})
        frame['target'] = [int(0 <= h < 6) for h in hours]
        ensemble = np.full(len(frame), .01)
        positive = frame.target.eq(1).to_numpy()
        if harp in ALARMED:
            ensemble[positive] = .6
        elif harp in MISSED and harp-100 < reach-1:
            ensemble[positive] = .2
        elif harp in MISSED and harp-100 == reach-1:
            ensemble[positive] = .05
            ensemble[[i for i, h in enumerate(hours) if h == -10]] = .2
        else:
            ensemble[positive] = .05
        frame['ensemble'] = ensemble
        parts.append(frame)
    frame = pd.concat(parts, ignore_index=True)
    frame['forecast_time'] = pd.to_datetime(frame.forecast_time, utc=True).astype('datetime64[ns, UTC]')
    frame['alert_alarm'] = frame.ensemble.ge(ALERT)
    frame['prediction_end'] = frame.forecast_time+pd.Timedelta('24h')
    frame['missing_fraction'] = 0.0
    return frame, start


def stored_runs(frame):
    ordered = frame.sort_values(['harp', 'forecast_time']).reset_index(drop=True)
    ordered['alert_episode_start'] = alert_episode_start(ordered)
    runs = positive_runs(ordered)
    runs['onset'] = np.where(runs.harp.eq(NO_MAP), 'unknown', np.where(runs.status.eq('missed'), 'first_event', 'follow_up'))
    return runs


def build(tmp_path, years=(2022, 2023), fallback=(2022,), reach=None):
    reach = reach or REACH
    control, table, audit, sgas, mapdir = (tmp_path/name for name in ['control', 'table', 'audit', 'sgas', 'map'])
    for directory in [control, table/'shards', audit, mapdir]:
        directory.mkdir(parents=True)
    hashes, audit_hashes, frames, products, map_records = {}, {}, {}, {}, []
    for year in years:
        frame, start = synthetic_year(year, reach[year])
        frames[year] = frame
        (control/str(year)).mkdir()
        frame.to_parquet(control/str(year)/'predictions.parquet', index=False)
        (control/str(year)/'thresholds.json').write_text(json.dumps({'watch': {'threshold': WATCH},
                                                                      'alert': {'threshold': ALERT, 'fallback': year in fallback}}))
        for name in ['predictions.parquet', 'thresholds.json']:
            hashes[f'{year}/{name}'] = digest(control/str(year)/name)
        stored_runs(frame).to_parquet(audit/f'runs_{year}.parquet', index=False)
        audit_hashes[f'runs_{year}.parquet'] = digest(audit/f'runs_{year}.parquet')
        # Daily products at 02:45; alarmed regions have an M event in the product two days before the run, all regions a C event.
        for offset in range(-6, 3):
            issued = start.normalize()+pd.Timedelta(days=offset)+pd.Timedelta('2h45min')
            rows = [('0100', '0105', '0110', region(h), 'C2.0') for h in MISSED]
            if offset == -1:
                rows += [('0300', '0305', '0310', region(h), 'M1.5') for h in ALARMED]
            products[issued] = rows
        days = pd.date_range(start.normalize()-pd.Timedelta('3D'), start.normalize()+pd.Timedelta('2D'), freq='D')
        harps = [*MISSED, *ALARMED]
        keywords = [{'name': 'HARPNUM', 'values': [str(h) for h in harps for _ in days]},
                    {'name': 'T_REC', 'values': [f'{d:%Y.%m.%d}_00:00:00_TAI' for _ in harps for d in days]},
                    {'name': 'NOAA_ARS', 'values': [str(noaa(h)) for h in harps for _ in days]}]
        (mapdir/f'{year}03.json').write_text(json.dumps({'keywords': keywords}))
        map_records.append({'month': f'{year}-03', 'file': f'{year}03.json', 'status': 'ok', 'sha256': digest(mapdir/f'{year}03.json')})
    write_sgas(sgas, products)
    (control/'report.json').write_text(json.dumps({'artifact_hashes': hashes}))
    run_audit_sha = json.loads(CONFIG.read_text())['evidence']['run_audit_protocol_sha256']
    (audit/'report.json').write_text(json.dumps({'protocol_sha256': run_audit_sha, 'artifact_hashes': audit_hashes}))
    (mapdir/'manifest.json').write_text(json.dumps({'period': ['2010-05-01', '2023-12-31'], 'records': map_records,
                                                    'http_fallback_months': 0}))
    labels = pd.concat(frames.values(), ignore_index=True)[['harp', 'forecast_time', 'target']]
    labels.to_parquet(table/'shards/a.parquet', index=False)
    shard = table/'shards/a.parquet'
    (table/'report.json').write_text(json.dumps({'shards': [{'file': 'a.parquet', 'bytes': shard.stat().st_size, 'sha256': digest(shard)}]}))
    config = json.loads(CONFIG.read_text())
    config['evidence'].update(control=str(control), control_report_sha256=digest(control/'report.json'), table=str(table),
                              table_report_sha256=digest(table/'report.json'), run_audit=str(audit),
                              run_audit_report_sha256=digest(audit/'report.json'), sgas_directory=str(sgas),
                              sgas_manifest_sha256=digest(sgas/'manifest.json'), mapping_directory=str(mapdir),
                              mapping_manifest_sha256=digest(mapdir/'manifest.json'))
    config.update(years=list(years), alert_fallback_years=list(fallback))
    config['population'].update(windows={str(y): len(f) for y, f in frames.items()},
                                positive_windows={str(y): int(f.target.sum()) for y, f in frames.items()},
                                positive_runs={str(y): 25 for y in years}, alarmed_positive_runs={str(y): 12 for y in years})
    path = tmp_path/'config.json'
    path.write_text(json.dumps(config))
    return path, config, control, audit, sgas


def rewrite(path, config):
    path.write_text(json.dumps(config))
    return path


def test_synthetic_run_counts_states_scores_and_writes_the_reading(tmp_path):
    path, config, control, _, _ = build(tmp_path)
    assert not list(control.rglob('models.joblib'))
    result, differences = run(path, tmp_path/'out')
    runs = pd.read_parquet(tmp_path/'out/runs_2022.parquet').set_index('harp')
    assert runs.loc[list(MISSED), 'causal_state'].eq('causal_quiet').all()
    assert runs.loc[list(ALARMED), 'causal_state'].eq('causal_active').all()
    assert runs.loc[NO_MAP, 'causal_state'] == 'no_history' and runs.loc[NO_MAP, 'status'] == 'missed'
    assert runs.loc[100, 'watch_reached'] and runs.loc[100, 'watch_reached_in_run']
    assert runs.loc[107, 'watch_reached'] and not runs.loc[107, 'watch_reached_in_run']
    assert not runs.loc[108, 'watch_reached'] and runs.loc[108, 'alert_ratio'] == pytest.approx(.05/ALERT)
    assert runs.loc[112, 'alert_ratio'] == pytest.approx(.6/ALERT) and not runs.lookback_truncated.any()
    row = differences.set_index('year').loc[2022]
    assert row.missed_classified == 12 and row.alarmed_classified == 12 and row.difference == 1 and row.lower > 0
    assert row.missed_causal_quiet_watch_reached == 8 and row.watch_share == pytest.approx(8/12) and row.route == 'threshold'
    states = pd.read_csv(tmp_path/'out/states.csv').set_index(['year', 'status', 'causal_state'])
    assert states.loc[(2022, 'missed', 'causal_quiet'), 'runs'] == 12
    assert states.loc[(2022, 'missed', 'causal_quiet'), 'share_of_classified'] == 1
    assert states.loc[(2022, 'missed', 'no_history'), 'runs'] == 1
    assert states.loc[(2022, 'missed', 'causal_quiet'), 'share_of_status'] == pytest.approx(12/13)
    scores = pd.read_csv(tmp_path/'out/score_scale.csv').set_index(['year', 'status', 'causal_state'])
    quiet = scores.loc[(2023, 'missed', 'causal_quiet')]
    assert quiet.watch_reached == 8 and quiet.watch_reached_in_run == 7 and quiet['0.50_to_0.75'] == 7 and quiet['0.75_to_1.00'] == 0
    assert quiet['below_0.25'] == 5 and scores.loc[(2023, 'alarmed', 'causal_active'), '1.00_and_above'] == 12
    agreement = pd.read_csv(tmp_path/'out/agreement.csv').set_index(['year', 'status', 'onset'])
    assert agreement.loc[(2022, 'missed', 'first_event'), 'causal_quiet'] == 12
    assert agreement.loc[(2022, 'missed', 'unknown'), 'no_history'] == 1
    assert agreement.loc[(2022, 'alarmed', 'follow_up'), 'agreement_share'] == 1
    tiers = pd.read_csv(tmp_path/'out/control.csv').set_index(['year', 'tier'])
    assert tiers.loc[(2022, 'alert'), 'missed_positive_runs'] == 13 and tiers.loc[(2022, 'watch'), 'missed_positive_runs'] == 6
    assert tiers.loc[(2022, 'alert'), 'precision'] == 1 and bool(tiers.loc[(2022, 'alert'), 'fallback'])
    assert result['reading'] == 'Q1_threshold_route' and result['outcome_label'] == 'result:goal-met'
    assert result['decision']['route_by_year'] == {'2022': 'threshold', '2023': 'threshold'}
    assert result['runs']['2022'] == dict(positive_runs=25, alarmed=12, missed=13, causal_quiet=12, causal_active=12, no_history=1,
                                          lookback_truncated=0)
    assert result['model_fits'] == 0 and result['downloads'] == 0 and result['new_thresholds'] == 0
    assert result['reserved_test_accessed'] is False and result['retrospective_onset_used_for_bins'] is False
    assert result['protocol_sha256'] == digest(path) and result['selections_sha256'] == digest(tmp_path/'out/selections.json')
    stored = json.loads((tmp_path/'out/report.json').read_text())
    node = stored
    for part in config['acceptance_rule']['metric_path'].split('.'):
        node = node[part]
    assert node == 1 and isinstance(node, int) and not isinstance(node, bool)
    assert stored['artifact_hashes']['selections.json'] == stored['selections_sha256']
    with pytest.raises(FileExistsError):
        run(path, tmp_path/'out')


def test_routes_follow_the_watch_share(tmp_path):
    path, _, _, _, _ = build(tmp_path/'a', reach={2022: 5, 2023: 5})
    assert run(path, tmp_path/'a/out')[0]['reading'] == 'Q2_input_route'
    path, _, _, _, _ = build(tmp_path/'b', reach={2022: 8, 2023: 5})
    result, _ = run(path, tmp_path/'b/out')
    assert result['reading'] == 'Q3_mixed_route' and result['decision']['causal_onset_with_agreed_route'] == 0


def test_retrospective_onset_never_changes_a_causal_bin_or_the_reading(tmp_path):
    path, config, _, audit, _ = build(tmp_path)
    first, _ = run(path, tmp_path/'first')
    for year in [2022, 2023]:
        runs = pd.read_parquet(audit/f'runs_{year}.parquet')
        runs['onset'] = np.where(runs.onset.eq('first_event'), 'follow_up', 'first_event')
        runs.to_parquet(audit/f'runs_{year}.parquet', index=False)
    hashes = {f'runs_{y}.parquet': digest(audit/f'runs_{y}.parquet') for y in [2022, 2023]}
    (audit/'report.json').write_text(json.dumps({'protocol_sha256': config['evidence']['run_audit_protocol_sha256'],
                                                 'artifact_hashes': hashes}))
    config['evidence']['run_audit_report_sha256'] = digest(audit/'report.json')
    second, _ = run(rewrite(path, config), tmp_path/'second')
    for name in ['states.csv', 'differences.csv', 'score_scale.csv', 'control.csv']:
        assert (tmp_path/'first'/name).read_text() == (tmp_path/'second'/name).read_text()
    assert (tmp_path/'first/agreement.csv').read_text() != (tmp_path/'second/agreement.csv').read_text()
    assert first['decision'] == second['decision'] and first['reading'] == second['reading']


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
    for name in ['windows_2022.parquet', 'windows_2023.parquet']:
        first = pd.read_parquet(tmp_path/'first'/name)
        assert first.equals(pd.read_parquet(tmp_path/'second'/name))
        assert not {'target', 'ensemble', 'onset', 'status'} & set(first.columns)
    assert not (tmp_path/'second/report.json').exists()


def test_changed_inputs_run_list_and_protocol_are_refused(tmp_path):
    path, config, control, audit, sgas = build(tmp_path)
    for change in [lambda c: c['causal_state']['bins'].reverse(),
                   lambda c: c['causal_state'].update(focus_bin='causal_active'),
                   lambda c: c['causal_state'].update(window_span_hours=27),
                   lambda c: c['causal_state'].update(safety_minutes=0),
                   lambda c: c['score_scale'].update(lookback_hours=48),
                   lambda c: c['reading_parameters'].update(watch_share_bound=.4),
                   lambda c: c['reading_parameters'].update(minimum_classified_runs_per_status=5),
                   lambda c: c['reading_parameters'].update(cycle25_years=[2023]),
                   lambda c: c['bootstrap'].update(draws=500),
                   lambda c: c['budget'].update(model_fits=1),
                   lambda c: c['budget'].update(new_thresholds=1),
                   lambda c: c['budget'].update(downloads=1),
                   lambda c: c.update(sgas_issue_dates_before='2025-01-01'),
                   lambda c: c.update(reserved_test_accessed=True),
                   lambda c: c['evidence'].update(run_audit_protocol_sha256='0'*64),
                   lambda c: c['evidence'].update(history_protocol_sha256='0'*64)]:
        changed = json.loads(path.read_text())
        change(changed)
        with pytest.raises(ValueError):
            run(rewrite(tmp_path/'changed.json', changed), tmp_path/'never')
        assert not (tmp_path/'never').exists()
    for key, value in [('positive_runs', 24), ('alarmed_positive_runs', 13)]:
        wrong = json.loads(path.read_text())
        wrong['population'][key]['2023'] = value
        with pytest.raises(ValueError, match='Positive runs'):
            run(rewrite(tmp_path/'runs.json', wrong), tmp_path/f'runs_{key}')
        assert not (tmp_path/f'runs_{key}/report.json').exists()
    wrong = json.loads(path.read_text())
    wrong['alert_fallback_years'] = []
    with pytest.raises(ValueError, match='fallback'):
        run(rewrite(tmp_path/'fallback.json', wrong), tmp_path/'fallback')
    # A run list that differs from the stored labels and alert state is refused, also with consistent hashes.
    runs = pd.read_parquet(audit/'runs_2023.parquet')
    runs.loc[0, 'status'] = 'alarmed' if runs.loc[0, 'status'] == 'missed' else 'missed'
    runs.to_parquet(audit/'runs_2023.parquet', index=False)
    with pytest.raises(ValueError, match='Input changed: runs_2023'):
        run(path, tmp_path/'list_hash')
    report = json.loads((audit/'report.json').read_text())
    report['artifact_hashes']['runs_2023.parquet'] = digest(audit/'runs_2023.parquet')
    (audit/'report.json').write_text(json.dumps(report))
    edited = json.loads(path.read_text())
    edited['evidence']['run_audit_report_sha256'] = digest(audit/'report.json')
    with pytest.raises(ValueError, match='stored run list'):
        run(rewrite(tmp_path/'list.json', edited), tmp_path/'list_out')
    assert not (tmp_path/'list_out/report.json').exists()
    first = sorted(sgas.glob('*SGAS.txt'))[0]
    first.write_text(first.read_text()+'x')
    with pytest.raises(ValueError, match='SGAS file changed'):
        run(rewrite(tmp_path/'list.json', edited), tmp_path/'sgas_out')
    (control/'2023/thresholds.json').write_text(json.dumps({'watch': {'threshold': .05}, 'alert': {'threshold': .4, 'fallback': False}}))
    with pytest.raises(ValueError, match='Input changed'):
        run(path, tmp_path/'retuned')
    assert not (tmp_path/'retuned').exists()


def test_reserved_years_and_sources_are_refused(tmp_path):
    path, config, _, _, sgas = build(tmp_path)
    for years in [[2022, 2023, 2024], [2025]]:
        config['years'] = years
        with pytest.raises(ValueError, match='reserved'):
            run(rewrite(tmp_path/'reserved.json', config), tmp_path/'reserved')
        assert not (tmp_path/'reserved').exists()
    path, config, _, _, sgas = build(tmp_path/'c')
    manifest = json.loads((sgas/'manifest.json').read_text())
    manifest['period'][1] = '2024-12-31'
    (sgas/'manifest.json').write_text(json.dumps(manifest))
    config['evidence']['sgas_manifest_sha256'] = digest(sgas/'manifest.json')
    with pytest.raises(ValueError, match='reserved'):
        run(rewrite(tmp_path/'c/reserved.json', config), tmp_path/'c/out')
    assert not (tmp_path/'c/out').exists()
