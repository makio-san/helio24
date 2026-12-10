"""Event-level audit of the positive runs the control alert tier misses and alarms (config/missed-run-audit-v1.json).

Zero fits. SGAS events and SRS positions only describe positive runs of the stored control; they are never a model input,
a threshold input or a label.
"""
import argparse
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd

from helio24.events import HOUR
from helio24.full_data import sha256
from helio24.orbital_disk import BAND, SIDE, disk_position_features, srs_positions
from scripts.audit_activity_history import XRAY, log_flux, parse_sgas
from scripts.audit_alarm_persistence import positive_run_stats, sha
from scripts.audit_alert_cooldown import assert_development_period, load_labels
from scripts.audit_alert_fp_activity import check_source_period, share_bootstrap
from scripts.audit_region_context_sources import load_mapping, load_srs
from scripts.audit_srs_evolution import refuse_reserved_sources

KEY = ['harp', 'forecast_time']
INTERVAL = pd.Timedelta('24h')
TOLERANCE = pd.Timedelta('5min')
LOOKBACK = pd.Timedelta('72h')
EPS = 1e-9
MX = -5.0
M2 = log_flux('M', '2.0')
M5 = log_flux('M', '5.0')
CLASS_BINS = ['M1.0_M1.9', 'M2.0_M4.9', 'M5.0_plus']
ONSET_BINS = ['first_event', 'follow_up']
DISK_BINS = ['cmd_0_30', 'cmd_30_60', 'cmd_over_60']
FACTORS = {'class': (CLASS_BINS, 'unmatched'), 'onset': (ONSET_BINS, 'unknown'), 'disk': (DISK_BINS, 'no_srs_location')}
FOCUS = {'class': 'M1.0_M1.9', 'onset': 'first_event', 'disk': 'cmd_over_60'}
UNMATCHED_REASONS = ['no_region', 'no_sgas', 'no_event']
STATUSES = ['missed', 'alarmed']
MINIMUM_RUNS = 10
CYCLE25 = (2022, 2023)
QUANTILES = [0, .10, .25, .50, .75, .90, 1]
LEAD_EDGES = [-np.inf, 0, 6, 12, 24, np.inf]
LEAD_BINS = ['below_0', '0_to_6', '6_to_12', '12_to_24', '24_and_above']
LEAD_MEASURES = ['lead_hours', 'lead_from_episode_hours', 'delay_hours']
LAST_DEVELOPMENT_YEAR = 2023
SCALE_CUTOVER_YEAR = 2020
READINGS = ['E1_near_threshold', 'E2_onset', 'E3_limb', 'E4_partial', 'E5_timing_stands']
ROUTE = {'class': 'E1_near_threshold', 'onset': 'E2_onset', 'disk': 'E3_limb'}
OUTCOME = {'E1_near_threshold': 'result:goal-met', 'E2_onset': 'result:goal-met', 'E3_limb': 'result:goal-met',
           'E4_partial': 'result:partial', 'E5_timing_stands': 'result:no-gain'}
ISSUED = re.compile(r'^:Issued: (\d{4} [A-Z][a-z]{2} \d{2} \d{4}) UTC\s*$', re.M)
CLOCK = re.compile(r'\d{4}')


def parse_event_peaks(text):
    """Section A M/X rows of one SGAS product with their peak time (Max, else End, else Begin) on the UT day before issue.

    Rows without a valid Begin clock are skipped (as in scripts.audit_history_latency_ceiling.parse_event_times) and counted.
    """
    match = ISSUED.search(text)
    if not match:
        return [], 0
    day = pd.Timestamp(pd.to_datetime(match.group(1), format='%Y %b %d %H%M'), tz='UTC').normalize()-pd.Timedelta('1D')
    rows, skipped, in_section = [], 0, False
    for line in text.splitlines():
        if line.startswith('A.'):
            in_section = True
            continue
        if line.startswith('B.'):
            in_section = False
        if not in_section or line.startswith('Begin') or not line.strip() or line.strip().lower() == 'none':
            continue
        padded = line.ljust(34)
        begin, peak, end = padded[1:5], padded[6:10], padded[11:15]
        region, xray = padded[16:21].strip(), XRAY.match(padded[28:33].strip())
        if not xray or log_flux(*xray.groups()) < MX-EPS:
            continue
        if not CLOCK.fullmatch(begin) or (region and not region.isdigit()):
            skipped += 1
            continue
        source, chosen = next(((name, value) for name, value in [('max', peak), ('end', end)] if CLOCK.fullmatch(value)),
                              ('begin', begin))
        minutes = int(chosen[:2])*60+int(chosen[2:])
        if minutes < int(begin[:2])*60+int(begin[2:]):
            minutes += 1440
        noaa = int(region) if region else None
        if noaa is not None and noaa < 5000:
            noaa += 10000
        rows.append({'peak_time': day+pd.Timedelta(minutes=minutes), 'peak_source': source, 'noaa': noaa,
                     'xray': xray.group(0), 'logflux': log_flux(*xray.groups())})
    return rows, skipped


def load_sgas_events(directory):
    """Merged SGAS M/X events from products issued before 2024-01-01 and the set of UT days covered by a product read.

    Records dated or issued at or after 2024-01-01 are skipped unopened. Rows with the same NOAA number (or none), peak
    time and class are one event.
    """
    manifest = json.loads((directory/'manifest.json').read_text())
    rows, days = [], set()
    problems = {'not_ok': 0, 'no_issue_time': 0, 'skipped_reserved': 0, 'mx_rows_without_begin': 0}
    products = 0
    for record in manifest['records']:
        if record['date'] >= '2024-01-01' or (record.get('issued_utc') or '') >= '2024-01-01':
            problems['skipped_reserved'] += 1
            continue
        if record['status'] != 'ok':
            problems['not_ok'] += 1
            continue
        path = directory/record['file']
        if sha256(path) != record['sha256']:
            raise ValueError(f'SGAS file changed: {record["file"]}')
        text = path.read_text(errors='replace')
        issued = parse_sgas(text)[0]
        if issued is None:
            problems['no_issue_time'] += 1
            continue
        assert_development_period([issued])
        products += 1
        days.add((issued.normalize()-pd.Timedelta('1D')).date())
        found, skipped = parse_event_peaks(text)
        problems['mx_rows_without_begin'] += skipped
        rows.extend(found)
    columns = ['peak_time', 'peak_source', 'noaa', 'xray', 'logflux']
    raw = pd.DataFrame(rows, columns=columns)
    raw['peak_time'] = pd.to_datetime(raw.peak_time, utc=True).astype('datetime64[ns, UTC]')
    assert_development_period(raw.peak_time)
    raw['noaa'] = raw.noaa.astype('Int64')
    events = raw.drop_duplicates(['noaa', 'peak_time', 'xray']).sort_values(['peak_time', 'noaa'], kind='stable')
    events = events.reset_index(drop=True)
    events.insert(0, 'event_id', np.arange(len(events), dtype=np.int64))
    counts = dict(products_read=products, mx_rows=len(raw), merged_duplicate_rows=len(raw)-len(events), events=len(events),
                  peak_source={name: int(events.peak_source.eq(name).sum()) for name in ['max', 'end', 'begin']})
    return events, days, problems, counts


def attribute_events(events, mapping):
    """Every HARP whose NOAA_ARS lists the event's NOAA number on the UT date of its peak; outcome per event."""
    keyed = events[['event_id', 'noaa', 'peak_time']].dropna(subset=['noaa']).copy()
    keyed['noaa'] = keyed.noaa.astype(np.int64)
    keyed['date'] = keyed.peak_time.dt.date
    pairs = keyed.merge(mapping[['harp', 'date', 'noaa']], on=['noaa', 'date'])[['event_id', 'harp']].drop_duplicates()
    pairs = pairs.sort_values(['event_id', 'harp']).reset_index(drop=True)
    harps = pairs.groupby('event_id').size().reindex(events.event_id, fill_value=0).to_numpy()
    outcome = np.select([events.noaa.isna().to_numpy(), harps == 0, harps == 1], ['no_region', 'unmapped', 'single'], 'multiple')
    return pairs, pd.Series(outcome, index=events.index, name='attribution')


def alert_episode_start(frame):
    """Per window: forecast time of the first window of the uninterrupted consecutive-hour alarmed sequence of its HARP that
    ends in it (NaT when the window is not alarmed). Uses the stored alert state only."""
    ordered = frame[[*KEY, 'alert_alarm']].sort_values(KEY)
    alarm = ordered.alert_alarm.astype(bool)
    adjacent = ordered.groupby('harp').forecast_time.diff().eq(HOUR)
    starts = ~(alarm & alarm.groupby(ordered.harp).shift(fill_value=False) & adjacent)
    group = starts.cumsum()
    first = ordered.forecast_time.groupby(group).transform('first')
    return first.where(alarm).reindex(frame.index)


def positive_runs(frame):
    """One row per positive run: maximal consecutive-hour target-1 windows of one HARP (positive_run_stats definition)."""
    ordered = frame.sort_values(KEY).reset_index(drop=True)
    if ordered.duplicated(KEY).any():
        raise ValueError('Duplicate forecast key')
    previous = ordered.groupby('harp').forecast_time.shift()
    continues = ordered.target.eq(1) & ordered.groupby('harp').target.shift().eq(1) & ordered.forecast_time.sub(previous).eq(HOUR)
    ordered['run_id'] = (~continues).cumsum()
    positive = ordered[ordered.target.eq(1)].copy()
    positive['alarm_time'] = positive.forecast_time.where(positive.alert_alarm.astype(bool))
    positive['alarm_episode_start'] = positive.alert_episode_start.where(positive.alert_alarm.astype(bool))
    grouped = positive.groupby('run_id', sort=True)
    runs = grouped.agg(harp=('harp', 'first'), run_start=('forecast_time', 'min'), run_last=('forecast_time', 'max'),
                       windows=('forecast_time', 'size'), alarmed_windows=('alert_alarm', 'sum'),
                       first_alert_time=('alarm_time', 'min'))
    first_rows = positive.dropna(subset=['alarm_time']).sort_values('alarm_time').drop_duplicates('run_id').set_index('run_id')
    runs['episode_start'] = first_rows.alarm_episode_start.reindex(runs.index)
    runs['alarmed'] = runs.alarmed_windows.gt(0)
    runs['status'] = np.where(runs.alarmed, 'alarmed', 'missed')
    return runs.reset_index(drop=True).astype({'harp': np.int64, 'windows': np.int64, 'alarmed_windows': np.int64})


def class_bin(logflux):
    value = np.asarray(logflux, dtype=float)
    return np.select([np.isnan(value), value < M2-EPS, value < M5-EPS], ['unmatched', 'M1.0_M1.9', 'M2.0_M4.9'], 'M5.0_plus')


def _days(start, end):
    """UT dates overlapped by [start, end)."""
    last = (end-pd.Timedelta(nanoseconds=1)).normalize()
    return [d.date() for d in pd.date_range(start.normalize(), last, freq='D')]


def run_attributes(runs, events, pairs, mapping, days, positions):
    """Class, onset, disk position and lead times of every positive run from the frozen matching rules.

    `positions` holds, per evaluation window, the label-free SRS disk band, absolute central meridian distance and side.
    """
    harp_dates = set(zip(mapping.harp, mapping.date))
    attributed = pairs.merge(events[['event_id', 'peak_time', 'logflux']], on='event_id')
    by_harp = {h: g.sort_values(['peak_time', 'event_id']) for h, g in attributed.groupby('harp')}
    out = []
    for run in runs.itertuples(index=False):
        end = run.run_last+INTERVAL
        interval_days = _days(run.run_start, end)
        has_region = any((run.harp, d) in harp_dates for d in interval_days)
        group = by_harp.get(run.harp)
        if group is None:
            group = attributed.iloc[:0]
        matched = group[(group.peak_time >= run.run_start-TOLERANCE) & (group.peak_time < end+TOLERANCE)]
        before = group[(group.peak_time >= run.run_start-LOOKBACK) & (group.peak_time < run.run_start-TOLERANCE)]
        earlier = group[group.peak_time < run.run_start-TOLERANCE]
        row = dict(harp=run.harp, run_start=run.run_start, matched_events=len(matched))
        if len(matched):
            largest = matched.sort_values(['logflux', 'peak_time'], ascending=[False, True]).iloc[0]
            inside = (matched.peak_time >= run.run_start) & (matched.peak_time < end)
            row.update(event_id=int(largest.event_id), logflux=float(largest.logflux), first_peak=matched.peak_time.min(),
                       edge_match=bool(not inside.any()), unmatched_reason='')
        else:
            reason = 'no_region' if not has_region else 'no_sgas' if any(d not in days for d in interval_days) else 'no_event'
            row.update(event_id=-1, logflux=np.nan, first_peak=pd.NaT, edge_match=False, unmatched_reason=reason)
        lookback_days = _days(run.run_start-LOOKBACK, run.run_start)
        if not has_region or any(d not in days for d in lookback_days):
            row['onset'] = 'unknown'
        else:
            row['onset'] = 'follow_up' if len(before) else 'first_event'
        row['hours_since_previous_mx'] = ((run.run_start-earlier.peak_time.max()).total_seconds()/3600 if len(earlier) else np.nan)
        out.append(row)
    table = pd.DataFrame(out, columns=['harp', 'run_start', 'matched_events', 'event_id', 'logflux', 'first_peak', 'edge_match',
                                       'unmatched_reason', 'onset', 'hours_since_previous_mx'])
    result = runs.copy()
    for column in table.columns[2:]:
        result[column] = table[column].to_numpy()
    result['first_peak'] = pd.to_datetime(result.first_peak, utc=True)
    result['class'] = class_bin(result.logflux)
    disk = positions.set_index(KEY)
    located = disk.reindex(pd.MultiIndex.from_arrays([result.harp, result.run_start]))
    result['disk'] = located[BAND].to_numpy()
    result['abs_cmd_deg'] = located['disk__abs_cmd_deg'].to_numpy()
    result['disk_side'] = located[SIDE].to_numpy()
    if result.disk.isna().any():
        raise ValueError('A positive run starts at a window without a disk position')
    hours = pd.Timedelta('1h')
    result['lead_hours'] = (result.first_peak-result.first_alert_time)/hours
    result['lead_from_episode_hours'] = (result.first_peak-result.episode_start)/hours
    result['delay_hours'] = (result.first_alert_time-result.run_start)/hours
    return result


def bin_rows(runs, year, fallback, scale):
    rows = []
    for factor, (bins, excluded) in FACTORS.items():
        for status in STATUSES:
            part = runs[runs.status.eq(status)]
            classified = part[part[factor].ne(excluded)]
            for name in [*bins, excluded]:
                sel = part[part[factor].eq(name)]
                rows.append(dict(year=year, alert_fallback=fallback, class_scale=scale, factor=factor, bin=name, status=status,
                                 runs=len(sel), positive_windows=int(sel.windows.sum()),
                                 alarmed_positive_windows=int(sel.alarmed_windows.sum()), harps=int(sel.harp.nunique()),
                                 share_of_status=len(sel)/len(part) if len(part) else None,
                                 share_of_classified=(len(sel)/len(classified) if len(classified) else None) if name != excluded else None))
    for status in STATUSES:
        part = runs[runs.status.eq(status)]
        for reason in UNMATCHED_REASONS:
            sel = part[part.unmatched_reason.eq(reason)]
            rows.append(dict(year=year, alert_fallback=fallback, class_scale=scale, factor='unmatched_reason', bin=reason,
                             status=status, runs=len(sel), positive_windows=int(sel.windows.sum()),
                             alarmed_positive_windows=int(sel.alarmed_windows.sum()), harps=int(sel.harp.nunique()),
                             share_of_status=len(sel)/len(part) if len(part) else None, share_of_classified=None))
    return rows


def difference_rows(runs, year, fallback, scale, draws=1000, seed=24, minimum=MINIMUM_RUNS):
    """Per factor: focus-bin share among classified missed runs minus among classified alarmed runs, HARP-clustered."""
    rows = []
    missed_all = runs.status.eq('missed').to_numpy()
    for factor, (_, excluded) in FACTORS.items():
        classified = runs[factor].ne(excluded).to_numpy()
        missed, alarmed = missed_all & classified, ~missed_all & classified
        hit = runs[factor].eq(FOCUS[factor]).to_numpy()
        missed_share = float(hit[missed].mean()) if missed.any() else None
        alarmed_share = float(hit[alarmed].mean()) if alarmed.any() else None
        difference = missed_share-alarmed_share if missed_share is not None and alarmed_share is not None else None
        interval = share_bootstrap(runs.harp.to_numpy(), missed, alarmed, hit, draws, seed)
        assessable = bool(missed.sum() >= minimum and alarmed.sum() >= minimum)
        met = bool(assessable and difference is not None and difference > 0 and interval['lower'] is not None and interval['lower'] > 0)
        rows.append(dict(year=year, alert_fallback=fallback, class_scale=scale, factor=factor, focus_bin=FOCUS[factor],
                         missed_classified=int(missed.sum()), alarmed_classified=int(alarmed.sum()), missed_share=missed_share,
                         alarmed_share=alarmed_share, difference=difference, **interval, assessable=assessable, condition_met=met))
    return rows


def lead_rows(runs, year, fallback, scale):
    alarmed = runs[runs.status.eq('alarmed')]
    groups = [('all', alarmed)]
    groups += [(name, alarmed[alarmed['class'].eq(name)]) for name in CLASS_BINS]
    groups += [(name, alarmed[alarmed.onset.eq(name)]) for name in ONSET_BINS]
    rows = []
    for measure in LEAD_MEASURES:
        for name, part in groups:
            values = part[measure].dropna().astype(float)
            row = dict(year=year, alert_fallback=fallback, class_scale=scale, measure=measure, group=name, runs=len(values))
            row.update({f'q{int(round(q*100)):03d}': float(values.quantile(q)) if len(values) else None for q in QUANTILES})
            counts = pd.cut(values, LEAD_EDGES, labels=LEAD_BINS, right=False).value_counts().reindex(LEAD_BINS, fill_value=0)
            row.update({name_: int(counts[name_]) for name_ in LEAD_BINS})
            rows.append(row)
    return rows


def read(met, cycle25=CYCLE25):
    """Exactly one reading for any result; `met` maps factor to {year: bool}. The rules are applied in order."""
    both = [factor for factor in FACTORS if all(met.get(factor, {}).get(y) for y in cycle25)]
    for factor in FACTORS:
        if factor in both:
            return ROUTE[factor]
    if any(sum(bool(met.get(factor, {}).get(y)) for y in cycle25) == 1 for factor in FACTORS):
        return 'E4_partial'
    return 'E5_timing_stands'


def decision(met, years, cycle25=CYCLE25):
    both = [factor for factor in FACTORS if all(met.get(factor, {}).get(y) for y in cycle25)]
    return dict(conditions_by_year={factor: {str(y): bool(met.get(factor, {}).get(y)) for y in years} for factor in FACTORS},
                factors_met_in_both_cycle25_years_list=both, factors_met_in_both_cycle25_years=int(len(both)),
                factors_met_in_one_cycle25_year=[factor for factor in FACTORS
                                                 if sum(bool(met.get(factor, {}).get(y)) for y in cycle25) == 1])


def class_scale(year):
    return 'true_goes16' if year >= SCALE_CUTOVER_YEAR else 'scaled_goes15'


def check_protocol(config):
    """Stop when the protocol asks for anything the frozen runner does not implement."""
    if any(not 2012 <= int(year) <= LAST_DEVELOPMENT_YEAR for year in config['years']):
        raise ValueError('Only development years before the reserved 2024-2025 period are allowed')
    if any(2019 <= int(year) <= 2020 for year in config['years']):
        raise ValueError('A year that straddles the GOES-16 scale cutover cannot be read on one class scale')
    factors = config['factors']
    for factor, (bins, excluded) in FACTORS.items():
        if factors[factor]['bins'] != bins or factors[factor]['excluded_bin'] != excluded or factors[factor]['focus_bin'] != FOCUS[factor]:
            raise ValueError(f'Factor bins differ from the frozen protocol: {factor}')
    if factors['onset']['lookback_hours'] != 72 or config['matching']['tolerance_minutes'] != 5:
        raise ValueError('Lookback or matching tolerance differs from the frozen protocol')
    if config['reading_parameters'] != {'minimum_classified_runs_per_status': MINIMUM_RUNS, 'cycle25_years': list(CYCLE25),
                                        'focus_bins': FOCUS}:
        raise ValueError('Reading parameters differ from the frozen protocol')
    if [key for key in config['reading'] if key != 'exclusive'] != READINGS:
        raise ValueError('Readings differ from the frozen protocol')
    if config['lead_time']['bins'] != LEAD_BINS or config['lead_time']['quantiles'] != QUANTILES:
        raise ValueError('Lead-time bins differ from the frozen protocol')
    if config['bootstrap'] != {'draws': 1000, 'seed': 24, 'cluster': 'harp', 'quantiles': [0.025, 0.975]}:
        raise ValueError('Bootstrap differs from the frozen protocol')
    if any(value != 0 for value in config['budget'].values()):
        raise ValueError('This runner fits nothing, downloads nothing and selects no threshold')
    if config['sgas_issue_dates_before'] != '2024-01-01':
        raise ValueError('SGAS must be read only with issue dates before 2024-01-01')
    if config['reserved_test_accessed'] is not False:
        raise ValueError('Protocol must not access the reserved period')


def run(config_path, output):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir, column = Path(evidence['control']), evidence['probability_column']
    sgas_dir, srs_dir, mapping_dir = Path(evidence['sgas_directory']), Path(evidence['srs_directory']), Path(evidence['mapping_directory'])
    for path, expected in [(control_dir/'report.json', evidence['control_report_sha256']),
                           (sgas_dir/'manifest.json', evidence['sgas_manifest_sha256']),
                           (srs_dir/'manifest.json', evidence['srs_manifest_sha256']),
                           (mapping_dir/'manifest.json', evidence['mapping_manifest_sha256'])]:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    stored_hashes = json.loads((control_dir/'report.json').read_text())['artifact_hashes']
    years = [int(year) for year in config['years']]
    for year in years:
        for name in ['predictions.parquet', 'thresholds.json']:
            if sha(control_dir/str(year)/name) != stored_hashes[f'{year}/{name}']:
                raise ValueError(f'Input changed: {year}/{name}')
    check_source_period(sgas_dir, 'date')
    check_source_period(srs_dir, 'date')
    check_source_period(mapping_dir, 'month')
    refuse_reserved_sources(srs_dir, mapping_dir)
    events, days, problems, event_counts = load_sgas_events(sgas_dir)
    issued, srs_rows, srs_problems = load_srs(srs_dir)
    if issued.issued_utc.max() >= pd.Timestamp('2024-01-01', tz='UTC'):
        raise ValueError('SRS product issued in the reserved period')
    expected_srs = config['sources']['srs_counts']
    if (len(issued), len(srs_rows)) != (expected_srs['products'], expected_srs['rows']):
        raise ValueError('SRS products or rows differ from the protocol')
    positions = srs_positions(issued, srs_rows)
    mapping, _, _ = load_mapping(mapping_dir)
    assert_development_period(pd.to_datetime(pd.Series(mapping.date.astype(str)), utc=True))
    pairs, attribution = attribute_events(events, mapping)
    events['attribution'] = attribution.to_numpy()
    output.mkdir(parents=True)
    # Phase 1: merged and attributed events, alert states, alert episodes and disk positions, without any label column.
    events.to_parquet(output/'events.parquet', index=False)
    pairs.to_parquet(output/'event_harps.parquet', index=False)
    selections = {'events_sha256': sha(output/'events.parquet'), 'event_harps_sha256': sha(output/'event_harps.parquet'),
                  'sgas_days': sorted(str(d) for d in days), 'years': {}}
    for year in years:
        chosen = json.loads((control_dir/str(year)/'thresholds.json').read_text())
        frame = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'prediction_end', column, 'alert_alarm'])
        frame['forecast_time'] = pd.to_datetime(frame.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        end = pd.to_datetime(frame.prediction_end, utc=True).astype('datetime64[ns, UTC]')
        if not frame.forecast_time.dt.year.eq(year).all() or len(frame) != config['population']['windows'][str(year)]:
            raise ValueError(f'Evaluation population changed: {year}')
        if not (end-frame.forecast_time).eq(INTERVAL).all():
            raise ValueError('Prediction interval is not 24 hours')
        assert_development_period(end-pd.Timedelta(nanoseconds=1))
        frame = frame.sort_values(KEY).reset_index(drop=True)
        if not np.array_equal(frame[column].ge(chosen['alert']['threshold']).to_numpy(), frame.alert_alarm.to_numpy(dtype=bool)):
            raise ValueError(f'Stored alert state not reproduced: {year}')
        disk = disk_position_features(frame[KEY], mapping, issued, positions)
        windows = frame[KEY].copy()
        windows['alert_alarm'] = frame.alert_alarm.to_numpy(dtype=bool)
        windows['alert_episode_start'] = alert_episode_start(windows)
        windows[BAND] = disk[BAND].to_numpy()
        windows['disk__abs_cmd_deg'] = disk['disk__abs_cmd_deg'].to_numpy()
        windows[SIDE] = disk[SIDE].to_numpy()
        windows.to_parquet(output/f'windows_{year}.parquet', index=False)
        selections['years'][str(year)] = dict(alert=chosen['alert'], windows_sha256=sha(output/f'windows_{year}.parquet'),
                                              class_scale=class_scale(year))
    fallback_years = [year for year in years if selections['years'][str(year)]['alert']['fallback']]
    if fallback_years != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    (output/'selections.json').write_text(json.dumps(selections, indent=2)+'\n')
    selections_sha = sha(output/'selections.json')
    # Phase 2: evaluation labels are read only now.
    for name in ['events', 'event_harps']:
        if sha(output/f'{name}.parquet') != selections[f'{name}_sha256']:
            raise ValueError('Events changed before labels were read')
    labels = load_labels(Path(evidence['table']), evidence['table_report_sha256'])
    draws, seed = config['bootstrap']['draws'], config['bootstrap']['seed']
    bins, differences, leads, met, run_counts = [], [], [], {factor: {} for factor in FACTORS}, {}
    for year in years:
        chosen = selections['years'][str(year)]
        if sha(output/f'windows_{year}.parquet') != chosen['windows_sha256']:
            raise ValueError(f'Window attributes changed before labels were read: {year}')
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target'])
        stored['forecast_time'] = pd.to_datetime(stored.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        windows = pd.read_parquet(output/f'windows_{year}.parquet')
        frame = stored.merge(windows, on=KEY, how='inner', validate='one_to_one')
        frame = frame.merge(labels.rename(columns={'target': 'table_target'}), on=KEY, how='left', validate='one_to_one')
        if len(frame) != len(stored) or not frame.table_target.eq(frame.target).all():
            raise ValueError(f'Evaluation labels do not match the relabelled table: {year}')
        if int(frame.target.sum()) != config['population']['positive_windows'][str(year)]:
            raise ValueError(f'Positive windows changed: {year}')
        frame = frame.sort_values(KEY).reset_index(drop=True)
        runs = positive_runs(frame)
        reference = positive_run_stats(frame.assign(alarm=frame.alert_alarm.astype(bool)))
        if (len(runs), int(runs.alarmed.sum())) != reference[:2]:
            raise ValueError(f'Positive runs do not reproduce positive_run_stats: {year}')
        if (len(runs), int(runs.alarmed.sum())) != (config['population']['positive_runs'][str(year)],
                                                     config['population']['alarmed_positive_runs'][str(year)]):
            raise ValueError(f'Positive runs or alarmed positive runs changed: {year}')
        runs = run_attributes(runs, events, pairs, mapping, days, windows)
        fallback, scale = bool(chosen['alert']['fallback']), chosen['class_scale']
        runs.assign(year=year, alert_fallback=fallback, class_scale=scale).to_parquet(output/f'runs_{year}.parquet', index=False)
        bins.extend(bin_rows(runs, year, fallback, scale))
        year_differences = difference_rows(runs, year, fallback, scale, draws, seed,
                                           config['reading_parameters']['minimum_classified_runs_per_status'])
        differences.extend(year_differences)
        for row in year_differences:
            met[row['factor']][year] = row['condition_met']
        leads.extend(lead_rows(runs, year, fallback, scale))
        run_counts[str(year)] = dict(positive_runs=len(runs), alarmed=int(runs.alarmed.sum()), missed=int((~runs.alarmed).sum()),
                                     matched=int(runs['class'].ne('unmatched').sum()), edge_matches=int(runs.edge_match.sum()),
                                     several_matched_events=int(runs.matched_events.gt(1).sum()))
    pd.DataFrame(bins).to_csv(output/'bins.csv', index=False)
    pd.DataFrame(differences).to_csv(output/'differences.csv', index=False)
    pd.DataFrame(leads).to_csv(output/'lead_times.csv', index=False)
    reading = read(met)
    protocol_sha = sha(config_path)
    result = {'protocol': config['id'], 'protocol_sha256': protocol_sha, 'config_sha256': protocol_sha,
              'control_report_sha256': evidence['control_report_sha256'], 'table_report_sha256': evidence['table_report_sha256'],
              'sgas_manifest_sha256': evidence['sgas_manifest_sha256'], 'srs_manifest_sha256': evidence['srs_manifest_sha256'],
              'mapping_manifest_sha256': evidence['mapping_manifest_sha256'], 'selections_sha256': selections_sha,
              'years': years, 'alert_fallback_years': fallback_years,
              'class_scale': {str(y): selections['years'][str(y)]['class_scale'] for y in years},
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'sgas_problems': problems, 'sgas_events': event_counts,
              'event_attribution': {name: int(events.attribution.eq(name).sum()) for name in ['single', 'multiple', 'unmapped', 'no_region']},
              'srs_products': len(issued), 'srs_rows': len(srs_rows), 'srs_problems': srs_problems,
              'runs': run_counts, 'decision': decision(met, years), 'reading': reading, 'outcome_label': OUTCOME[reading],
              'model_fits': 0, 'downloads': 0, 'new_thresholds': 0, 'sgas_used_as_feature': False, 'srs_used_as_feature': False,
              'reserved_test_accessed': False, 'model_promoted': False, 'threshold_changed': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    return result, pd.DataFrame(differences)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('config/missed-run-audit-v1.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table.round(4).to_string(index=False))
    print(json.dumps({'decision': result['decision'], 'reading': result['reading']}, indent=1))
