# Late positive training weights at the alert tier on the adopted pipeline (2026-12-07)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test.

Reading `L3_no_gain`, outcome label `result:no-gain`, by the rule frozen in
[`config/late-positive-weighting-v1.json`](../config/late-positive-weighting-v1.json) before any result. The protocol
carries an `acceptance_rule` (`decision.late_positive_w3_goal_met_and_beats_uniform >= 1`); Hale `interpret_result` on
`artifacts/late_positive_weighting_20261207_r1` returns `reject` with observed value 0. That decision is the outcome, and
the frozen reading agrees with it: no candidate meets the goal against the control, so `L2_reweighting_only` does not
apply either. Giving weight 3 to the late positive windows of each training positive run (12 or more hours from the
start of the run) does not raise alert precision by the frozen rule, and neither does the equal total reweighting of
all training positives.

- `late_positive_w3` meets the per-year primary acceptance in 2016 only (of six years); `uniform_positive_matched` meets
  it in 2014 and 2015. Neither meets `all_year_primary` or `cycle25_primary` (2022 and 2023).
- `late_positive_w3` beats `uniform_positive_matched` in 2016 and 2017 only. In 2022 its alert precision is higher
  (0.4685 against 0.4552, paired interval [0.0014, 0.0264]) but it misses one more positive run (30 against 29 of 72);
  in 2014, 2015 and 2023 its precision is not higher.
- Alert precision of `late_positive_w3` against the control: higher in 2015 and 2016, lower in 2014, 2017, 2022 and 2023.
  In 2014 it alarms more (window recall 0.3342 against 0.2824, 62 against 66 of 88 positive runs missed) at lower
  precision (0.6435 against 0.6825). In 2015 precision is higher (0.5604 against 0.5439) but it misses one more positive
  run (28 against 27 of 57).
- Cycle 25. In the 2022 fallback year alert precision is 0.4685 for `late_positive_w3` and 0.4552 for
  `uniform_positive_matched` against 0.4727 for the control; `late_positive_w3` misses fewer positive runs (30 against 32
  of 72) with 53 more false-positive windows (1231 against 1178). The paired bootstrap interval of the precision
  difference against the control is [-0.0207, 0.0087] for `late_positive_w3` and [-0.0321, -0.0075] for
  `uniform_positive_matched`. In 2023 precision is 0.4214 and 0.4258 against 0.4263, with 68 of 159 positive runs missed
  by all three; `late_positive_w3` delivers window recall 0.4173 against 0.3879.
- Candidate thresholds move with the weighted scores. The alert thresholds of `late_positive_w3` are below those of the
  control in every year except 2015, and its window recall is higher than that of the control in the same five years;
  except in 2016 the higher recall comes with lower alert precision. In 2017
  both candidates select much lower alert thresholds than the control (0.2955 and 0.2644 against 0.4145): alert
  precision falls from 0.8676 to 0.7263 and 0.6546 while one more of the 6 positive runs is alarmed. No candidate alert
  threshold is a fallback outside 2022, which is an alert fallback year for the control and for both candidates.
- Secondary, reported and not judged: alert precision is at least 0.50 in 2014, 2015 and 2017 for the control and for
  both candidates. 2016, 2022 and 2023 stay below 0.50 for every candidate.
- Descriptive: the within-flaring-HARP AP of `late_positive_w3` is 0.4989 in 2022 and 0.4112 in 2023, against 0.4968 and
  0.4057 for the control and 0.4940 and 0.4059 for `uniform_positive_matched`. The oracle-matched precision at the
  control's alert recall is higher for `late_positive_w3` than for the control in five of six years (all but 2017), by
  at most 0.0463 (2014); it uses evaluation labels, is never deployable and is not part of the reading. The share of
  lingering alert false positives is 0.3298 in 2022 and 0.3485 in 2023 for `late_positive_w3`, against 0.3132 and 0.3305
  for the control.

Consequence: on this evidence a training weight of 3 on the late positives of each run is not a route to higher alert
precision at the prior-year thresholds of the adopted pipeline. No model is promoted and no alert, threshold, operating
point or dashboard setting is changed. The run used 24 constituent fits, the budget of the protocol, and downloaded
nothing. The reserved 2024 to 2025 test was not accessed.

## Why this was tried

Idea issue #22. Inside a positive run the earliest positive windows are up to 24 hours before the flare and look much
like the neighbouring negative hours, while the late ones are closest to it; the pooled loss treats them alike.
[Near-miss training weights](near-miss-weighting-20261126.md) (reading `N3_no_gain`) found that up-weighting the
negatives near flares did not change the within-flaring-HARP AP, and [alert cooldown](alert-cooldown-20261125.md)
(reading `C3_no_gain`) found lingering to be the largest alert false-positive class in 2015, 2016, 2017, 2022 and 2023.
The [relabelled cycle-25 diagnostic](cycle25-diagnostic-relabelled-20261112.md) found that the alert tier finds the region
and ranks the hours inside it poorly. No earlier protocol weighted positives by their place in the positive run.

## What was run

One execution of the protocol exactly as merged in #29, from `main` commit `a6e1c64`: 2 candidates, 6 years, 2
constituents, 24 constituent fits, no hyperparameter search, 0 downloads. The control is the stored pipeline and was
not refitted. Wall time 250 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_late_positive_weighting --config config/late-positive-weighting-v1.json --output artifacts/late_positive_weighting_20261207_r1
```

| item | sha256 |
| --- | --- |
| `config/late-positive-weighting-v1.json` | `ba9c47447a154760d6808d05465b770f9dc8bebf87159fbd0c5571ddff6b17eb` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` (pipeline protocol) | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` (base recipes) | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `artifacts/late_positive_weighting_20261207_r1/phase1.json` | `0388fc85e07400adcee8b201a1377e70830f73d0936f942bae56601c80cf3d28` |
| `artifacts/late_positive_weighting_20261207_r1/thresholds.json` | `25bf6b3a1c6a73915270c91f9bdef7dab740e22d3abbf1ab2c8d821be41ab79a` |
| `artifacts/late_positive_weighting_20261207_r1/weights.csv` | `18352b315a9534e4333920afe15efea9520982690e27ad18a39723ee406734e7` |
| `artifacts/late_positive_weighting_20261207_r1/results.csv` | `12f52dd4cf34665cffdb4a1c1f59899a771543d9118fa7745dd09552d3be66f1` |
| `artifacts/late_positive_weighting_20261207_r1/intervals.csv` | `03eadc5df1e4c0c093d7a1b735bc3444742fb11777860a7285878ec21174839b` |
| `artifacts/late_positive_weighting_20261207_r1/report.json` | `76fddf5ec34d9b4bc23df636ebc621f12af5cf664e82c4f95b3e07469e64f75b` |

Before the run every input named by the protocol was checked against its sha256: the table report, the control report,
both pipeline protocols, and the per-year `predictions.parquet` and `thresholds.json` of the control against
`artifact_hashes` of its report. `models.joblib` was never opened. The runner recomputed the training population, the
training positive runs and the late positives of every fold and found them equal to the protocol. Thresholds, weights
and candidate probabilities were written and hashed (`phase1.json`) before any evaluation label was read, and still had
the recorded hashes after the evaluation. The target stored beside the control probabilities equals the table label for
every evaluation window.

## Method

Population: the evaluation windows of the adopted pipeline, one per HARP and hour, for 2014, 2015, 2016, 2017, 2022 and
2023. 2018 to 2021 are skipped by the adopted pipeline and stay out. 2022 is an alert fallback year of the control: its
stored alert threshold comes from the fallback rule of `config/walk-forward-v2.json`. The fallback flag of each
candidate's own alert threshold is given in every table.

Candidates. `control`: the stored ensemble probabilities and the stored per-year watch and alert thresholds of
`artifacts/walk_forward_v2_20261112_r1`, not refitted. `late_positive_w3`: a refit of the unchanged `walk-forward-v1`
recipes on the 96 SHARP summaries in which every training positive at 12 or more hours from the start of its positive
run gets sample weight 3 and every other training row weight 1. `uniform_positive_matched`: the same refit in which
every training positive gets weight `1 + 2 * late_positives / train_positives` of its fold and negatives weight 1, so
the total positive weight equals that of `late_positive_w3` and only the placement of the extra weight differs. This is
the weight control.

A positive run is a maximal group of positive training windows of one HARP with consecutive forecast times one hour
apart; the position of a positive window is the number of hours since the first window of its run. Run membership and
position use rows and labels of the training role only, after `helio24.walk_forward.annual_fold` purged boundary
windows; a negative window, a missing hour or the edge of the training role ends a run. Run position is never a model
input. The weight is passed to the final estimator of each constituent (logistic regression and XGBoost); imputer,
scaler, sigmoid calibration on the prior year, threshold selection and every measure are unweighted. The ensemble is
0.45 logistic and 0.55 XGBoost. Per candidate and year the watch threshold (prior-year window recall 0.90) and the alert
threshold (prior-year precision 0.50, recall floor 0.10, fallback flag) are selected on calibration-year probabilities,
so each candidate is judged at its own prior-year thresholds.

Acceptance, identical to [`config/activity-history-v2.json`](../config/activity-history-v2.json): a candidate meets the
per-year primary acceptance when its alert precision is higher than the control, its missed positive runs are not above
the control and its window recall drops by at most 0.02. `all_year_primary`: this holds in all six years.
`cycle25_primary`: it holds in both 2022 and 2023. A candidate meets the goal against the control when
`all_year_primary` holds, or when `cycle25_primary` holds and the lower bound of the paired HARP-cluster bootstrap
interval of the precision difference (1000 draws, seed 24, 2.5 and 97.5 percent quantiles) is above 0 in both 2022 and
2023. In a year `late_positive_w3` beats `uniform_positive_matched` when the per-year primary acceptance holds with
`uniform_positive_matched` in the place of the control.

Reading rule, applied in this order: `L1_late_positive_helps` if `late_positive_w3` meets the goal against the control
by a path and beats `uniform_positive_matched` in every year of that path; otherwise `L2_reweighting_only` if
`late_positive_w3` or `uniform_positive_matched` meets the goal against the control; otherwise `L3_no_gain`.

Counts are overlapping hourly windows. A positive run is a contiguous group of positive windows of one HARP. Neither is
an independent event.

## Training weights

Label counts of the training role only. The late share is `late_positives / train_positives`. Negatives, calibration and
evaluation rows always have weight 1.0.

| year | training rows | training positives | training negatives | training positive runs | late positives | late share of positives | flaring training HARPs | late positive weight | uniform positive weight | total positive weight `late_positive_w3` | total positive weight `uniform_positive_matched` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 150935 | 3161 | 147774 | 103 | 1991 | 0.6299 | 60 | 3.0 | 2.259728 | 7143.0 | 7143.0 |
| 2015 | 228635 | 4616 | 224019 | 156 | 2834 | 0.6140 | 93 | 3.0 | 2.227903 | 10284.0 | 10284.0 |
| 2016 | 307980 | 7129 | 300851 | 245 | 4338 | 0.6085 | 138 | 3.0 | 2.217001 | 15805.0 | 15805.0 |
| 2017 | 379962 | 8638 | 371324 | 304 | 5195 | 0.6014 | 167 | 3.0 | 2.202825 | 19028.0 | 19028.0 |
| 2022 | 466206 | 9141 | 457065 | 319 | 5527 | 0.6046 | 174 | 3.0 | 2.209277 | 20195.0 | 20195.0 |
| 2023 | 496391 | 9518 | 486873 | 335 | 5720 | 0.6010 | 186 | 3.0 | 2.201933 | 20958.0 | 20958.0 |

## Alert tier

Precision is given with the delivered window recall and the missed positive runs. Intervals are HARP-cluster bootstrap
intervals of each candidate. `fallback` marks an alert threshold selected by the fallback rule.

| year | candidate | fallback | alert threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.4627 | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 22 | 66/88 |
| 2014 | `late_positive_w3` | no | 0.3929 | 814 | 451 | 1622 | 75464 | 0.3342 | [0.1433, 0.4927] | 0.6435 | [0.4185, 0.8043] | 0.9735 | 0.9689 | 1265 | 26 | 62/88 |
| 2014 | `uniform_positive_matched` | no | 0.4587 | 713 | 306 | 1723 | 75609 | 0.2927 | [0.1065, 0.4556] | 0.6997 | [0.4581, 0.8518] | 0.9741 | 0.9689 | 1019 | 23 | 65/88 |
| 2015 | `control` | no | 0.2631 | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 30 | 27/57 |
| 2015 | `late_positive_w3` | no | 0.2634 | 538 | 422 | 923 | 68671 | 0.3682 | [0.1635, 0.5284] | 0.5604 | [0.3329, 0.7273] | 0.9809 | 0.9793 | 960 | 29 | 28/57 |
| 2015 | `uniform_positive_matched` | no | 0.2596 | 570 | 447 | 891 | 68646 | 0.3901 | [0.1853, 0.5451] | 0.5605 | [0.3501, 0.7272] | 0.9810 | 0.9793 | 1017 | 31 | 26/57 |
| 2016 | `control` | no | 0.2564 | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 5 | 3/8 |
| 2016 | `late_positive_w3` | no | 0.2516 | 99 | 109 | 115 | 42819 | 0.4626 | [0.0000, 0.8276] | 0.4760 | [0.0000, 0.6585] | 0.9948 | 0.9950 | 208 | 6 | 2/8 |
| 2016 | `uniform_positive_matched` | no | 0.2600 | 91 | 107 | 123 | 42821 | 0.4252 | [0.0000, 0.8736] | 0.4596 | [0.0000, 0.5876] | 0.9947 | 0.9950 | 198 | 5 | 3/8 |
| 2017 | `control` | no | 0.4145 | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 3 | 3/6 |
| 2017 | `late_positive_w3` | no | 0.2955 | 199 | 75 | 66 | 19503 | 0.7509 | [0.1628, 0.9363] | 0.7263 | [0.0000, 0.9384] | 0.9929 | 0.9866 | 274 | 4 | 2/6 |
| 2017 | `uniform_positive_matched` | no | 0.2644 | 199 | 105 | 66 | 19473 | 0.7509 | [0.1395, 0.9427] | 0.6546 | [0.0000, 0.9024] | 0.9914 | 0.9866 | 304 | 4 | 2/6 |
| 2022 | `control` | yes | 0.1570 | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 40 | 32/72 |
| 2022 | `late_positive_w3` | yes | 0.1500 | 1085 | 1231 | 1105 | 62172 | 0.4954 | [0.3370, 0.6178] | 0.4685 | [0.3454, 0.5960] | 0.9644 | 0.9666 | 2316 | 42 | 30/72 |
| 2022 | `uniform_positive_matched` | yes | 0.1494 | 1103 | 1320 | 1087 | 62083 | 0.5037 | [0.3464, 0.6263] | 0.4552 | [0.3340, 0.5784] | 0.9633 | 0.9666 | 2423 | 43 | 29/72 |
| 2023 | `control` | no | 0.2689 | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 91 | 68/159 |
| 2023 | `late_positive_w3` | no | 0.2617 | 1707 | 2344 | 2384 | 90556 | 0.4173 | [0.3160, 0.4933] | 0.4214 | [0.3475, 0.5014] | 0.9513 | 0.9578 | 4051 | 91 | 68/159 |
| 2023 | `uniform_positive_matched` | no | 0.2710 | 1599 | 2156 | 2492 | 90744 | 0.3909 | [0.2921, 0.4694] | 0.4258 | [0.3470, 0.5078] | 0.9521 | 0.9578 | 3755 | 91 | 68/159 |

## Acceptance

`precision difference` is candidate minus control. `recall drop` is control recall minus candidate recall; a negative
value is a gain. The interval is the paired HARP-cluster bootstrap interval of the precision difference. In 2017 982 of
the 1000 draws could be used against the control (a draw without any alert window of the control or of the candidate is
skipped).

| year | candidate | control fallback | candidate fallback | control precision | candidate precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs control | missed runs candidate | precision higher | missed runs not above | recall drop at most 0.02 | per-year primary met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `late_positive_w3` | no | no | 0.6825 | 0.6435 | -0.0391 | [-0.0739, 0.0070] | 1000 | -0.0517 | 66 | 62 | no | yes | yes | no |
| 2014 | `uniform_positive_matched` | no | no | 0.6825 | 0.6997 | 0.0172 | [0.0030, 0.0352] | 1000 | -0.0103 | 66 | 65 | yes | yes | yes | yes |
| 2015 | `late_positive_w3` | no | no | 0.5439 | 0.5604 | 0.0165 | [-0.0100, 0.0343] | 1000 | 0.0048 | 27 | 28 | yes | no | yes | no |
| 2015 | `uniform_positive_matched` | no | no | 0.5439 | 0.5605 | 0.0166 | [-0.0053, 0.0407] | 1000 | -0.0171 | 27 | 26 | yes | yes | yes | yes |
| 2016 | `late_positive_w3` | no | no | 0.4631 | 0.4760 | 0.0129 | [-0.0084, 0.0839] | 1000 | -0.0234 | 3 | 2 | yes | yes | yes | yes |
| 2016 | `uniform_positive_matched` | no | no | 0.4631 | 0.4596 | -0.0035 | [-0.0798, 0.0179] | 1000 | 0.0140 | 3 | 3 | no | yes | yes | no |
| 2017 | `late_positive_w3` | no | no | 0.8676 | 0.7263 | -0.1414 | [-0.2757, 0.1505] | 982 | -0.0830 | 3 | 2 | no | yes | yes | no |
| 2017 | `uniform_positive_matched` | no | no | 0.8676 | 0.6546 | -0.2130 | [-0.3819, 0.1048] | 982 | -0.0830 | 3 | 2 | no | yes | yes | no |
| 2022 | `late_positive_w3` | yes | yes | 0.4727 | 0.4685 | -0.0042 | [-0.0207, 0.0087] | 1000 | -0.0132 | 32 | 30 | no | yes | yes | no |
| 2022 | `uniform_positive_matched` | yes | yes | 0.4727 | 0.4552 | -0.0175 | [-0.0321, -0.0075] | 1000 | -0.0215 | 32 | 29 | no | yes | yes | no |
| 2023 | `late_positive_w3` | no | no | 0.4263 | 0.4214 | -0.0049 | [-0.0187, 0.0083] | 1000 | -0.0293 | 68 | 68 | no | yes | yes | no |
| 2023 | `uniform_positive_matched` | no | no | 0.4263 | 0.4258 | -0.0004 | [-0.0118, 0.0108] | 1000 | -0.0029 | 68 | 68 | no | yes | yes | no |

`late_positive_w3` against `uniform_positive_matched`, the same three conditions with `uniform_positive_matched` in the
place of the control. The interval is descriptive.

| year | `uniform_positive_matched` fallback | `late_positive_w3` fallback | `uniform_positive_matched` precision | `late_positive_w3` precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs `uniform_positive_matched` | missed runs `late_positive_w3` | precision higher | missed runs not above | recall drop at most 0.02 | beats `uniform_positive_matched` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | no | 0.6997 | 0.6435 | -0.0562 | [-0.0917, -0.0128] | 1000 | -0.0415 | 65 | 62 | no | yes | yes | no |
| 2015 | no | no | 0.5605 | 0.5604 | -0.0001 | [-0.0326, 0.0191] | 1000 | 0.0219 | 26 | 28 | no | no | no | no |
| 2016 | no | no | 0.4596 | 0.4760 | 0.0164 | [-0.0237, 0.1500] | 1000 | -0.0374 | 3 | 2 | yes | yes | yes | yes |
| 2017 | no | no | 0.6546 | 0.7263 | 0.0717 | [0.0000, 0.1105] | 1000 | 0.0000 | 2 | 2 | yes | yes | yes | yes |
| 2022 | yes | yes | 0.4552 | 0.4685 | 0.0133 | [0.0014, 0.0264] | 1000 | 0.0082 | 29 | 30 | yes | no | yes | no |
| 2023 | no | no | 0.4258 | 0.4214 | -0.0045 | [-0.0190, 0.0104] | 1000 | -0.0264 | 68 | 68 | no | yes | yes | no |

| candidate | years meeting per-year primary | all_year_primary | cycle25_primary | bootstrap lower bound above 0 in 2022 and 2023 | goal met against control | years beating `uniform_positive_matched` | alert fallback years | years with alert precision at least 0.50 (secondary) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  |  | 2022 | 2014, 2015, 2017 |
| `late_positive_w3` | 2016 | no | no | no | no | 2016, 2017 | 2022 | 2014, 2015, 2017 |
| `uniform_positive_matched` | 2014, 2015 | no | no | no | no |  | 2022 | 2014, 2015, 2017 |

## Ranking and origin of alert false positives (descriptive)

Reported, not judged. Average precision, region AP and within-flaring-HARP AP do not depend on a threshold. The
false-positive shares are taken at each candidate's own alert threshold. `precision at control recall` is the
candidate's precision at the evaluation-year threshold that delivers the control's alert recall: an oracle-matched
description that uses evaluation labels and is never deployable.

| year | candidate | fallback | average precision | region AP | within-flaring-HARP AP | alert FP windows | alert FP share from never-flaring HARPs | alert FP share within 72 h of a positive window | control alert recall | precision at control recall (oracle) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.5015 | 0.7600 | 0.5528 | 320 | 0.1437 | 0.7063 | 0.2824 | 0.6825 |
| 2014 | `late_positive_w3` | no | 0.5078 | 0.7680 | 0.5601 | 451 | 0.1175 | 0.7428 | 0.2824 | 0.7288 |
| 2014 | `uniform_positive_matched` | no | 0.5094 | 0.7674 | 0.5607 | 306 | 0.1536 | 0.7157 | 0.2824 | 0.7130 |
| 2015 | `control` | no | 0.4823 | 0.8264 | 0.5331 | 457 | 0.0853 | 0.8249 | 0.3730 | 0.5439 |
| 2015 | `late_positive_w3` | no | 0.4947 | 0.8304 | 0.5432 | 422 | 0.0853 | 0.8152 | 0.3730 | 0.5578 |
| 2015 | `uniform_positive_matched` | no | 0.4822 | 0.8223 | 0.5317 | 447 | 0.0671 | 0.8277 | 0.3730 | 0.5659 |
| 2016 | `control` | no | 0.4060 | 0.6333 | 0.4853 | 109 | 0.2569 | 0.5688 | 0.4393 | 0.4631 |
| 2016 | `late_positive_w3` | no | 0.4144 | 0.6875 | 0.4944 | 109 | 0.2477 | 0.5688 | 0.4393 | 0.4747 |
| 2016 | `uniform_positive_matched` | no | 0.4129 | 0.5375 | 0.4947 | 107 | 0.2523 | 0.5701 | 0.4393 | 0.4631 |
| 2017 | `control` | no | 0.7975 | 1.0000 | 0.8727 | 27 | 0.1111 | 0.8889 | 0.6679 | 0.8676 |
| 2017 | `late_positive_w3` | no | 0.7990 | 1.0000 | 0.8695 | 75 | 0.4667 | 0.5067 | 0.6679 | 0.8634 |
| 2017 | `uniform_positive_matched` | no | 0.7902 | 1.0000 | 0.8684 | 105 | 0.5810 | 0.4095 | 0.6679 | 0.8429 |
| 2022 | `control` | yes | 0.4622 | 0.8315 | 0.4968 | 1178 | 0.0823 | 0.7139 | 0.4822 | 0.4727 |
| 2022 | `late_positive_w3` | yes | 0.4649 | 0.8341 | 0.4989 | 1231 | 0.0934 | 0.6954 | 0.4822 | 0.4802 |
| 2022 | `uniform_positive_matched` | yes | 0.4602 | 0.8391 | 0.4940 | 1320 | 0.0932 | 0.6955 | 0.4822 | 0.4767 |
| 2023 | `control` | no | 0.3626 | 0.8655 | 0.4057 | 2136 | 0.1320 | 0.7561 | 0.3879 | 0.4263 |
| 2023 | `late_positive_w3` | no | 0.3673 | 0.8677 | 0.4112 | 2344 | 0.1374 | 0.7462 | 0.3879 | 0.4406 |
| 2023 | `uniform_positive_matched` | no | 0.3621 | 0.8678 | 0.4059 | 2156 | 0.1317 | 0.7505 | 0.3879 | 0.4267 |

Alert false-positive direction shares (72 hours, `scripts.audit_alert_cooldown.direction_classes`) and the alert delay
from the start of an alarmed positive run to its first alert window, at each candidate's own alert threshold. Shares are
fractions of the alert false-positive windows of the row.

| year | candidate | fallback | `early` | `lingering` | `between` | `flaring_harp_other` | `never_flaring_harp` | median alert delay (hours) | maximum alert delay (hours) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.1969 | 0.1875 | 0.3219 | 0.1500 | 0.1437 | 1.5 | 28.0 |
| 2014 | `late_positive_w3` | no | 0.1663 | 0.2173 | 0.3592 | 0.1397 | 0.1175 | 0.0 | 28.0 |
| 2014 | `uniform_positive_matched` | no | 0.1961 | 0.1699 | 0.3497 | 0.1307 | 0.1536 | 0.0 | 28.0 |
| 2015 | `control` | no | 0.1860 | 0.3873 | 0.2516 | 0.0897 | 0.0853 | 0.0 | 30.0 |
| 2015 | `late_positive_w3` | no | 0.1706 | 0.3768 | 0.2678 | 0.0995 | 0.0853 | 0.0 | 30.0 |
| 2015 | `uniform_positive_matched` | no | 0.1924 | 0.3960 | 0.2394 | 0.1051 | 0.0671 | 0.0 | 19.0 |
| 2016 | `control` | no | 0.0000 | 0.4862 | 0.0826 | 0.1743 | 0.2569 | 1.0 | 14.0 |
| 2016 | `late_positive_w3` | no | 0.0000 | 0.4862 | 0.0826 | 0.1835 | 0.2477 | 2.5 | 26.0 |
| 2016 | `uniform_positive_matched` | no | 0.0000 | 0.4860 | 0.0841 | 0.1776 | 0.2523 | 3.0 | 14.0 |
| 2017 | `control` | no | 0.0000 | 0.8889 | 0.0000 | 0.0000 | 0.1111 | 2.0 | 21.0 |
| 2017 | `late_positive_w3` | no | 0.0133 | 0.4933 | 0.0000 | 0.0267 | 0.4667 | 2.0 | 20.0 |
| 2017 | `uniform_positive_matched` | no | 0.0476 | 0.3619 | 0.0000 | 0.0095 | 0.5810 | 2.0 | 20.0 |
| 2022 | `control` | yes | 0.1528 | 0.3132 | 0.2479 | 0.2037 | 0.0823 | 0.0 | 35.0 |
| 2022 | `late_positive_w3` | yes | 0.1373 | 0.3298 | 0.2283 | 0.2112 | 0.0934 | 0.0 | 30.0 |
| 2022 | `uniform_positive_matched` | yes | 0.1492 | 0.3144 | 0.2318 | 0.2114 | 0.0932 | 0.0 | 30.0 |
| 2023 | `control` | no | 0.2289 | 0.3305 | 0.1966 | 0.1119 | 0.1320 | 0.0 | 44.0 |
| 2023 | `late_positive_w3` | no | 0.2048 | 0.3485 | 0.1928 | 0.1165 | 0.1374 | 0.0 | 43.0 |
| 2023 | `uniform_positive_matched` | no | 0.2129 | 0.3451 | 0.1925 | 0.1178 | 0.1317 | 1.0 | 32.0 |

## Watch tier

Each candidate at its own prior-year watch threshold (window recall 0.90 on the prior year). No watch threshold is a
fallback.

| year | candidate | fallback | watch threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.0311 | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 82 | 6/88 |
| 2014 | `late_positive_w3` | no | 0.0281 | 2178 | 9718 | 258 | 66197 | 0.8941 | [0.8270, 0.9429] | 0.1831 | [0.1265, 0.2480] | 0.8727 | 0.9689 | 11896 | 83 | 5/88 |
| 2014 | `uniform_positive_matched` | no | 0.0302 | 2164 | 9290 | 272 | 66625 | 0.8883 | [0.8133, 0.9399] | 0.1889 | [0.1293, 0.2550] | 0.8780 | 0.9689 | 11454 | 82 | 6/88 |
| 2015 | `control` | no | 0.0364 | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 56 | 1/57 |
| 2015 | `late_positive_w3` | no | 0.0300 | 1401 | 9676 | 60 | 59417 | 0.9589 | [0.8967, 0.9971] | 0.1265 | [0.0767, 0.1797] | 0.8620 | 0.9793 | 11077 | 56 | 1/57 |
| 2015 | `uniform_positive_matched` | no | 0.0368 | 1390 | 7744 | 71 | 61349 | 0.9514 | [0.8828, 0.9962] | 0.1522 | [0.0941, 0.2107] | 0.8892 | 0.9793 | 9134 | 56 | 1/57 |
| 2016 | `control` | no | 0.0471 | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 8 | 0/8 |
| 2016 | `late_positive_w3` | no | 0.0462 | 200 | 1755 | 14 | 41173 | 0.9346 | [0.4545, 1.0000] | 0.1023 | [0.0000, 0.1880] | 0.9590 | 0.9950 | 1955 | 8 | 0/8 |
| 2016 | `uniform_positive_matched` | no | 0.0470 | 201 | 1744 | 13 | 41184 | 0.9393 | [0.4545, 1.0000] | 0.1033 | [0.0000, 0.1880] | 0.9593 | 0.9950 | 1945 | 8 | 0/8 |
| 2017 | `control` | no | 0.0270 | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 5 | 1/6 |
| 2017 | `late_positive_w3` | no | 0.0236 | 243 | 1065 | 22 | 18513 | 0.9170 | [0.7692, 1.0000] | 0.1858 | [0.0000, 0.4573] | 0.9452 | 0.9866 | 1308 | 5 | 1/6 |
| 2017 | `uniform_positive_matched` | no | 0.0251 | 242 | 1070 | 23 | 18508 | 0.9132 | [0.7692, 1.0000] | 0.1845 | [0.0000, 0.4612] | 0.9449 | 0.9866 | 1312 | 5 | 1/6 |
| 2022 | `control` | no | 0.0183 | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 67 | 5/72 |
| 2022 | `late_positive_w3` | no | 0.0172 | 2048 | 12318 | 142 | 51085 | 0.9352 | [0.8746, 0.9757] | 0.1426 | [0.0989, 0.1916] | 0.8100 | 0.9666 | 14366 | 68 | 4/72 |
| 2022 | `uniform_positive_matched` | no | 0.0187 | 2024 | 11641 | 166 | 51762 | 0.9242 | [0.8519, 0.9718] | 0.1481 | [0.1028, 0.2007] | 0.8200 | 0.9666 | 13665 | 67 | 5/72 |
| 2023 | `control` | no | 0.0405 | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 149 | 10/159 |
| 2023 | `late_positive_w3` | no | 0.0378 | 3716 | 16665 | 375 | 76235 | 0.9083 | [0.8521, 0.9499] | 0.1823 | [0.1475, 0.2169] | 0.8243 | 0.9578 | 20381 | 149 | 10/159 |
| 2023 | `uniform_positive_matched` | no | 0.0397 | 3706 | 15911 | 385 | 76989 | 0.9059 | [0.8501, 0.9458] | 0.1889 | [0.1527, 0.2251] | 0.8320 | 0.9578 | 19617 | 149 | 10/159 |

Watch-tier accuracy is below the always-negative accuracy for every candidate in every year.

## Selected thresholds

Selected on calibration-year probabilities before any evaluation label was read. `prior-year recall` and
`prior-year precision` are the calibration-year values at the selected threshold.

| year | candidate | tier | threshold | prior-year recall | prior-year precision | fallback |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `watch` | 0.0311 |  |  | no |
| 2014 | `control` | `alert` | 0.4627 | 0.1326 | 0.5000 | no |
| 2014 | `late_positive_w3` | `watch` | 0.0281 |  |  | no |
| 2014 | `late_positive_w3` | `alert` | 0.3929 | 0.1897 | 0.5000 | no |
| 2014 | `uniform_positive_matched` | `watch` | 0.0302 |  |  | no |
| 2014 | `uniform_positive_matched` | `alert` | 0.4587 | 0.1381 | 0.5000 | no |
| 2015 | `control` | `watch` | 0.0364 |  |  | no |
| 2015 | `control` | `alert` | 0.2631 | 0.4906 | 0.5000 | no |
| 2015 | `late_positive_w3` | `watch` | 0.0300 |  |  | no |
| 2015 | `late_positive_w3` | `alert` | 0.2634 | 0.4840 | 0.5000 | no |
| 2015 | `uniform_positive_matched` | `watch` | 0.0368 |  |  | no |
| 2015 | `uniform_positive_matched` | `alert` | 0.2596 | 0.4934 | 0.5000 | no |
| 2016 | `control` | `watch` | 0.0471 |  |  | no |
| 2016 | `control` | `alert` | 0.2564 | 0.4969 | 0.5000 | no |
| 2016 | `late_positive_w3` | `watch` | 0.0462 |  |  | no |
| 2016 | `late_positive_w3` | `alert` | 0.2516 | 0.5216 | 0.5000 | no |
| 2016 | `uniform_positive_matched` | `watch` | 0.0470 |  |  | no |
| 2016 | `uniform_positive_matched` | `alert` | 0.2600 | 0.4990 | 0.5000 | no |
| 2017 | `control` | `watch` | 0.0270 |  |  | no |
| 2017 | `control` | `alert` | 0.4145 | 0.2196 | 0.5000 | no |
| 2017 | `late_positive_w3` | `watch` | 0.0236 |  |  | no |
| 2017 | `late_positive_w3` | `alert` | 0.2955 | 0.3738 | 0.5000 | no |
| 2017 | `uniform_positive_matched` | `watch` | 0.0251 |  |  | no |
| 2017 | `uniform_positive_matched` | `alert` | 0.2644 | 0.3879 | 0.5000 | no |
| 2022 | `control` | `watch` | 0.0183 |  |  | no |
| 2022 | `control` | `alert` | 0.1570 | 0.2361 | 0.1996 | yes |
| 2022 | `late_positive_w3` | `watch` | 0.0172 |  |  | no |
| 2022 | `late_positive_w3` | `alert` | 0.1500 | 0.2546 | 0.1920 | yes |
| 2022 | `uniform_positive_matched` | `watch` | 0.0187 |  |  | no |
| 2022 | `uniform_positive_matched` | `alert` | 0.1494 | 0.2573 | 0.1936 | yes |
| 2023 | `control` | `watch` | 0.0405 |  |  | no |
| 2023 | `control` | `alert` | 0.2689 | 0.4461 | 0.5000 | no |
| 2023 | `late_positive_w3` | `watch` | 0.0378 |  |  | no |
| 2023 | `late_positive_w3` | `alert` | 0.2617 | 0.4653 | 0.5000 | no |
| 2023 | `uniform_positive_matched` | `watch` | 0.0397 |  |  | no |
| 2023 | `uniform_positive_matched` | `alert` | 0.2710 | 0.4511 | 0.5000 | no |

## Frozen-label results

Kept visible for comparison, copied from [hard-negative training](hard-negative-years-20261029.md) and not recomputed:
teacher-mined hard negatives with weight 3 on frozen labels, thresholds at prior-year recall 0.95, XGBoost retrained
only. It is a different basis, a different definition of the weighted windows and a different tier; the values are
never pooled with the tables above and are not comparable with them. That report found recall at least 0.95 in 3 of 6
comparable positive evaluation years for the weighted arm and an all-year gate result of `False`.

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

Already inspected years: adaptive development evidence, not an independent test. The control is the stored pipeline and
is not refitted; `uniform_positive_matched` is the refit and weight control. Late positives are between 0.6010 and
0.6299 of the training positives, so the matched uniform positive weight is between 2.201933 and 2.259728 and
`uniform_positive_matched` also changes the class balance of training; the comparison that attributes a gain to run
position is therefore `late_positive_w3` against `uniform_positive_matched`, not against the control. Weighted training
changes the raw scores; calibration on the prior year is unweighted, so the candidates' thresholds move with them and
each candidate is judged at its own prior-year thresholds. One factor (3) and one late offset (12 hours) were fixed in
advance; this result says nothing about other values, and none may be chosen from these results. Run position uses
window labels, not flare peak times: a merged run of two or more flares puts the extra weight on its later part only
approximately, and a run cut by the fold purge or a data gap restarts its count. Consecutive hourly windows overlap in
23 of their 24 hours and HARPs repeat, so counts are windows and positive runs, never independent events, and intervals
are HARP-clustered. 2016 and 2017 have few positive runs (8 and 6) and wide intervals. The bootstrap intervals hold the
fitted models and thresholds fixed and omit training and calibration uncertainty. The oracle-matched precision uses
evaluation labels and is descriptive only. The relabelled labels are an association by NOAA SGAS and JSOC `NOAA_ARS`,
not ground truth. 2022 is an alert fallback year for all three.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_late_positive_weighting --config config/late-positive-weighting-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/late-positive-weighting-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `ba9c47447a154760d6808d05465b770f9dc8bebf87159fbd0c5571ddff6b17eb`; `phase1.json` sha256
`0388fc85e07400adcee8b201a1377e70830f73d0936f942bae56601c80cf3d28`; `report.json` sha256
`76fddf5ec34d9b4bc23df636ebc621f12af5cf664e82c4f95b3e07469e64f75b`. Use a new output directory; the runner refuses to
overwrite an existing one.
