"""Training-only weights for the late positive windows of each positive run (config/late-positive-weighting-v1.json)."""
import numpy as np
import pandas as pd

HOUR_NS = 3_600_000_000_000


def _checked(train):
    if 'role' in train.columns and not train.role.eq('train').all():
        raise ValueError('Run position is computed inside the training role only')
    if not train.target.isin([0, 1]).all():
        raise ValueError('Binary training labels required')
    if train.duplicated(['harp', 'forecast_time']).any():
        raise ValueError('Duplicate forecast key')


def run_position_hours(train):
    """(position, run_id): hours from the start of the positive run of each positive window, NaN and -1 for negatives.

    A positive run is a maximal group of positive windows of one HARP with consecutive forecast times one hour apart,
    as in scripts.audit_alarm_episodes.positive_runs. A gap, a negative window or the edge of the frame ends a run, so a
    run cut by the fold purge or by a data gap restarts its count. Only the rows of `train` are looked at.
    """
    _checked(train)
    time = pd.to_datetime(train.forecast_time, utc=True).astype('datetime64[ns, UTC]').astype('int64').to_numpy()
    harp = train.harp.to_numpy()
    positive = train.target.eq(1).to_numpy()
    order = np.lexsort((time, harp))
    h, t, p = harp[order], time[order], positive[order]
    continues = np.zeros(len(order), dtype=bool)
    continues[1:] = p[1:] & p[:-1] & (h[1:] == h[:-1]) & (t[1:]-t[:-1] == HOUR_NS)
    starts = p & ~continues
    run_sorted = np.where(p, np.cumsum(starts)-1, -1)
    start_time = np.full(len(order), -1, dtype=np.int64)
    if p.any():
        first = t[starts]
        start_time[p] = first[run_sorted[p]]
    position_sorted = np.where(p, (t-start_time)/HOUR_NS, np.nan)
    position, run_id = np.empty(len(order)), np.empty(len(order), dtype=np.int64)
    position[order], run_id[order] = position_sorted, run_sorted
    return position, run_id


def late_positive_weights(train, factor, late_from_hours):
    """(late, uniform, mask): late positives at `factor`, and the same total positive weight spread over every positive.

    A late positive is a positive window at `late_from_hours` or more from the start of its run. Negatives keep weight 1
    in both; the two weightings differ only in which positives carry the extra weight.
    """
    if factor <= 1:
        raise ValueError('Weight factor above 1 required')
    if late_from_hours <= 0:
        raise ValueError('Positive late offset required')
    position, _ = run_position_hours(train)
    positive = train.target.eq(1).to_numpy()
    mask = positive & (np.nan_to_num(position, nan=-1.0) >= late_from_hours)
    if not mask.any():
        raise ValueError('No late positive in training: the two weightings would be identical')
    late = np.where(mask, float(factor), 1.0)
    uniform = np.ones(len(train))
    uniform[positive] = 1+(factor-1)*mask.sum()/positive.sum()
    if not np.isclose(late[positive].sum(), uniform[positive].sum()) or not (late[~positive] == 1).all() \
            or not (uniform[~positive] == 1).all():
        raise ValueError('Positive weight totals differ')
    return late, uniform, mask
