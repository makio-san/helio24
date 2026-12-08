"""Zero-fit majority vote of stored refit arms, each at its own stored prior-year threshold (config/refit-vote-v1.json)."""
import numpy as np
import pandas as pd

KEY = ['harp', 'forecast_time']


def strict_majority(members):
    """Smallest count that is more than half of an odd member list."""
    if len(members) < 3 or len(members) % 2 == 0 or len(set(members)) != len(members):
        raise ValueError('A vote needs an odd number of at least three distinct members')
    return len(members)//2+1


def align_members(control, members):
    """One frame with the control and every member probability on identical evaluation keys, or an error.

    control: KEY and 'control'; members: name -> frame with KEY and that name. No label column may enter.
    """
    frames = {'control': control, **members}
    reference = None
    for name, frame in frames.items():
        if set(frame.columns) != {*KEY, name}:
            raise ValueError(f'Member frame must hold only the keys and its own probability: {name}')
        if frame.duplicated(KEY).any():
            raise ValueError(f'Duplicate evaluation key: {name}')
        values = frame[name].to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values < 0).any() or (values > 1).any():
            raise ValueError(f'Missing or invalid probability: {name}')
        keys = pd.MultiIndex.from_frame(frame[KEY]).sort_values()
        if reference is None:
            reference = keys
        elif len(keys) != len(reference) or not keys.equals(reference):
            raise ValueError(f'Evaluation keys differ from the control: {name}')
    out = control.sort_values(KEY).reset_index(drop=True)
    for name, frame in members.items():
        out = out.merge(frame, on=KEY, how='inner', validate='one_to_one')
    if len(out) != len(reference):
        raise ValueError('Evaluation keys do not match')
    return out


def member_alarms(frame, names, thresholds, tier):
    """Boolean matrix, one column per member: probability at or above that member's own stored threshold of the tier."""
    return np.column_stack([frame[name].to_numpy(dtype=float) >= float(thresholds[name][tier]['threshold']) for name in names])


def vote_count(frame, names, thresholds, tier):
    """Number of members that alarm on each window at their own stored thresholds."""
    return member_alarms(frame, names, thresholds, tier).sum(axis=1).astype(int)


def count_distribution(count, mask, size):
    """Windows with 0..size alarming members among the windows where mask holds."""
    return np.bincount(np.asarray(count)[np.asarray(mask, dtype=bool)], minlength=size+1)[:size+1].astype(int)
