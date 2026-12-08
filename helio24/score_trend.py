"""Causal score trend and prior-fold stack inputs (config/prior-fold-trend-stack-v1.json).

Everything here reads stored model scores and forecast keys only. No function accepts a label column: the trend of a
window uses earlier windows of the same HARP in the same stored prediction file, never a window of another year.
"""
import numpy as np
import pandas as pd
from scipy.special import logit

KEY = ['harp', 'forecast_time']
SCORES = ['logistic', 'xgboost', 'ensemble']
CLIP = 1e-6
LAGS = {'d6': 6, 'd24': 24}
INPUTS = ['logit_logistic', 'logit_xgboost', 'control_logit', 'd6', 'd24', 'missing_d6', 'missing_d24']
STACK_INPUTS = {
    'restack_control': ['control_logit'],
    'restack_constituents': ['logit_logistic', 'logit_xgboost'],
    'trend_stack': ['logit_logistic', 'logit_xgboost', 'd6', 'd24', 'missing_d6', 'missing_d24'],
}


def clipped_logit(probability, clip=CLIP):
    """Logit of a stored probability clipped to [clip, 1 - clip]."""
    return logit(np.clip(np.asarray(probability, dtype=float), clip, 1-clip))


def stack_inputs(scores):
    """Stack inputs of every window of one stored prediction year, in the row order of `scores`.

    `scores` holds harp, forecast_time and the stored logistic, xgboost and ensemble probabilities of one calendar year.
    d6 and d24 are the control (ensemble) logit at t minus the control logit of the same HARP at exactly t - 6 and
    t - 24 hours; when that window is absent the difference is 0 and missing_d6 or missing_d24 is 1.
    """
    if {'target', 'label_status'} & set(scores.columns):
        raise ValueError('Stack inputs never see a label column')
    missing = [c for c in [*KEY, *SCORES] if c not in scores.columns]
    if missing:
        raise ValueError(f'Stored score columns missing: {missing}')
    if scores.duplicated(KEY).any():
        raise ValueError('Duplicate forecast key')
    times = pd.to_datetime(scores.forecast_time, utc=True).astype('datetime64[ns, UTC]')
    if times.dt.year.nunique() > 1:
        raise ValueError('The score trend is taken within one stored prediction year only')
    frame = pd.DataFrame({'harp': scores.harp.to_numpy(), 'forecast_time': times.to_numpy()})
    frame['logit_logistic'] = clipped_logit(scores.logistic)
    frame['logit_xgboost'] = clipped_logit(scores.xgboost)
    frame['control_logit'] = clipped_logit(scores.ensemble)
    earlier = frame[KEY+['control_logit']].rename(columns={'control_logit': 'earlier'})
    for name, hours in LAGS.items():
        shifted = earlier.assign(forecast_time=earlier.forecast_time+pd.Timedelta(hours=hours))
        matched = frame[KEY].merge(shifted, on=KEY, how='left', validate='one_to_one')
        absent = matched.earlier.isna().to_numpy()
        frame[name] = np.where(absent, 0.0, frame.control_logit.to_numpy()-matched.earlier.to_numpy())
        frame[f'missing_{name}'] = absent.astype(float)
    frame.index = scores.index
    return frame[[*KEY, *INPUTS]]
