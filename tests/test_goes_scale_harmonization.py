"""Synthetic tests of config/goes-scale-harmonization-v1.json and its runner; no project data, evidence or network is used."""
import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.audit_goes_scale_harmonization as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.goes_scale import (attribute, check_observatories, event_list_dates, event_list_url, harmonized_target,
                                harmonizing_events, parse_xra)
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/goes-scale-harmonization-v1.json'
YEARS = [2022, 2023]
HOUR = pd.Timedelta(hours=1)
CUTOVER = pd.Timestamp('2019-12-09', tz='UTC')
UTC = 'UTC'


def harp_windows(harp, start, hours, positive_hours=()):
    frame = pd.DataFrame({'harp': harp, 'forecast_time': [pd.Timestamp(start, tz=UTC)+int(h)*HOUR for h in hours]})
    frame['target'] = [int(h in set(positive_hours)) for h in hours]
    frame['observation_start'] = frame.forecast_time-12*HOUR
    frame['prediction_end'] = frame.forecast_time+24*HOUR
    frame['label_status'] = np.where(frame.target.eq(1), 'positive', 'negative')
    frame['missing_fraction'] = 0.0
    return frame


def xra_line(number, begin, maximum, end, goes_class, region='', observatory='G15', linked=False, flux='1.2E-03'):
    plus = '+' if linked else ' '
    return f'{number:4d} {plus}     {begin:>5}   {maximum:>5}     {end:>5}  {observatory}  5   XRA  1-8A      {goes_class:<6}  {flux}   {region}'.rstrip()


def event_text(date, lines=()):
    date = pd.Timestamp(date)
    header = [f':Product: {date:%Y%m%d}events.txt', f':Date: {date:%Y %m %d}', '#Event    Begin    Max       End  Obs  Q  Type  Loc/Frq   Particulars       Reg#']
    return '\n'.join([*header, *lines])+'\n'


# HARP 101 (2019-03-03 onward, no relabelled positive) gets an attributed C7.5 event; HARP 102 a C6.9 (below the band);
# HARP 103 straddles the cutover and gets a C8.0 peaking 2019-12-08 20:00; HARP 104 shares its region with HARP 105.
EVENT_DAYS = {
    '2019-03-05': [xra_line(10, '0050', '0100', '0130', 'C7.5', '2700'), xra_line(11, '0300', '0310', '0320', 'C6.9', '2702'),
                   xra_line(12, '0400', '0410', '0420', 'M1.2', '2700')],
    '2019-12-08': [xra_line(20, '1950', '2000', '2030', 'C8.0', '2701')],
    '2019-06-10': [xra_line(30, '1000', '1010', '1020', 'C9.9', '2703'), xra_line(31, '1100', '1110', '1120', 'C9.0'),
                   xra_line(32, '1200', '////', '1220', 'C7.1', '2702')],
}
MAPPING = [(101, '2019.03.05', '12700'), (102, '2019.03.05', '12702'), (103, '2019.12.08', '12701'),
           (104, '2019.06.10', '12703'), (105, '2019.06.10', '12703'), (101, '2019.03.06', 'MISSING')]


def synthetic_development(seed=24):
    """Eight HARPs a year from 2018 to 2023 plus five HARPs that carry the synthetic C7.0 to C9.9 events."""
    rng = np.random.default_rng(seed)
    parts, harp = [], 0
    for year in range(2018, 2024):
        for k in range(8):
            harp += 1
            start = pd.Timestamp(f'{year}-02-01')+pd.Timedelta(days=30*k)
            part = harp_windows(harp, start, range(240), range(100, 124) if k % 2 == 0 else ())
            part['flaring'] = int(k % 2 == 0)
            parts.append(part)
    for number, start in [(101, '2019-03-03'), (102, '2019-03-03'), (103, '2019-12-06'), (104, '2019-06-08'), (105, '2019-06-08')]:
        parts.append(harp_windows(number, start, range(120)).assign(flaring=0))
    table = pd.concat(parts, ignore_index=True)
    values = rng.normal(size=(len(table), len(FEATURE_COLUMNS))).astype(np.float32)
    values[:, 0] += 2*table.target.to_numpy()+table.flaring.to_numpy()
    table = pd.concat([table.drop(columns='flaring'), pd.DataFrame(values, columns=FEATURE_COLUMNS)], axis=1)
    year = table.forecast_time.dt.year
    table['role'] = np.where(year <= 2021, 'train', np.where(year == 2022, 'calibration', 'validation'))
    return table


def mapping_frame():
    frame = pd.DataFrame(MAPPING, columns=['harp', 't_rec', 'noaa'])
    frame['date'] = pd.to_datetime(frame.t_rec, format='%Y.%m.%d').dt.date
    frame = frame[frame.noaa.ne('MISSING')].assign(noaa=lambda f: f.noaa.astype(int))
    return frame[['harp', 'date', 'noaa']]


def fake_fetch(days=None, fail=(), calls=None, size=0):
    days = EVENT_DAYS if days is None else days

    def fetch(url, path):
        if calls is not None:
            calls.append(url)
        date = pd.Timestamp(path.name[:8])
        if f'{date:%Y-%m-%d}' in fail:
            return False, 'HTTP 404'
        text = event_text(date, days.get(f'{date:%Y-%m-%d}', []))
        path.write_text(text+'#'*size)
        return True, None
    return fetch


def population(meta, years):
    out = {}
    for year in years:
        train = annual_fold(runner.blind(meta, year), year)[0]['train']
        before = train.prediction_end.le(CUTOVER)
        out[str(year)] = dict(train_rows=len(train), train_positives=int(train.target.sum()), train_negatives=int(train.target.eq(0).sum()),
                              train_rows_before_cutover=int(before.sum()), train_negatives_before_cutover=int((before & train.target.eq(0)).sum()))
    return out


def stored_thresholds(year):
    return {'watch': {'threshold': 0.2}, 'comparison_recall_0.95': {'threshold': 0.1},
            'alert': {'threshold': 0.6, 'calibration_recall': 0.5, 'calibration_precision': 0.4, 'fallback': year == 2022}}


def stub_fit(calls):
    def fit(base, x, y_train, y_cal):
        calls.append(dict(y_train=np.asarray(y_train).copy(), y_cal=np.asarray(y_cal).copy(),
                          rows={role: len(values) for role, values in x.items()}, columns={role: values.shape[1] for role, values in x.items()}))
        scale = 1+np.asarray(y_train).sum()/1000
        return 1/(1+np.exp(-scale*x['calibration'][:, 0])), 1/(1+np.exp(-scale*x['evaluation'][:, 0])), 2
    return fit


@pytest.fixture(scope='module')
def development():
    return synthetic_development()


@pytest.fixture(scope='module')
def attributed():
    rows = [row for day, lines in EVENT_DAYS.items() for row in parse_xra(event_text(day, lines), pd.Timestamp(day))]
    events = pd.DataFrame(rows)
    events['peak_time'] = pd.to_datetime(events.peak_time, utc=True)
    chosen = attribute(harmonizing_events(events, runner.LOW_TENTHS, runner.HIGH_TENTHS), mapping_frame(), CUTOVER)
    return chosen, chosen[chosen.outcome.eq('attributed')].reset_index(drop=True)


def test_parser_reads_xra_rows_strictly():
    text = event_text('2014-09-03', [
        xra_line(3300, '1320', '1354', '1423', 'M2.5', '2155', flux='6.6E-02'),
        xra_line(3310, '2350', '0005', '0020', 'C7.0', '2157', linked=True),
        xra_line(3320, 'B1200', 'U1210', '1220', 'C9.9'),
        xra_line(3330, '////', '////', '1300', 'C8.1', '2158'),
        '3300       1407   1409      1420  HOL  3   FLA  S14W18    SF      ERU       2152',
        'NO EVENT REPORTS.'])
    rows = parse_xra(text, pd.Timestamp('2014-09-03'))
    assert [r['goes_class'] for r in rows] == ['M2.5', 'C7.0', 'C9.9', 'C8.1']
    assert rows[0]['noaa'] == 12155 and rows[0]['peak_time'] == pd.Timestamp('2014-09-03 13:54', tz=UTC)
    # A maximum before the begin time is on the next UTC day.
    assert rows[1]['peak_time'] == pd.Timestamp('2014-09-04 00:05', tz=UTC) and rows[1]['class_tenths'] == 70
    assert rows[2]['noaa'] is None and rows[2]['peak_time'] == pd.Timestamp('2014-09-03 12:10', tz=UTC)
    assert rows[3]['peak_time'] is None and rows[3]['goes_number'] == 15
    with pytest.raises(ValueError, match='date mismatch'):
        parse_xra(text, pd.Timestamp('2014-09-04'))
    for bad in [xra_line(1, '1320', '1354', '1423', 'C7.5', '2155').replace('1-8A', '0.5-4'),
                xra_line(1, '1320', '1354', '1423', 'C7', '2155'),
                xra_line(1, '1320', '1354', '1423', 'C7.5', 'ABCD'),
                xra_line(1, '1320', '1394', '1423', 'C7.5', '2155'),
                xra_line(1, '1320', '1354', '1423', 'C7.5', '2155', observatory='SVI')]:
        with pytest.raises(ValueError):
            parse_xra(event_text('2014-09-03', [bad]), pd.Timestamp('2014-09-03'))


def test_download_plan_never_reaches_the_cutover_2020_or_the_reserved_period():
    dates = event_list_dates('2010-05-01', '2019-12-08', CUTOVER)
    assert len(dates) == 3509 and dates[0] == pd.Timestamp('2010-05-01') and dates[-1] == pd.Timestamp('2019-12-08')
    assert event_list_url(dates[-1]).endswith('/solar_event_reports/2019/12/20191208events.txt')
    with pytest.raises(ValueError):
        event_list_dates('2010-05-01', '2019-12-09', CUTOVER)
    with pytest.raises(ValueError):
        event_list_dates('2010-05-01', '2020-01-02', '2021-01-01')
    with pytest.raises(ValueError):
        event_list_dates('2024-01-01', '2024-01-05', '2026-01-01')
    for date in ['2020-01-01', '2024-03-01', '2025-06-01']:
        with pytest.raises(ValueError):
            event_list_url(date)


def test_class_band_is_scaled_c70_to_c99_and_equals_true_m10():
    events = pd.DataFrame(parse_xra(event_text('2015-01-02', [
        xra_line(1, '0100', '0110', '0120', 'C6.9', '2255'), xra_line(2, '0200', '0210', '0220', 'C7.0', '2255'),
        xra_line(3, '0300', '0310', '0320', 'C9.9', '2255'), xra_line(4, '0400', '0410', '0420', 'M1.0', '2255'),
        xra_line(5, '0500', '0510', '0520', 'X1.0', '2255'), xra_line(6, '0200', '0210', '0220', 'C7.0', '2255')]),
        pd.Timestamp('2015-01-02')))
    chosen = harmonizing_events(events, runner.LOW_TENTHS, runner.HIGH_TENTHS)
    assert list(chosen.goes_class) == ['C7.0', 'C9.9']
    assert np.isclose(7.0e-6/0.7, 1.0e-5) and runner.FROZEN['xrs_b_scaling_factor'] == 0.7


def test_attribution_outcomes(attributed):
    chosen, used = attributed
    outcome = dict(zip(chosen.goes_class, chosen.outcome))
    assert outcome == {'C7.5': 'attributed', 'C8.0': 'attributed', 'C9.9': 'ambiguous', 'C9.0': 'no_region', 'C7.1': 'no_peak'}
    assert sorted(used.harps.astype(int)) == [101, 103]
    late = chosen.head(1).assign(peak_time=CUTOVER)
    assert attribute(late, mapping_frame(), CUTOVER).outcome.tolist() == ['after_cutover']
    unmapped = chosen.head(1).assign(noaa=12999)
    assert attribute(unmapped, mapping_frame(), CUTOVER).outcome.tolist() == ['unmapped']


def test_harmonized_labels_change_only_negative_training_windows_before_the_cutover(development, attributed):
    _, used = attributed
    meta = development[runner.META]
    train = annual_fold(runner.blind(meta, 2022), 2022)[0]['train']
    target, turned = harmonized_target(train, used, CUTOVER)
    flipped = train[turned]
    # HARP 101: peak 2019-03-05 01:00 lies in [forecast_time, forecast_time + 24 h) for 24 windows.
    one = flipped[flipped.harp.eq(101)]
    assert len(one) == 24 and one.forecast_time.min() == pd.Timestamp('2019-03-04 02:00', tz=UTC)
    # HARP 103: peak 2019-12-08 20:00, but only windows ending at or before the cutover turn positive.
    three = flipped[flipped.harp.eq(103)]
    assert len(three) == 4 and three.prediction_end.max() == CUTOVER
    assert set(flipped.harp) == {101, 103} and (train.target[turned] == 0).all()
    assert (target[~turned] == train.target.to_numpy()[~turned]).all() and target.sum() == train.target.sum()+24+4
    with pytest.raises(ValueError):
        harmonized_target(train.assign(role='calibration'), used, CUTOVER)
    with pytest.raises(ValueError):
        harmonized_target(train, used.assign(outcome='ambiguous'), CUTOVER)
    with pytest.raises(ValueError):
        harmonized_target(train, used.assign(peak_time=CUTOVER), CUTOVER)


def test_a_goes16_xra_row_before_the_cutover_stops_the_run():
    rows = parse_xra(event_text('2019-11-01', [xra_line(1, '0100', '0110', '0120', 'C7.5', '2750', observatory='G16')]),
                     pd.Timestamp('2019-11-01'))
    with pytest.raises(ValueError, match='GOES-16'):
        check_observatories(pd.DataFrame(rows), 15)
    check_observatories(pd.DataFrame(parse_xra(event_text('2019-11-01', [xra_line(1, '0100', '0110', '0120', 'C7.5', '2750')]),
                                               pd.Timestamp('2019-11-01'))), 15)


def test_download_is_bounded_and_retries_once(tmp_path, monkeypatch):
    calls = []
    manifest = runner.download_event_lists(tmp_path/'a', fake_fetch(fail={'2015-01-01'}, calls=calls))
    assert manifest['files'] == 3509 and manifest['unavailable_days'] == ['2015-01-01'] and len(calls) == 3509+1
    assert all('/2020/' not in url and '/2024/' not in url and '/2025/' not in url for url in calls)
    assert all(r['sha256'] == sha256(tmp_path/'a'/f'{pd.Timestamp(r["date"]):%Y%m%d}events.txt') for r in manifest['records'] if 'sha256' in r)
    missing = {f'{d:%Y-%m-%d}' for d in pd.date_range('2012-01-01', periods=36)}
    with pytest.raises(RuntimeError, match='unavailable'):
        runner.download_event_lists(tmp_path/'b', fake_fetch(fail=missing))
    monkeypatch.setitem(runner.DOWNLOAD, 'max_total_bytes', 200_000)
    with pytest.raises(RuntimeError, match='Download bound'):
        runner.download_event_lists(tmp_path/'c', fake_fetch())
    monkeypatch.setitem(runner.DOWNLOAD, 'max_total_bytes', 20_000_000)
    with pytest.raises(RuntimeError, match='file bound'):
        runner.download_event_lists(tmp_path/'d', fake_fetch(size=70_000))


def test_labels_ignore_calibration_and_evaluation_labels_and_stop_when_nothing_turns(development, attributed):
    _, used = attributed
    meta = development[runner.META]
    config = {'years': YEARS, 'population': population(meta, YEARS)}
    folds = {year: annual_fold(meta, year)[1] for year in YEARS}
    labels, counts, turned = runner.label_phase(config, meta, folds, used)
    # Flipping the 2022 calibration-year and later labels changes nothing in the 2022 fold's training labels.
    single = dict(config, years=[2022])
    flipped = meta.assign(target=meta.target.where(meta.forecast_time.dt.year < 2021, 1-meta.target))
    first, first_counts, _ = runner.label_phase(single, meta, folds, used)
    other, other_counts, _ = runner.label_phase(single, flipped, {2022: annual_fold(flipped, 2022)[1]}, used)
    assert np.array_equal(first[2022], other[2022]) and first_counts == other_counts
    assert [c['turned_positive'] for c in counts] == [28, 28] and len(turned) == 56
    with pytest.raises(RuntimeError, match='identical'):
        runner.label_phase(config, meta, folds, used.iloc[:0])
    changed = copy.deepcopy(config)
    changed['population']['2023']['train_negatives_before_cutover'] += 1
    with pytest.raises(ValueError):
        runner.label_phase(changed, meta, folds, used)


def test_fit_phase_scores_both_arms_with_unchanged_calibration_labels(development, attributed):
    _, used = attributed
    meta = development[runner.META]
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    config = {'years': YEARS, 'population': population(meta, YEARS), 'budget': {'constituent_fits': 8}}
    folds = {year: annual_fold(meta, year)[1] for year in YEARS}
    labels, _, _ = runner.label_phase(config, meta, folds, used)
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    calls = []
    thresholds, probabilities, fits = runner.fit_phase(config, {}, pipeline, meta, features, {y: stored_thresholds(y) for y in YEARS},
                                                       labels, stub_fit(calls))
    assert fits == 8 and len(calls) == 4
    for year, (refit, harmonized) in zip(YEARS, zip(calls[::2], calls[1::2])):
        split = annual_fold(meta, year)[0]
        assert np.array_equal(refit['y_train'], split['train'].target.to_numpy())
        assert harmonized['y_train'].sum() == refit['y_train'].sum()+28
        assert np.array_equal(refit['y_cal'], harmonized['y_cal']) and np.array_equal(refit['y_cal'], split['calibration'].target.to_numpy())
        assert set(harmonized['columns'].values()) == {len(FEATURE_COLUMNS)}
        assert list(probabilities[year].columns) == ['harp', 'forecast_time', *runner.CANDIDATES]
        assert thresholds[str(year)]['control'] == stored_thresholds(year)
    with pytest.raises(RuntimeError):
        runner.fit_phase(dict(config, budget={'constituent_fits': 6}), {}, pipeline, meta, features,
                         {y: stored_thresholds(y) for y in YEARS}, labels, stub_fit([]))
    with pytest.raises(RuntimeError):
        runner.fit_phase(dict(config, budget={'constituent_fits': 10}), {}, pipeline, meta, features,
                         {y: stored_thresholds(y) for y in YEARS}, labels, stub_fit([]))


def test_every_result_falls_into_exactly_one_reading():
    seen = set()
    for a, b, c, d, e in itertools.product([False, True], repeat=5):
        harmonized = dict(cycle25_primary=a, cycle25_bootstrap_lower_above_zero=b, beats_refit_cycle25=c)
        refit = dict(cycle25_primary=d, cycle25_bootstrap_lower_above_zero=e)
        decision = runner.read({'scale_harmonized': harmonized, 'refit_unchanged': refit})
        expected = 'G1_harmonized_helps' if a and b and c else 'G2_refit_only' if (a and b) or (d and e) else 'G3_no_gain'
        assert decision['reading'] == expected
        assert decision['scale_harmonized_goal_met_and_beats_refit'] == int(expected == 'G1_harmonized_helps')
        seen.add(expected)
    assert seen == set(runner.READINGS)
    labels = {runner.read({'scale_harmonized': dict(cycle25_primary=True, cycle25_bootstrap_lower_above_zero=True, beats_refit_cycle25=v),
                           'refit_unchanged': dict(cycle25_primary=False, cycle25_bootstrap_lower_above_zero=False)})['outcome_label']
              for v in [True, False]}
    assert labels == {'result:goal-met', 'result:partial'}


def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    text = CONFIG.read_text()
    config = json.loads(text)
    v2 = json.loads((ROOT/'config/activity-history-v2.json').read_text())
    late = json.loads((ROOT/'config/late-positive-weighting-v1.json').read_text())
    runner.check_protocol(config)
    assert config['id'] == 'goes-scale-harmonization-v1' and config['status'] == 'frozen_before_any_candidate_result'
    assert config['reserved_test_accessed'] is False and not {chr(0x2013), chr(0x2014)} & set(text)
    assert config['years'] == v2['years'] == [2014, 2015, 2016, 2017, 2022, 2023] and config['alert_fallback_years'] == [2022]
    assert [c['id'] for c in config['candidates']] == runner.CANDIDATES and config['control']['id'] == 'control'
    assert config['budget']['constituent_fits'] == 24 and config['budget']['hyperparameter_search'] == 0
    assert config['harmonization']['xrs_b_scaling_factor'] == 0.7 and config['harmonization']['cutover_utc'] == '2019-12-09T00:00:00Z'
    assert config['download']['max_total_bytes'] == 20_000_000
    evidence = config['evidence']
    assert evidence['table'] == 'artifacts/relabelled_development_20261111_r1' and evidence['control'] == 'artifacts/walk_forward_v2_20261112_r1'
    assert evidence['table_report_sha256'] == v2['evidence']['table_report_sha256'] == late['evidence']['table_report_sha256']
    assert evidence['control_report_sha256'] == v2['evidence']['control_report_sha256']
    assert sha256(ROOT/evidence['pipeline_protocol']) == evidence['pipeline_protocol_sha256']
    assert sha256(ROOT/evidence['base_protocol']) == evidence['base_protocol_sha256']
    assert config['acceptance']['per_year_primary'] == v2['acceptance']['per_year_primary']
    assert set(config['reading']) == {*runner.READINGS, 'exclusive'}
    assert config['acceptance_rule'] == {**config['acceptance_rule'], 'metric_path': 'decision.scale_harmonized_goal_met_and_beats_refit',
                                         'op': '>=', 'value': 1}
    assert set(config['population'])-{'source'} == {str(year) for year in config['years']}
    for year in config['years']:
        counts = config['population'][str(year)]
        assert counts['train_rows'] == counts['train_positives']+counts['train_negatives']
        assert counts['train_negatives_before_cutover'] <= counts['train_rows_before_cutover'] <= counts['train_rows']
        assert all(counts[k] == late['population'][str(year)][k] for k in ['train_rows', 'train_positives', 'train_negatives'])
    # Training of the cycle-24 folds ends long before the cutover; 2022 and 2023 share the pre-cutover rows.
    assert all(config['population'][str(y)]['train_rows_before_cutover'] == config['population'][str(y)]['train_rows'] for y in [2014, 2015, 2016, 2017])
    assert config['population']['2022']['train_rows_before_cutover'] == config['population']['2023']['train_rows_before_cutover']
    assert not any(str(year) in config['population'] for year in [2024, 2025])


@pytest.mark.parametrize('change', [
    lambda c: c['candidates'].append({'id': 'scale_harmonized_c5'}),
    lambda c: c['candidates'].reverse(),
    lambda c: c['harmonization'].update(xrs_b_scaling_factor=0.85),
    lambda c: c['harmonization'].update(cutover_utc='2020-01-01T00:00:00Z'),
    lambda c: c['harmonization'].update(last_file_date='2020-03-01'),
    lambda c: c['harmonization'].update(scaled_class_from='C5.0'),
    lambda c: c['download'].update(max_total_bytes=50_000_000),
    lambda c: c['years'].append(2024),
    lambda c: c['years'].remove(2022),
    lambda c: c['budget'].update(constituent_fits=36),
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
    """A materialized table, a stored control, a NOAA_ARS mapping and a protocol copy that point at synthetic files only."""
    table_dir, control_dir, mapping_dir = directory/'table', directory/'control', directory/'mapping'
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
    mapping_dir.mkdir()
    harps, t_rec, ars = zip(*MAPPING)
    (mapping_dir/'201903.json').write_text(json.dumps({'keywords': [
        {'name': 'HARPNUM', 'values': [str(h) for h in harps]}, {'name': 'T_REC', 'values': [f'{t}_00:00:00_TAI' for t in t_rec]},
        {'name': 'NOAA_ARS', 'values': list(ars)}]}))
    (mapping_dir/'manifest.json').write_text(json.dumps({'http_fallback_months': 0, 'records': [
        {'status': 'ok', 'file': '201903.json', 'sha256': sha256(mapping_dir/'201903.json')}]}))
    base = json.loads((ROOT/'config/walk-forward-v1.json').read_text())
    base['candidates']['xgboost']['n_estimators'] = 8
    (directory/'base.json').write_text(json.dumps(base))
    config = json.loads(CONFIG.read_text())
    config.update(years=YEARS, population=population(meta, YEARS))
    config['budget']['constituent_fits'] = 8
    config['evidence'].update(table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
                              control_report_sha256=sha256(control_dir/'report.json'), mapping=str(mapping_dir),
                              mapping_manifest_sha256=sha256(mapping_dir/'manifest.json'), base_protocol=str(directory/'base.json'),
                              base_protocol_sha256=sha256(directory/'base.json'),
                              pipeline_protocol=str(ROOT/'config/walk-forward-v2.json'))
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture(scope='module')
def executed(tmp_path_factory, development):
    directory = tmp_path_factory.mktemp('goes_scale')
    config_path = write_inputs(directory, development)
    result, table = runner.run(config_path, directory/'output', fetch=fake_fetch())
    return directory, config_path, result, table


def test_run_on_synthetic_inputs_freezes_events_labels_and_thresholds_before_evaluation_labels(executed):
    directory, config_path, result, _ = executed
    output = directory/'output'
    phase1 = json.loads((output/'phase1.json').read_text())
    assert set(phase1) == {'event_lists.json', 'harmonizing_events.csv', 'thresholds.json', 'labels.csv', 'turned_windows.parquet',
                           'probabilities_2022.parquet', 'probabilities_2023.parquet'}
    assert all(sha256(output/name) == value for name, value in phase1.items())
    assert result['phase1_sha256'] == sha256(output/'phase1.json') and result['config_sha256'] == sha256(config_path)
    assert result['constituent_fits'] == 8 and result['alert_fallback_years_control'] == [2022]
    assert result['reserved_test_accessed'] is False and result['model_promoted'] is False and result['threshold_adopted'] is False
    events = result['harmonization']['events']
    assert events['outcomes'] == {'attributed': 2, 'ambiguous': 1, 'unmapped': 0, 'no_region': 1, 'no_peak': 1, 'after_cutover': 0}
    assert events['last_file_date_by_observatory'] == {'G15': '2019-12-08'} and events['harmonizing_events_with_region'] == 4
    assert [row['turned_positive'] for row in result['harmonization']['per_year']] == [28, 28]
    assert len(list((output/'event_lists').iterdir())) == 3509
    thresholds = json.loads((output/'thresholds.json').read_text())
    assert all(thresholds[str(year)]['control'] == stored_thresholds(year) for year in YEARS)


def test_run_reports_every_arm_and_one_reading(executed):
    _, _, result, table = executed
    assert set(zip(table.year, table.candidate, table.tier)) == set(itertools.product(YEARS, ['control', *runner.CANDIDATES], ['watch', 'alert']))
    alert = table[table.tier.eq('alert')].set_index(['year', 'candidate'])
    assert bool(alert.loc[(2022, 'control'), 'fallback']) and alert.loc[(2022, 'control'), 'threshold'] == 0.6
    assert alert.missed_positive_runs.notna().all()
    decision = result['decision']
    assert result['reading'] == decision['reading'] in runner.READINGS
    assert decision['scale_harmonized_goal_met_and_beats_refit'] == int(decision['reading'] == 'G1_harmonized_helps')
    assert {'beats_refit_cycle25', 'beats_refit_years', 'harm_check_years_worse_than_refit'} <= set(result['acceptance']['scale_harmonized'])


def test_run_refuses_an_existing_output_and_changed_inputs(executed, tmp_path):
    directory, config_path, _, _ = executed
    before = {p.name: sha256(p) for p in (directory/'output').iterdir() if p.is_file()}
    with pytest.raises(FileExistsError):
        runner.run(config_path, directory/'output', fetch=fake_fetch())
    assert before == {p.name: sha256(p) for p in (directory/'output').iterdir() if p.is_file()}
    config = json.loads(config_path.read_text())

    def refused(change, name):
        changed = copy.deepcopy(config)
        change(changed)
        path = tmp_path/f'{name}.json'
        path.write_text(json.dumps(changed))
        calls = []
        with pytest.raises(ValueError):
            runner.run(path, tmp_path/f'{name}_output', fetch=fake_fetch(calls=calls))
        assert not calls and not (tmp_path/f'{name}_output').exists()

    refused(lambda c: c['evidence'].update(control_report_sha256='0'*64), 'control_hash')
    refused(lambda c: c['evidence'].update(table_report_sha256='0'*64), 'table_hash')
    refused(lambda c: c['evidence'].update(mapping_manifest_sha256='0'*64), 'mapping_hash')
    refused(lambda c: c['evidence'].update(base_protocol_sha256='0'*64), 'recipes_hash')
    refused(lambda c: c.update(alert_fallback_years=[2023]), 'fallback')
    refused(lambda c: c['years'].append(2024), 'reserved')
    refused(lambda c: c['harmonization'].update(cutover_utc='2020-06-01T00:00:00Z'), 'cutover')


def test_run_stops_before_any_fit_when_the_event_lists_contradict_the_cutover(tmp_path, development):
    config_path = write_inputs(tmp_path, development)
    days = dict(EVENT_DAYS, **{'2019-12-01': [xra_line(40, '0100', '0110', '0120', 'C7.5', '2701', observatory='G16')]})
    calls = []
    with pytest.raises(ValueError, match='GOES-16'):
        runner.run(config_path, tmp_path/'out', fit=stub_fit(calls), fetch=fake_fetch(days=days))
    assert not calls and not (tmp_path/'out'/'phase1.json').exists()
