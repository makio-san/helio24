"""Synthetic tests of config/reference-forecasts-v1.json and its runner; no project data, evidence or network is used."""
import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.audit_reference_forecasts as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.reference_forecasts import (beats, drops, latest_product, mcintosh_probability, persistence, rate_table, srs_match,
                                         unmapped_rate)
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/reference-forecasts-v1.json'
YEARS = [2022, 2023]
HOUR = pd.Timedelta(hours=1)
UTC = 'UTC'
FIRST_DAY, LAST_DAY = pd.Timestamp('2018-01-01'), pd.Timestamp('2023-12-31')
NO_ISSUE_TIME_DAY = pd.Timestamp('2021-03-15')
MISSING_SGAS_DAY = pd.Timestamp('2021-06-10')


def ts(value):
    return pd.Timestamp(value, tz=UTC)


def harp_windows(harp, start, hours, positive_hours=()):
    frame = pd.DataFrame({'harp': harp, 'forecast_time': [pd.Timestamp(start, tz=UTC)+int(h)*HOUR for h in hours]})
    frame['target'] = [int(h in set(positive_hours)) for h in hours]
    frame['observation_start'] = frame.forecast_time-12*HOUR
    frame['prediction_end'] = frame.forecast_time+24*HOUR
    frame['label_status'] = np.where(frame.target.eq(1), 'positive', 'negative')
    frame['missing_fraction'] = 0.0
    return frame


def harp_plan():
    """Eight HARPs a year from 2018 to 2023: even k flaring (class Dkc, M event on day 4), k = 7 without a NOAA number."""
    plan, harp = [], 0
    for year in range(2018, 2024):
        for k in range(8):
            harp += 1
            start = pd.Timestamp(f'{year}-02-01')+pd.Timedelta(days=30*k)
            plan.append(dict(harp=harp, start=start, flaring=k % 2 == 0, mapped=k != 7, k=k))
    return plan


def synthetic_development(seed=24):
    rng = np.random.default_rng(seed)
    parts = []
    for item in harp_plan():
        part = harp_windows(item['harp'], item['start'], range(240), range(100, 124) if item['flaring'] else ())
        part['flaring'] = int(item['flaring'])
        parts.append(part)
    table = pd.concat(parts, ignore_index=True)
    values = rng.normal(size=(len(table), len(FEATURE_COLUMNS))).astype(np.float32)
    values[:, 0] += 2*table.target.to_numpy()+table.flaring.to_numpy()
    table = pd.concat([table.drop(columns='flaring'), pd.DataFrame(values, columns=FEATURE_COLUMNS)], axis=1)
    year = table.forecast_time.dt.year
    table['role'] = np.where(year <= 2021, 'train', np.where(year == 2022, 'calibration', 'validation'))
    return table


def alive(day):
    return [item for item in harp_plan() if item['start'] <= day < item['start']+pd.Timedelta(days=11)]


def srs_text(day, with_issue=True):
    rows = [f'{item["harp"]+2000:04d} N10W20  100  0120 {"Dkc" if item["flaring"] else "Bxo"}   10   15 Beta'
            for item in alive(day) if item['mapped']]
    header = [f':Product: {day:%m%d}SRS.txt'] + ([f':Issued: {day:%Y %b %d} 0030 UTC'] if with_issue else [])
    body = ['I.  Regions with Sunspots.  Locations Valid at 0000Z', 'Nmbr Location  Lo  Area  Z   LL   NN Mag Type', *rows,
            'IA. H-alpha Plages without Spots.', 'II. Regions Due to Return.']
    return '\n'.join([*header, *body])+'\n'


def sgas_line(begin, peak, end, region, xray):
    return f' {begin} {peak} {end} {region:>5}       {xray:<5}'


def sgas_text(day):
    """The SGAS issued on `day` at 02:45 reports the events of the day before."""
    reported = day-pd.Timedelta(days=1)
    lines = []
    for item in alive(reported):
        offset = (reported-item['start']).days
        region = f'{item["harp"]+2000:04d}' if item['mapped'] else ''
        if item['flaring'] and offset == 4:
            lines.append(sgas_line('0350', '0400', '0410', region, 'M1.5'))
        if not item['flaring'] and offset == 2:
            lines.append(sgas_line('0350', '0400', '0410', region, 'C9.9'))
    body = ['A.  Energetic Events', 'Begin  Max  End  Rgn   Loc   Xray  Op 245MHz 10cm   Sweep', *(lines or ['None']),
            'B.  Proton Events:  None.', 'E.  Daily Indices: 10 cm 100  SSN 50  Afr/Ap 005/005   X-ray Background B1.0']
    return '\n'.join([f':Product: {day:%m%d}SGAS.txt', f':Issued: {day:%Y %b %d} 0245 UTC', *body])+'\n'


def write_products(directory, kind):
    directory.mkdir(parents=True)
    records = []
    for day in pd.date_range(FIRST_DAY, LAST_DAY, freq='D'):
        name = f'{day:%Y%m%d}{kind}.txt'
        if kind == 'SGAS' and day == MISSING_SGAS_DAY:
            records.append(dict(date=f'{day:%Y-%m-%d}', file=name, status='unavailable'))
            continue
        text = srs_text(day, day != NO_ISSUE_TIME_DAY) if kind == 'SRS' else sgas_text(day)
        (directory/name).write_text(text)
        issued = None if (kind == 'SRS' and day == NO_ISSUE_TIME_DAY) else f'{day:%Y-%m-%d}T00:30:00+00:00'
        records.append(dict(date=f'{day:%Y-%m-%d}', file=name, status='ok', sha256=sha256(directory/name), issued_utc=issued))
    # A record of the reserved period whose file does not exist: opening it would raise.
    records.append(dict(date='2024-01-01', file=f'20240101{kind}.txt', status='ok', sha256='0'*64, issued_utc='2024-01-01T00:30:00+00:00'))
    (directory/'manifest.json').write_text(json.dumps({'records': records}))


def write_mapping(directory):
    directory.mkdir(parents=True)
    harps, t_rec, ars = [], [], []
    for item in harp_plan():
        for d in range(11):
            day = item['start']+pd.Timedelta(days=d)
            harps.append(str(item['harp']))
            t_rec.append(f'{day:%Y.%m.%d}_00:00:00_TAI')
            ars.append(str(item['harp']+12000) if item['mapped'] else 'MISSING')
    (directory/'all.json').write_text(json.dumps({'keywords': [
        {'name': 'HARPNUM', 'values': harps}, {'name': 'T_REC', 'values': t_rec}, {'name': 'NOAA_ARS', 'values': ars}]}))
    (directory/'manifest.json').write_text(json.dumps({'http_fallback_months': 0, 'records': [
        {'status': 'ok', 'file': 'all.json', 'sha256': sha256(directory/'all.json')}]}))


def mapping_frame():
    rows = [(item['harp'], (item['start']+pd.Timedelta(days=d)).date(), item['harp']+12000)
            for item in harp_plan() if item['mapped'] for d in range(11)]
    return pd.DataFrame(rows, columns=['harp', 'date', 'noaa'])


def stored_thresholds(year):
    return {'watch': {'threshold': 0.2}, 'comparison_recall_0.95': {'threshold': 0.1},
            'alert': {'threshold': 0.6, 'calibration_recall': 0.5, 'calibration_precision': 0.4, 'fallback': year == 2022}}


def write_inputs(directory, development):
    """A materialized table, a stored control, SGAS, SRS and mapping directories and a protocol copy pointing at them."""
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
    write_products(directory/'sgas', 'SGAS')
    write_products(directory/'srs', 'SRS')
    write_mapping(directory/'mapping')
    config = json.loads(CONFIG.read_text())
    config.update(years=YEARS)
    config['evidence'].update(
        table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
        control_report_sha256=sha256(control_dir/'report.json'), sgas_directory=str(directory/'sgas'),
        sgas_manifest_sha256=sha256(directory/'sgas/manifest.json'), srs_directory=str(directory/'srs'),
        srs_manifest_sha256=sha256(directory/'srs/manifest.json'), mapping_directory=str(directory/'mapping'),
        mapping_manifest_sha256=sha256(directory/'mapping/manifest.json'), pipeline_protocol=str(ROOT/'config/walk-forward-v2.json'),
        operating_point=str(ROOT/'config/operating-point-v3.json'))
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture(scope='module')
def development():
    return synthetic_development()


@pytest.fixture(scope='module')
def inputs(tmp_path_factory, development):
    directory = tmp_path_factory.mktemp('reference_inputs')
    return directory, write_inputs(directory, development)


@pytest.fixture(scope='module')
def executed(tmp_path_factory, inputs):
    _, config_path = inputs
    output = tmp_path_factory.mktemp('reference_run')/'output'
    result, table = runner.run(config_path, output)
    return output, config_path, result, table


def test_latest_product_respects_the_margin_freshness_and_missing_days():
    issued = pd.Series([ts('2021-01-01 00:30'), ts('2021-01-02 00:30'), ts('2021-01-04 00:30')])
    times = pd.Series([ts('2021-01-01 00:59'), ts('2021-01-01 01:00'), ts('2021-01-02 00:59'), ts('2021-01-03 03:00'),
                       ts('2021-01-03 05:00'), ts('2020-12-31 23:00')])
    used = latest_product(issued, times)
    assert pd.isna(used[0]) and used[1] == ts('2021-01-01 00:30') and used[2] == ts('2021-01-01 00:30')
    assert used[3] == ts('2021-01-02 00:30')
    assert pd.isna(used[4]), 'a product older than 27.5 hours must not fill a missing day'
    assert pd.isna(used[5])


def test_persistence_alerts_only_on_issued_major_events_of_mapped_regions():
    products = pd.DataFrame({'issued_utc': [ts('2021-05-02 02:45'), ts('2021-05-03 02:45')]})
    events = pd.DataFrame({'issued_utc': [ts('2021-05-02 02:45'), ts('2021-05-02 02:45'), ts('2021-05-03 02:45'), ts('2021-05-02 02:45')],
                           'noaa': [12001, 12002, 12003, np.nan], 'logflux': [-4.8, -5.3, -4.0, -3.5],
                           'event_time': [ts('2021-05-01 04:00')]*4})
    mapping = pd.DataFrame({'harp': [1, 2, 3, 4], 'date': [pd.Timestamp('2021-05-02').date()]*4, 'noaa': [12001, 12002, 12003, 12009]})
    keys = pd.DataFrame({'harp': [1, 1, 2, 3, 4, 1], 'forecast_time': [ts('2021-05-02 03:00'), ts('2021-05-02 03:30'), ts('2021-05-02 04:00'),
                                                                       ts('2021-05-02 04:00'), ts('2021-05-02 04:00'), ts('2021-05-02 01:00')]})
    out = persistence(keys, mapping, products, events)
    # 03:00 is less than 30 minutes after the 02:45 issue; 03:30 sees the M event of its own region.
    assert out.persistence_sgas.tolist() == [0, 1, 0, 0, 0, 0]
    assert out.persistence_issued.tolist() == [False, True, True, True, True, False]


def test_rate_table_reads_no_listing_or_event_of_the_year_and_drops_days_without_sgas():
    rows = pd.DataFrame({'issued_utc': [ts('2021-03-01 00:30'), ts('2021-03-01 00:30'), ts('2021-03-02 00:30'), ts('2021-12-31 00:30'),
                                        ts('2022-01-05 00:30'), ts('2021-03-03 00:30')],
                         'noaa': [12001, 12002, 12001, 12001, 12001, 12001], 'z': ['Dkc', 'Bxo', 'Dkc', 'Dkc', 'Dkc', 'Dkc']})
    products = pd.DataFrame({'issued_utc': [ts('2021-03-02 02:45'), ts('2021-03-03 02:45'), ts('2022-01-01 02:45'), ts('2022-01-06 02:45')]})
    events = pd.DataFrame({'issued_utc': [ts('2021-03-02 02:45'), ts('2021-03-02 02:45'), ts('2021-03-02 02:45'), ts('2022-01-01 02:45'),
                                          ts('2022-01-06 02:45')],
                           'noaa': [12001, 12001, 12001, 12001, 12001], 'logflux': [-4.9, -4.9, -5.5, -4.0, -4.0],
                           'event_time': [ts('2021-03-01 04:00'), ts('2021-03-01 04:00'), ts('2021-03-01 05:00'), ts('2021-12-31 04:00'),
                                          ts('2022-01-05 04:00')]})
    table, summary = rate_table(rows, products, events, 2022)
    rates = table.set_index('z')
    # Listings 2021-03-01 (two classes) and 2021-03-02 count; 2021-03-03 has no SGAS day; 2021-12-31 and 2022 are outside.
    assert rates.loc['Dkc', 'listings'] == 2 and rates.loc['Dkc', 'events'] == 1 and rates.loc['Bxo', 'events'] == 0
    assert summary['listings_without_sgas_day'] == 1 and summary['last_listing_day'] == '2021-03-02'
    assert summary['pooled_rate'] == pytest.approx(1/3)
    later = pd.concat([events, events.assign(issued_utc=ts('2022-02-01 02:45'))], ignore_index=True)
    assert table.equals(rate_table(rows, products, later, 2022)[0])


def test_mcintosh_probability_sums_class_rates_and_uses_the_unmapped_and_pooled_rates():
    status = pd.DataFrame({'srs_issued': [True, True, True, False], 'srs_matched': [True, True, False, False]})
    matched = pd.DataFrame({'position': [0, 0, 1], 'noaa': [1, 2, 3], 'z': ['Dkc', 'Bxo', 'Fkc']})
    table = pd.DataFrame({'z': ['Bxo', 'Dkc'], 'rate': [0.1, 0.4]})
    probability, unseen = mcintosh_probability(status, matched, table, pooled=0.2, unmapped=0.05)
    assert probability[0] == pytest.approx(1-np.exp(-0.5)) and probability[1] == pytest.approx(1-np.exp(-0.2))
    assert probability[2] == pytest.approx(1-np.exp(-0.05)) and np.isnan(probability[3]) and unseen == 1


def test_unmapped_rate_uses_only_windows_ending_before_the_year():
    windows = pd.DataFrame({'prediction_end': [ts('2021-12-31'), ts('2021-12-31'), ts('2022-01-01 00:00'), ts('2022-01-01 01:00')],
                            'target': [1, 0, 0, 1]})
    status = pd.DataFrame({'srs_issued': [True]*4, 'srs_matched': [False]*4})
    out = unmapped_rate(windows, status, 2022)
    assert out['windows'] == 3 and out['share'] == pytest.approx(1/3) and out['rate'] == pytest.approx(-np.log(2/3))


def test_srs_match_uses_the_mapped_regions_of_the_latest_issued_srs():
    issued = pd.DataFrame({'issued_utc': [ts('2021-05-02 00:30'), ts('2021-05-03 00:30')]})
    rows = pd.DataFrame({'issued_utc': [ts('2021-05-02 00:30'), ts('2021-05-03 00:30'), ts('2021-05-02 00:30')],
                         'noaa': [12001, 12001, 12002], 'z': ['Bxo', 'Fkc', 'Dkc']})
    mapping = pd.DataFrame({'harp': [1, 2], 'date': [pd.Timestamp('2021-05-02').date()]*2, 'noaa': [12001, 12005]})
    keys = pd.DataFrame({'harp': [1, 2, 1], 'forecast_time': [ts('2021-05-02 12:00'), ts('2021-05-02 12:00'), ts('2021-05-02 00:45')]})
    status, matched = srs_match(keys, mapping, issued, rows)
    assert status.srs_issued.tolist() == [True, True, False] and status.srs_matched.tolist() == [True, False, False]
    assert matched.z.tolist() == ['Bxo']


def test_loaders_never_open_a_record_of_the_reserved_period(inputs):
    directory, _ = inputs
    issued, rows, problems = runner.load_srs_before_reserved(directory/'srs')
    assert problems == {'not_ok': 0, 'no_issue_time': 1, 'skipped_reserved': 1}
    assert issued.issued_utc.max() < ts('2024-01-01') and len(rows)


def test_beats_and_drops_follow_the_frozen_definitions():
    assert beats({'precision': 0.5, 'missed_positive_runs': 3}, {'precision': 0.4, 'missed_positive_runs': 3})
    assert not beats({'precision': 0.5, 'missed_positive_runs': 4}, {'precision': 0.4, 'missed_positive_runs': 3})
    assert beats({'precision': 0.1, 'missed_positive_runs': 3}, {'precision': None, 'missed_positive_runs': 9})
    assert not beats({'precision': None, 'missed_positive_runs': 0}, {'precision': 0.1, 'missed_positive_runs': 9})
    rows = {2014: {'precision': 0.5}, 2015: {'precision': 0.3}, 2022: {'precision': 0.2}, 2023: {'precision': None}}
    assert drops(rows, [2014, 2015], [2022, 2023])
    assert not drops({**rows, 2022: {'precision': 0.3}}, [2014, 2015], [2022, 2023])
    assert not drops({2014: {'precision': None}, 2022: {'precision': 0.1}, 2023: {'precision': 0.1}}, [2014], [2022, 2023])


def test_every_result_falls_into_exactly_one_reading():
    years = [2014, 2022, 2023]
    seen = set()
    levels = [(None, 9), (0.1, 1), (0.2, 3), (0.5, 3), (0.5, 1)]
    for combination in itertools.product(levels, repeat=6):
        alert = {('control', y): {'precision': 0.4, 'missed_positive_runs': 2} for y in years}
        for (reference, year), (precision, missed) in zip(itertools.product(runner.REFERENCES, years), combination):
            alert[(reference, year)] = {'precision': precision, 'missed_positive_runs': missed}
        decision = runner.decide(alert, years)
        assert decision['reading'] in runner.READINGS
        assert decision['control_beats_both_references_all_years'] == int(decision['reading'] == runner.READINGS[0])
        assert decision['outcome_label'] == runner.OUTCOME[decision['reading']]
        seen.add(decision['reading'])
    assert seen == set(runner.READINGS)


def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    config = json.loads(CONFIG.read_text())
    runner.check_protocol(config)
    assert config['years'] == runner.YEARS and config['alert_fallback_years'] == [2022]
    assert [c['id'] for c in config['candidates']] == runner.REFERENCES and config['budget']['model_fits'] == 0
    assert config['reserved_test_accessed'] is False and 'Idea issue #53' in config['why']
    assert set(config['reading']) == {*runner.READINGS, 'exclusive'}
    assert config['acceptance_rule']['metric_path'] == 'decision.control_beats_both_references_all_years'
    evidence = config['evidence']
    assert evidence['control'] == 'artifacts/walk_forward_v2_20261112_r1' and evidence['table'] == 'artifacts/relabelled_development_20261111_r1'
    for name in ['pipeline_protocol', 'operating_point']:
        assert sha256(ROOT/evidence[name]) == evidence[f'{name}_sha256']
    pipeline = json.loads((ROOT/evidence['pipeline_protocol']).read_text())
    assert pipeline['tiers']['alert']['precision_target'] == 0.5 and pipeline['tiers']['alert']['recall_floor'] == 0.1
    assert json.loads((ROOT/evidence['operating_point']).read_text())['status'].startswith('adopted')
    text = json.dumps(config)
    assert chr(0x2014) not in text and chr(0x2013) not in text


@pytest.mark.parametrize('change', [
    lambda c: c.update(status='draft'),
    lambda c: c.update(reserved_test_accessed=True),
    lambda c: c['candidates'].pop(),
    lambda c: c['candidates'].append({'id': 'persistence_any_region'}),
    lambda c: c['references'].update(safety_minutes=0),
    lambda c: c['references'].update(max_age_hours=48),
    lambda c: c['references'].update(mx_logflux=-5.5),
    lambda c: c['references'].update(rate_first_day='2012-01-01'),
    lambda c: c['years'].append(2024),
    lambda c: c.update(years=[2014, 2015]),
    lambda c: c['budget'].update(model_fits=2),
    lambda c: c['budget'].update(downloads=1),
    lambda c: c.update(alert_fallback_years=[2019]),
])
def test_runner_refuses_a_changed_protocol(change):
    config = json.loads(CONFIG.read_text())
    change(config)
    with pytest.raises(ValueError):
        runner.check_protocol(config)


def test_phase_one_does_not_depend_on_evaluation_labels(inputs, development):
    directory, config_path = inputs
    config = json.loads(config_path.read_text())
    sources, _ = runner.sources_phase(config['evidence'])
    pipeline = json.loads((ROOT/'config/walk-forward-v2.json').read_text())
    control_dir = Path(config['evidence']['control'])
    folds = {f['year']: f['audit'] for f in json.loads((control_dir/'report.json').read_text())['folds']}
    meta = development[runner.META].copy()

    def flipped(start):
        out = meta.copy()
        late = out.forecast_time.ge(ts(start))
        out.loc[late, 'target'] = 1-out.loc[late, 'target']
        return out

    # Labels of 2023 are evaluation labels of both years' phase 1 runs (2022 hides them as later labels).
    first = runner.reference_phase(config, pipeline, meta, sources, control_dir, folds)
    second = runner.reference_phase(config, pipeline, flipped('2023-01-01'), sources, control_dir, folds)
    assert first[0] == second[0]
    for year in YEARS:
        pd.testing.assert_frame_equal(first[1][year], second[1][year])
    pd.testing.assert_frame_equal(first[2], second[2])
    assert first[3] == second[3]
    only_2022 = dict(config, years=[2022])
    third = runner.reference_phase(only_2022, pipeline, flipped('2022-01-01'), sources, control_dir, folds)
    assert third[0]['2022'] == first[0]['2022']
    pd.testing.assert_frame_equal(third[1][2022], first[1][2022])


def test_run_on_synthetic_inputs_freezes_phase_one_before_evaluation_labels(executed):
    output, config_path, result, _ = executed
    phase1 = json.loads((output/'phase1.json').read_text())
    assert set(phase1) == {'thresholds.json', 'rates.csv', 'rate_summary.csv', 'coverage.csv', 'references_2022.parquet',
                           'references_2023.parquet'}
    assert all(sha256(output/name) == value for name, value in phase1.items())
    assert result['phase1_sha256'] == sha256(output/'phase1.json') and result['config_sha256'] == sha256(config_path)
    assert result['model_fits'] == 0 and result['alert_fallback_years_control'] == [2022]
    assert result['reserved_test_accessed'] is False and result['model_promoted'] is False and result['threshold_adopted'] is False
    for name in phase1:
        if name.startswith('references_'):
            assert 'target' not in pd.read_parquet(output/name).columns
    thresholds = json.loads((output/'thresholds.json').read_text())
    assert all(thresholds[str(year)]['control'] == stored_thresholds(year) for year in YEARS)
    assert all(thresholds[str(year)]['mcintosh_poisson']['alert']['threshold'] > 0 for year in YEARS)
    sources = result['sources']
    assert sources['srs_problems']['skipped_reserved'] == 1 and sources['sgas_problems']['skipped_reserved'] == 1
    assert sources['sgas_problems']['not_ok'] == 1
    rates = pd.read_csv(output/'rates.csv')
    assert set(rates.z) == {'Dkc', 'Bxo'} and (rates[rates.z.eq('Bxo')].events == 0).all() and (rates[rates.z.eq('Dkc')].rate > 0).all()


def test_run_reports_every_arm_and_one_reading(executed):
    _, _, result, table = executed
    assert set(zip(table.year, table.candidate)) == set(itertools.product(YEARS, runner.ARMS))
    alert = table.set_index(['year', 'candidate'])
    assert bool(alert.loc[(2022, 'control'), 'fallback']) and alert.loc[(2022, 'control'), 'threshold'] == 0.6
    assert alert.missed_positive_runs.notna().all() and (alert.loc[(2022, 'persistence_sgas'), 'alarm_windows'] > 0)
    assert {'precision_difference_lower', 'control_beats', 'beats_control'} <= set(table.columns)
    decision = result['decision']
    assert result['reading'] == decision['reading'] in runner.READINGS
    assert decision['control_beats_both_references_all_years'] == int(decision['reading'] == runner.READINGS[0])


def test_run_refuses_an_existing_output_and_changed_inputs(executed, tmp_path):
    output, config_path, _, _ = executed
    before = {p.name: sha256(p) for p in output.iterdir() if p.is_file()}
    with pytest.raises(FileExistsError):
        runner.run(config_path, output)
    assert before == {p.name: sha256(p) for p in output.iterdir() if p.is_file()}
    config = json.loads(config_path.read_text())

    def refused(change, name):
        changed = copy.deepcopy(config)
        change(changed)
        path = tmp_path/f'{name}.json'
        path.write_text(json.dumps(changed))
        with pytest.raises(ValueError):
            runner.run(path, tmp_path/f'{name}_output')
        assert not (tmp_path/f'{name}_output').exists()

    for field in ['control_report_sha256', 'table_report_sha256', 'sgas_manifest_sha256', 'srs_manifest_sha256',
                  'mapping_manifest_sha256', 'pipeline_protocol_sha256', 'operating_point_sha256']:
        refused(lambda c, f=field: c['evidence'].update({f: '0'*64}), field)
    refused(lambda c: c.update(alert_fallback_years=[2023]), 'fallback')
    refused(lambda c: c['years'].append(2024), 'reserved')
