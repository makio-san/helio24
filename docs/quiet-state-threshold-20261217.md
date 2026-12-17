# Separate prior-year alert threshold for windows in a causal SGAS quiet state on the adopted pipeline (2026-12-17)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test.

Reading `S3_no_gain`, outcome label `result:no-gain`, by the rule frozen in
[`config/quiet-state-threshold-v1.json`](../config/quiet-state-threshold-v1.json) before any candidate result existed.
The protocol carries an `acceptance_rule` (`decision.split_goal_both_cycle25_years >= 1`); Hale `interpret_result` on
`artifacts/quiet_state_threshold_20261217_r1` returns `reject` with observed value 0. That decision is the outcome, and the
frozen reading agrees with it: `split_goal` holds in neither 2022 nor 2023, so neither `S1_split_helps` nor
`S2_one_cycle25_year` applies. A separate prior-year alert threshold for `causal_quiet` windows lowers the missed
positive runs, but at a precision cost far beyond the frozen margin of 0.02.

- 2022 (alert fallback year): `state_split` misses 22 of 72 positive runs against 32 for `refit_unchanged`, but alert
  precision falls from 0.4727 to 0.3914 and the paired HARP-cluster interval of the difference is [-0.1381, -0.0445],
  whose lower bound is below -0.02. Alert windows rise from 2234 to 3030.
- 2023: `state_split` misses 40 of 159 positive runs against 68, but precision falls from 0.4263 to 0.2930 with the
  interval [-0.1907, -0.0860]. Alert windows rise from 3723 to 8316.
- The quiet threshold was below the pooled alert threshold in 5 of 6 years (0.1122 against 0.1570 in 2022, 0.1013
  against 0.2689 in 2023) and above it in 2014 (0.5744 against 0.4627). No year used a quiet-rule fallback. 2014 to 2017
  give the same picture and are never read: fewer missed runs with a large precision loss in 2015, 2016 and 2017, and in
  2014 two more missed runs (68 against 66) with higher precision (0.7469 against 0.6825).
- Missed runs that start in `causal_quiet` fall from 26 to 17 in 2022 and from 51 to 23 in 2023; the added alert windows
  are mostly false positives in quiet regions (`causal_quiet` alert FP 576 to 1242 in 2022 and 1003 to 4746 in 2023).
- `refit_unchanged` gives the same alert and watch windows as the stored control in all six years (identical TP, FP, FN
  and TN), so every comparison of `state_split` with `refit_unchanged` equals its comparison with the control. Neither
  candidate meets the per-year primary acceptance against the control in any year (descriptive, never read).

The result changes no model, threshold, operating point, dashboard default or the adopted pipeline. Because the goal is
not met, no adoption question is raised.

## Why this was tried

Idea issue #70. [Missed-run audit](missed-run-audit-20261213.md) (reading `E2_onset`) found the missed alert-tier positive
runs of 2022 and 2023 concentrated in first events of a region after at least 72 quiet hours, and
[causal onset audit](causal-onset-audit-20261216.md) (reading `Q1_threshold_route`) found the same with a forecast-time
SGAS state. The adopted alert threshold is one number per year chosen on pooled calibration windows, most of whose
positives belong to regions that are already flaring. [Activity history on relabelled data](activity-history-relabelled-20261112.md)
(`R3_no_gain`) found that SGAS history as model inputs did not raise alert precision; here the state only routes the
threshold and is never an input. Sources named in the issue: Camporeale and Berger 2025, arXiv:2508.01114; Park, Leka,
Kusano et al. 2020, ApJ 890, 124, arXiv:2001.02808. [HARP bagging](harp-bagging-20261212.md) is the precedent for a
`refit_unchanged` arm that is not required to reproduce the stored control (issue #33).

## What was run

One execution of the protocol exactly as merged (`config/quiet-state-threshold-v1.json`, issue #70), from `main` commit
`2db5e56`: 2 candidate rules, 6 years, 12 constituent fits (the frozen budget), 0 hyperparameter searches, 0 downloads.
The control is the stored artifact and was not refitted. Wall time 200 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_quiet_state_threshold --config config/quiet-state-threshold-v1.json --output artifacts/quiet_state_threshold_20261217_r1
```

| item | sha256 |
| --- | --- |
| `config/quiet-state-threshold-v1.json` | `ecd16922f21a997ed5c43d5f45c218e9916260cb1da42ae4afb85ee6eb51fbc8` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `data/activity_summaries_20261109_r1/manifest.json` (SGAS) | `bc41aee04ac893da9278ed1b4fd3f97b90e90e28a956f93b0e1125a5dd1eb91d` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` (mapping) | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/activity-history-v1.json` | `f8797376e56bf6be386181fd160f3fde21e8fa9797efe5274316b577cf195d40` |
| `config/activity-history-v2.json` | `4c3da3f030a6154585c016e03277654e8ca1a86dd8275170deadd0b8d149064a` |
| `artifacts/quiet_state_threshold_20261217_r1/phase1.json` | `e22bb28b60a6f0680e4f7ff5d565d95ef3576cdfd25ca745af69f90a10d5e560` |
| `artifacts/quiet_state_threshold_20261217_r1/thresholds.json` | `4d6c350e25c4df9e12ffee78bf59dcd7decee962dbc62599e06004294a3e4053` |
| `artifacts/quiet_state_threshold_20261217_r1/calibration_states.csv` | `9819888cf9b43c44f446262d3f52815d4af740be9ccd2066b8019f99c29e21ee` |
| `artifacts/quiet_state_threshold_20261217_r1/results.csv` | `182c0fa7f0e6b5415003d530df8aab1a85e5c6779801d3f8fb6a4d27a13f4cfe` |
| `artifacts/quiet_state_threshold_20261217_r1/intervals.csv` | `02f3def4c9b84b1778234e4578cf7f276c0db0b4d73273ad60ecbd9698289fb7` |
| `artifacts/quiet_state_threshold_20261217_r1/states.csv` | `b31cfc76157b1948b1482604c4d1babff20fa478967b449d22b3d698ad083675` |
| `artifacts/quiet_state_threshold_20261217_r1/runs_by_state.csv` | `894b1693bdf5dbb93fb84a8d2896146ed4951bc28661c1020801ed6419bc595e` |
| `artifacts/quiet_state_threshold_20261217_r1/report.json` | `e955c7e0135c633bfd24b97d4d9e6dfe513d6ffb28eab1c0016c7289555e05f6` |

Before the run every input named by the protocol was checked against its sha256 (the table, control, SGAS and mapping
manifests and the five protocol files). The runner checked the per-year control `predictions.parquet` and
`thresholds.json` against the control's `artifact_hashes`, confirmed that the stored alert fallback years equal the
protocol list (2022), checked that no SGAS or mapping file reaches 2024, and recomputed the eight population counts of
every fold, which equalled the protocol. No `models.joblib` was opened. It read 4979 SGAS products with 12286 regional
event rows (13 products unavailable, 1 without an issue time, 0 skipped as reserved). Thresholds, calibration state
records and evaluation probabilities with causal states were written and hashed (`phase1.json`) before any evaluation
label was read, and still had the recorded hashes after the evaluation. The runner counted exactly 12 constituent fits.

## Method

Population: the evaluation windows of the adopted pipeline, one per HARP and hour, for 2014, 2015, 2016, 2017, 2022 and
2023 (78351, 70554, 43142, 19843, 65593 and 96991 windows). 2018 to 2021 are skipped by the adopted pipeline as
evaluation years; their windows enter training and calibration as in the control. 2022 is an alert fallback year of the
control and of both candidates' pooled alert thresholds.

Arms. `control`: the stored ensemble probabilities and stored thresholds of `artifacts/walk_forward_v2_20261112_r1`.
`refit_unchanged`: one refit of the unchanged walk-forward-v1 recipes on the 96 SHARP summaries and the full training
role, sigmoid calibration on the prior year, ensemble 0.45 logistic and 0.55 XGBoost, with a pooled watch threshold
(prior-year window recall 0.90) and a pooled alert threshold (prior-year precision 0.50, recall floor 0.10, fallback
flag). `state_split`: the `refit_unchanged` probabilities and watch threshold; at the alert tier `causal_active` and
`no_history` windows keep the pooled alert threshold T, and `causal_quiet` windows use the quiet threshold.

Causal state of a window at forecast time t (`config/activity-history-v1.json`): only SGAS products issued at or before
t - 30 min, regional events through the HARP's `NOAA_ARS` on the UT date of t, 75-hour span on issue time.
`causal_quiet`: history available and `reg_mx_3d` equal to 0. `causal_active`: `reg_mx_3d` above 0. `no_history`: no
NOAA number or no SGAS issued in the last 75 hours. Absence of history is never encoded as quiet.

Quiet threshold, per year on calibration-year windows and labels only: r is the window recall at T among calibration
`causal_active` positive windows; the quiet threshold is the highest calibration probability of a `causal_quiet` positive
window at which the window recall among calibration `causal_quiet` positive windows is at least r - 1e-12. It falls back
to T when the calibration year has no `causal_active` positive window, r is 0, or there is no `causal_quiet` positive
window.

`split_goal` in a year: `state_split` has strictly fewer missed alert-tier positive runs than `refit_unchanged`, and the
2.5 percent quantile of the paired HARP-cluster bootstrap of the alert precision difference `state_split` minus
`refit_unchanged` (1000 draws, seed 24) is above -0.02. Reading rule, applied in this order: `S1_split_helps` if
`split_goal` holds in both 2022 and 2023; otherwise `S2_one_cycle25_year` if it holds in exactly one; otherwise
`S3_no_gain`. The 2014 to 2017 flags and the acceptance against the stored control are reported and never read.

Counts are overlapping hourly windows. A positive run is a contiguous group of positive windows of one HARP. An episode
is a contiguous group of alarm windows of one HARP. None of them is an independent event.

## Alert tier

Precision with delivered window recall and missed positive runs. Intervals are HARP-cluster bootstrap intervals.
`fallback` marks a pooled alert threshold chosen by the best-precision fallback because prior-year precision 0.50 was
unreachable; 2022 is the alert fallback year of all three arms. `quiet threshold` is the `state_split` threshold of
`causal_quiet` windows; its other windows use the pooled threshold.

| year | arm | fallback | threshold | quiet threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | episode precision | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.4627 | - | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `refit_unchanged` | no | 0.4627 | - | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `state_split` | no | 0.4627 | 0.5744 | 664 | 225 | 1772 | 75690 | 0.2726 | [0.0910, 0.4315] | 0.7469 | [0.5191, 0.8767] | 0.9745 | 0.9689 | 889 | 81 | 0.5802 | 20 | 68/88 |
| 2015 | `control` | no | 0.2631 | - | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `refit_unchanged` | no | 0.2631 | - | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `state_split` | no | 0.2631 | 0.0565 | 1103 | 3746 | 358 | 65347 | 0.7550 | [0.6585, 0.8390] | 0.2275 | [0.1421, 0.3232] | 0.9418 | 0.9793 | 4849 | 328 | 0.1646 | 47 | 10/57 |
| 2016 | `control` | no | 0.2564 | - | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `refit_unchanged` | no | 0.2564 | - | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `state_split` | no | 0.2564 | 0.0961 | 131 | 733 | 83 | 42195 | 0.6121 | [0.0455, 0.9080] | 0.1516 | [0.0000, 0.2909] | 0.9811 | 0.9950 | 864 | 94 | 0.0957 | 8 | 0/8 |
| 2017 | `control` | no | 0.4145 | - | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `refit_unchanged` | no | 0.4146 | - | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `state_split` | no | 0.4146 | 0.1376 | 211 | 312 | 54 | 19266 | 0.7962 | [0.6279, 0.8662] | 0.4034 | [0.0000, 0.7856] | 0.9816 | 0.9866 | 523 | 43 | 0.2791 | 5 | 1/6 |
| 2022 | `control` | yes | 0.1570 | - | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `refit_unchanged` | yes | 0.1570 | - | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `state_split` | yes | 0.1570 | 0.1122 | 1186 | 1844 | 1004 | 61559 | 0.5416 | [0.4043, 0.6504] | 0.3914 | [0.2823, 0.5024] | 0.9566 | 0.9666 | 3030 | 231 | 0.2900 | 50 | 22/72 |
| 2023 | `control` | no | 0.2689 | - | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `refit_unchanged` | no | 0.2689 | - | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `state_split` | no | 0.2689 | 0.1013 | 2437 | 5879 | 1654 | 87021 | 0.5957 | [0.5138, 0.6653] | 0.2930 | [0.2411, 0.3495] | 0.9223 | 0.9578 | 8316 | 595 | 0.2655 | 119 | 40/159 |

## Split goal (read in 2022 and 2023)

Paired HARP-cluster bootstrap of the alert precision difference `state_split` minus `refit_unchanged`, 1000 draws, seed
24 (982 draws with alerts in both arms in 2017, 1000 in every other year). Only 2022 and 2023 are read.

| year | missed runs `refit_unchanged` | missed runs `state_split` | fewer missed runs | precision `refit_unchanged` | precision `state_split` | difference 95% interval | lower bound above -0.02 | `split_goal` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 66/88 | 68/88 | no | 0.6825 | 0.7469 | [-0.0037, 0.1400] | yes | no |
| 2015 | 27/57 | 10/57 | yes | 0.5439 | 0.2275 | [-0.4615, -0.1559] | no | no |
| 2016 | 3/8 | 0/8 | yes | 0.4631 | 0.1516 | [-0.4914, 0.0545] | no | no |
| 2017 | 3/6 | 1/6 | yes | 0.8676 | 0.4034 | [-0.6391, 0.1329] | no | no |
| 2022 | 32/72 | 22/72 | yes | 0.4727 | 0.3914 | [-0.1381, -0.0445] | no | no |
| 2023 | 68/159 | 40/159 | yes | 0.4263 | 0.2930 | [-0.1907, -0.0860] | no | no |

`split_goal` holds in no year. In 2022 and 2023 the missed-run condition holds and the precision margin fails. In 2014
the margin holds and the missed-run condition fails.

## Quiet threshold selection (calibration year only)

All quantities come from the calibration year of each fold and its labels. `quiet` is `causal_quiet`, `active` is
`causal_active` and `no-history` is `no_history`.

| fold (evaluation year) | calibration year | pooled alert threshold | quiet windows | quiet positives | quiet recall at pooled | active windows | active positives | active recall at pooled (target r) | no-history windows | no-history positives | no-history recall at pooled | quiet threshold | direction | quiet-rule fallback | quiet recall at quiet threshold | quiet alert windows at quiet threshold | quiet precision at quiet threshold |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 2013 | 0.4627 | 45263 | 921 | 0.1672 | 3085 | 534 | 0.0730 | 28362 | 0 | - | 0.5744 | higher | no | 0.0738 | 111 | 0.6126 |
| 2015 | 2014 | 0.2631 | 37392 | 1123 | 0.2663 | 3558 | 1127 | 0.7107 | 37401 | 186 | 0.5108 | 0.0565 | lower | no | 0.7115 | 5892 | 0.1356 |
| 2016 | 2015 | 0.2564 | 35710 | 844 | 0.3661 | 2813 | 590 | 0.6915 | 32031 | 27 | 0.3333 | 0.0961 | lower | no | 0.6919 | 2319 | 0.2518 |
| 2017 | 2016 | 0.4146 | 23499 | 101 | 0.0198 | 295 | 113 | 0.3982 | 19348 | 0 | - | 0.1376 | lower | no | 0.4059 | 208 | 0.1971 |
| 2022 | 2021 | 0.1570 | 18788 | 274 | 0.2007 | 1110 | 103 | 0.3301 | 9989 | 0 | - | 0.1122 | lower | no | 0.3321 | 602 | 0.1512 |
| 2023 | 2022 | 0.2689 | 36590 | 1160 | 0.2457 | 3872 | 1030 | 0.6718 | 25131 | 0 | - | 0.1013 | lower | no | 0.6724 | 3611 | 0.2160 |

On the calibration year the quiet threshold keeps quiet-window recall equal to active-window recall, at a calibration
quiet-window precision of 0.1512 for the 2022 fold and 0.2160 for the 2023 fold, well below the 0.50 aim of the pooled
rule. In the 2014 fold active recall at T was only 0.0730, so the rule raised the quiet threshold.

## Alert windows by causal state

Evaluation windows per causal state with alert windows, alert TP and FP and the share of the arm's alert windows.

| year | arm | causal state | windows | positive windows | alert windows | alert TP | alert FP | share of the arm's alert windows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `causal_quiet` | 37392 | 1123 | 264 | 136 | 128 | 0.2619 |
| 2014 | `control` | `causal_active` | 3558 | 1127 | 665 | 514 | 151 | 0.6597 |
| 2014 | `control` | `no_history` | 37401 | 186 | 79 | 38 | 41 | 0.0784 |
| 2014 | `refit_unchanged` | `causal_quiet` | 37392 | 1123 | 264 | 136 | 128 | 0.2619 |
| 2014 | `refit_unchanged` | `causal_active` | 3558 | 1127 | 665 | 514 | 151 | 0.6597 |
| 2014 | `refit_unchanged` | `no_history` | 37401 | 186 | 79 | 38 | 41 | 0.0784 |
| 2014 | `state_split` | `causal_quiet` | 37392 | 1123 | 145 | 112 | 33 | 0.1631 |
| 2014 | `state_split` | `causal_active` | 3558 | 1127 | 665 | 514 | 151 | 0.7480 |
| 2014 | `state_split` | `no_history` | 37401 | 186 | 79 | 38 | 41 | 0.0889 |
| 2015 | `control` | `causal_quiet` | 35710 | 844 | 347 | 168 | 179 | 0.3463 |
| 2015 | `control` | `causal_active` | 2813 | 590 | 640 | 376 | 264 | 0.6387 |
| 2015 | `control` | `no_history` | 32031 | 27 | 15 | 1 | 14 | 0.0150 |
| 2015 | `refit_unchanged` | `causal_quiet` | 35710 | 844 | 347 | 168 | 179 | 0.3463 |
| 2015 | `refit_unchanged` | `causal_active` | 2813 | 590 | 640 | 376 | 264 | 0.6387 |
| 2015 | `refit_unchanged` | `no_history` | 32031 | 27 | 15 | 1 | 14 | 0.0150 |
| 2015 | `state_split` | `causal_quiet` | 35710 | 844 | 4194 | 726 | 3468 | 0.8649 |
| 2015 | `state_split` | `causal_active` | 2813 | 590 | 640 | 376 | 264 | 0.1320 |
| 2015 | `state_split` | `no_history` | 32031 | 27 | 15 | 1 | 14 | 0.0031 |
| 2016 | `control` | `causal_quiet` | 23499 | 101 | 84 | 35 | 49 | 0.4138 |
| 2016 | `control` | `causal_active` | 295 | 113 | 116 | 59 | 57 | 0.5714 |
| 2016 | `control` | `no_history` | 19348 | 0 | 3 | 0 | 3 | 0.0148 |
| 2016 | `refit_unchanged` | `causal_quiet` | 23499 | 101 | 84 | 35 | 49 | 0.4138 |
| 2016 | `refit_unchanged` | `causal_active` | 295 | 113 | 116 | 59 | 57 | 0.5714 |
| 2016 | `refit_unchanged` | `no_history` | 19348 | 0 | 3 | 0 | 3 | 0.0148 |
| 2016 | `state_split` | `causal_quiet` | 23499 | 101 | 745 | 72 | 673 | 0.8623 |
| 2016 | `state_split` | `causal_active` | 295 | 113 | 116 | 59 | 57 | 0.1343 |
| 2016 | `state_split` | `no_history` | 19348 | 0 | 3 | 0 | 3 | 0.0035 |
| 2017 | `control` | `causal_quiet` | 11653 | 101 | 46 | 31 | 15 | 0.2255 |
| 2017 | `control` | `causal_active` | 398 | 164 | 158 | 146 | 12 | 0.7745 |
| 2017 | `control` | `no_history` | 7792 | 0 | 0 | 0 | 0 | 0.0000 |
| 2017 | `refit_unchanged` | `causal_quiet` | 11653 | 101 | 46 | 31 | 15 | 0.2255 |
| 2017 | `refit_unchanged` | `causal_active` | 398 | 164 | 158 | 146 | 12 | 0.7745 |
| 2017 | `refit_unchanged` | `no_history` | 7792 | 0 | 0 | 0 | 0 | 0.0000 |
| 2017 | `state_split` | `causal_quiet` | 11653 | 101 | 365 | 65 | 300 | 0.6979 |
| 2017 | `state_split` | `causal_active` | 398 | 164 | 158 | 146 | 12 | 0.3021 |
| 2017 | `state_split` | `no_history` | 7792 | 0 | 0 | 0 | 0 | 0.0000 |
| 2022 | `control` | `causal_quiet` | 36590 | 1160 | 917 | 341 | 576 | 0.4105 |
| 2022 | `control` | `causal_active` | 3872 | 1030 | 1317 | 715 | 602 | 0.5895 |
| 2022 | `control` | `no_history` | 25131 | 0 | 0 | 0 | 0 | 0.0000 |
| 2022 | `refit_unchanged` | `causal_quiet` | 36590 | 1160 | 917 | 341 | 576 | 0.4105 |
| 2022 | `refit_unchanged` | `causal_active` | 3872 | 1030 | 1317 | 715 | 602 | 0.5895 |
| 2022 | `refit_unchanged` | `no_history` | 25131 | 0 | 0 | 0 | 0 | 0.0000 |
| 2022 | `state_split` | `causal_quiet` | 36590 | 1160 | 1713 | 471 | 1242 | 0.5653 |
| 2022 | `state_split` | `causal_active` | 3872 | 1030 | 1317 | 715 | 602 | 0.4347 |
| 2022 | `state_split` | `no_history` | 25131 | 0 | 0 | 0 | 0 | 0.0000 |
| 2023 | `control` | `causal_quiet` | 46160 | 2200 | 1667 | 664 | 1003 | 0.4478 |
| 2023 | `control` | `causal_active` | 8775 | 1891 | 2054 | 923 | 1131 | 0.5517 |
| 2023 | `control` | `no_history` | 42056 | 0 | 2 | 0 | 2 | 0.0005 |
| 2023 | `refit_unchanged` | `causal_quiet` | 46160 | 2200 | 1667 | 664 | 1003 | 0.4478 |
| 2023 | `refit_unchanged` | `causal_active` | 8775 | 1891 | 2054 | 923 | 1131 | 0.5517 |
| 2023 | `refit_unchanged` | `no_history` | 42056 | 0 | 2 | 0 | 2 | 0.0005 |
| 2023 | `state_split` | `causal_quiet` | 46160 | 2200 | 6260 | 1514 | 4746 | 0.7528 |
| 2023 | `state_split` | `causal_active` | 8775 | 1891 | 2054 | 923 | 1131 | 0.2470 |
| 2023 | `state_split` | `no_history` | 42056 | 0 | 2 | 0 | 2 | 0.0002 |

## Positive runs by causal state

Missed alert-tier positive runs by the causal state at the first window of the run.

| year | causal state at the first window of the run | positive runs | missed `control` | missed `refit_unchanged` | missed `state_split` |
| --- | --- | --- | --- | --- | --- |
| 2014 | `causal_quiet` | 53 | 44 | 44 | 46 |
| 2014 | `causal_active` | 24 | 14 | 14 | 14 |
| 2014 | `no_history` | 11 | 8 | 8 | 8 |
| 2015 | `causal_quiet` | 34 | 17 | 17 | 3 |
| 2015 | `causal_active` | 21 | 9 | 9 | 6 |
| 2015 | `no_history` | 2 | 1 | 1 | 1 |
| 2016 | `causal_quiet` | 6 | 3 | 3 | 0 |
| 2016 | `causal_active` | 2 | 0 | 0 | 0 |
| 2016 | `no_history` | 0 | 0 | 0 | 0 |
| 2017 | `causal_quiet` | 6 | 3 | 3 | 1 |
| 2017 | `causal_active` | 0 | 0 | 0 | 0 |
| 2017 | `no_history` | 0 | 0 | 0 | 0 |
| 2022 | `causal_quiet` | 46 | 26 | 26 | 17 |
| 2022 | `causal_active` | 26 | 6 | 6 | 5 |
| 2022 | `no_history` | 0 | 0 | 0 | 0 |
| 2023 | `causal_quiet` | 101 | 51 | 51 | 23 |
| 2023 | `causal_active` | 58 | 17 | 17 | 17 |
| 2023 | `no_history` | 0 | 0 | 0 | 0 |

## Acceptance against the stored control (descriptive, never read)

Per-year primary acceptance of `config/activity-history-v2.json`. Intervals are the paired HARP-cluster bootstrap of the
alert precision difference candidate minus control. Neither candidate meets `all_year_primary` or `cycle25_primary`.

| year | candidate | precision higher than control | missed runs not above control | window recall drop at most 0.02 | primary met | precision difference to control 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `refit_unchanged` | no | yes | yes | no | [0.0000, 0.0000] |
| 2014 | `state_split` | yes | no | yes | no | [-0.0037, 0.1400] |
| 2015 | `refit_unchanged` | no | yes | yes | no | [0.0000, 0.0000] |
| 2015 | `state_split` | no | yes | yes | no | [-0.4615, -0.1559] |
| 2016 | `refit_unchanged` | no | yes | yes | no | [0.0000, 0.0000] |
| 2016 | `state_split` | no | yes | yes | no | [-0.4914, 0.0545] |
| 2017 | `refit_unchanged` | no | yes | yes | no | [0.0000, 0.0000] |
| 2017 | `state_split` | no | yes | yes | no | [-0.6391, 0.1329] |
| 2022 | `refit_unchanged` | no | yes | yes | no | [0.0000, 0.0000] |
| 2022 | `state_split` | no | yes | yes | no | [-0.1381, -0.0445] |
| 2023 | `refit_unchanged` | no | yes | yes | no | [0.0000, 0.0000] |
| 2023 | `state_split` | no | yes | yes | no | [-0.1907, -0.0860] |

## Ranking and origin of alert false positives (descriptive)

`state_split` shares the `refit_unchanged` probabilities and so its AP. Precision at control recall is an oracle-matched
description that uses evaluation labels and is never deployable; it is not defined for `state_split`, which is an alert
state and not a score. `refit_unchanged` differs from the stored control in it in 2014 (0.6846 against 0.6825), 2017
(0.8762 against 0.8676) and 2022 (0.4752 against 0.4727), consistent with issue #33, while its alarm windows are the
same.

| year | arm | average precision | within-flaring-HARP AP | region AP | alert FP share from never-flaring HARPs | alert FP share within 72 h of a positive window | precision at control recall (oracle) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 0.5015 | 0.5528 | 0.7600 | 0.1437 | 0.7063 | 0.6825 |
| 2014 | `refit_unchanged` | 0.5015 | 0.5528 | 0.7600 | 0.1437 | 0.7063 | 0.6846 |
| 2014 | `state_split` | 0.5015 | 0.5528 | 0.7600 | 0.1244 | 0.8311 | not defined |
| 2015 | `control` | 0.4823 | 0.5331 | 0.8264 | 0.0853 | 0.8249 | 0.5439 |
| 2015 | `refit_unchanged` | 0.4823 | 0.5331 | 0.8264 | 0.0853 | 0.8249 | 0.5439 |
| 2015 | `state_split` | 0.4823 | 0.5331 | 0.8264 | 0.5456 | 0.2955 | not defined |
| 2016 | `control` | 0.4060 | 0.4853 | 0.6333 | 0.2569 | 0.5688 | 0.4631 |
| 2016 | `refit_unchanged` | 0.4060 | 0.4853 | 0.6333 | 0.2569 | 0.5688 | 0.4631 |
| 2016 | `state_split` | 0.4060 | 0.4853 | 0.6333 | 0.5116 | 0.2810 | not defined |
| 2017 | `control` | 0.7975 | 0.8727 | 1.0000 | 0.1111 | 0.8889 | 0.8676 |
| 2017 | `refit_unchanged` | 0.7975 | 0.8727 | 1.0000 | 0.1111 | 0.8889 | 0.8762 |
| 2017 | `state_split` | 0.7975 | 0.8727 | 1.0000 | 0.7212 | 0.2788 | not defined |
| 2022 | `control` | 0.4622 | 0.4968 | 0.8315 | 0.0823 | 0.7139 | 0.4727 |
| 2022 | `refit_unchanged` | 0.4622 | 0.4968 | 0.8315 | 0.0823 | 0.7139 | 0.4752 |
| 2022 | `state_split` | 0.4622 | 0.4968 | 0.8315 | 0.1659 | 0.5537 | not defined |
| 2023 | `control` | 0.3626 | 0.4057 | 0.8655 | 0.1320 | 0.7561 | 0.4263 |
| 2023 | `refit_unchanged` | 0.3626 | 0.4057 | 0.8655 | 0.1320 | 0.7561 | 0.4263 |
| 2023 | `state_split` | 0.3626 | 0.4057 | 0.8655 | 0.3319 | 0.4872 | not defined |

## Watch tier

The watch tier stays pooled; all three arms give the same watch windows in every year.

| year | arm | fallback | threshold | quiet threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | episode precision | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.0311 | - | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `refit_unchanged` | no | 0.0311 | - | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `state_split` | no | 0.0311 | - | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2015 | `control` | no | 0.0364 | - | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `refit_unchanged` | no | 0.0364 | - | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `state_split` | no | 0.0364 | - | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2016 | `control` | no | 0.0471 | - | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `refit_unchanged` | no | 0.0471 | - | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `state_split` | no | 0.0471 | - | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2017 | `control` | no | 0.0270 | - | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `refit_unchanged` | no | 0.0270 | - | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `state_split` | no | 0.0270 | - | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2022 | `control` | no | 0.0183 | - | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `refit_unchanged` | no | 0.0183 | - | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `state_split` | no | 0.0183 | - | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2023 | `control` | no | 0.0405 | - | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `refit_unchanged` | no | 0.0405 | - | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `state_split` | no | 0.0405 | - | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |

## Frozen-label results

Kept visible for comparison, copied from [hard-negative training](hard-negative-years-20261029.md) (as also shown in
[HARP bagging](harp-bagging-20261212.md)) and not recomputed: teacher-mined hard negatives with weight 3 on frozen
labels, thresholds at prior-year recall 0.95, XGBoost retrained only. It is a different basis and a different tier; the
values are never pooled with the tables above and are not comparable with them.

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

Already inspected years: adaptive development evidence, not an independent test. The idea follows from audits of 2022
and 2023, and the state definition was taken from them. The control is the stored pipeline and is not refitted;
`refit_unchanged` is one refit and one draw of refit noise, and the effect of `state_split` is attributed only against
it (here its alarm windows equal the control's). The causal state is forecast-time with respect to SGAS issue times, but
`NOAA_ARS` on the forecast date is the definitive JSOC association fixed after the fact, accepted as in
`config/activity-history-v1.json`. `reg_mx_3d` counts M/X events listed in products issued in the last 75 hours, so
`causal_quiet` is not the retrospective `first_event` bin of the missed-run audit. SGAS lists energetic events, not every
flare, and archived text may differ from the bytes first issued. The quiet threshold rests on the calibration-year
`causal_quiet` positive windows (101 in the 2017 fold) and on one fixed rule, matching quiet recall to active recall;
this null result says nothing about other routing rules, a watch-tier split or quiet-region inputs, and none may be
chosen from these results. Consecutive hourly windows overlap in 23 of their 24 hours and HARPs repeat, so counts are
windows and positive runs, never independent events, and intervals are HARP-clustered. 2016 and 2017 have few positive
runs (8 and 6) and wide intervals. The bootstrap intervals hold the probabilities and thresholds fixed and omit training
and calibration uncertainty. The relabelled labels are an association by NOAA SGAS and JSOC `NOAA_ARS`, not ground
truth.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_quiet_state_threshold --config config/quiet-state-threshold-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/quiet-state-threshold-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `ecd16922f21a997ed5c43d5f45c218e9916260cb1da42ae4afb85ee6eb51fbc8`; `phase1.json` sha256
`e22bb28b60a6f0680e4f7ff5d565d95ef3576cdfd25ca745af69f90a10d5e560`; `report.json` sha256
`e955c7e0135c633bfd24b97d4d9e6dfe513d6ffb28eab1c0016c7289555e05f6`. Use a new output directory; the runner refuses to
overwrite an existing one.
