"""Training labels harmonized across the GOES-16 XRS-B scaling cutover, at the alert tier (config/goes-scale-harmonization-v1.json).

Run once from the repository root:
    OMP_NUM_THREADS=3 python -m scripts.audit_goes_scale_harmonization --config config/goes-scale-harmonization-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>

The run downloads the SWPC edited event lists named by the protocol (2010-05-01 to 2019-12-08 only, at most 20 MB) into
<output>/event_lists before any fit.
"""
import argparse
import gc
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.data import FEATURE_COLUMNS
from helio24.goes_scale import (attribute, check_observatories, event_list_dates, event_list_url, harmonized_target,
                                harmonizing_events, parse_xra)
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap, precision_at_recall
from scripts.audit_alarm_persistence import sha
from scripts.audit_cycle25 import decomposition
from scripts.audit_cycle25_relabelled import alert_false_positive_origin
from scripts.audit_late_positive_weighting import descriptive_alert
from scripts.audit_near_miss_weighting import blind, entry, fit_weighted
from scripts.audit_region_context_sources import load_mapping
from scripts.audit_two_tier import point
from scripts.rebuild_walk_forward_v2 import select_thresholds

KEY = ['harp', 'forecast_time']
TIERS = ['watch', 'alert']
META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
CANDIDATES = ['refit_unchanged', 'scale_harmonized']
CYCLE25 = [2022, 2023]
HARM_CHECK_YEARS = [2014, 2015, 2016, 2017]
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
READINGS = ['G1_harmonized_helps', 'G2_refit_only', 'G3_no_gain']
FROZEN = dict(xrs_b_scaling_factor=0.7, cutover_utc='2019-12-09T00:00:00Z', first_file_date='2010-05-01',
              last_file_date='2019-12-08', scaled_class_from='C7.0', scaled_class_to='C9.9', last_scaled_goes=15)
LOW_TENTHS, HIGH_TENTHS = 70, 99
DOWNLOAD = dict(max_total_bytes=20_000_000, max_file_bytes=65_536, max_unavailable_days=35)
CUTOVER = pd.Timestamp(FROZEN['cutover_utc'])
POPULATION_CHECKED = ['train_rows', 'train_positives', 'train_negatives', 'train_rows_before_cutover',
                      'train_negatives_before_cutover']


def check_protocol(config):
    """Refuse anything but the frozen arms, factor, cutover, class band, download bounds, budget and years."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if [c['id'] for c in config['candidates']] != CANDIDATES:
        raise ValueError('Candidate set differs from the frozen one')
    harmonization = config['harmonization']
    if any(harmonization.get(k) != v for k, v in FROZEN.items()):
        raise ValueError('Scaling factor, cutover, file dates or class band differ from the frozen ones')
    if not np.isclose(LOW_TENTHS/10*1e-6/FROZEN['xrs_b_scaling_factor'], 1e-5):
        raise ValueError('The lower class edge must be the true-flux M1.0 threshold')
    download = config['download']
    if any(download.get(k) != v for k, v in DOWNLOAD.items()):
        raise ValueError('Download bounds differ from the frozen ones')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years):
        raise ValueError('Only development years before the reserved test are allowed')
    if not set(CYCLE25) <= set(years):
        raise ValueError('The reading needs 2022 and 2023')
    if config['budget']['constituent_fits'] != len(years)*len(CANDIDATES)*2:
        raise ValueError('Fit budget differs from arms x years x constituents')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')


def curl_fetch(url, path):
    command = ['curl', '--fail', '--silent', '--show-error', '--location', '--max-time', '25',
               '--max-filesize', str(DOWNLOAD['max_file_bytes']), '--proto', '=https', '--output', str(path), url]
    result = subprocess.run(command, capture_output=True, text=True, timeout=40)
    if result.returncode != 0 and path.exists():
        path.unlink()
    return result.returncode == 0, result.stderr.strip() or None


def download_event_lists(directory, fetch=curl_fetch):
    """The protocol's bounded download: one file per day before the cutover, each retried once, at most 20 MB in all."""
    dates = event_list_dates(FROZEN['first_file_date'], FROZEN['last_file_date'], CUTOVER)
    directory.mkdir(parents=True)
    records, total = [], 0
    for date in dates:
        url = event_list_url(date)
        path = directory/f'{date:%Y%m%d}events.txt'
        ok, error = fetch(url, path)
        if not ok:
            ok, error = fetch(url, path)
        record = dict(date=f'{date:%Y-%m-%d}', url=url, status='downloaded' if ok else 'unavailable', error=error)
        if ok:
            size = path.stat().st_size
            if size > DOWNLOAD['max_file_bytes']:
                raise RuntimeError(f'Event list above the file bound: {path.name}')
            total += size
            record.update(bytes=size, sha256=sha(path))
            if total > DOWNLOAD['max_total_bytes']:
                raise RuntimeError('Download bound of the protocol exceeded')
        records.append(record)
    unavailable = [r['date'] for r in records if r['status'] != 'downloaded']
    manifest = dict(first=FROZEN['first_file_date'], last=FROZEN['last_file_date'], files=len(records), bytes=total,
                    unavailable_days=unavailable, retrieved_utc=datetime.now(timezone.utc).isoformat(), records=records)
    if len(unavailable) > DOWNLOAD['max_unavailable_days']:
        raise RuntimeError(f'{len(unavailable)} event lists unavailable, more than the protocol allows')
    return manifest


def read_events(directory, manifest):
    rows = []
    for record in manifest['records']:
        if record['status'] != 'downloaded':
            continue
        path = directory/f'{pd.Timestamp(record["date"]):%Y%m%d}events.txt'
        if sha(path) != record['sha256']:
            raise ValueError(f'Event list changed after download: {path.name}')
        rows.extend(parse_xra(path.read_text(errors='strict'), pd.Timestamp(record['date'])))
    columns = ['file_date', 'event_number', 'begin', 'maximum', 'end', 'observatory', 'goes_number', 'goes_class', 'letter',
               'class_tenths', 'noaa', 'peak_time', 'line_number']
    events = pd.DataFrame(rows, columns=columns)
    events['peak_time'] = pd.to_datetime(events.peak_time, utc=True)
    check_observatories(events, FROZEN['last_scaled_goes'])
    regions = events.noaa.dropna()
    if len(regions) and not regions.between(11000, 12999).all():
        raise ValueError('A NOAA region outside 11000 to 12999 before the cutover: the region normalization is wrong')
    return events


def events_phase(output, mapping, fetch=curl_fetch):
    """Phase 0: download, parse and attribute the harmonizing events. No window label is read here."""
    directory = output/'event_lists'
    manifest = download_event_lists(directory, fetch)
    (output/'event_lists.json').write_text(json.dumps(manifest, indent=2)+'\n')
    xra = read_events(directory, manifest)
    if len(xra) and xra.peak_time.dropna().max() >= RESERVED_START:
        raise ValueError('Reserved period in the event lists')
    chosen = attribute(harmonizing_events(xra, LOW_TENTHS, HIGH_TENTHS), mapping, CUTOVER)
    chosen.to_csv(output/'harmonizing_events.csv', index=False)
    last_by_satellite = xra.groupby('observatory').file_date.max()
    summary = dict(xra_rows=int(len(xra)), xra_rows_by_observatory={k: int(v) for k, v in xra.observatory.value_counts().items()},
                   last_file_date_by_observatory={k: str(v) for k, v in last_by_satellite.items()},
                   harmonizing_events=int(len(chosen)),
                   harmonizing_events_with_region=int(chosen.noaa.notna().sum()),
                   outcomes={o: int(chosen.outcome.eq(o).sum()) for o in ['attributed', 'ambiguous', 'unmapped', 'no_region',
                                                                            'no_peak', 'after_cutover']},
                   per_year={str(y): int(n) for y, n in chosen.peak_time.dt.year.value_counts().sort_index().items()})
    return chosen[chosen.outcome.eq('attributed')].reset_index(drop=True), summary


def unchanged_fit(base, x, y_train, y_cal):
    """The unchanged walk-forward-v1 recipes, unweighted (weight one), sigmoid calibration on the prior year."""
    return fit_weighted(base, x, y_train, y_cal, np.ones(len(y_train)))


def label_phase(config, meta, control_folds, attributed):
    """Training labels of both arms per year, before any fit; labels at or after each evaluation year are hidden."""
    labels, counts, turned_keys = {}, [], []
    for year in config['years']:
        split, audit = annual_fold(blind(meta, year), year)
        stored = control_folds[year]
        if audit[:2] != stored[:2] or any(audit[2][k] != stored[2][k] for k in audit[2] if k != 'positives'):
            raise ValueError(f'Annual populations changed: {year}')
        if split['evaluation'].target.any() or max(g.prediction_end.max() for g in split.values()) > RESERVED_START:
            raise ValueError(f'Evaluation labels or reserved period reached phase 1: {year}')
        train = split['train']
        harmonized, turned = harmonized_target(train, attributed, CUTOVER)
        before = train.prediction_end.le(CUTOVER).to_numpy()
        positive = train.target.eq(1).to_numpy()
        used = attributed[attributed.harps.astype(int).isin(train.harp[turned])]
        row = dict(year=year, train_rows=len(train), train_positives=int(positive.sum()), train_negatives=int((~positive).sum()),
                   train_rows_before_cutover=int(before.sum()), train_negatives_before_cutover=int((before & ~positive).sum()),
                   turned_positive=int(turned.sum()), harmonized_train_positives=int(harmonized.sum()),
                   harps_with_turned_windows=int(train.harp[turned].nunique()), attributed_events_of_harps_with_turned_windows=int(len(used)))
        expected = config['population'][str(year)]
        if any(row[k] != expected[k] for k in POPULATION_CHECKED):
            raise ValueError(f'Training population differs from the protocol: {year}')
        counts.append(row)
        labels[year] = harmonized
        turned_keys.append(train.loc[turned, KEY].assign(year=year))
        del split
    if any(row['turned_positive'] == 0 for row in counts if row['year'] in CYCLE25):
        raise RuntimeError('No training window turns positive for 2022 or 2023: the arms would be identical; stop before any fit')
    return labels, counts, pd.concat(turned_keys, ignore_index=True)


def fit_phase(config, base, pipeline, meta, features, control_thresholds, labels, fit=unchanged_fit):
    """Phase 1: fits and thresholds of both arms; calibration and thresholds use the unchanged prior-year labels."""
    budget = config['budget']['constituent_fits']
    thresholds, probabilities, fits = {}, {}, 0
    for year in config['years']:
        split, _ = annual_fold(blind(meta, year), year)
        train, calibration = split['train'], split['calibration']
        evaluation = split['evaluation'].drop(columns=['target', 'label_status'])
        if len(labels[year]) != len(train):
            raise ValueError(f'Harmonized labels do not match the training role: {year}')
        x = {role: features[group.index.to_numpy()] for role, group in [('train', train), ('calibration', calibration), ('evaluation', evaluation)]}
        y_cal = calibration.target.to_numpy(dtype=np.int8)
        targets = {'refit_unchanged': train.target.to_numpy(dtype=np.int8), 'scale_harmonized': labels[year]}
        chosen = {'control': control_thresholds[year]}
        frame = evaluation[KEY].reset_index(drop=True)
        for candidate in CANDIDATES:
            if fits+2 > budget:
                raise RuntimeError('Fit budget of the protocol would be exceeded')
            p_cal, p_eval, used = fit(base, x, targets[candidate], y_cal)
            fits += used
            chosen[candidate] = select_thresholds(pipeline, y_cal, p_cal)
            frame[candidate] = p_eval
            gc.collect()
        thresholds[str(year)], probabilities[year] = chosen, frame
        print(f'{year}: alert thresholds ' + ', '.join(f'{c}={v["alert"]["threshold"]:.4f}' for c, v in chosen.items()), flush=True)
        del split, x
        gc.collect()
    if fits != budget:
        raise RuntimeError('Constituent fits differ from the protocol budget')
    return thresholds, probabilities, fits


def freeze_phase(output, thresholds, probabilities, counts, turned):
    """Write thresholds, label counts, turned windows and probabilities, and hash every phase 0 and 1 file."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2)+'\n')
    pd.DataFrame(counts).to_csv(output/'labels.csv', index=False)
    turned.to_parquet(output/'turned_windows.parquet', index=False)
    for year, frame in probabilities.items():
        frame.to_parquet(output/f'probabilities_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir()) if p.is_file()}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def goal(summary):
    """The cycle-25 path of config/activity-history-v2.json: per-year primary in 2022 and 2023 and bootstrap lower bound above 0."""
    return bool(summary['cycle25_primary'] and summary['cycle25_bootstrap_lower_above_zero'])


def read(summary):
    """G1, G2 or G3, tried in this order; the first that holds is the reading."""
    harmonized = summary['scale_harmonized']
    specific = bool(goal(harmonized) and harmonized['beats_refit_cycle25'])
    meeting = [c for c in CANDIDATES if goal(summary[c])]
    reading = READINGS[0] if specific else READINGS[1] if meeting else READINGS[2]
    return dict(reading=reading, scale_harmonized_goal_met_and_beats_refit=int(specific),
                candidates_meeting_goal_against_control=meeting,
                outcome_label={'G1_harmonized_helps': 'result:goal-met', 'G2_refit_only': 'result:partial',
                               'G3_no_gain': 'result:no-gain'}[reading])


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels (the unchanged target) are read only here, after phase 1 was written and hashed."""
    tolerance = config['acceptance']['per_year_primary']['window_recall_drop_at_most']
    names = ['control', *CANDIDATES]
    rows, intervals = [], []
    for year in config['years']:
        split, audit = annual_fold(meta, year)
        if audit != control_folds[year]:
            raise ValueError(f'Annual populations changed: {year}')
        labels = split['evaluation'][[*KEY, 'target', 'missing_fraction']]
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'ensemble'])
        candidate = pd.read_parquet(output/f'probabilities_{year}.parquet')
        frame = labels.merge(stored.rename(columns={'ensemble': 'control', 'target': 'stored_target'}), on=KEY, how='inner')
        frame = frame.merge(candidate, on=KEY, how='inner')
        if not len(frame) == len(labels) == len(stored) == len(candidate):
            raise ValueError(f'Evaluation keys do not match: {year}')
        if not frame.target.eq(frame.stored_target).all():
            raise ValueError(f'Stored control labels differ from the relabelled table: {year}')
        if frame.forecast_time.max() >= RESERVED_START:
            raise ValueError('Reserved period reached the evaluation')
        frame = frame.drop(columns='stored_target').sort_values(KEY).reset_index(drop=True)
        year_rows, alarms = {}, {}
        for name in names:
            scored = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=frame[name])
            chosen = thresholds[str(year)][name]
            parts = decomposition(scored, chosen['watch']['threshold'])
            origin = alert_false_positive_origin(scored, chosen['alert']['threshold'])
            alarms[name] = frame[name].ge(chosen['alert']['threshold']).to_numpy()
            for tier in TIERS:
                row = point(scored, tier, chosen[tier], year)
                row.update(candidate=name, average_precision=parts['overall_ap'], within_flaring_ap=parts['within_flaring_ap'],
                           region_ap=parts['region_ap'])
                if tier == 'alert':
                    row.update(alert_fp_share_never_flaring_harps=origin['alert_fp_share_never_flaring_harps'],
                               alert_fp_share_within_72h_of_positive=origin['alert_fp_share_within_72h_of_positive'],
                               **descriptive_alert(scored, chosen['alert']['threshold']))
                year_rows[(name, tier)] = row
        control = year_rows[('control', 'alert')]
        control['precision_at_control_recall'] = control['precision']
        for name in CANDIDATES:
            row = year_rows[(name, 'alert')]
            flags = acceptance(row, control, tolerance)
            row.update(flags)
            row['primary_met'] = bool(all(flags.values()))
            row['precision_at_control_recall'] = precision_at_recall(frame.target.to_numpy(), frame[name].to_numpy(), control['recall'])
            interval = paired_precision_bootstrap(frame, alarms['control'], alarms[name])
            intervals.append(dict(year=year, candidate=name, reference='control', metric='alert_precision_difference', **interval))
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'])
        harmonized, refit = year_rows[('scale_harmonized', 'alert')], year_rows[('refit_unchanged', 'alert')]
        harmonized['beats_refit'] = bool(all(acceptance(harmonized, refit, tolerance).values()))
        interval = paired_precision_bootstrap(frame, alarms['refit_unchanged'], alarms['scale_harmonized'])
        intervals.append(dict(year=year, candidate='scale_harmonized', reference='refit_unchanged',
                              metric='alert_precision_difference', **interval))
        harmonized.update(precision_difference_to_refit_lower=interval['lower'], precision_difference_to_refit_upper=interval['upper'])
        rows.extend(year_rows.values())
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    alert = table[table.tier.eq('alert')]
    summary = {name: entry(alert[alert.candidate.eq(name)].set_index('year'), None if name == 'control' else 'control') for name in names}
    part = alert[alert.candidate.eq('scale_harmonized')].set_index('year')
    beats = part.beats_refit.astype(bool)
    refit = alert[alert.candidate.eq('refit_unchanged')].set_index('year')
    harm = [int(y) for y in HARM_CHECK_YEARS if y in part.index and (
        not (pd.notna(part.precision[y]) and pd.notna(refit.precision[y]) and part.precision[y] >= refit.precision[y])
        or part.missed_positive_runs[y] > refit.missed_positive_runs[y])]
    summary['scale_harmonized'].update(beats_refit_years=[int(y) for y in beats.index[beats]], beats_refit_cycle25=bool(beats[CYCLE25].all()),
                                       harm_check_years_worse_than_refit=harm)
    return table, summary


def run(config_path, output, fit=unchanged_fit, fetch=curl_fetch):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir, mapping_dir = Path(evidence['control']), Path(evidence['mapping'])
    for path, expected in [(Path(evidence['table'])/'report.json', evidence['table_report_sha256']),
                           (control_dir/'report.json', evidence['control_report_sha256']),
                           (mapping_dir/'manifest.json', evidence['mapping_manifest_sha256']),
                           (Path(evidence['pipeline_protocol']), evidence['pipeline_protocol_sha256']),
                           (Path(evidence['base_protocol']), evidence['base_protocol_sha256'])]:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    control_report = json.loads((control_dir/'report.json').read_text())
    control_folds = {f['year']: f['audit'] for f in control_report['folds'] if f['year'] in config['years']}
    control_thresholds = {}
    for year in config['years']:
        for name in ['thresholds.json', 'predictions.parquet']:
            if sha(control_dir/str(year)/name) != control_report['artifact_hashes'][f'{year}/{name}']:
                raise ValueError(f'Stored control file changed: {year}/{name}')
        control_thresholds[year] = json.loads((control_dir/str(year)/'thresholds.json').read_text())
    fallback = [year for year in config['years'] if control_thresholds[year]['alert']['fallback']]
    if fallback != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    pipeline = json.loads(Path(evidence['pipeline_protocol']).read_text())
    base = json.loads(Path(evidence['base_protocol']).read_text())
    mapping, mapping_problems, _ = load_mapping(mapping_dir)
    groups, _ = load_development(Path(evidence['table']), evidence['table_report_sha256'])
    development = pd.concat(groups.values(), ignore_index=True)
    del groups
    if development.forecast_time.max() >= RESERVED_START:
        raise ValueError('Reserved period in the development table')
    meta = development[META].copy()
    features = development[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    del development
    gc.collect()
    output.mkdir(parents=True)
    attributed, event_summary = events_phase(output, mapping, fetch)
    labels, counts, turned = label_phase(config, meta, control_folds, attributed)
    thresholds, probabilities, fits = fit_phase(config, base, pipeline, meta, features, control_thresholds, labels, fit)
    del features, labels
    phase1 = freeze_phase(output, thresholds, probabilities, counts, turned)
    del probabilities
    phase1_sha = sha(output/'phase1.json')
    table, summary = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    decision = read(summary)
    result = {'config_sha256': sha(config_path), 'phase1_sha256': phase1_sha, 'thresholds_sha256': phase1['thresholds.json'],
              'years': config['years'], 'alert_fallback_years_control': fallback,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'harmonization': {**FROZEN, 'events': event_summary, 'mapping_problems': mapping_problems, 'per_year': counts},
              'acceptance': summary, 'decision': decision, 'reading': decision['reading'], 'constituent_fits': fits,
              'reserved_test_accessed': False, 'model_promoted': False, 'threshold_adopted': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir()) if p.is_file()}}
    (output/'report.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    return result, table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table[['year', 'candidate', 'tier', 'fallback', 'tp', 'fp', 'recall', 'precision', 'accuracy', 'always_negative_accuracy',
                 'missed_positive_runs', 'positive_runs', 'average_precision', 'within_flaring_ap']].round(4).to_string(index=False))
    print(json.dumps({'acceptance': result['acceptance'], 'decision': result['decision']}, indent=1))
