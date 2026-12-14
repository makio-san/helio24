"""Synthetic tests of config/label-shift-prior-v1.json and its runner; no project data, evidence or network is used."""
import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import scripts.audit_label_shift_prior as runner
from helio24.data import FEATURE_COLUMNS
from helio24.full_data import sha256
from helio24.label_shift import adjust, apply_estimates, em_rate, mean_rate, update_times, weekly_estimates
from helio24.v2_training import METADATA
from helio24.walk_forward import annual_fold

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT/'config/label-shift-prior-v1.json'
YEARS = [2022, 2023]
HOUR = pd.Timedelta(hours=1)


def ts(value):
    return pd.Timestamp(value, tz='UTC')


def calibrated_scores(n, rate, base_rate, seed):
    """Labels drawn at `rate`, scores N(+1, 1) or N(-1, 1), turned into the exact posterior under `base_rate`."""
    rng = np.random.default_rng(seed)
    y = rng.random(n) < rate
    x = rng.normal(np.where(y, 1.0, -1.0), 1.0)
    odds = np.exp(2*x)*base_rate/(1-base_rate)
    return odds/(1+odds), y


def test_adjust_is_the_identity_at_the_base_rate_and_monotone():
    p = np.array([0.0, 0.01, 0.2, 0.5, 0.9, 1.0])
    np.testing.assert_allclose(adjust(p, 0.1, 0.1), p)
    up = adjust(p, 0.3, 0.1)
    assert up[0] == 0 and up[-1] == 1 and np.all(np.diff(up) > 0) and np.all(up[1:-1] > p[1:-1])
    assert np.all(adjust(p, 0.03, 0.1)[1:-1] < p[1:-1])
    with pytest.raises(ValueError):
        adjust(p, 0.0, 0.1)
    with pytest.raises(ValueError):
        adjust([1.2], 0.2, 0.1)


def test_em_recovers_a_shifted_prior_where_the_mean_is_biased():
    p, y = calibrated_scores(200_000, 0.25, 0.05, seed=24)
    rate, iterations, converged = em_rate(p, 0.05)
    assert converged and iterations > 1
    assert abs(rate-y.mean()) < 0.01
    assert abs(mean_rate(p)-y.mean()) > 0.05
    same, _, ok = em_rate(*calibrated_scores(200_000, 0.05, 0.05, seed=7)[:1], 0.05)
    assert ok and abs(same-0.05) < 0.01
    capped, used, flagged = em_rate(p, 0.05, max_iterations=2)
    assert used == 2 and flagged is False and 0 < capped < 1


def test_updates_are_the_mondays_of_the_year():
    updates = update_times(2023)
    assert len(updates) == 52 and all(u.day_of_week == 0 and u.hour == 0 for u in updates)
    assert updates[0] == ts('2023-01-02') and updates[-1] == ts('2023-12-25') and str(updates.tz) == 'UTC'


def year_scores(year, seed=3, start='01-01', hours=24*360, harps=2):
    rng = np.random.default_rng(seed)
    times = pd.date_range(ts(f'{year}-{start}'), periods=hours, freq='h')
    frame = pd.concat([pd.DataFrame({'harp': h+1, 'forecast_time': times}) for h in range(harps)], ignore_index=True)
    frame['ensemble'] = rng.beta(1, 12, len(frame))
    return frame


def test_estimates_use_only_scores_issued_before_each_update_and_respect_the_warm_up():
    scores = year_scores(2022)
    estimates = weekly_estimates(scores, 2022, 0.05)
    assert list(estimates['update']) == list(update_times(2022))
    first = scores.forecast_time.min()
    assert (estimates.active == estimates['update'].ge(first+pd.Timedelta(days=30))).all()
    inactive = estimates[~estimates.active]
    assert (inactive.em_rate == 0.05).all() and (inactive.mean_rate == 0.05).all() and inactive.em_converged.isna().all()
    for k in [10, 30, 45]:
        update = estimates['update'][k]
        # Changing every score at or after the update leaves that update unchanged.
        changed = scores.assign(ensemble=np.where(scores.forecast_time.ge(update), 0.99, scores.ensemble))
        again = weekly_estimates(changed, 2022, 0.05)
        assert again.loc[:k].equals(estimates.loc[:k])
        trailing = scores[scores.forecast_time.ge(update-pd.Timedelta(days=90)) & scores.forecast_time.lt(update)]
        assert estimates.windows[k] == len(trailing)
        assert estimates.mean_rate[k] == pytest.approx(trailing.ensemble.mean())
    late = year_scores(2022, start='06-01', hours=24*100)
    late_estimates = weekly_estimates(late, 2022, 0.05)
    assert not late_estimates[late_estimates['update'].lt(ts('2022-07-01'))].active.any()
    assert late_estimates[late_estimates['update'].ge(ts('2022-07-04')) & late_estimates['update'].lt(ts('2022-09-08'))].active.all()
    gap = late_estimates[late_estimates['update'].ge(ts('2022-12-12'))]
    assert (gap.windows == 0).all() and not gap.active.any()


def test_estimates_refuse_labels_other_years_and_the_reserved_period():
    scores = year_scores(2022)
    with pytest.raises(ValueError):
        weekly_estimates(scores.assign(target=0), 2022, 0.05)
    with pytest.raises(ValueError):
        weekly_estimates(scores, 2023, 0.05)
    with pytest.raises(ValueError):
        weekly_estimates(year_scores(2023, start='12-20', hours=24*20), 2023, 0.05)


def test_corrections_apply_the_latest_update_and_keep_uncorrected_windows():
    scores = year_scores(2022).sample(frac=1, random_state=1).reset_index(drop=True)
    estimates = weekly_estimates(scores, 2022, 0.05)
    out = apply_estimates(scores, estimates, 0.05)
    assert out[['harp', 'forecast_time']].equals(scores[['harp', 'forecast_time']])
    assert np.array_equal(out.control.to_numpy(), scores.ensemble.to_numpy())
    plain = ~out.corrected
    assert plain.any() and np.array_equal(out.em_prior[plain], out.control[plain]) and np.array_equal(out.mean_prior[plain], out.control[plain])
    assert out[out.forecast_time.lt(ts('2022-01-31'))].corrected.eq(False).all()
    row = out[out.corrected].iloc[100]
    expected = estimates[estimates['update'].le(row.forecast_time)].iloc[-1]
    assert row['update'] == expected['update']
    assert row.em_prior == pytest.approx(adjust([row.control], expected.em_rate, 0.05)[0])
    assert row.mean_prior == pytest.approx(adjust([row.control], expected.mean_rate, 0.05)[0])
    assert 'target' not in out.columns


def test_corrections_accept_stored_microsecond_forecast_times():
    scores = year_scores(2022)
    stored = scores.assign(forecast_time=scores.forecast_time.dt.as_unit('us'))
    estimates = weekly_estimates(stored, 2022, 0.05)
    out = apply_estimates(stored, estimates, 0.05)
    reference = apply_estimates(scores.assign(forecast_time=scores.forecast_time.dt.as_unit('ns')), estimates, 0.05)
    assert out.corrected.any()
    for column in ['control', 'em_prior', 'mean_prior', 'corrected']:
        assert np.array_equal(out[column].to_numpy(), reference[column].to_numpy())


def test_every_result_falls_into_exactly_one_reading():
    years = [2016, 2022, 2023]
    levels = [(None, 9, None), (0.5, 3, -0.05), (0.5, 3, 0.1), (0.5, 1, 0.1), (0.2, 1, 0.1)]
    seen = set()
    for combination in itertools.product(levels, repeat=6):
        alert = {('control', y): {'precision': 0.4, 'missed_positive_runs': 2} for y in years}
        intervals = {}
        for (candidate, year), (precision, missed, upper) in zip(itertools.product(runner.CANDIDATES, years), combination):
            alert[(candidate, year)] = {'precision': precision, 'missed_positive_runs': missed}
            intervals[(candidate, year)] = {'lower': None if upper is None else upper-0.2, 'upper': upper}
        decision = runner.decide(alert, intervals, years)
        assert decision['reading'] in runner.READINGS and decision['outcome_label'] == runner.OUTCOME[decision['reading']]
        assert decision['em_prior_meets_gain'] == int(decision['reading'] == runner.READINGS[0])
        assert decision['em_step_attributed'] == (decision['reading'] == runner.READINGS[0] and not decision['mean_prior_meets_gain'])
        seen.add(decision['reading'])
    assert seen == set(runner.READINGS)


def test_gain_needs_both_cycle25_years_and_no_interval_below_zero():
    years = [2016, 2022, 2023]
    good = {'precision': 0.5, 'missed_positive_runs': 1}
    alert = {('control', y): {'precision': 0.4, 'missed_positive_runs': 2} for y in years}
    alert.update({(c, y): dict(good) for c in runner.CANDIDATES for y in years})
    intervals = {(c, y): {'lower': -0.1, 'upper': 0.2} for c in runner.CANDIDATES for y in years}
    assert runner.meets_gain(alert, intervals, 'em_prior', years)
    assert not runner.meets_gain({**alert, ('em_prior', 2023): {'precision': 0.5, 'missed_positive_runs': 3}}, intervals, 'em_prior', years)
    assert not runner.meets_gain({**alert, ('em_prior', 2022): {'precision': 0.4, 'missed_positive_runs': 1}}, intervals, 'em_prior', years)
    assert not runner.meets_gain(alert, {**intervals, ('em_prior', 2016): {'lower': -0.3, 'upper': -0.01}}, 'em_prior', years)
    assert not runner.meets_gain(alert, {**intervals, ('em_prior', 2016): {'lower': None, 'upper': None}}, 'em_prior', years)
    # Cycle-24 precision below the control does not block the gain while its interval reaches 0.
    assert runner.meets_gain({**alert, ('em_prior', 2016): {'precision': 0.1, 'missed_positive_runs': 9}}, intervals, 'em_prior', years)


def test_frozen_protocol_matches_the_idea_and_the_adopted_basis():
    config = json.loads(CONFIG.read_text())
    runner.check_protocol(config)
    assert config['years'] == runner.YEARS and config['alert_fallback_years'] == [2022]
    assert [c['id'] for c in config['candidates']] == runner.CANDIDATES and config['budget']['model_fits'] == 0
    assert config['budget']['new_thresholds'] == 0 and config['reserved_test_accessed'] is False
    assert 'Idea issue #60' in config['why']
    for report in ['docs/threshold-selection-v2-results-20261108.md', 'docs/reference-forecasts-20261211.md']:
        assert report in config['why'] and (ROOT/report).exists()
    assert set(config['reading']) == {*runner.READINGS, 'exclusive'}
    rule = config['acceptance_rule']
    assert rule['metric_path'] == 'decision.em_prior_meets_gain' and rule['op'] == '>=' and rule['value'] == 1
    evidence = config['evidence']
    assert evidence['control'] == 'artifacts/walk_forward_v2_20261112_r1' and evidence['table'] == 'artifacts/relabelled_development_20261111_r1'
    for name in ['pipeline_protocol', 'operating_point']:
        assert sha256(ROOT/evidence[name]) == evidence[f'{name}_sha256']
    assert json.loads((ROOT/evidence['operating_point']).read_text())['status'].startswith('adopted')
    text = json.dumps(config)
    assert chr(0x2014) not in text and chr(0x2013) not in text


@pytest.mark.parametrize('change', [
    lambda c: c.update(status='draft'),
    lambda c: c.update(reserved_test_accessed=True),
    lambda c: c['candidates'].pop(),
    lambda c: c['candidates'].append({'id': 'bbse_prior'}),
    lambda c: c['correction'].update(span_days=60),
    lambda c: c['correction'].update(step_days=1),
    lambda c: c['correction'].update(warm_up_days=0),
    lambda c: c['correction'].update(em_tolerance=1e-3),
    lambda c: c['correction'].update(em_max_iterations=10),
    lambda c: c['years'].append(2024),
    lambda c: c.update(years=[2014, 2015]),
    lambda c: c['budget'].update(model_fits=1),
    lambda c: c['budget'].update(new_thresholds=6),
    lambda c: c['budget'].update(downloads=1),
    lambda c: c.update(alert_fallback_years=[2019]),
])
def test_runner_refuses_a_changed_protocol(change):
    config = json.loads(CONFIG.read_text())
    change(config)
    with pytest.raises(ValueError):
        runner.check_protocol(config)


def synthetic_development(seed=24):
    """Six HARPs a year from 2020 to 2023, each alive 40 days; odd HARPs flare for one day. 2023 flares more often."""
    rng = np.random.default_rng(seed)
    parts, harp = [], 0
    for year in range(2020, 2024):
        for k in range(6):
            harp += 1
            start = ts(f'{year}-01-03')+pd.Timedelta(days=55*k)
            hours = np.arange(24*40)
            flaring = k % 2 == 1 or (year == 2023 and k == 2)
            part = pd.DataFrame({'harp': harp, 'forecast_time': start+hours*HOUR})
            part['target'] = ((hours >= 300) & (hours < 324) & flaring).astype(int)
            parts.append(part)
    table = pd.concat(parts, ignore_index=True)
    table['observation_start'] = table.forecast_time-12*HOUR
    table['prediction_end'] = table.forecast_time+24*HOUR
    table['label_status'] = np.where(table.target.eq(1), 'positive', 'negative')
    table['missing_fraction'] = 0.0
    values = rng.normal(size=(len(table), len(FEATURE_COLUMNS))).astype(np.float32)
    values[:, 0] += 2.5*table.target.to_numpy()-2
    table = pd.concat([table, pd.DataFrame(values, columns=FEATURE_COLUMNS)], axis=1)
    year = table.forecast_time.dt.year
    table['role'] = np.where(year <= 2020, 'train', np.where(year == 2021, 'calibration', 'validation'))
    return table


def stored_thresholds(year):
    return {'watch': {'threshold': 0.1}, 'comparison_recall_0.95': {'threshold': 0.05},
            'alert': {'threshold': 0.4, 'calibration_recall': 0.5, 'calibration_precision': 0.5, 'fallback': year == 2022}}


def write_inputs(directory, development):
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
        probability = 1/(1+np.exp(-score))
        evaluation[['harp', 'forecast_time', 'target', 'missing_fraction']].assign(
            ensemble=probability, alert_alarm=probability >= stored_thresholds(year)['alert']['threshold']).to_parquet(
            control_dir/str(year)/'predictions.parquet', index=False)
        (control_dir/str(year)/'thresholds.json').write_text(json.dumps(stored_thresholds(year)))
        folds.append({'year': year, 'audit': audit, 'status': 'complete'})
        hashes.update({f'{year}/{name}': sha256(control_dir/str(year)/name) for name in ['predictions.parquet', 'thresholds.json']})
    (control_dir/'report.json').write_text(json.dumps({'folds': folds, 'artifact_hashes': hashes}))
    config = json.loads(CONFIG.read_text())
    config.update(years=YEARS)
    config['evidence'].update(
        table=str(table_dir), table_report_sha256=sha256(table_dir/'report.json'), control=str(control_dir),
        control_report_sha256=sha256(control_dir/'report.json'), pipeline_protocol=str(ROOT/'config/walk-forward-v2.json'),
        operating_point=str(ROOT/'config/operating-point-v3.json'))
    (directory/'config.json').write_text(json.dumps(config))
    return directory/'config.json'


@pytest.fixture(scope='module')
def development():
    return synthetic_development()


@pytest.fixture(scope='module')
def inputs(tmp_path_factory, development):
    directory = tmp_path_factory.mktemp('label_shift_inputs')
    return directory, write_inputs(directory, development)


@pytest.fixture(scope='module')
def executed(tmp_path_factory, inputs):
    _, config_path = inputs
    output = tmp_path_factory.mktemp('label_shift_run')/'output'
    result, table = runner.run(config_path, output)
    return output, config_path, result, table


def control_folds(config):
    report = json.loads((Path(config['evidence']['control'])/'report.json').read_text())
    return {f['year']: f['audit'] for f in report['folds']}


def test_phase_one_does_not_depend_on_evaluation_labels(inputs, development):
    _, config_path = inputs
    config = json.loads(config_path.read_text())
    control_dir = Path(config['evidence']['control'])
    folds = control_folds(config)
    meta = development[runner.META].copy()

    def flipped(start):
        out = meta.copy()
        late = out.forecast_time.ge(ts(start))
        out.loc[late, 'target'] = 1-out.loc[late, 'target']
        return out

    first = runner.correction_phase(config, meta, control_dir, folds)
    second = runner.correction_phase(config, flipped('2023-01-01'), control_dir, folds)
    assert first[0] == second[0]
    for year in YEARS:
        pd.testing.assert_frame_equal(first[1][year], second[1][year])
    pd.testing.assert_frame_equal(first[2], second[2])
    third = runner.correction_phase(dict(config, years=[2022]), flipped('2022-01-01'), control_dir, folds)
    assert third[0]['2022'] == first[0]['2022']
    pd.testing.assert_frame_equal(third[1][2022], first[1][2022])
    assert first[0]['2023']['calibration_base_rate'] == pytest.approx(
        annual_fold(meta, 2023)[0]['calibration'].target.mean())


def test_run_freezes_phase_one_before_evaluation_labels_and_keeps_the_stored_threshold(executed):
    output, config_path, result, _ = executed
    phase1 = json.loads((output/'phase1.json').read_text())
    assert set(phase1) == {'thresholds.json', 'priors.csv', 'corrected_2022.parquet', 'corrected_2023.parquet'}
    assert all(sha256(output/name) == value for name, value in phase1.items())
    assert result['phase1_sha256'] == sha256(output/'phase1.json') and result['config_sha256'] == sha256(config_path)
    assert result['model_fits'] == 0 and result['new_thresholds'] == 0 and result['alert_fallback_years_control'] == [2022]
    assert result['reserved_test_accessed'] is False and result['model_promoted'] is False and result['threshold_adopted'] is False
    for name in phase1:
        if name.startswith('corrected_'):
            frame = pd.read_parquet(output/name)
            assert 'target' not in frame.columns and frame.corrected.any() and not frame.corrected.all()
    assert 'target' not in pd.read_csv(output/'priors.csv').columns
    thresholds = json.loads((output/'thresholds.json').read_text())
    for year in YEARS:
        chosen = thresholds[str(year)]
        assert chosen['control'] == stored_thresholds(year)
        assert chosen['em_prior']['alert'] == chosen['mean_prior']['alert'] == stored_thresholds(year)['alert']


def test_run_reports_every_arm_and_one_reading(executed):
    output, _, result, table = executed
    assert set(zip(table.year, table.candidate)) == set(itertools.product(YEARS, runner.ARMS))
    alert = table.set_index(['year', 'candidate'])
    assert bool(alert.loc[(2022, 'em_prior'), 'fallback']) and (alert.threshold == 0.4).all()
    assert alert.missed_positive_runs.notna().all()
    assert {'precision_difference_lower', 'helps', 'interval_below_zero', 'beats_mean_prior'} <= set(table.columns)
    decision = result['decision']
    assert result['reading'] == decision['reading'] in runner.READINGS
    assert decision['em_prior_meets_gain'] == int(decision['reading'] == runner.READINGS[0])
    realised = pd.read_csv(output/'priors_realised.csv')
    assert len(realised) == sum(len(update_times(y)) for y in YEARS) and realised.week_realised_rate.notna().any()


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

    for field in ['control_report_sha256', 'table_report_sha256', 'pipeline_protocol_sha256', 'operating_point_sha256']:
        refused(lambda c, f=field: c['evidence'].update({f: '0'*64}), field)
    refused(lambda c: c.update(alert_fallback_years=[2023]), 'fallback')
    refused(lambda c: c['years'].append(2024), 'reserved')


def alert_frame():
    times = pd.date_range('2016-01-01', periods=24, freq='h', tz='UTC')
    return pd.DataFrame({'harp': [1]*12+[2]*12, 'forecast_time': list(times[:12])*2, 'target': [0, 1]*12,
                         'missing_fraction': 0.0, 'probability': 0.1})


def test_alert_point_counts_a_rule_without_any_alarm():
    tier = dict(threshold=0.5, calibration_recall=0.4, calibration_precision=0.2)
    row = runner.point(alert_frame(), 'alert', tier, 2016)
    assert row['tp'] == row['fp'] == row['alarm_windows'] == row['episodes'] == 0
    assert row['fn'] == 12 and row['tn'] == 12 and row['recall'] == 0.0 and row['precision'] is None
    assert row['positive_runs'] == row['missed_positive_runs'] == 12 and row['positive_runs_alarmed'] == 0
    assert row['episode_precision'] is None and row['accuracy'] == row['always_negative_accuracy'] == 0.5
    assert row['fallback'] is False and row['threshold'] == 0.5


def test_alert_point_with_alarms_is_the_two_tier_point():
    frame = alert_frame()
    frame.loc[frame.target.eq(1) & frame.harp.eq(1), 'probability'] = 0.9
    tier = dict(threshold=0.5, calibration_recall=0.4, calibration_precision=0.2, fallback=True)
    row = runner.point(frame, 'alert', tier, 2016)
    assert row == runner.two_tier_point(frame, 'alert', tier, 2016)
    assert row['tp'] == 6 and row['fp'] == 0 and list(row) == list(runner.point(alert_frame(), 'alert', tier, 2016))
