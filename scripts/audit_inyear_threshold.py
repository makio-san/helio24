"""Causal in-year re-selection of the alert threshold from matured evaluation-year labels (config/inyear-threshold-v1.json).

Phase 1 walks through every evaluation year week by week. At each Monday 00:00 UTC update the label vault releases only
evaluation-year windows whose prediction interval ended at least 48 hours earlier; the weekly thresholds of both candidates
are chosen from them and appended to a hash-chained log on disk before the vault releases the labels of the next update.
Phase 2 reads the full evaluation labels only after every weekly threshold and every alert state is written and hashed.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.two_tier import precision_threshold
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap
from scripts.audit_alarm_persistence import sha
from scripts.audit_alert_cooldown import assert_development_period, load_labels, tier_row

KEY = ['harp', 'forecast_time']
CONTROL = 'control'
ROLLING = 'rolling_90d'
PRIOR_SHIFT = 'prior_shift'
CANDIDATES = [CONTROL, ROLLING, PRIOR_SHIFT]
SPAN = pd.Timedelta(days=90)
STEP = pd.Timedelta(days=7)
LAG = pd.Timedelta(hours=48)
MIN_POSITIVE_RUNS = 5
PRECISION_TARGET = 0.50
RECALL_FLOOR = 0.10
HOUR = pd.Timedelta(hours=1)
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
LAST_DEVELOPMENT_YEAR = 2023
CYCLE25 = (2022, 2023)
OUTCOME = {'T1_goal_met': 'result:goal-met', 'T2_partial': 'result:partial', 'T3_no_gain': 'result:no-gain'}
GENESIS = '0'*64
FROZEN = {'span_days': 90, 'update_step_days': 7, 'update_weekday': 'Monday', 'update_time_utc': '00:00',
          'maturity_lag_hours': 48, 'minimum_positive_runs': 5, 'precision_target': 0.50, 'recall_floor': 0.10}


def update_times(year):
    """Every Monday 00:00 UTC inside the calendar year; the days before the first Monday keep the stored threshold."""
    start = pd.Timestamp(f'{year}-01-01', tz='UTC')
    first = start+pd.Timedelta(days=(7-start.weekday()) % 7)
    times = pd.date_range(first, pd.Timestamp(f'{year+1}-01-01', tz='UTC'), freq=STEP, inclusive='left')
    return list(times)


def week_of(forecast_time, updates):
    """Index of the update whose week holds each forecast time; -1 before the first Monday of the year."""
    times = pd.DatetimeIndex(pd.to_datetime(pd.Series(forecast_time), utc=True)).as_unit('ns')
    return pd.DatetimeIndex(updates).as_unit('ns').searchsorted(times, side='right')-1


def count_positive_runs(windows):
    """Positive runs: maximal sets of positive windows of one HARP whose forecast times follow each other by one hour."""
    positive = windows[windows.target.eq(1)].sort_values(KEY)
    if positive.empty:
        return 0
    new = positive.harp.ne(positive.harp.shift()) | positive.forecast_time.diff().ne(HOUR)
    return int(new.sum())


def line_hash(previous, record):
    return hashlib.sha256((previous+json.dumps(record, sort_keys=True)).encode()).hexdigest()


class LabelVault:
    """The only reader of evaluation labels in phase 1.

    `reveal(update)` returns the evaluation-year windows of the year whose prediction_end is at or before update - 48 hours,
    read with a row filter so that no later label is loaded. Updates must come in order, and every earlier update must have
    its weekly record committed to the hash-chained log on disk (and the file must still match the chain) before the next
    reveal.
    """

    def __init__(self, predictions, year, column, log_path):
        self.predictions, self.year, self.column, self.log_path = Path(predictions), int(year), column, Path(log_path)
        self.start = pd.Timestamp(f'{year}-01-01', tz='UTC')
        self.end = pd.Timestamp(f'{year+1}-01-01', tz='UTC')
        self.chain, self.committed, self.pending = [GENESIS], [], None
        self.max_label_time_read = None
        if self.log_path.exists():
            raise FileExistsError(self.log_path)

    def _verify_log(self):
        lines = self.log_path.read_text().splitlines() if self.log_path.exists() else []
        if len(lines) != len(self.committed):
            raise ValueError('Weekly log changed on disk')
        previous = GENESIS
        for line, expected in zip(lines, self.chain[1:]):
            entry = json.loads(line)
            if entry['previous_sha256'] != previous or line_hash(previous, entry['record']) != expected \
                    or entry['sha256'] != expected:
                raise ValueError('Weekly log changed on disk')
            previous = expected

    def reveal(self, update):
        update = pd.Timestamp(update)
        if self.pending is not None:
            raise ValueError('The previous weekly threshold is not committed')
        if self.committed and update <= self.committed[-1]:
            raise ValueError('Updates must move forward in time')
        if not self.start <= update < self.end:
            raise ValueError('Update outside the evaluation year')
        cutoff = update-LAG
        assert_development_period([cutoff, update])
        self._verify_log()
        filters = [('prediction_end', '<=', cutoff), ('forecast_time', '>=', self.start), ('forecast_time', '<', self.end)]
        frame = pd.read_parquet(self.predictions, columns=[*KEY, 'prediction_end', self.column, 'target'], filters=filters)
        for name in ['forecast_time', 'prediction_end']:
            frame[name] = pd.to_datetime(frame[name], utc=True).astype('datetime64[ns, UTC]')
        if len(frame) and (frame.prediction_end.max() > cutoff or frame.forecast_time.min() < self.start):
            raise ValueError('Label vault released a label that has not matured')
        if len(frame):
            latest = frame.prediction_end.max()
            self.max_label_time_read = latest if self.max_label_time_read is None else max(self.max_label_time_read, latest)
        self.pending = update
        return frame.rename(columns={self.column: 'probability'}).sort_values(KEY).reset_index(drop=True)

    def commit(self, update, record):
        """Append the weekly record to the log on disk with its chained sha256; returns the hash."""
        if self.pending is None or pd.Timestamp(update) != self.pending:
            raise ValueError('Commit does not match the revealed update')
        previous = self.chain[-1]
        digest = line_hash(previous, record)
        with self.log_path.open('a') as handle:
            handle.write(json.dumps({'record': record, 'previous_sha256': previous, 'sha256': digest}, sort_keys=True)+'\n')
            handle.flush()
        self.chain.append(digest)
        self.committed.append(self.pending)
        self.pending = None
        self._verify_log()
        return digest


def shifted(probability, prior_rate, matured_rate):
    """Saerens-style prior correction of a calibrated probability from the calibration rate to the matured in-year rate."""
    p = np.asarray(probability, dtype=float)
    up = matured_rate/prior_rate
    down = (1-matured_rate)/(1-prior_rate)
    return up*p/(up*p+down*(1-p))


def weekly_record(matured, update, stored_threshold, prior_rate):
    """Both candidates' choices for the week starting at `update`, from matured windows of the trailing 90 days only."""
    cutoff = update-LAG
    if len(matured) and matured.prediction_end.max() > cutoff:
        raise ValueError('Immature label in the weekly selection')
    span = matured[matured.forecast_time.ge(update-SPAN) & matured.forecast_time.lt(update)]
    runs = count_positive_runs(span)
    positives = int(span.target.eq(1).sum())
    record = {'update': update.isoformat(), 'label_cutoff': cutoff.isoformat(), 'span_start': (update-SPAN).isoformat(),
              'matured_windows': int(len(span)), 'matured_positive_windows': positives, 'matured_positive_runs': runs,
              'latest_prediction_end_used': span.prediction_end.max().isoformat() if len(span) else None}
    enough = runs >= MIN_POSITIVE_RUNS
    rolling = {'threshold': float(stored_threshold), 'source': 'stored_minimum_runs', 'calibration_recall': None,
               'calibration_precision': None}
    if enough:
        try:
            threshold, recall, precision, fallback = precision_threshold(span.target.to_numpy(), span.probability.to_numpy(),
                                                                         PRECISION_TARGET, RECALL_FLOOR)
        except ValueError:
            rolling['source'] = 'stored_selection_error'
        else:
            if fallback:
                rolling['source'] = 'stored_rule_fallback'
            else:
                rolling = {'threshold': threshold, 'source': 'reselected', 'calibration_recall': recall,
                           'calibration_precision': precision}
    rate = positives/len(span) if len(span) else None
    shift = {'threshold': float(stored_threshold), 'prior_rate': float(prior_rate), 'matured_rate': rate,
             'source': 'stored_minimum_runs'}
    if enough:
        shift['source'] = 'shifted' if 0 < rate < 1 else 'stored_degenerate_rate'
    record[ROLLING], record[PRIOR_SHIFT] = rolling, shift
    return record


def apply_week(probability, record, stored_threshold):
    """Alert states of the control and both candidates for windows of one week."""
    p = np.asarray(probability, dtype=float)
    rolling = record[ROLLING]['threshold'] if record else stored_threshold
    states = {CONTROL: p >= stored_threshold, ROLLING: p >= rolling}
    if record and record[PRIOR_SHIFT]['source'] == 'shifted':
        shift = record[PRIOR_SHIFT]
        states[PRIOR_SHIFT] = shifted(p, shift['prior_rate'], shift['matured_rate']) >= stored_threshold
    else:
        states[PRIOR_SHIFT] = p >= stored_threshold
    return states


def select_year(predictions, year, column, stored_threshold, prior_rate, output):
    """Phase 1 for one year: weekly records committed in order, then the alert states; returns (states, records, vault)."""
    frame = pd.read_parquet(predictions, columns=[*KEY, 'prediction_end', column, 'alert_alarm'])
    for name in ['forecast_time', 'prediction_end']:
        frame[name] = pd.to_datetime(frame[name], utc=True).astype('datetime64[ns, UTC]')
    frame = frame.sort_values(KEY).reset_index(drop=True).rename(columns={column: 'probability'})
    updates = update_times(year)
    vault = LabelVault(predictions, year, column, output/f'weekly_{year}.jsonl')
    records = []
    for update in updates:
        matured = vault.reveal(update)
        record = weekly_record(matured, update, stored_threshold, prior_rate)
        record['sha256'] = vault.commit(update, record)
        records.append(record)
    week = week_of(frame.forecast_time, updates)
    states = {name: np.zeros(len(frame), dtype=bool) for name in CANDIDATES}
    for index in np.unique(week):
        rows = week == index
        chosen = apply_week(frame.probability.to_numpy()[rows], records[index] if index >= 0 else None, stored_threshold)
        for name in CANDIDATES:
            states[name][rows] = chosen[name]
    alarms = pd.concat([frame[KEY], pd.DataFrame(states)], axis=1)
    alarms['week'] = week
    return frame, alarms, records, vault


def week_counts(records, alarms):
    """Weeks (including the days before the first Monday as week -1) each candidate used the stored threshold."""
    weeks = sorted(set(alarms.week.tolist()) | set(range(len(records))))
    sources = {ROLLING: {}, PRIOR_SHIFT: {}}
    for index in weeks:
        for name in sources:
            source = 'stored_before_first_update' if index < 0 else records[index][name]['source']
            sources[name][source] = sources[name].get(source, 0)+1
    stored = {name: sum(v for k, v in counts.items() if k.startswith('stored')) for name, counts in sources.items()}
    return dict(weeks=len(weeks), sources=sources, weeks_on_stored_threshold=stored)


def summarize(alert, years, cycle25=CYCLE25):
    summary = {}
    for candidate in CANDIDATES:
        part = alert[alert.candidate.eq(candidate)].set_index('year').loc[years]
        entry = {'years_precision_at_least_0.50': [int(y) for y in years if pd.notna(part.precision[y]) and part.precision[y] >= 0.5],
                 'alert_fallback_years': [int(y) for y in years if part.fallback[y]]}
        if candidate != CONTROL:
            met = part.primary_met.astype(bool)
            upper = part.precision_difference_upper
            loss = [int(y) for y in years if pd.notna(upper[y]) and upper[y] < 0]
            entry.update(met_years=[int(y) for y in years if met[y]], cycle25_primary=bool(met[list(cycle25)].all()),
                         cycle25_any_primary=bool(met[list(cycle25)].any()), significant_loss_years=loss,
                         no_significant_loss=not loss)
            entry['goal_met'] = bool(entry['cycle25_primary'] and entry['no_significant_loss'])
        summary[candidate] = entry
    return summary


def read(summary):
    """Exactly one reading for any result; the rules are applied in order."""
    candidates = [summary[name] for name in (ROLLING, PRIOR_SHIFT)]
    if any(entry['cycle25_primary'] and entry['no_significant_loss'] for entry in candidates):
        return 'T1_goal_met'
    if any(entry['cycle25_any_primary'] for entry in candidates):
        return 'T2_partial'
    return 'T3_no_gain'


def decision(summary):
    goal = [name for name in (ROLLING, PRIOR_SHIFT) if summary[name]['goal_met']]
    partial = [name for name in (ROLLING, PRIOR_SHIFT) if summary[name]['cycle25_any_primary']]
    return dict(candidates_meeting_goal=len(goal), goal_candidates=goal,
                candidates_meeting_primary_in_a_cycle25_year=len(partial), partial_candidates=partial)


def check_protocol(config):
    """Stop when the protocol asks for anything the frozen runner does not implement."""
    if any(not 2012 <= int(year) <= LAST_DEVELOPMENT_YEAR for year in config['years']):
        raise ValueError('Only development years before the reserved 2024-2025 period are allowed')
    if [c['id'] for c in config['candidates']] != CANDIDATES:
        raise ValueError('Candidate set differs from the frozen protocol')
    if config['update_rule'] != FROZEN:
        raise ValueError('Update rule differs from the frozen protocol')
    budget = config['budget']
    if budget['model_fits'] != 0 or budget['constituent_fits'] != 0 or budget['downloads'] != 0:
        raise ValueError('This runner fits nothing and downloads nothing')
    if config['reserved_test_accessed'] is not False:
        raise ValueError('Protocol must not access the reserved period')


def run(config_path, output):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir, column = Path(evidence['control']), evidence['probability_column']
    if sha(control_dir/'report.json') != evidence['control_report_sha256']:
        raise ValueError(f'Input changed: {control_dir/"report.json"}')
    stored_hashes = json.loads((control_dir/'report.json').read_text())['artifact_hashes']
    years = [int(year) for year in config['years']]
    for year in years:
        for name in ['predictions.parquet', 'thresholds.json', 'split.json']:
            if sha(control_dir/str(year)/name) != stored_hashes[f'{year}/{name}']:
                raise ValueError(f'Input changed: {year}/{name}')
    population = config['population']
    output.mkdir(parents=True)
    # Phase 1: weekly thresholds from matured labels only, each committed to disk before the next reveal.
    selections, weekly_records, fallback_years = {}, {}, []
    for year in years:
        chosen = json.loads((control_dir/str(year)/'thresholds.json').read_text())
        split = {a['role']: a for a in json.loads((control_dir/str(year)/'split.json').read_text())['audit']}
        calibration = split['calibration']
        if [calibration['rows'], calibration['positives']] != population['calibration'][str(year)]:
            raise ValueError(f'Calibration counts changed: {year}')
        prior_rate = calibration['positives']/calibration['rows']
        stored = chosen['alert']['threshold']
        predictions = control_dir/str(year)/'predictions.parquet'
        frame, alarms, records, vault = select_year(predictions, year, column, stored, prior_rate, output)
        assert_development_period(frame.forecast_time)
        assert_development_period(frame.prediction_end-pd.Timedelta(nanoseconds=1))
        if not frame.forecast_time.dt.year.eq(year).all() or len(frame) != population['windows'][str(year)]:
            raise ValueError(f'Evaluation population changed: {year}')
        if not np.array_equal(alarms[CONTROL].to_numpy(dtype=bool), frame.alert_alarm.to_numpy(dtype=bool)):
            raise ValueError(f'Stored alert state not reproduced: {year}')
        alarms.to_parquet(output/f'alarms_{year}.parquet', index=False)
        if chosen['alert']['fallback']:
            fallback_years.append(year)
        selections[str(year)] = dict(alert=chosen['alert'], watch=chosen['watch'], prior_calibration_rate=prior_rate,
                                     weekly_log_sha256=sha(output/f'weekly_{year}.jsonl'), weekly_chain_head=vault.chain[-1],
                                     alarms_sha256=sha(output/f'alarms_{year}.parquet'), updates=len(records),
                                     max_label_time_read=vault.max_label_time_read.isoformat() if vault.max_label_time_read is not None else None,
                                     weeks=week_counts(records, alarms),
                                     alert_windows={name: int(alarms[name].sum()) for name in CANDIDATES})
        weekly_records[year] = records
    if fallback_years != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    (output/'selections.json').write_text(json.dumps(selections, indent=2)+'\n')
    selections_sha = sha(output/'selections.json')
    # Phase 2: the full evaluation labels are read only now.
    labels = load_labels(Path(evidence['table']), evidence['table_report_sha256'])
    tolerance = config['acceptance']['per_year_primary']['window_recall_drop_at_most']
    rows, intervals, weekly = [], [], []
    for year in years:
        chosen = selections[str(year)]
        for name, key in [(f'alarms_{year}.parquet', 'alarms_sha256'), (f'weekly_{year}.jsonl', 'weekly_log_sha256')]:
            if sha(output/name) != chosen[key]:
                raise ValueError(f'Selections changed after phase 1: {name}')
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target', 'missing_fraction', column])
        stored['forecast_time'] = pd.to_datetime(stored.forecast_time, utc=True).astype('datetime64[ns, UTC]')
        frame = stored.merge(pd.read_parquet(output/f'alarms_{year}.parquet'), on=KEY, how='inner', validate='one_to_one')
        frame = frame.merge(labels.rename(columns={'target': 'table_target'}), on=KEY, how='left', validate='one_to_one')
        if len(frame) != len(stored) or not frame.table_target.eq(frame.target).all():
            raise ValueError(f'Evaluation labels do not match the relabelled table: {year}')
        if int(frame.target.sum()) != population['positive_windows'][str(year)]:
            raise ValueError(f'Positive windows changed: {year}')
        frame = frame.sort_values(KEY).reset_index(drop=True).rename(columns={column: 'probability'})
        watch = tier_row(frame, frame.probability.ge(chosen['watch']['threshold']), 'watch', chosen['watch'], year, CONTROL)
        year_rows = {}
        for candidate in CANDIDATES:
            row = tier_row(frame, frame[candidate].to_numpy(dtype=bool), 'alert', chosen['alert'], year, candidate)
            if candidate != CONTROL:
                row['weeks_on_stored_threshold'] = chosen['weeks']['weeks_on_stored_threshold'][candidate]
                row['weeks'] = chosen['weeks']['weeks']
            year_rows[candidate] = row
        control = year_rows[CONTROL]
        for candidate in (ROLLING, PRIOR_SHIFT):
            row = year_rows[candidate]
            flags = acceptance(row, control, tolerance)
            row.update(flags)
            row['primary_met'] = bool(all(flags.values()))
            interval = paired_precision_bootstrap(frame, frame[CONTROL].to_numpy(dtype=bool), frame[candidate].to_numpy(dtype=bool))
            intervals.append(dict(year=year, candidate=candidate, metric='alert_precision_difference', **interval))
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'],
                       alert_windows_added=int((frame[candidate] & ~frame[CONTROL]).sum()),
                       alert_windows_removed=int((frame[CONTROL] & ~frame[candidate]).sum()))
        rows.extend([watch, *year_rows.values()])
        for record in weekly_records[year]:
            weekly.append(dict(year=year, update=record['update'], matured_windows=record['matured_windows'],
                               matured_positive_runs=record['matured_positive_runs'],
                               rolling_90d_threshold=record[ROLLING]['threshold'], rolling_90d_source=record[ROLLING]['source'],
                               prior_shift_matured_rate=record[PRIOR_SHIFT]['matured_rate'],
                               prior_shift_source=record[PRIOR_SHIFT]['source'], record_sha256=record['sha256']))
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    pd.DataFrame(weekly).to_csv(output/'weekly.csv', index=False)
    summary = summarize(table[table.tier.eq('alert')], years)
    reading = read(summary)
    protocol_sha = sha(config_path)
    result = {'protocol': config['id'], 'protocol_sha256': protocol_sha, 'config_sha256': protocol_sha,
              'control_report_sha256': evidence['control_report_sha256'], 'table_report_sha256': evidence['table_report_sha256'],
              'selections_sha256': selections_sha, 'years': years, 'alert_fallback_years': fallback_years,
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'candidates': CANDIDATES, 'update_rule': FROZEN, 'acceptance': summary, 'decision': decision(summary),
              'reading': reading, 'outcome_label': OUTCOME[reading], 'label_use': 'in-year feedback from matured labels',
              'model_fits': 0, 'constituent_fits': 0, 'downloads': 0,
              'reserved_test_accessed': False, 'model_promoted': False, 'threshold_changed': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2)+'\n')
    return result, table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('config/inyear-threshold-v1.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table[['year', 'candidate', 'tier', 'fallback', 'tp', 'fp', 'recall', 'precision', 'missed_positive_runs', 'positive_runs',
                 'episodes']].round(4).to_string(index=False))
    print(json.dumps({'acceptance': result['acceptance'], 'decision': result['decision'], 'reading': result['reading']}, indent=1))
