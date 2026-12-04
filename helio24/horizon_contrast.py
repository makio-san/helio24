"""72-hour companion score for the horizon contrast stack (config/horizon-contrast-v1.json).

`fit_m72` trains the unchanged walk-forward-v1 constituents on 72-hour training labels, calibrates them with the
sigmoid of helio24.calibration on 72-hour calibration labels, and applies the calibrated 0.45/0.55 ensemble to any
set of feature rows. It sees only the arrays it is given; no evaluation label enters it.
"""
import numpy as np

from helio24.calibration import SigmoidCalibration
from helio24.v2_training import candidate_models
from helio24.within_harp import control_logit

HORIZON_HOURS = 72


def clipped_logit(probability):
    """Logit of a calibrated probability clipped to [1e-9, 1-1e-9], as for the control ensemble."""
    return control_logit(probability)


def _binary(y, role):
    y = np.asarray(y)
    if set(np.unique(y)) != {0, 1}:
        raise ValueError(f'The 72-hour {role} labels need both classes')
    return y.astype(np.int8)


def fit_m72(base, x_train, y_train, x_calibration, y_calibration, apply):
    """Calibrated m72 ensemble probabilities on every array of `apply`, and the number of constituent fits.

    The same steps as scripts.audit_activity_history_relabelled.fit_probabilities on the 72-hour table of
    config/horizon-72h-v1.json; only the rows the fitted ensemble is applied to differ.
    """
    y_train, y_calibration = _binary(y_train, 'training'), _binary(y_calibration, 'calibration')
    if len(x_train) != len(y_train) or len(x_calibration) != len(y_calibration):
        raise ValueError('Features and 72-hour labels differ in length')
    weight = base['ensemble']['logistic_weight']
    parts = {name: {} for name in apply}
    fits = 0
    for name, model in candidate_models(base).items():
        model.fit(x_train, y_train)
        fits += 1
        raw = np.clip(model.predict_proba(x_calibration)[:, 1], 1e-9, 1-1e-9)
        calibrator = SigmoidCalibration().fit(raw, y_calibration)
        for target, x in apply.items():
            parts[target][name] = calibrator.transform(np.clip(model.predict_proba(x)[:, 1], 1e-9, 1-1e-9))
        del model
    return {target: weight*p['logistic']+(1-weight)*p['xgboost'] for target, p in parts.items()}, fits
