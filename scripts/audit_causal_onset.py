"""Causal SGAS onset state and stored score level of the positive runs of the missed-run audit (config/causal-onset-audit-v1.json).

Zero fits. The causal SGAS state of config/activity-history-v1.json only describes positive runs of the stored control; it is
never a model input, a threshold input or a label. The retrospective onset bin of the run audit is read only for the
agreement table.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.full_data import sha256
from scripts.audit_activity_history import THREE, attach_history, parse_sgas
from scripts.audit_alarm_persistence import sha
from scripts.audit_alert_cooldown import assert_development_period, load_labels, tier_row
from scripts.audit_alert_fp_activity import check_source_period, share_bootstrap
from scripts.audit_missed_runs import alert_episode_start, positive_runs
from scripts.audit_region_context_sources import SAFETY, load_mapping

ROOT = Path(__file__).resolve().parents[1]
KEY = ['harp', 'forecast_time']
STATES = ['causal_quiet', 'causal_active']
EXCLUDED = 'no_history'
FOCUS = 'causal_quiet'
ALL_STATES = [*STATES, EXCLUDED]
RETRO = ['first_event', 'follow_up', 'unknown']
AGREE = {('first_event', 'causal_quiet'), ('follow_up', 'causal_active')}
STATUSES = ['missed', 'alarmed']
MINIMUM_RUNS = 10
WATCH_SHARE_BOUND = 0.5
CYCLE25 = (2022, 2023)
LOOKBACK = pd.Timedelta('24h')
QUANTILES = [0, .10, .25, .50, .75, .90, 1]
RATIO_EDGES = [-np.inf, .25, .50, .75, 1.0, np.inf]
RATIO_BINS = ['below_0.25', '0.25_to_0.50', '0.50_to_0.75', '0.75_to_1.00', '1.00_and_above']
LAST_DEVELOPMENT_YEAR = 2023
RESERVED = '2024-01-01'
READINGS = ['Q1_threshold_route', 'Q2_input_route', 'Q3_mixed_route', 'Q4_partial', 'Q5_no_causal_onset']
OUTCOME = {'Q1_threshold_route': 'result:goal-met', 'Q2_input_route': 'result:goal-met', 'Q3_mixed_route': 'result:partial',
           'Q4_partial': 'result:partial', 'Q5_no_causal_onset': 'result:no-gain'}
RUN_COLUMNS = ['harp', 'run_start', 'run_last', 'status', 'onset']


def load_sgas_products(directory):
    """SGAS products and event rows exactly as scripts.audit_activity_history.load_sgas reads them, from records dated and
    issued before 2024-01-01 only; later records are skipped unopened and counted."""
    manifest = json.loads((directory/'manifest.json').read_text())
    reports, events = [], []
    problems = {'skipped_reserved': 0, 'unavailable': 0, 'no_issue_time': 0, 'unparsed_event_lines': 0}
    for record in manifest['records']:
        if record['date'] >= RESERVED or (record.get('issued_utc') or '') >= RESERVED:
            problems['skipped_reserved'] += 1
            continue
        if record['status'] != 'ok':
            problems['unavailable'] += 1
            continue
        path = directory/record['file']
        if sha256(path) != record['sha256']:
            raise ValueError(f'SGAS file changed: {record["file"]}')
        issued, rows, background, unparsed = parse_sgas(path.read_text(errors='replace'))
        problems['unparsed_event_lines'] += unparsed
        if issued is None:
            problems['no_issue_time'] += 1
            continue
        assert_development_period([issued])
        reports.append({'issued_utc': issued, 'background': background})
        events.extend({'issued_utc': issued, **row} for row in rows)
    reports = pd.DataFrame(reports, columns=['issued_utc', 'background'])
    reports = reports.drop_duplicates('issued_utc').sort_values('issued_utc').reset_index(drop=True)
    events = pd.DataFrame(events, columns=['issued_utc', 'noaa', 'logflux'])
    return reports, events, problems


def causal_state(history):
    """causal_quiet, causal_active or no_history from history_available and reg_mx_3d; absence is never quiet."""
    available = history.history_available.to_numpy() == 1
    mx = history.reg_mx_3d.to_numpy(dtype=float)
    return np.where(~available, EXCLUDED, np.where(mx > 0, 'causal_active', 'causal_quiet'))


def window_states(frame, mapping, reports, events, chosen):
    """Label-free attributes of every evaluation window: causal SGAS state, stored alert state, watch state, alert ratio."""
    history = attach_history(frame[KEY], mapping, reports, events)
    out = frame[KEY].copy()
    out['history_available'] = history.history_available.to_numpy()
    out['reg_mx_3d'] = history.reg_mx_3d.to_numpy()
    out['causal_state'] = causal_state(history)
    out['alert_alarm'] = frame.alert_alarm.to_numpy(dtype=bool)
    out['watch_on'] = frame.ensemble.ge(chosen['watch']['threshold']).to_numpy()
    out['alert_ratio'] = (frame.ensemble/chosen['alert']['threshold']).to_numpy(dtype=float)
    return out


def score_attributes(runs, windows, year):
    """Per run: watch tier reached in [run_start - 24 h, run_last], in the run only, and the highest alert ratio of the run."""
    year_start = pd.Timestamp(f'{year}-01-01', tz='UTC')
    by_harp = {h: g.sort_values('forecast_time') for h, g in windows.groupby('harp')}
    reached, inside, ratio, truncated = [], [], [], []
    for run in runs.itertuples(index=False):
        group = by_harp[run.harp]
        times = group.forecast_time
        before = group[(times >= run.run_start-LOOKBACK) & (times <= run.run_last)]
        own = group[(times >= run.run_start) & (times <= run.run_last)]
        reached.append(bool(before.watch_on.any()))
        inside.append(bool(own.watch_on.any()))
        ratio.append(float(own.alert_ratio.max()))
        truncated.append(bool(run.run_start-LOOKBACK < year_start))
    return runs.assign(watch_reached=reached, watch_reached_in_run=inside, alert_ratio=ratio, lookback_truncated=truncated)


def state_rows(runs, year, fallback):
    rows = []
    for status in STATUSES:
        part = runs[runs.status.eq(status)]
        classified = part[part.causal_state.ne(EXCLUDED)]
        for name in ALL_STATES:
            sel = part[part.causal_state.eq(name)]
            rows.append(dict(year=year, alert_fallback=fallback, status=status, causal_state=name, runs=len(sel),
                             positive_windows=int(sel.windows.sum()), alarmed_positive_windows=int(sel.alarmed_windows.sum()),
                             harps=int(sel.harp.nunique()), share_of_status=len(sel)/len(part) if len(part) else None,
                             share_of_classified=(len(sel)/len(classified) if len(classified) else None) if name != EXCLUDED else None))
    return rows


def route_of(watch_share, bound=WATCH_SHARE_BOUND):
    if watch_share is None:
        return None
    return 'threshold' if watch_share >= bound else 'input'


def difference_row(runs, year, fallback, draws=1000, seed=24, minimum=MINIMUM_RUNS, bound=WATCH_SHARE_BOUND):
    """causal_quiet share among classified missed runs minus among classified alarmed runs, HARP-clustered, and the watch share."""
    missed_all = runs.status.eq('missed').to_numpy()
    classified = runs.causal_state.ne(EXCLUDED).to_numpy()
    missed, alarmed = missed_all & classified, ~missed_all & classified
    hit = runs.causal_state.eq(FOCUS).to_numpy()
    missed_share = float(hit[missed].mean()) if missed.any() else None
    alarmed_share = float(hit[alarmed].mean()) if alarmed.any() else None
    difference = missed_share-alarmed_share if missed_share is not None and alarmed_share is not None else None
    interval = share_bootstrap(runs.harp.to_numpy(), missed, alarmed, hit, draws, seed)
    assessable = bool(missed.sum() >= minimum and alarmed.sum() >= minimum)
    met = bool(assessable and difference is not None and difference > 0 and interval['lower'] is not None and interval['lower'] > 0)
    quiet_missed = runs[missed & hit]
    watch_share = float(quiet_missed.watch_reached.mean()) if len(quiet_missed) else None
    return dict(year=year, alert_fallback=fallback, focus_bin=FOCUS, missed_classified=int(missed.sum()),
                alarmed_classified=int(alarmed.sum()), missed_share=missed_share, alarmed_share=alarmed_share, difference=difference,
                **interval, assessable=assessable, condition_met=met, missed_causal_quiet=len(quiet_missed),
                missed_causal_quiet_watch_reached=int(quiet_missed.watch_reached.sum()), watch_share=watch_share,
                route=route_of(watch_share, bound))


def score_rows(runs, year, fallback):
    rows = []
    for status in STATUSES:
        for name in ALL_STATES:
            sel = runs[runs.status.eq(status) & runs.causal_state.eq(name)]
            values = sel.alert_ratio.astype(float)
            row = dict(year=year, alert_fallback=fallback, status=status, causal_state=name, runs=len(sel),
                       watch_reached=int(sel.watch_reached.sum()), watch_reached_in_run=int(sel.watch_reached_in_run.sum()),
                       lookback_truncated=int(sel.lookback_truncated.sum()))
            counts = pd.cut(values, RATIO_EDGES, labels=RATIO_BINS, right=False).value_counts().reindex(RATIO_BINS, fill_value=0)
            row.update({name_: int(counts[name_]) for name_ in RATIO_BINS})
            row.update({f'ratio_q{int(round(q*100)):03d}': float(values.quantile(q)) if len(values) else None for q in QUANTILES})
            rows.append(row)
    return rows


def agreement_rows(runs, year, fallback):
    rows = []
    for status in STATUSES:
        part = runs[runs.status.eq(status)]
        both = part[part.onset.ne('unknown') & part.causal_state.ne(EXCLUDED)]
        agree = sum((o, c) in AGREE for o, c in zip(both.onset, both.causal_state))
        for retro in RETRO:
            row = dict(year=year, alert_fallback=fallback, status=status, onset=retro)
            row.update({name: int((part.onset.eq(retro) & part.causal_state.eq(name)).sum()) for name in ALL_STATES})
            row.update(classified_both=len(both), agreement_share=agree/len(both) if len(both) else None)
            rows.append(row)
    return rows


def read(met, routes, cycle25=CYCLE25):
    """Exactly one reading for any result; met maps year to bool, routes maps year to 'threshold', 'input' or None."""
    held = [bool(met.get(y)) for y in cycle25]
    if all(held):
        chosen = {routes.get(y) for y in cycle25}
        if chosen == {'threshold'}:
            return 'Q1_threshold_route'
        if chosen == {'input'}:
            return 'Q2_input_route'
        return 'Q3_mixed_route'
    if sum(held) == 1:
        return 'Q4_partial'
    return 'Q5_no_causal_onset'


def decision(met, routes, watch_shares, years, cycle25=CYCLE25):
    reading = read(met, routes, cycle25)
    return dict(conditions_by_year={str(y): bool(met.get(y)) for y in years},
                watch_share_by_year={str(y): watch_shares.get(y) for y in years},
                route_by_year={str(y): routes.get(y) for y in years},
                causal_onset_years_in_cycle25=int(sum(bool(met.get(y)) for y in cycle25)),
                causal_onset_with_agreed_route=int(reading in ('Q1_threshold_route', 'Q2_input_route')))


def check_protocol(config):
    """Stop when the protocol asks for anything the frozen runner does not implement."""
    if any(not 2012 <= int(year) <= LAST_DEVELOPMENT_YEAR for year in config['years']):
        raise ValueError('Only development years before the reserved 2024-2025 period are allowed')
    state = config['causal_state']
    if state['bins'] != STATES or state['excluded_bin'] != EXCLUDED or state['focus_bin'] != FOCUS:
        raise ValueError('Causal bins differ from the frozen protocol')
    if pd.Timedelta(hours=state['window_span_hours']) != THREE or pd.Timedelta(minutes=state['safety_minutes']) != SAFETY:
        raise ValueError('Causal span or safety margin differs from config/activity-history-v1.json')
    scale = config['score_scale']
    if pd.Timedelta(hours=scale['lookback_hours']) != LOOKBACK or scale['alert_ratio_bins'] != RATIO_BINS:
        raise ValueError('Score scale differs from the frozen protocol')
    if config['reading_parameters'] != {'minimum_classified_runs_per_status': MINIMUM_RUNS, 'cycle25_years': list(CYCLE25),
                                        'focus_bin': FOCUS, 'watch_share_bound': WATCH_SHARE_BOUND}:
        raise ValueError('Reading parameters differ from the frozen protocol')
    if [key for key in config['reading'] if key != 'exclusive'] != READINGS:
        raise ValueError('Readings differ from the frozen protocol')
    if config['bootstrap'] != {'draws': 1000, 'seed': 24, 'cluster': 'harp', 'quantiles': [0.025, 0.975]}:
        raise ValueError('Bootstrap differs from the frozen protocol')
    if any(value != 0 for value in config['budget'].values()):
        raise ValueError('This runner fits nothing, downloads nothing and selects no threshold')
    if config['sgas_issue_dates_before'] != RESERVED:
        raise ValueError('SGAS must be read only with issue dates before 2024-01-01')
    if config['reserved_test_accessed'] is not False:
        raise ValueError('Protocol must not access the reserved period')


def _repo_path(value):
    path = Path(value)
    return path if path.is_absolute() or path.exists() else ROOT/path


def check_inputs(config, years):
    evidence = config['evidence']
    control_dir, audit_dir = Path(evidence['control']), Path(evidence['run_audit'])
    sgas_dir, mapping_dir = Path(evidence['sgas_directory']), Path(evidence['mapping_directory'])
    checks = [(control_dir/'report.json', evidence['control_report_sha256']),
              (audit_dir/'report.json', evidence['run_audit_report_sha256']),
              (sgas_dir/'manifest.json', evidence['sgas_manifest_sha256']),
              (mapping_dir/'manifest.json', evidence['mapping_manifest_sha256'])]
    for name in ['run_audit_protocol', 'history_protocol', 'pipeline_protocol', 'operating_point']:
        checks.append((_repo_path(evidence[name]), evidence[f'{name}_sha256']))
    for path, expected in checks:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    stored = json.loads((control_dir/'report.json').read_text())['artifact_hashes']
    audit = json.loads((audit_dir/'report.json').read_text())
    if audit.get('protocol_sha256') != evidence['run_audit_protocol_sha256']:
        raise ValueError('Input changed: the run audit was not produced by the frozen run audit protocol')
    for year in years:
        for name in ['predictions.parquet', 'thresholds.json']:
            if sha(control_dir/str(year)/name) != stored[f'{year}/{name}']:
                raise ValueError(f'Input changed: {year}/{name}')
        if sha(audit_dir/f'runs_{year}.parquet') != audit['artifact_hashes'][f'runs_{year}.parquet']:
            raise ValueError(f'Input changed: runs_{year}.parquet')
    check_source_period(sgas_dir, 'date')
    check_source_period(mapping_dir, 'month')


def run(config_path, output):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    years = [int(year) for year in config['years']]
    check_inputs(config, years)
    evidence = config['evidence']
    control_dir, audit_dir, column = Path(evidence['control']), Path(evidence['run_audit']), evidence['probability_column']
    if column != 'ensemble':
        raise ValueError('Only the stored ensemble column is read')
    reports, events, problems = load_sgas_products(Path(evidence['sgas_directory']))
    mapping, _, _ = load_mapping(Path(evidence['mapping_directory']))
    assert_development_period(pd.to_datetime(pd.Series(mapping.date.astype(str)), utc=True))
    output.mkdir(parents=True)
    # Phase 1: causal SGAS state, stored alert state, watch state and alert ratio of every window, without any label column.
    selections = {'years': {}}
    for year in years:
        chosen = json.loads((control_dir/str(year)/'thresholds.json').read_text())
        frame = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'prediction_end', column, 'alert_alarm'])
        frame['forecast_time'] = pd.to_datetime(frame.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        end = pd.to_datetime(frame.prediction_end, utc=True)
        if not frame.forecast_time.dt.year.eq(year).all() or len(frame) != config['population']['windows'][str(year)]:
            raise ValueError(f'Evaluation population changed: {year}')
        assert_development_period(end-pd.Timedelta(nanoseconds=1))
        frame = frame.sort_values(KEY).reset_index(drop=True)
        if frame.duplicated(KEY).any():
            raise ValueError('Duplicate forecast key')
        if not np.array_equal(frame[column].ge(chosen['alert']['threshold']).to_numpy(), frame.alert_alarm.to_numpy(dtype=bool)):
            raise ValueError(f'Stored alert state not reproduced: {year}')
        windows = window_states(frame, mapping, reports, events, chosen)
        windows.to_parquet(output/f'windows_{year}.parquet', index=False)
        selections['years'][str(year)] = dict(alert=chosen['alert'], watch=chosen['watch'],
                                              windows_sha256=sha(output/f'windows_{year}.parquet'))
    fallback_years = [year for year in years if selections['years'][str(year)]['alert']['fallback']]
    if fallback_years != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    (output/'selections.json').write_text(json.dumps(selections, indent=2)+'\n')
    selections_sha = sha(output/'selections.json')
    # Phase 2: evaluation labels and the label-derived run list are read only now.
    labels = load_labels(Path(evidence['table']), evidence['table_report_sha256'])
    draws, seed = config['bootstrap']['draws'], config['bootstrap']['seed']
    minimum = config['reading_parameters']['minimum_classified_runs_per_status']
    bound = config['reading_parameters']['watch_share_bound']
    states, differences, scores, agreement, control = [], [], [], [], []
    met, routes, watch_shares, run_counts = {}, {}, {}, {}
    for year in years:
        chosen = selections['years'][str(year)]
        if sha(output/f'windows_{year}.parquet') != chosen['windows_sha256']:
            raise ValueError(f'Window states changed before labels were read: {year}')
        windows = pd.read_parquet(output/f'windows_{year}.parquet')
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'missing_fraction'])
        stored['forecast_time'] = pd.to_datetime(stored.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        frame = stored.merge(windows, on=KEY, how='inner', validate='one_to_one')
        frame = frame.merge(labels.rename(columns={'target': 'table_target'}), on=KEY, how='left', validate='one_to_one')
        if len(frame) != len(stored) or not frame.table_target.eq(frame.target).all():
            raise ValueError(f'Evaluation labels do not match the relabelled table: {year}')
        if int(frame.target.sum()) != config['population']['positive_windows'][str(year)]:
            raise ValueError(f'Positive windows changed: {year}')
        frame = frame.sort_values(KEY).reset_index(drop=True)
        frame['alert_episode_start'] = alert_episode_start(frame)
        recomputed = positive_runs(frame)
        listed = pd.read_parquet(audit_dir/f'runs_{year}.parquet')
        listed['run_start'] = pd.to_datetime(listed.run_start, utc=True).astype('datetime64[ns, UTC]')
        listed['run_last'] = pd.to_datetime(listed.run_last, utc=True).astype('datetime64[ns, UTC]')
        listed = listed.sort_values(['harp', 'run_start']).reset_index(drop=True)
        mine = recomputed.sort_values(['harp', 'run_start']).reset_index(drop=True)
        if len(listed) != len(mine) or not listed[RUN_COLUMNS[:4]].astype(str).equals(mine[RUN_COLUMNS[:4]].astype(str)):
            raise ValueError(f'Positive runs do not reproduce the stored run list: {year}')
        if (len(mine), int(mine.alarmed.sum())) != (config['population']['positive_runs'][str(year)],
                                                     config['population']['alarmed_positive_runs'][str(year)]):
            raise ValueError(f'Positive runs or alarmed positive runs changed: {year}')
        runs = mine.assign(onset=listed.onset.to_numpy())
        start = windows.set_index(KEY).reindex(pd.MultiIndex.from_arrays([runs.harp, runs.run_start]))
        runs['history_available'] = start.history_available.to_numpy()
        runs['reg_mx_3d'] = start.reg_mx_3d.to_numpy()
        runs['causal_state'] = start.causal_state.to_numpy()
        runs = score_attributes(runs, windows, year)
        if (runs.alert_ratio[runs.status.eq('missed')] >= 1).any() or (runs.alert_ratio[runs.status.eq('alarmed')] < 1).any():
            raise ValueError(f'Alert ratio disagrees with the stored alert state: {year}')
        fallback = bool(chosen['alert']['fallback'])
        runs.assign(year=year, alert_fallback=fallback).to_parquet(output/f'runs_{year}.parquet', index=False)
        states.extend(state_rows(runs, year, fallback))
        row = difference_row(runs, year, fallback, draws, seed, minimum, bound)
        differences.append(row)
        met[year], routes[year], watch_shares[year] = row['condition_met'], row['route'], row['watch_share']
        scores.extend(score_rows(runs, year, fallback))
        agreement.extend(agreement_rows(runs, year, fallback))
        for tier in ['watch', 'alert']:
            alarm = frame.watch_on.to_numpy(dtype=bool) if tier == 'watch' else frame.alert_alarm.to_numpy(dtype=bool)
            control.append(tier_row(frame, alarm, tier, chosen[tier], year, 'control'))
        run_counts[str(year)] = dict(positive_runs=len(runs), alarmed=int(runs.alarmed.sum()), missed=int((~runs.alarmed).sum()),
                                     **{name: int(runs.causal_state.eq(name).sum()) for name in ALL_STATES},
                                     lookback_truncated=int(runs.lookback_truncated.sum()))
    pd.DataFrame(states).to_csv(output/'states.csv', index=False)
    pd.DataFrame(differences).to_csv(output/'differences.csv', index=False)
    pd.DataFrame(scores).to_csv(output/'score_scale.csv', index=False)
    pd.DataFrame(agreement).to_csv(output/'agreement.csv', index=False)
    pd.DataFrame(control).to_csv(output/'control.csv', index=False)
    reading = read(met, routes)
    protocol_sha = sha(config_path)
    result = {'protocol': config['id'], 'protocol_sha256': protocol_sha, 'config_sha256': protocol_sha,
              'control_report_sha256': evidence['control_report_sha256'], 'table_report_sha256': evidence['table_report_sha256'],
              'run_audit_report_sha256': evidence['run_audit_report_sha256'],
              'sgas_manifest_sha256': evidence['sgas_manifest_sha256'], 'mapping_manifest_sha256': evidence['mapping_manifest_sha256'],
              'selections_sha256': selections_sha, 'years': years, 'alert_fallback_years': fallback_years,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'sgas_products_read': len(reports), 'sgas_event_rows': len(events), 'sgas_problems': problems,
              'runs': run_counts, 'decision': decision(met, routes, watch_shares, years), 'reading': reading,
              'outcome_label': OUTCOME[reading], 'retrospective_onset_used_for_bins': False,
              'model_fits': 0, 'downloads': 0, 'new_thresholds': 0, 'sgas_used_as_feature': False,
              'reserved_test_accessed': False, 'model_promoted': False, 'threshold_changed': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    return result, pd.DataFrame(differences)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('config/causal-onset-audit-v1.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table.round(4).to_string(index=False))
    print(json.dumps({'decision': result['decision'], 'reading': result['reading']}, indent=1))
