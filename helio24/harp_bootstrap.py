"""HARP-clustered bootstrap resamples of the training role (config/harp-bagging-v1.json)."""
import hashlib

import numpy as np


def harp_draw_counts(harps, seed):
    """(unique, counts): the sorted distinct HARPs and how often each is drawn.

    n HARPs are drawn with replacement from the n distinct HARPs with numpy.random.default_rng(seed).integers(0, n, n).
    Only the set of HARP numbers enters; labels, times and features never do.
    """
    unique = np.unique(np.asarray(harps))
    if not len(unique):
        raise ValueError('No HARP to resample')
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError('A fixed non-negative integer seed is required')
    draws = np.random.default_rng(int(seed)).integers(0, len(unique), size=len(unique))
    return unique, np.bincount(draws, minlength=len(unique))


def counts_sha256(unique, counts):
    """sha256 of the HARP numbers and draw counts as int64 bytes, for the phase 1 record."""
    return hashlib.sha256(np.asarray(unique, dtype=np.int64).tobytes()+np.asarray(counts, dtype=np.int64).tobytes()).hexdigest()


def resample_rows(train, seed):
    """(rows, unique, counts): positions into `train` of the bootstrap sample.

    Every window of a drawn HARP is kept, repeated as often as its HARP is drawn (the realization of a weight equal to
    the draw count, which the imputer and the scaler see as well); a HARP that is not drawn loses all its windows. Rows
    stay in their original order. `train` must be the training role of one fold.
    """
    if 'role' in train.columns and not train.role.eq('train').all():
        raise ValueError('Bootstrap resampling is done inside the training role only')
    if train.duplicated(['harp', 'forecast_time']).any():
        raise ValueError('Duplicate forecast key')
    harp = train.harp.to_numpy()
    unique, counts = harp_draw_counts(harp, seed)
    per_row = counts[np.searchsorted(unique, harp)]
    return np.repeat(np.arange(len(train)), per_row), unique, counts
