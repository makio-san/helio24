# Label-free weekly prior-shift correction of the stored alert probabilities on the adopted pipeline (2026-12-14)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test.

Reading `P3_no_gain`, outcome label `result:no-gain`, by the rule frozen in
[`config/label-shift-prior-v1.json`](../config/label-shift-prior-v1.json) (issue #60) before any prior-shift result
existed. The protocol carries an `acceptance_rule` (`decision.em_prior_meets_gain >= 1`); Hale `interpret_result` on
`artifacts/label_shift_prior_20261214_r3` returns `reject` with observed value 0. That decision is the outcome, and the
frozen reading agrees with it: `em_prior` does not meet the gain rule (`P1_em_prior_gain` does not apply) and neither does
`mean_prior` (`P2_mean_prior_gain` does not apply). A causal, label-free weekly re-estimate of the evaluation-year class
prior, applied before the unchanged stored alert threshold, does not raise 24-hour alert precision by the frozen rule.

- Neither candidate helps in any of the six years: in every year its alert precision is not higher than the control's,
  or its missed positive runs are higher. So neither helps in 2022 or 2023, and `em_step_attributed` is false.
- The paired HARP-cluster interval of the alert precision difference lies entirely below 0 for `em_prior` in 2014, 2022
  and 2023, and 2016 has no usable interval for it (0 alert windows), which counts as below 0. For `mean_prior` it lies
  entirely below 0 in 2014 and 2022.
- In 2022 (alert fallback year) the control has alert precision 0.472695 with 32 missed positive runs of 72; `em_prior`
  has 0.160713 with 12 missed and `mean_prior` 0.335694 with 17 missed. In 2023 the control has 0.426269 with 68 missed of
  159; `em_prior` 0.315776 with 43 missed and `mean_prior` 0.412993 with 61 missed. In both cycle 25 years the weekly
  estimates mostly lay above the calibration base rate (medians below), so more windows crossed the stored threshold:
  fewer missed runs, lower precision.
- In the quiet years 2015 and 2016 the EM estimate collapses toward the rate floor (weekly median 0.0000), and
  `em_prior` issues 6 and 0 alert windows, missing 56 of 57 and 8 of 8 positive runs. `em_prior` beats `mean_prior` in no
  year.
- `mean_prior` has higher precision than the control only in 2015 (0.621005 against 0.543912), with 37 missed positive
  runs against 27, so it does not help there either.

No correction, threshold, operating point or dashboard default is adopted, and no `agents:needs-human` adoption issue is
opened.

## Why this was tried

The alert threshold is selected once on the prior calendar year and held for twelve months while the share of flaring
windows moves with the solar cycle. [Threshold selection v2](threshold-selection-v2-results-20261108.md) found that no
prior-year recall rule passes in all six positive years; [reference forecasts](reference-forecasts-20261211.md) (reading
`R4_mixed`) left open how the stored score maps to an alert in a year whose base rate differs from the calibration year;
[prior-fold trend stack](prior-fold-trend-stack-20261211.md) (reading `T3_no_gain`) showed that a shift between the
calibration basis and the evaluated year moves the alert tier strongly. Saerens, Latinne and Decaestecker (2002) give an
EM re-estimation of the class prior for a fixed calibrated classifier from unlabelled scores; Alexandari, Kundaje and
Shrikumar (2020) found it hard to beat for label shift adaptation. This protocol tests that idea with no evaluation label
in any estimate, unlike issue #31 and protocol PR #37.

## What was run

One completed execution of the protocol as merged, from `main` commit `8f8b88a` plus two runner fixes on the execution
branch (below): 2 candidates, 6 years, 0 model fits, 0 new thresholds, 0 downloads, 0 hyperparameter searches. The control
is the stored artifact. Wall time 20 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_label_shift_prior --config config/label-shift-prior-v1.json --output artifacts/label_shift_prior_20261214_r3
```

| item | sha256 |
| --- | --- |
| `config/label-shift-prior-v1.json` | `3b0a75c654bb3d4a1c12078fab6f0cab2a082e35cd114448f2bfff4efba89adb` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `artifacts/label_shift_prior_20261214_r3/phase1.json` | `62f1a96a0af502afc72f13f7b5947fa4258b3e81a14f3da081e7e20999703fcc` |
| `artifacts/label_shift_prior_20261214_r3/thresholds.json` | `c9c53c9fb4c4f490893de221e275e47f2055125be467f6c542a20d9c43778e0e` |
| `artifacts/label_shift_prior_20261214_r3/priors.csv` | `f27f769d8d8bf572738dd58fe14f2d0188ef21214a5dd98bd3c22015584ac6c3` |
| `artifacts/label_shift_prior_20261214_r3/results.csv` | `639f9e4aeed79b80ef997761ce4be9a453cbc942998b498b2610a6d85e3a84c3` |
| `artifacts/label_shift_prior_20261214_r3/intervals.csv` | `1794fae9975393e8c82b8f0a307ef6495a1083f380397eb3698eb0d88c62d6fc` |
| `artifacts/label_shift_prior_20261214_r3/priors_realised.csv` | `2bef7ee69fa423a36a06ad8e3264ab977fd817e023f659f4a58c92ca66e71a13` |
| `artifacts/label_shift_prior_20261214_r3/report.json` | `293b6c0ce462dade83e5f323c36251439696108cbd7b2d1dbda767da061a0587` |

Run history. The completed run is `_r3`; the two earlier attempts failed on runner bugs that do not touch what the
protocol says, and each fix is its own `fix(research): ...` commit with a test.

- `_r1` failed in phase 1 at the first year, before any file was written and before any evaluation label was read: the
  weekly estimate merge in `helio24.label_shift.apply_estimates` refused the stored `forecast_time` (microsecond unit)
  against the update times (nanosecond unit). Its directory is empty. A diagnostic repeat to a throwaway directory failed
  at the same point and was deleted. Fix `f2a5cc2` aligns both keys to nanoseconds before the merge.
- `_r2` completed phase 1 (written and hashed) and failed in phase 2 in 2016, after the evaluation labels of 2014 to 2016
  had been read and before any measure was printed or written: the shared alarm episode evaluation
  (`scripts.audit_alarm_persistence.evaluate`) crashed for an arm with no alert window. Fix `a2372ec` counts such an arm
  (0 TP, 0 FP, no precision). The crash itself showed that one arm had no alert window in 2016; nothing else was seen.
- `_r3` completed. Its `phase1.json` is identical to the one of `_r2` (`62f1a96a0af5`), so the corrected probabilities
  were fixed before `_r2` read any label and did not change.

Code used. All three attempts started from `main` commit `8f8b88a`; `_r2` ran with fix `f2a5cc2` and `_r3` with fixes
`f2a5cc2` and `a2372ec`, both on the execution branch and not on `main`. Fix `a2372ec` changed the shared helper
`scripts/audit_alarm_persistence.py`, which other runners import. In review it was moved into the protocol's own runner:
fix `02380ce` restores the shared helper to `main` and counts a rule without alert windows in
`scripts/audit_label_shift_prior.py`; rules with alert windows still go through `scripts.audit_two_tier.point` unchanged.
A repeat of the runner at `02380ce` into a throwaway directory, deleted afterwards, wrote all 19 output files
byte-identical to `_r3` (same sha256 for each file, `report.json` included). That repeat read the same evaluation labels
again; it is a reproduction check of the committed code, not a new execution, and nothing in this report comes from it.

Before the run every input named by the protocol was checked against its sha256. The runner checked the per-year control
`predictions.parquet` and `thresholds.json` against the control's `artifact_hashes`, confirmed that the stored alert
fallback years equal the protocol list (2022), and checked that the fold of the relabelled table equals the stored
control fold and evaluation keys. No `models.joblib` was opened. Phase 1 read only `harp`, `forecast_time` and
`ensemble` of the stored predictions; thresholds, weekly estimates and corrected probabilities were written and hashed
(`phase1.json`) before any evaluation label was read, and still had the recorded hashes after the evaluation.

## Method

Population: exactly the stored control evaluation windows, one per HARP and hour, for 2014, 2015, 2016, 2017, 2022 and
2023. 2022 is an alert fallback year of the control; both candidates keep the control's stored threshold and so share its
fallback flag.

Correction. Base rate b: the positive window rate of the calibration windows of the control's fold (the labels the
stored probabilities were calibrated on, with every label at or after the evaluation year hidden). Every Monday 00:00
UTC of the evaluation year an update u takes the stored ensemble probabilities of that year's evaluation windows with
forecast time in [u - 90 days, u). The update is active when the earliest stored window of the year lies at or before
u - 30 days and the span holds at least one window. The estimated rate r (clipped to [1e-6, 1 - 1e-6]) rescales each
probability p of the following windows to p' = (r / b) p / ((r / b) p + ((1 - r) / (1 - b)) (1 - p)), and p' is compared
with the unchanged stored alert threshold. Windows before the first active update keep p.

Arms. `control`: stored probabilities and stored alert threshold. `em_prior`: r from the Saerens EM iteration starting at
b (tolerance 1e-10, at most 1000 iterations, the last iterate flagged when not converged). `mean_prior`: r is the plain
mean of the trailing probabilities, a matched reference that separates the EM step from the rescaling.

Acceptance. In a year a candidate helps when its alert precision is higher than the control's and its missed positive
runs are not more than the control's (no alert window means no precision, so no help). The paired HARP-cluster bootstrap
of the precision difference, candidate minus control, uses 1000 draws, seed 24 and the 2.5 and 97.5 percent quantiles; a
year without a usable interval counts as below 0. A candidate meets the gain rule when it helps in both 2022 and 2023 and
in no evaluated year its interval lies entirely below 0. Reading rule, applied in this order: `P1_em_prior_gain` if
`em_prior` meets the gain rule; otherwise `P2_mean_prior_gain` if `mean_prior` meets it; otherwise `P3_no_gain`.

Counts are overlapping hourly windows. A positive run is a contiguous group of positive windows of one HARP. None of them
is an independent event.

## Alert tier

Precision and recall intervals are HARP-cluster bootstrap intervals of each arm. 2022 is an alert fallback year.

| year | arm | threshold | fallback | TP | FP | FN | TN | alert windows | precision | precision interval | recall | recall interval | positive runs | missed positive runs | accuracy | always-negative accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 0.462728 | no | 688 | 320 | 1748 | 75595 | 1008 | 0.682540 | 0.4308 to 0.8477 | 0.282430 | 0.1030 to 0.4369 | 88 | 66 | 0.973606 | 0.968909 |
| 2014 | `em_prior` | 0.462728 | no | 1020 | 1445 | 1416 | 74470 | 2465 | 0.413793 | 0.2623 to 0.5629 | 0.418719 | 0.2634 to 0.5227 | 88 | 47 | 0.963485 | 0.968909 |
| 2014 | `mean_prior` | 0.462728 | no | 866 | 635 | 1570 | 75280 | 1501 | 0.576949 | 0.3688 to 0.7386 | 0.355501 | 0.1791 to 0.4919 | 88 | 58 | 0.971857 | 0.968909 |
| 2015 | `control` | 0.263114 | no | 545 | 457 | 916 | 68636 | 1002 | 0.543912 | 0.3286 to 0.7166 | 0.373032 | 0.1693 to 0.5283 | 57 | 27 | 0.980540 | 0.979292 |
| 2015 | `em_prior` | 0.263114 | no | 2 | 4 | 1459 | 69089 | 6 | 0.333333 | 0.0000 to 0.6667 | 0.001369 | 0.0000 to 0.0050 | 57 | 56 | 0.979264 | 0.979292 |
| 2015 | `mean_prior` | 0.263114 | no | 272 | 166 | 1189 | 68927 | 438 | 0.621005 | 0.2733 to 0.8306 | 0.186174 | 0.0521 to 0.3070 | 57 | 37 | 0.980795 | 0.979292 |
| 2016 | `control` | 0.256367 | no | 94 | 109 | 120 | 42819 | 203 | 0.463054 | 0.0000 to 0.6230 | 0.439252 | 0.0000 to 0.8506 | 8 | 3 | 0.994692 | 0.995040 |
| 2016 | `em_prior` | 0.256367 | no | 0 | 0 | 214 | 42928 | 0 | n/a | n/a to n/a | 0.000000 | 0.0000 to 0.0000 | 8 | 8 | 0.995040 | 0.995040 |
| 2016 | `mean_prior` | 0.256367 | no | 42 | 52 | 172 | 42876 | 94 | 0.446809 | 0.0000 to 0.4667 | 0.196262 | 0.0000 to 0.4828 | 8 | 6 | 0.994808 | 0.995040 |
| 2017 | `control` | 0.414550 | no | 177 | 27 | 88 | 19551 | 204 | 0.867647 | 0.0000 to 1.0000 | 0.667925 | 0.0000 to 0.8535 | 6 | 3 | 0.994205 | 0.986645 |
| 2017 | `em_prior` | 0.414550 | no | 177 | 593 | 88 | 18985 | 770 | 0.229870 | 0.0000 to 0.5853 | 0.667925 | 0.2308 to 0.9554 | 6 | 1 | 0.965681 | 0.986645 |
| 2017 | `mean_prior` | 0.414550 | no | 177 | 123 | 88 | 19455 | 300 | 0.590000 | 0.0000 to 0.8874 | 0.667925 | 0.0000 to 0.9490 | 6 | 3 | 0.989367 | 0.986645 |
| 2022 | `control` | 0.156951 | yes | 1056 | 1178 | 1134 | 62225 | 2234 | 0.472695 | 0.3482 to 0.6021 | 0.482192 | 0.3268 to 0.6058 | 72 | 32 | 0.964752 | 0.966612 |
| 2022 | `em_prior` | 0.156951 | yes | 1831 | 9562 | 359 | 53841 | 11393 | 0.160713 | 0.1105 to 0.2187 | 0.836073 | 0.7225 to 0.9193 | 72 | 12 | 0.848749 | 0.966612 |
| 2022 | `mean_prior` | 0.156951 | yes | 1422 | 2814 | 768 | 60589 | 4236 | 0.335694 | 0.2408 to 0.4425 | 0.649315 | 0.5151 to 0.7534 | 72 | 17 | 0.945391 | 0.966612 |
| 2023 | `control` | 0.268941 | no | 1587 | 2136 | 2504 | 90764 | 3723 | 0.426269 | 0.3483 to 0.5053 | 0.387925 | 0.2918 to 0.4663 | 159 | 68 | 0.952161 | 0.957821 |
| 2023 | `em_prior` | 0.268941 | no | 2506 | 5430 | 1585 | 87470 | 7936 | 0.315776 | 0.2619 to 0.3767 | 0.612564 | 0.5121 to 0.6978 | 159 | 43 | 0.927674 | 0.957821 |
| 2023 | `mean_prior` | 0.268941 | no | 1958 | 2783 | 2133 | 90117 | 4741 | 0.412993 | 0.3503 to 0.4807 | 0.478612 | 0.3777 to 0.5570 | 159 | 61 | 0.949315 | 0.957821 |

## Acceptance

`helps` and the interval flag decide the gain rule. Both candidates meet it in no year; the reading is `P3_no_gain`.

| year | candidate | precision difference lower | precision difference upper | draws used | helps | interval entirely below 0 | `em_prior` beats `mean_prior` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `em_prior` | -0.385838 | -0.111750 | 1000 | no | yes | no |
| 2014 | `mean_prior` | -0.164430 | -0.024418 | 1000 | no | yes | - |
| 2015 | `em_prior` | -0.675864 | 0.145059 | 978 | no | no | no |
| 2015 | `mean_prior` | -0.059570 | 0.162421 | 1000 | no | no | - |
| 2016 | `em_prior` | n/a | n/a | 0 | no | yes | no |
| 2016 | `mean_prior` | -0.595168 | 0.075992 | 986 | no | no | - |
| 2017 | `em_prior` | -0.758792 | 0.036149 | 982 | no | no | no |
| 2017 | `mean_prior` | -0.525440 | 0.000000 | 982 | no | no | - |
| 2022 | `em_prior` | -0.420776 | -0.215749 | 1000 | no | yes | no |
| 2022 | `mean_prior` | -0.217748 | -0.080322 | 1000 | no | yes | - |
| 2023 | `em_prior` | -0.179938 | -0.044998 | 1000 | no | yes | no |
| 2023 | `mean_prior` | -0.049049 | 0.017824 | 1000 | no | no | - |

## Corrections per year

The calibration windows are the control's calibration fold. The evaluation year has 52 Monday updates; an update is
inactive in the first weeks of the year (warm-up) and in weeks whose trailing span holds no window.

| year | calibration base rate | calibration windows | evaluation windows | corrected windows | updates | active updates | EM not converged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 0.018968 | 76710 | 78351 | 71651 | 52 | 48 | 0 |
| 2015 | 0.031091 | 78351 | 70554 | 63433 | 52 | 48 | 1 |
| 2016 | 0.020708 | 70554 | 43142 | 38338 | 52 | 48 | 1 |
| 2017 | 0.004960 | 43142 | 19843 | 17655 | 52 | 47 | 0 |
| 2022 | 0.012614 | 29887 | 65593 | 60776 | 52 | 47 | 0 |
| 2023 | 0.033388 | 65593 | 96991 | 91136 | 52 | 47 | 1 |

The three updates whose EM did not converge within 1000 iterations are 2015-10-26, 2016-04-25 and 2023-10-30; in each the
iterate was drifting toward the rate floor.

## Weekly estimates against realised rates (descriptive)

Computed after phase 2 only, over active updates. The realised rates use the evaluation labels of the trailing span and
of the following week; they play no part in any estimate or reading.

| year | active updates | `em_prior` rate median | `em_prior` rate min | `em_prior` rate max | `mean_prior` rate median | `mean_prior` rate min | `mean_prior` rate max | realised trailing rate median | realised following-week rate median | median absolute error `em_prior` | median absolute error `mean_prior` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 48 | 0.0381 | 0.0029 | 0.1225 | 0.0234 | 0.0157 | 0.0466 | 0.0296 | 0.0201 | 0.0269 | 0.0187 |
| 2015 | 48 | 0.0000 | 0.0000 | 0.0226 | 0.0205 | 0.0147 | 0.0293 | 0.0207 | 0.0045 | 0.0096 | 0.0207 |
| 2016 | 48 | 0.0000 | 0.0000 | 0.0011 | 0.0104 | 0.0048 | 0.0144 | 0.0066 | 0.0000 | 0.0000 | 0.0105 |
| 2017 | 47 | 0.0479 | 0.0000 | 0.1727 | 0.0142 | 0.0012 | 0.0463 | 0.0111 | 0.0000 | 0.0481 | 0.0146 |
| 2022 | 47 | 0.1043 | 0.0000 | 0.1810 | 0.0237 | 0.0108 | 0.0333 | 0.0327 | 0.0284 | 0.0706 | 0.0245 |
| 2023 | 47 | 0.0652 | 0.0000 | 0.2523 | 0.0392 | 0.0250 | 0.0772 | 0.0461 | 0.0292 | 0.0328 | 0.0253 |

The EM estimate is far more volatile than the plain mean: it sits at the floor in quiet stretches (median 0.0000 in 2015
and 2016) and rises to 0.1810 in 2022 and 0.2523 in 2023, several times the realised rates. Its median absolute error
against the realised following-week rate is larger than that of the plain mean in 2014, 2017, 2022 and 2023. This is
consistent with the stored ensemble not being calibrated at the base rate in the evaluation years, so the label shift
assumption the EM step relies on does not hold well here.

## Frozen-label results

Kept visible for comparison, copied from [hard-negative training](hard-negative-years-20261029.md) and not recomputed:
teacher-mined hard negatives with weight 3 on frozen labels, thresholds at prior-year recall 0.95, XGBoost retrained only.
It is a different basis and a different tier; the values are never pooled with the tables above and are not comparable
with them.

| year | arm | windows | positives | precision | recall | FP | FN | threshold |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `baseline_unweighted` | 75228 | 2310 | 0.135905 | 0.945455 | 13886 | 126 | 0.011475 |
| 2014 | `hard_negative_weighted` | 75228 | 2310 | 0.140464 | 0.940260 | 13291 | 138 | 0.011643 |
| 2014 | `uniform_negative_matched_weight` | 75228 | 2310 | 0.132063 | 0.948052 | 14393 | 120 | 0.010818 |
| 2015 | `baseline_unweighted` | 69138 | 1355 | 0.105164 | 0.993358 | 11453 | 9 | 0.018839 |
| 2015 | `hard_negative_weighted` | 69138 | 1355 | 0.106261 | 0.997048 | 11363 | 4 | 0.019888 |
| 2015 | `uniform_negative_matched_weight` | 69138 | 1355 | 0.104511 | 0.993358 | 11533 | 9 | 0.018748 |
| 2016 | `baseline_unweighted` | 42987 | 181 | 0.071400 | 0.972376 | 2289 | 5 | 0.030831 |
| 2016 | `hard_negative_weighted` | 42987 | 181 | 0.076453 | 0.966851 | 2114 | 6 | 0.035959 |
| 2016 | `uniform_negative_matched_weight` | 42987 | 181 | 0.070683 | 0.972376 | 2314 | 5 | 0.030137 |
| 2017 | `baseline_unweighted` | 19529 | 253 | 0.155512 | 0.936759 | 1287 | 16 | 0.012000 |
| 2017 | `hard_negative_weighted` | 19529 | 253 | 0.149527 | 0.936759 | 1348 | 16 | 0.012829 |
| 2017 | `uniform_negative_matched_weight` | 19529 | 253 | 0.156229 | 0.936759 | 1280 | 16 | 0.012192 |
| 2022 | `baseline_unweighted` | 50756 | 421 | 0.039573 | 0.985748 | 10072 | 6 | 0.008994 |
| 2022 | `hard_negative_weighted` | 50756 | 421 | 0.039281 | 0.985748 | 10150 | 6 | 0.009074 |
| 2022 | `uniform_negative_matched_weight` | 50756 | 421 | 0.038778 | 0.985748 | 10287 | 6 | 0.008743 |
| 2023 | `baseline_unweighted` | 60366 | 781 | 0.103397 | 0.884763 | 5992 | 90 | 0.018203 |
| 2023 | `hard_negative_weighted` | 60366 | 781 | 0.097381 | 0.895006 | 6479 | 82 | 0.016408 |
| 2023 | `uniform_negative_matched_weight` | 60366 | 781 | 0.101536 | 0.888604 | 6141 | 87 | 0.017537 |

## Limits

Already inspected years: adaptive development evidence, not an independent test. The correction assumes label shift:
the class-conditional score distributions stay as in the calibration year. The 2023 model change and the GOES-16 XRS
scale change (issues #42 and #50) may violate this, and the volatility of the EM estimate suggests it is violated; this
null result is about this frozen correction, span, warm-up and schedule, and says nothing that permits tuning any of
them. The stored probabilities are an ensemble of two separately calibrated models, so they are only approximately
calibrated at the base rate, which biases both estimates. The unlabelled score set is the stored control population,
which excludes windows by label status (`excluded_unassigned_major_event`, `excluded_ambiguous_harp`), so it is
label-conditioned even though no label is read. The trailing span uses only evaluation-year scores, so the first weeks of
each year are uncorrected by construction. Windows of one HARP repeat hourly and overlap in 23 of 24 hours, so the
trailing span is dominated by a few active regions; counts are windows and positive runs, never independent events, and
intervals are HARP-clustered and conditional on the stored thresholds. 2016 and 2017 have few positive runs (8 and 6) and
wide intervals. The run completed on the third attempt after two runner fixes that do not change inputs, candidates,
measures or reading; `_r2` had read the evaluation labels of 2014 to 2016 before it crashed, without any measure being
seen. The relabelled labels are an association by NOAA SGAS and JSOC `NOAA_ARS`, not ground truth.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_label_shift_prior --config config/label-shift-prior-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/label-shift-prior-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `3b0a75c654bb3d4a1c12078fab6f0cab2a082e35cd114448f2bfff4efba89adb`; `phase1.json` sha256
`62f1a96a0af502afc72f13f7b5947fa4258b3e81a14f3da081e7e20999703fcc`; `report.json` sha256
`293b6c0ce462dade83e5f323c36251439696108cbd7b2d1dbda767da061a0587`. Use a new output directory; the runner refuses to
overwrite an existing one.
