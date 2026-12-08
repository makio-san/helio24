"""Zero-fit majority vote of the stored refit arms of the adopted basis at the alert tier (config/refit-vote-v1.json).

Run once from the repository root:
    python -m scripts.audit_refit_vote --config config/refit-vote-v1.json --output artifacts/<name>_<YYYYMMDD>_r<n>
"""
import argparse
import gc
import json
from pathlib import Path

import numpy as np
import pandas as pd

from helio24.refit_vote import KEY, align_members, count_distribution, strict_majority, vote_count
from helio24.v2_training import load_development
from helio24.walk_forward import annual_fold
from scripts.audit_activity_history_relabelled import acceptance, paired_precision_bootstrap
from scripts.audit_alarm_persistence import sha
from scripts.audit_near_miss_weighting import entry, meets_goal
from scripts.audit_two_tier import point

TIERS = ['watch', 'alert']
META = [*KEY, 'observation_start', 'prediction_end', 'target', 'label_status', 'missing_fraction']
CYCLE25 = [2022, 2023]
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
SOURCE_OF = {
    'control': 'control',
    'near_miss_w3': 'near_miss', 'uniform_matched': 'near_miss',
    'late_positive_w3': 'late_positive', 'uniform_positive_matched': 'late_positive',
    'srs_flag': 'orbital_disk', 'orbital_phase': 'orbital_disk', 'disk_position': 'orbital_disk', 'both': 'orbital_disk',
    'srs_static': 'srs_evolution', 'srs_evolution': 'srs_evolution',
    'age_only': 'life_phase', 'life_phase': 'life_phase',
}
MEMBERS = list(SOURCE_OF)
SUMMARIES = ['control', 'near_miss_w3', 'uniform_matched', 'late_positive_w3', 'uniform_positive_matched']
VOTES = {'vote_summaries': (SUMMARIES, 3), 'vote_all': (MEMBERS, 7)}
READINGS = ['V1_summaries_vote_helps', 'V2_all_vote_only', 'V3_no_gain']


def check_protocol(config):
    """Refuse anything but the frozen members, votes, majorities, zero-fit budget and development years."""
    if not str(config.get('status', '')).startswith('frozen_before_any') or config.get('reserved_test_accessed') is not False:
        raise ValueError('Protocol is not frozen or touches the reserved test')
    if [(m['id'], m['source']) for m in config['members']] != list(SOURCE_OF.items()):
        raise ValueError('Member list differs from the frozen one')
    votes = {v['id']: (v['members'], v['majority']) for v in config['votes']}
    if votes != VOTES or any(majority != strict_majority(members) for members, majority in votes.values()):
        raise ValueError('Votes or majorities differ from the frozen ones')
    years = config['years']
    if years != sorted(set(years)) or any(not 2012 <= year <= 2023 for year in years):
        raise ValueError('Only development years before the reserved test are allowed')
    if not set(CYCLE25) <= set(years):
        raise ValueError('The reading needs 2022 and 2023')
    budget = config['budget']
    if budget['fits'] != 0 or budget['new_thresholds'] != 0 or budget['votes'] != len(VOTES):
        raise ValueError('The vote is zero-fit and selects no threshold')
    if not set(config['alert_fallback_years']) <= set(years):
        raise ValueError('Alert fallback years must be evaluated years')
    frozen = config['frozen_thresholds']
    if sorted(frozen) != [str(y) for y in years] or any(sorted(frozen[str(y)]) != sorted(MEMBERS) for y in years):
        raise ValueError('Frozen thresholds must name every member in every year')


def stored_threshold(chosen):
    return {'watch': float(chosen['watch']['threshold']), 'alert': float(chosen['alert']['threshold']),
            'alert_fallback': bool(chosen['alert']['fallback'])}


def load_sources(config, control_dir, control_report):
    """Hash-check every source and return the stored thresholds of every member and year."""
    years = config['years']
    for year in years:
        for name in ['thresholds.json', 'predictions.parquet']:
            if sha(control_dir/str(year)/name) != control_report['artifact_hashes'][f'{year}/{name}']:
                raise ValueError(f'Stored control file changed: {year}/{name}')
    control = {year: json.loads((control_dir/str(year)/'thresholds.json').read_text()) for year in years}
    thresholds = {year: {'control': stored_threshold(control[year])} for year in years}
    paths = {}
    for key, source in config['evidence']['sources'].items():
        directory = Path(source['artifact'])
        if sha(directory/'report.json') != source['report_sha256']:
            raise ValueError(f'Input changed: {directory}/report.json')
        report = json.loads((directory/'report.json').read_text())
        phase1 = directory/'phase1.json'
        if sha(phase1) != source['phase1_sha256'] or report['phase1_sha256'] != source['phase1_sha256']:
            raise ValueError(f'Stored phase 1 manifest changed: {key}')
        manifest = json.loads(phase1.read_text())
        if manifest['thresholds.json'] != source['thresholds_sha256'] or sha(directory/'thresholds.json') != source['thresholds_sha256']:
            raise ValueError(f'Stored thresholds changed: {key}')
        for year in years:
            name = f'probabilities_{year}.parquet'
            if sha(directory/name) != manifest[name]:
                raise ValueError(f'Stored probabilities changed: {key} {year}')
        stored = json.loads((directory/'thresholds.json').read_text())
        for year in years:
            if stored_threshold(stored[str(year)]['control']) != thresholds[year]['control']:
                raise ValueError(f'Control thresholds of {key} differ from the stored control: {year}')
            for member in [m for m, s in SOURCE_OF.items() if s == key]:
                thresholds[year][member] = stored_threshold(stored[str(year)][member])
        paths[key] = directory
    for year in years:
        if thresholds[year] != config['frozen_thresholds'][str(year)]:
            raise ValueError(f'Stored member thresholds differ from the frozen inventory: {year}')
    fallback = [year for year in years if thresholds[year]['control']['alert_fallback']]
    if fallback != config['alert_fallback_years']:
        raise ValueError('Stored alert fallback years differ from the protocol')
    return thresholds, paths


def tier_thresholds(chosen):
    return {name: {'watch': {'threshold': t['watch']}, 'alert': {'threshold': t['alert']}} for name, t in chosen.items()}


def vote_phase(config, control_dir, thresholds, paths):
    """Phase 1: members aligned on their evaluation keys and votes counted in memory. No label is read."""
    member_rows, frames = [], {}
    for year in config['years']:
        control = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'ensemble'])
        control = control.rename(columns={'ensemble': 'control'})
        members = {}
        for member in MEMBERS[1:]:
            source = paths[SOURCE_OF[member]]
            members[member] = pd.read_parquet(source/f'probabilities_{year}.parquet', columns=[*KEY, member])
        frame = align_members(control, members)
        if len(frame) != config['population'][str(year)]['evaluation_rows']:
            raise ValueError(f'Evaluation rows differ from the protocol: {year}')
        if frame.forecast_time.max() >= RESERVED_START or frame.forecast_time.min() < pd.Timestamp(f'{year}-01-01', tz='UTC'):
            raise ValueError(f'Evaluation keys leave the year or reach the reserved period: {year}')
        chosen = tier_thresholds(thresholds[year])
        for vote, (names, _) in VOTES.items():
            for tier in TIERS:
                frame[f'{tier}_votes_{vote}'] = vote_count(frame, names, chosen, tier)
        for member in MEMBERS:
            member_rows.append(dict(year=year, member=member, source=SOURCE_OF[member],
                                    watch_threshold=thresholds[year][member]['watch'], alert_threshold=thresholds[year][member]['alert'],
                                    alert_fallback=thresholds[year][member]['alert_fallback'],
                                    watch_windows=int(frame[member].ge(thresholds[year][member]['watch']).sum()),
                                    alert_windows=int(frame[member].ge(thresholds[year][member]['alert']).sum())))
        frames[year] = frame
        del members, control
        gc.collect()
    return frames, member_rows


def freeze_phase(output, thresholds, frames, member_rows):
    """Write the vote counts, the members and their thresholds and hash them; nothing after this may change them."""
    for year, frame in frames.items():
        frame.to_parquet(output/f'votes_{year}.parquet', index=False)
    (output/'members.json').write_text(json.dumps({'members': MEMBERS, 'votes': {k: {'members': v[0], 'majority': v[1]}
                                                                                  for k, v in VOTES.items()},
                                                   'thresholds': {str(y): t for y, t in thresholds.items()}}, indent=2)+'\n')
    pd.DataFrame(member_rows).to_csv(output/'member_alerts.csv', index=False)
    manifest = {p.name: sha(p) for p in sorted(output.iterdir())}
    (output/'phase1.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def read(summary):
    """V1, V2 or V3, tried in this order; the first that holds is the reading."""
    summaries, everything = meets_goal(summary['vote_summaries']), meets_goal(summary['vote_all'])
    reading = READINGS[0] if summaries else READINGS[1] if everything else READINGS[2]
    return dict(reading=reading, vote_summaries_goal_met=int(summaries), vote_all_goal_met=int(everything),
                votes_meeting_goal_against_control=[v for v, met in [('vote_summaries', summaries), ('vote_all', everything)] if met],
                outcome_label={'V1_summaries_vote_helps': 'result:goal-met', 'V2_all_vote_only': 'result:partial',
                               'V3_no_gain': 'result:no-gain'}[reading])


def evaluate_phase(config, meta, control_dir, control_folds, thresholds, output):
    """Phase 2: evaluation labels are read only here, after phase 1 was written and hashed."""
    tolerance = config['acceptance']['per_year_primary']['window_recall_drop_at_most']
    names = ['control', *VOTES]
    rows, intervals, distribution = [], [], []
    for year in config['years']:
        split, audit = annual_fold(meta, year)
        if audit != control_folds[year]:
            raise ValueError(f'Annual populations changed: {year}')
        labels = split['evaluation'][[*KEY, 'target', 'missing_fraction']]
        stored = pd.read_parquet(control_dir/str(year)/'predictions.parquet', columns=[*KEY, 'target'])
        votes = pd.read_parquet(output/f'votes_{year}.parquet')
        frame = labels.merge(stored.rename(columns={'target': 'stored_target'}), on=KEY, how='inner').merge(votes, on=KEY, how='inner')
        if not len(frame) == len(labels) == len(stored) == len(votes):
            raise ValueError(f'Evaluation keys do not match: {year}')
        if not frame.target.eq(frame.stored_target).all():
            raise ValueError(f'Stored control labels differ from the relabelled table: {year}')
        if frame.forecast_time.max() >= RESERVED_START:
            raise ValueError('Reserved period reached the evaluation')
        frame = frame.drop(columns='stored_target').sort_values(KEY).reset_index(drop=True)
        base = frame[[*KEY, 'target', 'missing_fraction']]
        control_chosen = thresholds[year]['control']
        year_rows, alarms = {}, {}
        for name in names:
            for tier in TIERS:
                if name == 'control':
                    scored = base.assign(probability=frame['control'])
                    chosen = {'threshold': control_chosen[tier], 'fallback': tier == 'alert' and control_chosen['alert_fallback']}
                else:
                    members, majority = VOTES[name]
                    scored = base.assign(probability=frame[f'{tier}_votes_{name}'].astype(float))
                    fallback_members = sum(thresholds[year][m]['alert_fallback'] for m in members) if tier == 'alert' else 0
                    chosen = {'threshold': majority, 'fallback': fallback_members > 0}
                row = point(scored, tier, chosen, year)
                row.update(candidate=name, members=1 if name == 'control' else len(VOTES[name][0]),
                           majority=None if name == 'control' else VOTES[name][1],
                           fallback_members=(int(control_chosen['alert_fallback']) if name == 'control' else fallback_members)
                           if tier == 'alert' else 0)
                if tier == 'alert':
                    alarms[name] = scored.probability.ge(chosen['threshold']).to_numpy()
                year_rows[(name, tier)] = row
        control = year_rows[('control', 'alert')]
        target = frame.target.eq(1).to_numpy()
        for name in VOTES:
            row = year_rows[(name, 'alert')]
            flags = acceptance(row, control, tolerance)
            row.update(flags)
            row['primary_met'] = bool(all(flags.values()))
            interval = paired_precision_bootstrap(frame, alarms['control'], alarms[name])
            intervals.append(dict(year=year, candidate=name, reference='control', metric='alert_precision_difference', **interval))
            row.update(precision_difference_lower=interval['lower'], precision_difference_upper=interval['upper'],
                       alert_windows_differing_from_control=int((alarms[name] != alarms['control']).sum()),
                       control_alert_windows_dropped=int((alarms['control'] & ~alarms[name]).sum()),
                       alert_windows_added_to_control=int((~alarms['control'] & alarms[name]).sum()))
            size = len(VOTES[name][0])
            count = frame[f'alert_votes_{name}'].to_numpy()
            for subset, mask in [('control_alert_tp', alarms['control'] & target), ('control_alert_fp', alarms['control'] & ~target),
                                 ('control_no_alert_positive', ~alarms['control'] & target)]:
                for members, windows in enumerate(count_distribution(count, mask, size)):
                    distribution.append(dict(year=year, vote=name, subset=subset, alerting_members=members, windows=int(windows)))
        rows.extend(year_rows.values())
    table = pd.DataFrame(rows)
    table.to_csv(output/'results.csv', index=False)
    pd.DataFrame(intervals).to_csv(output/'intervals.csv', index=False)
    pd.DataFrame(distribution).to_csv(output/'vote_distribution.csv', index=False)
    alert = table[table.tier.eq('alert')]
    summary = {name: entry(alert[alert.candidate.eq(name)].set_index('year'), None if name == 'control' else 'control') for name in names}
    return table, summary


def run(config_path, output):
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(config_path.read_text())
    check_protocol(config)
    evidence = config['evidence']
    control_dir = Path(evidence['control'])
    for path, expected in [(Path(evidence['table'])/'report.json', evidence['table_report_sha256']),
                           (control_dir/'report.json', evidence['control_report_sha256'])]:
        if sha(path) != expected:
            raise ValueError(f'Input changed: {path}')
    control_report = json.loads((control_dir/'report.json').read_text())
    control_folds = {f['year']: f['audit'] for f in control_report['folds'] if f['year'] in config['years']}
    thresholds, paths = load_sources(config, control_dir, control_report)
    frames, member_rows = vote_phase(config, control_dir, thresholds, paths)
    output.mkdir(parents=True)
    phase1 = freeze_phase(output, thresholds, frames, member_rows)
    del frames
    gc.collect()
    phase1_sha = sha(output/'phase1.json')
    groups, _ = load_development(Path(evidence['table']), evidence['table_report_sha256'])
    development = pd.concat(groups.values(), ignore_index=True)
    del groups
    if development.forecast_time.max() >= RESERVED_START:
        raise ValueError('Reserved period in the development table')
    meta = development[META].copy()
    del development
    gc.collect()
    table, summary = evaluate_phase(config, meta, control_dir, control_folds, thresholds, output)
    if {name: sha(output/name) for name in phase1} != phase1:
        raise RuntimeError('Phase 1 files changed after evaluation labels were read')
    decision = read(summary)
    result = {'config_sha256': sha(config_path), 'phase1_sha256': phase1_sha, 'members_sha256': phase1['members.json'],
              'years': config['years'], 'alert_fallback_years_control': config['alert_fallback_years'],
              'development_basis': 'relabelled table, walk-forward-v2, operating-point-v3',
              'votes': {k: {'members': v[0], 'majority': v[1]} for k, v in VOTES.items()},
              'acceptance': summary, 'decision': decision, 'reading': decision['reading'], 'fits': 0, 'new_thresholds': 0,
              'adaptive_evidence': True, 'reserved_test_accessed': False, 'model_promoted': False, 'threshold_adopted': False,
              'artifact_hashes': {p.name: sha(p) for p in sorted(output.iterdir())}}
    (output/'report.json').write_text(json.dumps(result, indent=2)+'\n')
    return result, table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result, table = run(args.config, args.output)
    pd.set_option('display.width', 250)
    print(table[['year', 'candidate', 'tier', 'fallback', 'tp', 'fp', 'recall', 'precision', 'accuracy', 'always_negative_accuracy',
                 'missed_positive_runs', 'positive_runs']].round(4).to_string(index=False))
    print(json.dumps({'acceptance': result['acceptance'], 'decision': result['decision']}, indent=1))
