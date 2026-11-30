"""SGAS activity in the prediction interval of alert false positives and flaring-HARP true negatives (config/alert-fp-activity-v1.json).

Zero fits. SGAS events are used only to describe evaluation windows of the stored control, never as a model input,
a threshold input or a label.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.full_data import sha256
from scripts.audit_activity_history import attach_history, log_flux, parse_sgas
from scripts.audit_alarm_persistence import sha
from scripts.audit_alert_cooldown import CLASSES as DIRECTIONS
from scripts.audit_alert_cooldown import assert_development_period, direction_classes, load_labels
from scripts.audit_history_latency_ceiling import parse_event_times
from scripts.audit_region_context_sources import load_mapping

KEY = ['harp', 'forecast_time']
CATEGORIES = ['class_near_miss', 'other_region_mx', 'weak_activity', 'none']
UNMAPPED = 'unmapped'
ROWS = [*CATEGORIES, UNMAPPED]
POPULATIONS = ['alert_fp', 'tn_flaring_harp']
TERCILES = ['low', 'middle', 'high', 'missing']
C5 = log_flux('C', '5.0')
MX = -5.0
EPS = 1e-9
EDGE = pd.Timedelta('1h')
INTERVAL = pd.Timedelta('24h')
NEAR_MISS_BOUND = 0.25
CYCLE25 = (2022, 2023)
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
LAST_DEVELOPMENT_YEAR = 2023
OUTCOME = {'K1_class_route': 'result:goal-met', 'K2_partial': 'result:partial', 'K3_timing_stands': 'result:no-gain'}


def load_sgas_before_reserved(directory):
    """SGAS products with issue date before 2024-01-01 only; later records are never opened.

    Returns the products (issue time and X-ray background, the input of attach_history), the event rows with their event
    time (End, else Max, else Begin, on the UT day before issue) and the set of UT event days covered by a product.
    """
    manifest = json.loads((directory/'manifest.json').read_text())
    products, events, problems = [], [], {'not_ok': 0, 'no_issue_time': 0, 'skipped_reserved': 0}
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
        issued, rows, background, _ = parse_sgas(text)
        if issued is None:
            problems['no_issue_time'] += 1
            continue
        assert_development_period([issued])
        products.append({'issued_utc': issued, 'background': background})
        # Event times come from the latency-ceiling parser, which keeps the rows with a valid Begin clock.
        for row in parse_event_times(text):
            events.append({'issued_utc': issued, 'noaa': row['noaa'], 'logflux': row['logflux'], 'event_time': row['event_time']})
    products = pd.DataFrame(products).drop_duplicates('issued_utc').sort_values('issued_utc').reset_index(drop=True)
    events = pd.DataFrame(events, columns=['issued_utc', 'noaa', 'logflux', 'event_time'])
    events['event_time'] = pd.to_datetime(events.event_time, utc=True)
    assert_development_period(events.event_time)
    days = set((products.issued_utc.dt.normalize()-pd.Timedelta('1D')).dt.date)
    return products, events, days, problems


def _range_count(times, cumulative, lo, hi):
    """Number of flagged events with time in [lo, hi); times sorted, cumulative the prefix sum of the flag."""
    return cumulative[np.searchsorted(times, hi, side='left')]-cumulative[np.searchsorted(times, lo, side='left')]


def _prefix(flag):
    return np.concatenate([[0], np.cumsum(np.asarray(flag, dtype=np.int64))])


def activity_categories(frame, mapping, events, days):
    """Category of every window by the SGAS events in its prediction interval [forecast_time, prediction_end), first match.

    Uses harp, forecast_time and prediction_end only, never a label or a probability. Regions of the HARP are the NOAA
    numbers mapped to it on the UT dates of forecast_time and of the last instant of the interval.
    """
    base = frame[['harp', 'forecast_time', 'prediction_end']].reset_index(drop=True).copy()
    start = pd.to_datetime(base.forecast_time, utc=True).astype('datetime64[ns, UTC]')
    end = pd.to_datetime(base.prediction_end, utc=True).astype('datetime64[ns, UTC]')
    if not (end-start).eq(INTERVAL).all():
        raise ValueError('Prediction interval is not 24 hours')
    assert_development_period(start)
    assert_development_period(end-pd.Timedelta(nanoseconds=1))
    first_day, last_day = start.dt.date, (end-pd.Timedelta(nanoseconds=1)).dt.date
    covered = list(days)
    has_sgas = (first_day.isin(covered) & last_day.isin(covered)).to_numpy()
    t0 = start.astype('int64').to_numpy()
    t1 = end.astype('int64').to_numpy()
    hour = EDGE.value
    # Regions of each window, deduplicated over the two dates.
    pairs = pd.concat([pd.DataFrame({'index': base.index, 'harp': base.harp, 'date': first_day}),
                       pd.DataFrame({'index': base.index, 'harp': base.harp, 'date': last_day})])
    pairs = pairs.merge(mapping[['harp', 'date', 'noaa']], on=['harp', 'date'])[['index', 'noaa']].drop_duplicates()
    has_region = np.zeros(len(base), dtype=bool)
    has_region[pairs['index'].to_numpy()] = True
    n = len(base)
    near, near_core, weak, weak_core, same_mx, same_mx_core = (np.zeros(n, dtype=np.int64) for _ in range(6))
    ev = events.dropna(subset=['event_time']).copy()
    ev['ns'] = pd.to_datetime(ev.event_time, utc=True).astype('datetime64[ns, UTC]').astype('int64')
    ev = ev.sort_values('ns', kind='stable')
    flux = ev.logflux.to_numpy()
    numbered = ev.noaa.notna().to_numpy()
    regional = {noaa: group for noaa, group in ev[numbered].groupby('noaa')}
    for noaa, rows in pairs.groupby('noaa'):
        group = regional.get(noaa)
        if group is None:
            continue
        index = rows['index'].to_numpy()
        times, gf = group.ns.to_numpy(), group.logflux.to_numpy()
        g_near, g_mx = (gf >= C5-EPS) & (gf < MX-EPS), gf >= MX-EPS
        g_weak = ~(g_near | g_mx)  # below C5.0, or no X-ray class
        lo, hi, clo, chi = t0[index], t1[index], t0[index]+hour, t1[index]-hour
        for total, core, flag in [(near, near_core, g_near), (weak, weak_core, g_weak), (same_mx, same_mx_core, g_mx)]:
            prefix = _prefix(flag)
            np.add.at(total, index, _range_count(times, prefix, lo, hi))
            np.add.at(core, index, _range_count(times, prefix, clo, chi))
    times = ev.ns.to_numpy()
    is_mx = flux >= MX-EPS
    numbered_mx, unnumbered_mx = _prefix(is_mx & numbered), _prefix(is_mx & ~numbered)
    disk_mx = _range_count(times, numbered_mx, t0, t1)
    disk_mx_core = _range_count(times, numbered_mx, t0+hour, t1-hour)
    other = disk_mx-same_mx
    other_core = disk_mx_core-same_mx_core
    mapped = has_region & has_sgas
    category = np.select([~mapped, near > 0, other > 0, weak > 0], [UNMAPPED, 'class_near_miss', 'other_region_mx', 'weak_activity'],
                         'none')
    edge_only = np.select([category == 'class_near_miss', category == 'other_region_mx', category == 'weak_activity'],
                          [near_core == 0, other_core == 0, weak_core == 0], False)
    out = pd.DataFrame({'harp': base.harp, 'forecast_time': start})
    out['category'] = category
    out['unmapped_reason'] = np.select([~has_region & ~has_sgas, ~has_region, ~has_sgas], ['no_region_no_sgas', 'no_region', 'no_sgas'],
                                       '')
    out['edge_only'] = edge_only.astype(bool)
    out['same_region_near_miss_events'] = near
    out['other_region_mx_events'] = other
    out['same_region_weak_events'] = weak
    out['same_region_mx_events'] = same_mx
    out['unnumbered_mx_events'] = _range_count(times, unnumbered_mx, t0, t1)
    out.index = frame.index
    return out


def background_terciles(background):
    """Tercile edges of xray_background_log over all evaluation windows of a year; computed without labels."""
    values = pd.Series(background).dropna()
    if not len(values):
        return None
    return [float(values.quantile(1/3)), float(values.quantile(2/3))]


def tercile_of(background, edges):
    values = pd.Series(background).to_numpy(dtype=float)
    if edges is None:
        return np.full(len(values), 'missing', dtype=object)
    return np.select([np.isnan(values), values <= edges[0], values <= edges[1]], ['missing', 'low', 'middle'], 'high')


def share_bootstrap(harp, in_fp, in_tn, hit, draws=1000, seed=24):
    """HARP-cluster bootstrap of (share of `hit` among in_fp) minus (share among in_tn), 2.5 and 97.5 percent quantiles."""
    counts = pd.DataFrame({'harp': np.asarray(harp), 'nf': in_fp, 'kf': in_fp & hit, 'nt': in_tn, 'kt': in_tn & hit})
    counts = counts[counts.nf | counts.nt].groupby('harp').sum().to_numpy(dtype=float)
    if not len(counts):
        return dict(lower=None, upper=None, draws_used=0)
    rng = np.random.default_rng(seed)
    differences = []
    for _ in range(draws):
        nf, kf, nt, kt = counts[rng.integers(0, len(counts), len(counts))].sum(axis=0)
        if nf and nt:
            differences.append(kf/nf-kt/nt)
    if not differences:
        return dict(lower=None, upper=None, draws_used=0)
    return dict(lower=float(np.quantile(differences, .025)), upper=float(np.quantile(differences, .975)), draws_used=len(differences))


def population_masks(frame):
    """Alert false positives, and true negatives of HARPs with at least one positive window in the year. Uses labels."""
    alert = frame.alert_alarm.to_numpy(dtype=bool)
    target = frame.target.eq(1).to_numpy()
    flaring = frame.harp.isin(frame.harp[target]).to_numpy()
    return {'alert_fp': alert & ~target, 'tn_flaring_harp': ~alert & ~target & flaring}


def category_rows(frame, masks, year, fallback):
    rows = []
    for population, mask in masks.items():
        part = frame[mask]
        classified = part[part.category.ne(UNMAPPED)]
        for name in ROWS:
            sel = part[part.category.eq(name)]
            rows.append(dict(year=year, alert_fallback=fallback, population=population, category=name, windows=len(sel),
                             harps=int(sel.harp.nunique()), share_of_population=len(sel)/len(part) if len(part) else None,
                             share_of_classified=(len(sel)/len(classified) if len(classified) else None) if name != UNMAPPED else None,
                             edge_only_windows=int(sel.edge_only.sum()),
                             edge_only_share=float(sel.edge_only.mean()) if len(sel) and name not in ('none', UNMAPPED) else None,
                             same_region_mx_windows=int(sel.same_region_mx_events.gt(0).sum()),
                             unnumbered_mx_windows=int(sel.unnumbered_mx_events.gt(0).sum()),
                             no_region_windows=int(sel.unmapped_reason.isin(['no_region', 'no_region_no_sgas']).sum()),
                             no_sgas_windows=int(sel.unmapped_reason.isin(['no_sgas', 'no_region_no_sgas']).sum())))
    return rows


def difference_rows(frame, masks, year, fallback, draws=1000, seed=24):
    """Share of each category among classified windows, alert FP minus flaring-HARP TN, with HARP-cluster intervals."""
    classified = frame.category.ne(UNMAPPED).to_numpy()
    fp, tn = masks['alert_fp'] & classified, masks['tn_flaring_harp'] & classified
    rows = []
    for name in CATEGORIES:
        hit = frame.category.eq(name).to_numpy()
        fp_share = float(hit[fp].mean()) if fp.any() else None
        tn_share = float(hit[tn].mean()) if tn.any() else None
        interval = share_bootstrap(frame.harp.to_numpy(), fp, tn, hit, draws, seed)
        rows.append(dict(year=year, alert_fallback=fallback, category=name, alert_fp_classified=int(fp.sum()),
                         tn_classified=int(tn.sum()), alert_fp_share=fp_share, tn_share=tn_share,
                         difference=fp_share-tn_share if fp_share is not None and tn_share is not None else None, **interval))
    return rows


def direction_rows(frame, fp_classes, year, fallback):
    """Alert false-positive windows of the control by cooldown direction class crossed with the activity category."""
    merged = fp_classes[[*KEY, 'direction']].merge(frame[[*KEY, 'category']], on=KEY, how='left', validate='one_to_one')
    rows = []
    for direction in DIRECTIONS:
        part = merged[merged.direction.eq(direction)]
        classified = part[part.category.ne(UNMAPPED)]
        for name in ROWS:
            count = int(part.category.eq(name).sum())
            rows.append(dict(year=year, alert_fallback=fallback, direction=direction, category=name, windows=count,
                             share_of_direction=count/len(part) if len(part) else None,
                             share_of_classified=(count/len(classified) if len(classified) else None) if name != UNMAPPED else None))
    return rows


def background_rows(frame, year, fallback):
    """Alert false-positive rate (FP over negative windows) and alert precision per background tercile."""
    alert = frame.alert_alarm.to_numpy(dtype=bool)
    target = frame.target.eq(1).to_numpy()
    rows = []
    for tercile in TERCILES:
        mask = frame.background_tercile.eq(tercile).to_numpy()
        negatives, fp, tp = int((mask & ~target).sum()), int((mask & alert & ~target).sum()), int((mask & alert & target).sum())
        rows.append(dict(year=year, alert_fallback=fallback, tercile=tercile, windows=int(mask.sum()), negative_windows=negatives,
                         alert_windows=fp+tp, alert_fp=fp, alert_tp=tp, alert_fp_rate=fp/negatives if negatives else None,
                         alert_precision=tp/(fp+tp) if fp+tp else None))
    return rows


def year_condition(differences, bound=NEAR_MISS_BOUND):
    """The frozen per-year condition on class_near_miss: share of classified alert FP >= bound and interval lower bound > 0."""
    row = next(r for r in differences if r['category'] == 'class_near_miss')
    share, lower = row['alert_fp_share'], row['lower']
    return bool(share is not None and share >= bound and lower is not None and lower > 0)


def read(met, years, cycle25=CYCLE25):
    """Exactly one reading for any result; the rules are applied in order."""
    in_cycle25 = sum(bool(met.get(y)) for y in cycle25)
    if in_cycle25 == len(cycle25):
        return 'K1_class_route'
    if in_cycle25 >= 1 or sum(bool(met.get(y)) for y in years) >= 3:
        return 'K2_partial'
    return 'K3_timing_stands'


def decision(met, years, cycle25=CYCLE25):
    return dict(years_meeting_class_condition=[int(y) for y in years if met.get(y)],
                n_years_meeting_class_condition=int(sum(bool(met.get(y)) for y in years)),
                cycle25_years_meeting_class_condition=int(sum(bool(met.get(y)) for y in cycle25)))


def check_protocol(config):
    """Stop when the protocol asks for anything the frozen runner does not implement."""
    if any(not 2012 <= int(year) <= LAST_DEVELOPMENT_YEAR for year in config['years']):
        raise ValueError('Only development years before the reserved 2024-2025 period are allowed')
    if list(config['categories']['order']) != CATEGORIES or config['categories']['unmapped_row'] != UNMAPPED:
        raise ValueError('Activity categories differ from the frozen protocol')
    if config['reading_parameters'] != {'near_miss_share_bound': NEAR_MISS_BOUND, 'cycle25_years': list(CYCLE25),
                                        'other_years_needed_for_partial': 3}:
        raise ValueError('Reading parameters differ from the frozen protocol')
    if config['bootstrap'] != {'draws': 1000, 'seed': 24, 'cluster': 'harp', 'quantiles': [0.025, 0.975]}:
        raise ValueError('Bootstrap differs from the frozen protocol')
    budget = config['budget']
    if budget['model_fits'] != 0 or budget['downloads'] != 0 or budget['new_thresholds'] != 0:
        raise ValueError('This runner fits nothing, downloads nothing and selects no threshold')
    if config['sgas_issue_dates_before'] != '2024-01-01':
        raise ValueError('SGAS must be read only with issue dates before 2024-01-01')
    if config['reserved_test_accessed'] is not False:
        raise ValueError('Protocol must not access the reserved period')


def check_source_period(directory, key):
    manifest = json.loads((directory/'manifest.json').read_text())
    if manifest['period'][1] > '2023-12-31':
        raise ValueError(f'Source manifest reaches the reserved period: {directory}')
    if key == 'month' and any(record['month'] >= '2024-01' for record in manifest['records']):
        raise ValueError(f'Source manifest reaches the reserved period: {directory}')


def run(config_path, output):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir, column = Path(evidence['control']), evidence['probability_column']
    sgas_dir, mapping_dir = Path(evidence['sgas_directory']), Path(evidence['mapping_directory'])
    for path, expected in [(control_dir/'report.json', evidence['control_report_sha256']),
                           (sgas_dir/'manifest.json', evidence['sgas_manifest_sha256']),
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
    check_source_period(mapping_dir, 'month')
    products, events, days, problems = load_sgas_before_reserved(sgas_dir)
    mapping, _, _ = load_mapping(mapping_dir)
    assert_development_period(pd.to_datetime(pd.Series(mapping.date.astype(str)), utc=True))
    output.mkdir(parents=True)
    # Phase 1: categories, background terciles and stored alert states, without any label column.
    selections = {}
    for year in years:
        chosen = json.loads((control_dir/str(year)/'thresholds.json').read_text())
        frame = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'prediction_end', column, 'alert_alarm'])
        frame['forecast_time'] = pd.to_datetime(frame.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        if not frame.forecast_time.dt.year.eq(year).all() or len(frame) != config['population']['windows'][str(year)]:
            raise ValueError(f'Evaluation population changed: {year}')
        frame = frame.sort_values(KEY).reset_index(drop=True)
        if not np.array_equal(frame[column].ge(chosen['alert']['threshold']).to_numpy(), frame.alert_alarm.to_numpy(dtype=bool)):
            raise ValueError(f'Stored alert state not reproduced: {year}')
        categories = activity_categories(frame, mapping, events, days)
        background = attach_history(frame[KEY], mapping, products, events[['issued_utc', 'noaa', 'logflux']]).xray_background_log
        edges = background_terciles(background)
        categories['xray_background_log'] = background.to_numpy()
        categories['background_tercile'] = tercile_of(background, edges)
        categories['alert_alarm'] = frame.alert_alarm.to_numpy(dtype=bool)
        categories.to_parquet(output/f'categories_{year}.parquet', index=False)
        selections[str(year)] = dict(alert=chosen['alert'], background_tercile_edges=edges,
                                     categories_sha256=sha(output/f'categories_{year}.parquet'),
                                     windows_per_category={name: int(categories.category.eq(name).sum()) for name in ROWS})
    fallback_years = [year for year in years if selections[str(year)]['alert']['fallback']]
    if fallback_years != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    (output/'selections.json').write_text(json.dumps(selections, indent=2)+'\n')
    selections_sha = sha(output/'selections.json')
    # Phase 2: evaluation labels are read only now.
    labels = load_labels(Path(evidence['table']), evidence['table_report_sha256'])
    draws, seed = config['bootstrap']['draws'], config['bootstrap']['seed']
    counts, differences, directions, terciles, met = [], [], [], [], {}
    for year in years:
        chosen = selections[str(year)]
        if sha(output/f'categories_{year}.parquet') != chosen['categories_sha256']:
            raise ValueError(f'Categories changed before labels were read: {year}')
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target'])
        stored['forecast_time'] = pd.to_datetime(stored.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        frame = stored.merge(pd.read_parquet(output/f'categories_{year}.parquet'), on=KEY, how='inner', validate='one_to_one')
        frame = frame.merge(labels.rename(columns={'target': 'table_target'}), on=KEY, how='left', validate='one_to_one')
        if len(frame) != len(stored) or not frame.table_target.eq(frame.target).all():
            raise ValueError(f'Evaluation labels do not match the relabelled table: {year}')
        if int(frame.target.sum()) != config['population']['positive_windows'][str(year)]:
            raise ValueError(f'Positive windows changed: {year}')
        frame = frame.sort_values(KEY).reset_index(drop=True)
        fallback = bool(chosen['alert']['fallback'])
        masks = population_masks(frame)
        counts.extend(category_rows(frame, masks, year, fallback))
        year_differences = difference_rows(frame, masks, year, fallback, draws, seed)
        differences.extend(year_differences)
        met[year] = year_condition(year_differences, config['reading_parameters']['near_miss_share_bound'])
        fp_classes = direction_classes(frame, frame.alert_alarm.to_numpy(dtype=bool), 72)
        directions.extend(direction_rows(frame, fp_classes, year, fallback))
        terciles.extend(background_rows(frame, year, fallback))
        frame[masks['alert_fp'] | masks['tn_flaring_harp']].assign(
            population=np.where(masks['alert_fp'], 'alert_fp', 'tn_flaring_harp')[masks['alert_fp'] | masks['tn_flaring_harp']]
        ).drop(columns=['table_target']).to_parquet(output/f'windows_{year}.parquet', index=False)
    pd.DataFrame(counts).to_csv(output/'categories.csv', index=False)
    pd.DataFrame(differences).to_csv(output/'differences.csv', index=False)
    pd.DataFrame(directions).to_csv(output/'directions.csv', index=False)
    pd.DataFrame(terciles).to_csv(output/'background_terciles.csv', index=False)
    reading = read(met, years)
    protocol_sha = sha(config_path)
    result = {'protocol': config['id'], 'protocol_sha256': protocol_sha, 'config_sha256': protocol_sha,
              'control_report_sha256': evidence['control_report_sha256'], 'table_report_sha256': evidence['table_report_sha256'],
              'sgas_manifest_sha256': evidence['sgas_manifest_sha256'], 'mapping_manifest_sha256': evidence['mapping_manifest_sha256'],
              'selections_sha256': selections_sha, 'years': years, 'alert_fallback_years': fallback_years,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'sgas_products_read': len(products), 'sgas_event_rows': len(events), 'sgas_problems': problems,
              'class_condition_by_year': {str(y): met[y] for y in years}, 'decision': decision(met, years),
              'reading': reading, 'outcome_label': OUTCOME[reading],
              'model_fits': 0, 'downloads': 0, 'new_thresholds': 0, 'sgas_used_as_feature': False,
              'reserved_test_accessed': False, 'model_promoted': False, 'threshold_changed': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2)+'\n')
    return result, pd.DataFrame(differences)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('config/alert-fp-activity-v1.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table.round(4).to_string(index=False))
    print(json.dumps({'decision': result['decision'], 'reading': result['reading']}, indent=1))
