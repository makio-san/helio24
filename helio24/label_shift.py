"""Label-free causal prior-shift correction of stored probabilities (config/label-shift-prior-v1.json).

The stored control probabilities were calibrated on the prior calendar year, whose positive window rate is the
base rate. Every Monday 00:00 UTC of the evaluation year the positive window rate is re-estimated from the stored
probabilities of the evaluation windows of the trailing 90 days whose forecast time is before the update, without
any label: either by the maximum likelihood (EM) prior re-estimation of Saerens, Latinne and Decaestecker 2002, as
studied by Alexandari, Kundaje and Shrikumar 2020, or by the plain mean of the probabilities. The probabilities of
the following week are then rescaled by the ratio of the estimated to the base-rate class odds (Bayes prior
correction) and compared with the unchanged stored alert threshold.
"""
import numpy as np
import pandas as pd

KEY = ['harp', 'forecast_time']
ESTIMATORS = ['em_prior', 'mean_prior']
SPAN = pd.Timedelta(days=90)
STEP = pd.Timedelta(days=7)
WARM_UP = pd.Timedelta(days=30)
UPDATE_FREQUENCY = 'W-MON'
TOLERANCE = 1e-10
MAX_ITERATIONS = 1000
RATE_FLOOR = 1e-6
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')


def clip_rate(rate):
    return float(min(max(rate, RATE_FLOOR), 1-RATE_FLOOR))


def adjust(probability, rate, base_rate):
    """Posterior under the class prior `rate` of a probability calibrated under `base_rate` (Saerens et al. 2002, eq. 2.4).

    The odds are multiplied by the ratio of the new to the old prior odds; the map is monotone, so 0 and 1 stay fixed.
    """
    p = np.asarray(probability, dtype=float)
    rate = np.asarray(rate, dtype=float)
    if not (0 < base_rate < 1 and np.all((rate > 0) & (rate < 1))):
        raise ValueError('Class priors must lie strictly between 0 and 1')
    if p.size and (np.nanmin(p) < 0 or np.nanmax(p) > 1):
        raise ValueError('Probabilities must lie in [0, 1]')
    positive = rate/base_rate*p
    negative = (1-rate)/(1-base_rate)*(1-p)
    return positive/(positive+negative)


def em_rate(probability, base_rate, tolerance=TOLERANCE, max_iterations=MAX_ITERATIONS):
    """Saerens EM: start from the base rate, set the prior to the mean adjusted posterior until it moves by at most tolerance.

    Returns (rate, iterations, converged). Without convergence the last iterate is returned and flagged.
    """
    p = np.asarray(probability, dtype=float)
    if not p.size:
        raise ValueError('EM needs at least one probability')
    rate = clip_rate(base_rate)
    for iteration in range(1, max_iterations+1):
        new = clip_rate(float(np.mean(adjust(p, rate, base_rate))))
        if abs(new-rate) <= tolerance:
            return new, iteration, True
        rate = new
    return rate, max_iterations, False


def mean_rate(probability):
    """The uncorrected estimate: the plain mean of the stored probabilities, clipped like the EM estimate."""
    p = np.asarray(probability, dtype=float)
    if not p.size:
        raise ValueError('The mean needs at least one probability')
    return clip_rate(float(np.mean(p)))


def update_times(year):
    """Every Monday 00:00 UTC of the evaluation year."""
    return pd.date_range(pd.Timestamp(f'{year}-01-01', tz='UTC'), pd.Timestamp(f'{year}-12-31 23:00', tz='UTC'),
                         freq=UPDATE_FREQUENCY)


def weekly_estimates(scores, year, base_rate):
    """One row per update: trailing windows, whether the correction is active, and both estimated rates.

    `scores` holds forecast_time and ensemble of the stored evaluation windows of `year` only, without any label. An
    update is active when the earliest stored score of the year lies at least 30 days before it and the trailing span
    [update - 90 days, update) holds at least one window; otherwise both rates equal the base rate (no change).
    """
    if 'target' in scores.columns or 'label_status' in scores.columns:
        raise ValueError('Labels must not reach the prior estimate')
    times = pd.to_datetime(scores.forecast_time)
    if len(times) and (times.min() < pd.Timestamp(f'{year}-01-01', tz='UTC') or times.max() >= pd.Timestamp(f'{year+1}-01-01', tz='UTC')):
        raise ValueError(f'Scores outside the evaluation year: {year}')
    if len(times) and times.max() >= RESERVED_START:
        raise ValueError('Reserved period reached the prior estimate')
    nanoseconds = pd.DatetimeIndex(times).tz_convert('UTC').as_unit('ns').asi8
    order = np.argsort(nanoseconds, kind='stable')
    nanoseconds = nanoseconds[order]
    values = scores.ensemble.to_numpy(dtype=float)[order]
    first = nanoseconds[0] if len(nanoseconds) else None
    rows = []
    for update in update_times(year):
        start = np.searchsorted(nanoseconds, (update-SPAN).as_unit('ns').value, side='left')
        stop = np.searchsorted(nanoseconds, update.as_unit('ns').value, side='left')
        trailing = values[start:stop]
        active = bool(first is not None and first <= (update-WARM_UP).as_unit('ns').value and len(trailing))
        row = dict(year=year, update=update, windows=int(len(trailing)), active=active, base_rate=float(base_rate),
                   em_rate=float(base_rate), em_iterations=0, em_converged=None, mean_rate=float(base_rate))
        if active:
            rate, iterations, converged = em_rate(trailing, base_rate)
            row.update(em_rate=rate, em_iterations=iterations, em_converged=converged, mean_rate=mean_rate(trailing))
        rows.append(row)
    return pd.DataFrame(rows)


def apply_estimates(scores, estimates, base_rate):
    """Rescale each stored probability with the estimate of the latest update at or before its forecast time.

    Windows before the first update, or under an inactive update, keep the stored probability.
    """
    frame = scores[[*KEY, 'ensemble']].copy()
    frame['row'] = np.arange(len(frame))
    frame['merge_time'] = pd.to_datetime(frame.forecast_time, utc=True).dt.as_unit('ns')
    ordered = frame.sort_values('merge_time')
    weekly = estimates[['update', 'active', 'em_rate', 'mean_rate']].copy()
    weekly['merge_update'] = pd.to_datetime(weekly['update'], utc=True).dt.as_unit('ns')
    weekly = weekly.sort_values('merge_update')
    merged = pd.merge_asof(ordered, weekly, left_on='merge_time', right_on='merge_update', direction='backward')
    merged = merged.sort_values('row').reset_index(drop=True)
    active = merged.active.fillna(False).astype(bool).to_numpy()
    out = frame[KEY].reset_index(drop=True).assign(control=merged.ensemble.to_numpy(dtype=float), update=merged['update'])
    for name, column in [('em_prior', 'em_rate'), ('mean_prior', 'mean_rate')]:
        values = out.control.to_numpy().copy()
        if active.any():
            rates = merged[column].to_numpy(dtype=float)[active]
            values[active] = adjust(values[active], rates, base_rate)
        out[name] = values
    out['corrected'] = active
    return out
