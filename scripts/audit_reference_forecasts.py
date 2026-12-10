"""Zero-fit SGAS persistence and McIntosh Poisson reference forecasts against the stored alert tier (config/reference-forecasts-v1.json).

Run once from the repository root:
    python -m scripts.audit_reference_forecasts --config config/reference-forecasts-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>

No model is fitted, nothing is downloaded and no file dated 2024 or later is opened.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from helio24.full_data import sha256
from helio24.reference_forecasts import (KEY, MAX_AGE, MX_LOGFLUX, RESERVED_START, SAFETY, assert_before_reserved, beats,
                                         check_mcintosh, drops, mcintosh_probability, persistence, rate_table, srs_match,
                                         unmapped_rate)
from helio24.two_tier import precision_threshold
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from scripts.audit_activity_history_relabelled import paired_precision_bootstrap
from scripts.audit_alarm_persistence import sha
from scripts.audit_alert_fp_activity import load_sgas_before_reserved
from scripts.audit_near_miss_weighting import blind
from scripts.audit_region_context_sources import load_mapping, parse_srs
from scripts.audit_two_tier import point

META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
REFERENCES = ['persistence_sgas', 'mcintosh_poisson']
ARMS = ['control', *REFERENCES]
YEARS = [2014, 2015, 2016, 2017, 2022, 2023]
CYCLE25 = [2022, 2023]
READINGS = ['R1_control_beats_references', 'R3_reference_beats_control_cycle25', 'R2_shared_cycle25_weakness', 'R4_mixed']
OUTCOME = {'R1_control_beats_references': 'result:goal-met', 'R2_shared_cycle25_weakness': 'result:partial',
           'R3_reference_beats_control_cycle25': 'result:no-gain', 'R4_mixed': 'result:partial'}
FROZEN = dict(safety_minutes=30, max_age_hours=27.5, mx_logflux=-5.0, rate_first_day='2010-05-01', last_listing_day='12-30',
              persistence_threshold=0.5)
PERSISTENCE_THRESHOLD = {'threshold': 0.5, 'rule': 'binary: alert when the latest issued SGAS lists an M/X event of a mapped region',
                         'calibration_recall': None, 'calibration_precision': None, 'fallback': False}


def check_protocol(config):
    """Refuse anything but the frozen references, years, issue-time rules, alert rule and zero-fit budget."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if [c['id'] for c in config['candidates']] != REFERENCES or config['control']['id'] != 'control':
        raise ValueError('Reference set differs from the frozen one')
    rules = config['references']
    if any(rules.get(k) != v for k, v in FROZEN.items()):
        raise ValueError('Issue-time rule, class threshold or rate period differs from the frozen one')
    if (pd.Timedelta(minutes=rules['safety_minutes']) != SAFETY or pd.Timedelta(hours=rules['max_age_hours']) != MAX_AGE
            or rules['mx_logflux'] != MX_LOGFLUX):
        raise ValueError('Frozen constants of helio24.reference_forecasts changed')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years) or not set(CYCLE25) <= set(years):
        raise ValueError('Only development years before the reserved test, including 2022 and 2023, are allowed')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')
    budget = config['budget']
    if budget.get('model_fits') != 0 or budget.get('references') != len(REFERENCES) or budget.get('downloads') != 0:
        raise ValueError('The protocol fits no model, downloads nothing and scores two references')


def load_srs_before_reserved(directory):
    """SRS products with a product date and issue time before 2024-01-01; later records are never opened."""
    manifest = json.loads((directory/'manifest.json').read_text())
    issued, rows, problems = [], [], {'not_ok': 0, 'no_issue_time': 0, 'skipped_reserved': 0}
    for record in manifest['records']:
        if record['date'] >= '2024-01-01' or (record.get('issued_utc') or '') >= '2024-01-01':
            problems['skipped_reserved'] += 1
            continue
        if record['status'] != 'ok':
            problems['not_ok'] += 1
            continue
        path = directory/record['file']
        if sha256(path) != record['sha256']:
            raise ValueError(f'SRS file changed: {record["file"]}')
        when, regions = parse_srs(path.read_text(errors='replace'))
        if when is None:
            problems['no_issue_time'] += 1
            continue
        assert_before_reserved([when])
        issued.append({'date': record['date'], 'issued_utc': when})
        rows.extend({'issued_utc': when, 'noaa': r['noaa'], 'z': r['z']} for r in regions)
    issued = pd.DataFrame(issued, columns=['date', 'issued_utc']).drop_duplicates('issued_utc').sort_values('issued_utc')
    rows = pd.DataFrame(rows, columns=['issued_utc', 'noaa', 'z']).drop_duplicates(['issued_utc', 'noaa'])
    check_mcintosh(rows)
    return issued.reset_index(drop=True), rows.reset_index(drop=True), problems


def sources_phase(evidence):
    """Phase 0: issued products and the NOAA_ARS mapping; no window label is read."""
    products, events, _, sgas_problems = load_sgas_before_reserved(Path(evidence['sgas_directory']))
    events = events.drop_duplicates(['issued_utc', 'noaa', 'logflux', 'event_time']).reset_index(drop=True)
    srs_issued, srs_rows, srs_problems = load_srs_before_reserved(Path(evidence['srs_directory']))
    mapping, mapping_problems, _ = load_mapping(Path(evidence['mapping_directory']))
    mapping = mapping[pd.to_datetime(mapping.date).lt(pd.Timestamp('2024-01-01'))]
    for values in [products.issued_utc, events.issued_utc, srs_issued.issued_utc]:
        assert_before_reserved(values)
    summary = dict(sgas_products=int(len(products)), sgas_event_rows=int(len(events)),
                   sgas_mx_event_rows=int(events.logflux.ge(MX_LOGFLUX).sum()), sgas_problems=sgas_problems,
                   srs_products=int(len(srs_issued)), srs_region_rows=int(len(srs_rows)), srs_problems=srs_problems,
                   mapping_rows=int(len(mapping)), mapping_problems=mapping_problems)
    return dict(products=products, events=events, srs_issued=srs_issued, srs_rows=srs_rows, mapping=mapping), summary


def reference_phase(config, pipeline, meta, sources, control_dir, control_folds):
    """Phase 1: rate tables, the McIntosh alert threshold on the prior year and both references on the evaluation keys.

    Every label at or after the evaluation year is hidden before the fold is built; only calibration-year labels select
    the threshold and only windows ending by 1 January of the year give the unmapped rate.
    """
    alert = pipeline['tiers']['alert']
    status_all, _ = srs_match(meta, sources['mapping'], sources['srs_issued'], sources['srs_rows'])
    thresholds, references, rates, rate_summary, coverage = {}, {}, [], [], []
    for year in config['years']:
        hidden = blind(meta, year)
        split, audit = annual_fold(hidden, year)
        stored_audit = control_folds[year]
        if audit[:2] != stored_audit[:2] or any(audit[2][k] != stored_audit[2][k] for k in audit[2] if k != 'positives'):
            raise ValueError(f'Annual populations changed: {year}')
        evaluation, calibration = split['evaluation'], split['calibration']
        if evaluation.target.any() or max(g.prediction_end.max() for g in split.values()) > RESERVED_START:
            raise ValueError(f'Evaluation labels or reserved period reached phase 1: {year}')
        stored_keys = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=KEY)
        if len(stored_keys) != len(evaluation) or len(stored_keys.merge(evaluation[KEY], on=KEY)) != len(evaluation):
            raise ValueError(f'Stored control evaluation keys differ from the fold: {year}')
        table, summary = rate_table(sources['srs_rows'], sources['products'], sources['events'], year,
                                    config['references']['rate_first_day'])
        unmapped = unmapped_rate(hidden, status_all, year)
        summary.update(unmapped_windows=unmapped['windows'], unmapped_positives=unmapped['positives'],
                       unmapped_share=unmapped['share'], unmapped_rate=unmapped['rate'])
        rates.append(table.assign(year=year))
        frames = {}
        for role, group in [('calibration', calibration), ('evaluation', evaluation)]:
            keys = group[KEY].reset_index(drop=True)
            status, matched = srs_match(keys, sources['mapping'], sources['srs_issued'], sources['srs_rows'])
            probability, unseen = mcintosh_probability(status, matched, table, summary['pooled_rate'], unmapped['rate'])
            frame = keys.join(status).assign(mcintosh_poisson=probability.to_numpy())
            if role == 'evaluation':
                frame = frame.join(persistence(keys, sources['mapping'], sources['products'], sources['events']))
            frames[role] = frame
            coverage.append(dict(year=year, role=role, windows=len(frame), srs_issued_share=float(status.srs_issued.mean()),
                                 srs_matched_share=float(status.srs_matched.mean()), unseen_class_rows=unseen,
                                 persistence_issued_share=float(frame.persistence_issued.mean()) if role == 'evaluation' else None,
                                 persistence_alert_windows=int(frame.persistence_sgas.sum()) if role == 'evaluation' else None))
            summary[f'{role}_unseen_class_rows'] = unseen
        rate_summary.append(summary)
        y_cal = calibration.target.to_numpy(dtype=np.int8)
        p_cal = frames['calibration'].mcintosh_poisson.fillna(0.0).to_numpy()
        threshold, recall, precision, fallback = precision_threshold(y_cal, p_cal, alert['precision_target'], alert['recall_floor'])
        if not threshold > 0:
            raise RuntimeError(f'McIntosh alert threshold is not positive: {year}')
        thresholds[str(year)] = {
            'control': json.loads((control_dir/str(year)/'thresholds.json').read_text()),
            'persistence_sgas': {'alert': dict(PERSISTENCE_THRESHOLD)},
            'mcintosh_poisson': {'alert': dict(threshold=threshold, calibration_recall=recall, calibration_precision=precision,
                                               fallback=fallback, calibration_windows=int(len(y_cal)))},
            'calibration_base_rate': float(y_cal.mean())}
        references[year] = frames['evaluation']
        print(f'{year}: mcintosh_poisson alert threshold {threshold:.6f}, fallback {fallback}', flush=True)
    return thresholds, references, pd.concat(rates, ignore_index=True), rate_summary, coverage


def freeze_phase(output, thresholds, references, rates, rate_summary, coverage):
    """Write thresholds, rate tables, coverage and reference forecasts, and hash every phase 1 file."""
    (output/'thresholds.json').write_text(json.dumps(thresholds, indent=2)+'\n')
    rates.to_csv(output/'rates.csv', index=False)
    pd.DataFrame(rate_summary).to_csv(output/'rate_summary.csv', index=False)
    pd.DataFrame(coverage).to_csv(output/'coverage.csv', index=False)
    for year, frame in references.items():
        frame.to_parquet(output/f'references_{year}.parquet', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir()) if p.is_file()}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def skill(target, probability, base_rate):
    """Average precision and Brier skill against the prior-year base rate; descriptive, on windows with a forecast."""
    if not len(target) or target.min() == target.max():
        return dict(average_precision=None, brier=None, brier_skill=None)
    brier = float(np.mean((probability-target)**2))
    reference = float(np.mean((base_rate-target)**2))
    return dict(average_precision=float(average_precision_score(target, probability)), brier=brier,
                brier_skill=float(1-brier/reference) if reference else None)


def decide(alert, years):
    """R1, R3, R2 or R4, tried in this order; the first that holds is the reading.

    alert maps (arm, year) to a dict with precision and missed_positive_runs.
    """
    cycle24 = [y for y in years if y not in CYCLE25]
    control = {y: alert[('control', y)] for y in years}
    control_beats = {r: {y: beats(control[y], alert[(r, y)]) for y in years} for r in REFERENCES}
    reference_beats = {r: {y: beats(alert[(r, y)], control[y]) for y in years} for r in REFERENCES}
    dropped = {r: drops({y: alert[(r, y)] for y in years}, cycle24, CYCLE25) for r in REFERENCES}
    r1 = all(control_beats[r][y] for r in REFERENCES for y in years)
    r3 = any(reference_beats[r][y] for r in REFERENCES for y in CYCLE25)
    r2 = all(control_beats[r][y] for r in REFERENCES for y in cycle24) and all(dropped.values())
    reading = READINGS[0] if r1 else READINGS[1] if r3 else READINGS[2] if r2 else READINGS[3]
    return dict(reading=reading, outcome_label=OUTCOME[reading], control_beats_both_references_all_years=int(r1),
                control_beats={r: [int(y) for y in years if v[y]] for r, v in control_beats.items()},
                reference_beats_control={r: [int(y) for y in years if v[y]] for r, v in reference_beats.items()},
                references_drop_in_cycle25=dropped,
                control_drops_in_cycle25=drops(control, cycle24, CYCLE25),
                needs_human_issue=bool(reading == 'R3_reference_beats_control_cycle25'))


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels are read only here, after phase 1 was written and hashed."""
    rows, intervals, alert = [], [], {}
    for year in config['years']:
        split, audit = annual_fold(meta, year)
        if audit != control_folds[year]:
            raise ValueError(f'Annual populations changed: {year}')
        labels = split['evaluation'][[*KEY, 'target', 'missing_fraction']]
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'ensemble'])
        references = pd.read_parquet(output/f'references_{year}.parquet')
        frame = labels.merge(stored.rename(columns={'ensemble': 'control', 'target': 'stored_target'}), on=KEY, how='inner')
        frame = frame.merge(references, on=KEY, how='inner')
        if not len(frame) == len(labels) == len(stored) == len(references):
            raise ValueError(f'Evaluation keys do not match: {year}')
        if not frame.target.eq(frame.stored_target).all():
            raise ValueError(f'Stored control labels differ from the relabelled table: {year}')
        if frame.forecast_time.max() >= RESERVED_START:
            raise ValueError('Reserved period reached the evaluation')
        frame = frame.drop(columns='stored_target').sort_values(KEY).reset_index(drop=True)
        chosen = thresholds[str(year)]
        base_rate = chosen['calibration_base_rate']
        issued = {'control': np.ones(len(frame), dtype=bool), 'persistence_sgas': frame.persistence_issued.to_numpy(dtype=bool),
                  'mcintosh_poisson': frame.srs_issued.to_numpy(dtype=bool)}
        alarms = {}
        for arm in ARMS:
            probability = frame[arm].fillna(0.0)
            scored = frame[[*KEY, 'target', 'missing_fraction']].assign(probability=probability)
            tier = chosen[arm]['alert']
            alarms[arm] = probability.ge(tier['threshold']).to_numpy() & issued[arm]
            row = point(scored, 'alert', tier, year)
            target = frame.target.to_numpy()[issued[arm]]
            row.update(candidate=arm, issued_windows=int(issued[arm].sum()), issued_share=float(issued[arm].mean()),
                       **skill(target, frame[arm].to_numpy(dtype=float)[issued[arm]], base_rate))
            rows.append(row)
            alert[(arm, year)] = row
        for reference in REFERENCES:
            interval = paired_precision_bootstrap(frame, alarms['control'], alarms[reference])
            intervals.append(dict(year=year, candidate=reference, reference='control', metric='alert_precision_difference', **interval))
            row = alert[(reference, year)]
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'],
                       control_beats=beats(alert[('control', year)], row), beats_control=beats(row, alert[('control', year)]))
        frame.to_parquet(output/f'predictions_{year}.parquet', index=False)
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    return table, decide(alert, config['years'])


def run(config_path, output):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir = Path(evidence['control'])
    for path, expected in [(Path(evidence['table'])/'report.json', evidence['table_report_sha256']),
                           (control_dir/'report.json', evidence['control_report_sha256']),
                           (Path(evidence['sgas_directory'])/'manifest.json', evidence['sgas_manifest_sha256']),
                           (Path(evidence['srs_directory'])/'manifest.json', evidence['srs_manifest_sha256']),
                           (Path(evidence['mapping_directory'])/'manifest.json', evidence['mapping_manifest_sha256']),
                           (Path(evidence['pipeline_protocol']), evidence['pipeline_protocol_sha256']),
                           (Path(evidence['operating_point']), evidence['operating_point_sha256'])]:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    control_report = json.loads((control_dir/'report.json').read_text())
    control_folds = {f['year']: f['audit'] for f in control_report['folds'] if f['year'] in config['years']}
    fallback = []
    for year in config['years']:
        for name in ['thresholds.json', 'predictions.parquet']:
            if sha(control_dir/str(year)/name) != control_report['artifact_hashes'][f'{year}/{name}']:
                raise ValueError(f'Stored control file changed: {year}/{name}')
        if json.loads((control_dir/str(year)/'thresholds.json').read_text())['alert']['fallback']:
            fallback.append(year)
    if fallback != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    pipeline = json.loads(Path(evidence['pipeline_protocol']).read_text())
    groups, _ = load_development(Path(evidence['table']), evidence['table_report_sha256'])
    meta = pd.concat([g[META] for g in groups.values()], ignore_index=True)
    del groups
    if meta.forecast_time.max() >= RESERVED_START:
        raise ValueError('Reserved period in the development table')
    sources, source_summary = sources_phase(evidence)
    output.mkdir(parents=True)
    thresholds, references, rates, rate_summary, coverage = reference_phase(config, pipeline, meta, sources, control_dir, control_folds)
    phase1 = freeze_phase(output, thresholds, references, rates, rate_summary, coverage)
    del references
    phase1_sha = sha(output/'phase1.json')
    table, decision = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    result = {'config_sha256': sha(config_path), 'phase1_sha256': phase1_sha, 'thresholds_sha256': phase1['thresholds.json'],
              'years': config['years'], 'alert_fallback_years_control': fallback,
              'alert_fallback_years_mcintosh_poisson': [int(y) for y in config['years'] if thresholds[str(y)]['mcintosh_poisson']['alert']['fallback']],
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'sources': source_summary, 'rates': rate_summary, 'decision': decision, 'reading': decision['reading'],
              'model_fits': 0, 'reserved_test_accessed': False, 'model_promoted': False, 'threshold_adopted': False,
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
    print(table[['year', 'candidate', 'threshold', 'fallback', 'tp', 'fp', 'recall', 'precision', 'alarm_windows',
                 'missed_positive_runs', 'positive_runs', 'issued_share', 'average_precision', 'brier_skill']].round(4).to_string(index=False))
    print(json.dumps(result['decision'], indent=1))
