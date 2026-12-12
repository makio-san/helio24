# HARP bootstrap bagging of the unchanged recipes against a single-refit noise arm at the alert tier on the adopted pipeline (2026-12-12)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test.

Reading `B3_no_gain`, outcome label `result:no-gain`, by the rule frozen in
[`config/harp-bagging-v1.json`](../config/harp-bagging-v1.json) before any candidate result existed. The protocol carries
an `acceptance_rule` (`decision.bag3_goal_met_and_beats_refit >= 1`); Hale `interpret_result` on
`artifacts/harp_bagging_20261212_r1` returns `reject` with observed value 0. That decision is the outcome, and the frozen
reading agrees with it: `bag3` does not meet `specific_goal` (`B1_bagging_helps` does not apply), and neither `bag3` nor
`refit_unchanged` meets the goal against the control (`B2_refit_only` does not apply). The mean of 3 HARP-bootstrap
refits of the unchanged recipes does not raise 24-hour alert precision by the frozen rule.

- Neither candidate meets the per-year primary acceptance in any of the six years, so neither meets `all_year_primary`
  or `cycle25_primary` (2022 and 2023), and `bag3` beats `refit_unchanged` in no year.
- `refit_unchanged` gives the same alert and watch windows as the stored control in all six years (identical TP, FP, FN
  and TN, so its alert precision is never higher). Its probabilities are not identical to the stored ones: the oracle
  precision at the control recall differs in 2014, 2017 and 2022 (0.6846, 0.8762 and 0.4752 against 0.6825, 0.8676 and
  0.4727), in line with issue #33. Because the alarms coincide, every comparison of `bag3` against `refit_unchanged`
  equals its comparison against the control.
- 2015: `bag3` raises alert precision from 0.5439 to 0.5932 and recall from 0.3730 to 0.3943, but misses 28 of 57
  positive runs against 27; the paired interval of the precision difference is [-0.0105, 0.1230].
- 2017: `bag3` raises precision from 0.8676 to 0.9314, but window recall falls from 0.6679 to 0.6151 (drop 0.0528, above
  the 0.02 limit) with the same 3 of 6 runs missed; interval [-0.0263, 0.2049].
- 2023: `bag3` raises precision from 0.4263 to 0.4345 (interval [-0.0145, 0.0319]), but recall falls from 0.3879 to
  0.3390 and it misses 80 of 159 positive runs against 68.
- 2014, 2016 and 2022: `bag3` precision is lower (0.6529 against 0.6825, 0.4444 against 0.4631, 0.4391 against 0.4727).
  In the 2022 fallback year the paired interval [-0.0713, -0.0084] lies below 0 while `bag3` misses 24 of 72 runs
  against 32. In 2014 the `bag3` alert threshold is a fallback (prior-year precision 0.50 unreachable on the `bag3`
  calibration probabilities).
- Noise band, reported and not judged: the alert precision of `refit_unchanged` and the three members, each at its own
  prior-year thresholds, spans 0.5664 to 0.6981 (2014), 0.5439 to 0.5780 (2015), 0.3430 to 0.4857 (2016), 0.8586 to
  0.9927 (2017), 0.4440 to 0.4738 (2022) and 0.4195 to 0.4582 (2023). `bag3` lies inside the band in 2014, 2016, 2017
  and 2023, above it in 2015 and below it in 2022. The four arms disagree on an alert for 0.0049 to 0.0264 of the
  evaluation windows.
- Secondary, reported and not judged: alert precision is at least 0.50 in 2014, 2015 and 2017 for the control, both
  candidates and all three members. 2016, 2022 and 2023 stay below 0.50.

Consequence: on this evidence a 3-member HARP-bootstrap bag of the unchanged recipes is not a route to higher alert
precision at the prior-year thresholds of the adopted pipeline. The per-year changes of `bag3` trade precision against
recall and missed positive runs in both directions and fall within or near the spread of single resampled refits. No
model is promoted and no alert, threshold, operating point or dashboard setting is changed. The run used 48 constituent
fits, the budget of the protocol, and downloaded nothing. The reserved 2024 to 2025 test was not accessed.

## Why this was tried

Idea issue #44. The adopted recipes are refitted once per year and are deterministic (`config/walk-forward-v1.json`:
subsample 1, colsample_bytree 1, fixed random_state), so a seed change alone gives no variance and resampling is needed to
see refit variance. [Orbital phase and disk position](orbital-disk-20261201.md) found `srs_flag`, a refit with one added
flag, within 0.0085 of the control's alert precision in every year, so part of the alert ranking may be refit variance.
Bagging averages refits on bootstrap resamples (Breiman's bagging; Cooper et al. 2024, arXiv:2301.11562; D'Amour et al.
2020, arXiv:2011.03395; Guerra et al. 2020, arXiv:2008.00382, as cited in the protocol). Issue #33: a refit cannot
reproduce the stored control to 1e-09 in the agent environment, so the matched comparison that attributes a gain to
bagging is `bag3` against `refit_unchanged`, and the control is the stored pipeline checked by sha256 only. No earlier
protocol resampled the training role.

## What was run

One execution of the protocol exactly as merged (`config/harp-bagging-v1.json`, issue #44), from `main` commit
`77c825b`: 2 candidates, 3 bag members, 6 years, 48 constituent fits (the frozen budget), 0 hyperparameter searches,
0 downloads. The control is the stored artifact and was not refitted. Wall time 1078 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.run_harp_bagging --config config/harp-bagging-v1.json --output artifacts/harp_bagging_20261212_r1
```

| item | sha256 |
| --- | --- |
| `config/harp-bagging-v1.json` | `b679aa62c151fc32619445b804560697ba49b4aecfeacfef178db53fa2d3385e` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/activity-history-v2.json` | `4c3da3f030a6154585c016e03277654e8ca1a86dd8275170deadd0b8d149064a` |
| `artifacts/harp_bagging_20261212_r1/phase1.json` | `f335a8b6f6aa1745c94c00b02fadc8cf64bcc0d179e119995cbcf0fc53038187` |
| `artifacts/harp_bagging_20261212_r1/thresholds.json` | `535f5a1e532bf50ef8ab0e15c8d81155947f8b6425edd55b08be49a2a6b4db9b` |
| `artifacts/harp_bagging_20261212_r1/resamples.csv` | `e699fd7a9f961d131567451387a2db7aa4c7afa0d3898d50e0bf7d9f90ccc757` |
| `artifacts/harp_bagging_20261212_r1/draws.parquet` | `7daa0465c0a24b999325cbdd5812744d78079885f94ea3fa9ab84a7bee02726b` |
| `artifacts/harp_bagging_20261212_r1/results.csv` | `bce5a50a56e48e21bf0cd94d0ff6f51d99f2bb468f4c16c012620708d4b6a55a` |
| `artifacts/harp_bagging_20261212_r1/intervals.csv` | `a30604939081305f621e10cc03d9a2b85637073180a683dd859013491c4aac7c` |
| `artifacts/harp_bagging_20261212_r1/noise_band.csv` | `d30c566e4c73ad6650fe587dbc7e5d2b61613635bb07b8c1753d74eb281a2f96` |
| `artifacts/harp_bagging_20261212_r1/report.json` | `7fe06413732d5f099286c3b91a1cd076fb22b075d522baf35fb0c0c778022a39` |

Before the run every input named by the protocol was checked against its sha256: the table report, the control report,
both pipeline protocols, the operating point and the acceptance source. The runner checked the per-year control
`predictions.parquet` and `thresholds.json` against the control's `artifact_hashes`, confirmed that the stored alert
fallback years equal the protocol list (2022), and recomputed the eight population counts of every fold, which equalled
the protocol. No `models.joblib` was opened. Thresholds, resamples, draw counts and arm probabilities were written and
hashed (`phase1.json`) before any evaluation label was read, and still had the recorded hashes after the evaluation. The
runner counted exactly 48 constituent fits.

## Method

Population: the evaluation windows of the adopted pipeline, one per HARP and hour, for 2014, 2015, 2016, 2017, 2022 and
2023 (78351, 70554, 43142, 19843, 65593 and 96991 windows). 2018 to 2021 are skipped by the adopted pipeline as
evaluation years; their windows enter training and calibration as in the control. 2022 is an alert fallback year of the
control.

Arms. `control`: the stored ensemble probabilities and stored thresholds of `artifacts/walk_forward_v2_20261112_r1`.
`refit_unchanged`: one refit of the unchanged walk-forward-v1 recipes on the 96 SHARP summaries and the full training
role, sigmoid calibration on the prior year, ensemble 0.45 logistic and 0.55 XGBoost. `bag3_member_<s>` (seed s in 1, 2,
3): the same refit on the HARP bootstrap resample of seed s of the training role; every training window of a drawn HARP
is kept as many times as its HARP is drawn, and an undrawn HARP contributes no window. `bag3`: the arithmetic mean of the
3 calibrated member probabilities, on the calibration role and on the evaluation role. Calibration and evaluation rows
are never resampled. Every arm gets its own watch threshold (prior-year window recall 0.90) and alert threshold
(prior-year precision 0.50, recall floor 0.10, fallback flag), selected once on the calibration-year probabilities;
member thresholds serve the noise band only.

Acceptance, identical to [`config/activity-history-v2.json`](../config/activity-history-v2.json): a candidate meets the
per-year primary acceptance when its alert precision is higher than the control, its missed positive runs are not above
the control and its window recall drops by at most 0.02. `all_year_primary`: this holds in all six years.
`cycle25_primary`: it holds in both 2022 and 2023. A candidate meets the goal against the control when
`all_year_primary` holds, or when `cycle25_primary` holds and the lower bound of the paired HARP-cluster bootstrap
interval of the precision difference (1000 draws, seed 24, 2.5 and 97.5 percent quantiles) is above 0 in both 2022 and
2023. `bag3` beats `refit_unchanged` in a year when the same three conditions hold with `refit_unchanged` in the place of
the control. `specific_goal`: `bag3` meets the goal against the control by a path and beats `refit_unchanged` in every
year of that path.

Reading rule, applied in this order: `B1_bagging_helps` if `bag3` meets `specific_goal`; otherwise `B2_refit_only` if
`bag3` or `refit_unchanged` meets the goal against the control; otherwise `B3_no_gain`.

Counts are overlapping hourly windows. A positive run is a contiguous group of positive windows of one HARP. An episode
is a contiguous group of alarm windows of one HARP. None of them is an independent event.

## Bootstrap resamples

Per year and member, drawn from the training HARP numbers and the seed only, before any fit. The full training role has
150935, 228635, 307980, 379962, 466206 and 496391 rows with 3161, 4616, 7129, 8638, 9141 and 9518 positives and 60, 93,
138, 167, 174 and 186 flaring HARPs (2014 to 2023). Between 36.1 and 37.6 percent of the training HARPs are out of bag
in each member.

| year | member | seed | training HARPs | distinct HARPs drawn | out-of-bag HARPs | flaring HARPs drawn | maximum draw count | bootstrap rows | bootstrap positives | bootstrap negatives | draw counts sha256 (12) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `bag3_member_1` | 1 | 1172 | 749 | 423 | 41 | 5 | 147886 | 3399 | 144487 | `3a176496c08d` |
| 2014 | `bag3_member_2` | 2 | 1172 | 737 | 435 | 36 | 7 | 145788 | 3567 | 142221 | `19351d8b00cd` |
| 2014 | `bag3_member_3` | 3 | 1172 | 742 | 430 | 39 | 5 | 151143 | 2726 | 148417 | `a78ae5eb69e7` |
| 2015 | `bag3_member_1` | 1 | 1763 | 1124 | 639 | 59 | 5 | 228220 | 4004 | 224216 | `71d552aba5f5` |
| 2015 | `bag3_member_2` | 2 | 1763 | 1112 | 651 | 55 | 6 | 227502 | 4525 | 222977 | `e40583fe7046` |
| 2015 | `bag3_member_3` | 3 | 1763 | 1117 | 646 | 54 | 6 | 226900 | 4289 | 222611 | `8b3123719b13` |
| 2016 | `bag3_member_1` | 1 | 2400 | 1511 | 889 | 95 | 6 | 311725 | 9495 | 302230 | `824ec9937f82` |
| 2016 | `bag3_member_2` | 2 | 2400 | 1503 | 897 | 85 | 6 | 304887 | 6596 | 298291 | `c0f1468a4299` |
| 2016 | `bag3_member_3` | 3 | 2400 | 1498 | 902 | 76 | 6 | 304066 | 6119 | 297947 | `70bd13c8f17b` |
| 2017 | `bag3_member_1` | 1 | 3000 | 1912 | 1088 | 111 | 6 | 377883 | 9213 | 368670 | `87acdb73cf9c` |
| 2017 | `bag3_member_2` | 2 | 3000 | 1909 | 1091 | 114 | 7 | 376426 | 9535 | 366891 | `86fd22866db9` |
| 2017 | `bag3_member_3` | 3 | 3000 | 1915 | 1085 | 107 | 6 | 376215 | 8940 | 367275 | `7193963adaf7` |
| 2022 | `bag3_member_1` | 1 | 3715 | 2345 | 1370 | 109 | 6 | 467214 | 8792 | 458422 | `dbd0301dab39` |
| 2022 | `bag3_member_2` | 2 | 3715 | 2352 | 1363 | 110 | 7 | 449515 | 9314 | 440201 | `983974c7a652` |
| 2022 | `bag3_member_3` | 3 | 3715 | 2332 | 1383 | 89 | 8 | 472286 | 8330 | 463956 | `83bf5be97949` |
| 2023 | `bag3_member_1` | 1 | 3970 | 2486 | 1484 | 111 | 8 | 482009 | 9522 | 472487 | `300becf549bb` |
| 2023 | `bag3_member_2` | 2 | 3970 | 2512 | 1458 | 120 | 6 | 505680 | 9716 | 495964 | `d3aadf4364ba` |
| 2023 | `bag3_member_3` | 3 | 3970 | 2503 | 1467 | 122 | 6 | 504329 | 9580 | 494749 | `35219455d149` |

## Alert tier

Precision is given with the delivered window recall and the missed positive runs. Intervals are HARP-cluster bootstrap
intervals. `fallback` marks an alert threshold selected by the best-precision fallback because prior-year precision 0.50
was unreachable.

| year | arm | fallback | threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | episode precision | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.4627 | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `refit_unchanged` | no | 0.4627 | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `bag3` | yes | 0.3931 | 728 | 387 | 1708 | 75528 | 0.2989 | [0.1029, 0.4710] | 0.6529 | [0.4123, 0.8309] | 0.9733 | 0.9689 | 1115 | 78 | 0.5769 | 24 | 64/88 |
| 2014 | `bag3_member_1` | no | 0.4143 | 666 | 288 | 1770 | 75627 | 0.2734 | [0.0966, 0.4383] | 0.6981 | [0.4325, 0.8650] | 0.9737 | 0.9689 | 954 | 87 | 0.6207 | 21 | 67/88 |
| 2014 | `bag3_member_2` | yes | 0.3179 | 815 | 624 | 1621 | 75291 | 0.3346 | [0.1310, 0.5009] | 0.5664 | [0.3293, 0.7476] | 0.9713 | 0.9689 | 1439 | 131 | 0.4122 | 27 | 61/88 |
| 2014 | `bag3_member_3` | yes | 0.4148 | 786 | 548 | 1650 | 75367 | 0.3227 | [0.1219, 0.4872] | 0.5892 | [0.3711, 0.7765] | 0.9719 | 0.9689 | 1334 | 93 | 0.6022 | 24 | 64/88 |
| 2015 | `control` | no | 0.2631 | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `refit_unchanged` | no | 0.2631 | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `bag3` | no | 0.2604 | 576 | 395 | 885 | 68698 | 0.3943 | [0.1905, 0.5483] | 0.5932 | [0.3936, 0.7636] | 0.9819 | 0.9793 | 971 | 79 | 0.5949 | 29 | 28/57 |
| 2015 | `bag3_member_1` | no | 0.2631 | 445 | 331 | 1016 | 68762 | 0.3046 | [0.1050, 0.4723] | 0.5735 | [0.2999, 0.7414] | 0.9809 | 0.9793 | 776 | 98 | 0.5000 | 30 | 27/57 |
| 2015 | `bag3_member_2` | no | 0.2774 | 480 | 387 | 981 | 68706 | 0.3285 | [0.1840, 0.4724] | 0.5536 | [0.3548, 0.7220] | 0.9806 | 0.9793 | 867 | 107 | 0.4486 | 27 | 30/57 |
| 2015 | `bag3_member_3` | no | 0.2729 | 556 | 406 | 905 | 68687 | 0.3806 | [0.1632, 0.5371] | 0.5780 | [0.3788, 0.7571] | 0.9814 | 0.9793 | 962 | 91 | 0.5714 | 30 | 27/57 |
| 2016 | `control` | no | 0.2564 | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `refit_unchanged` | no | 0.2564 | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `bag3` | no | 0.2658 | 88 | 110 | 126 | 42818 | 0.4112 | [0.0000, 0.7356] | 0.4444 | [0.0000, 0.5696] | 0.9945 | 0.9950 | 198 | 23 | 0.2609 | 6 | 2/8 |
| 2016 | `bag3_member_1` | no | 0.2838 | 69 | 90 | 145 | 42838 | 0.3224 | [0.0000, 0.5172] | 0.4340 | [0.0000, 0.6400] | 0.9946 | 0.9950 | 159 | 39 | 0.4103 | 5 | 3/8 |
| 2016 | `bag3_member_2` | no | 0.2766 | 85 | 90 | 129 | 42838 | 0.3972 | [0.0000, 0.7816] | 0.4857 | [0.0000, 0.5645] | 0.9949 | 0.9950 | 175 | 20 | 0.3000 | 5 | 3/8 |
| 2016 | `bag3_member_3` | no | 0.3076 | 71 | 136 | 143 | 42792 | 0.3318 | [0.0000, 0.5862] | 0.3430 | [0.0000, 0.9524] | 0.9935 | 0.9950 | 207 | 25 | 0.4000 | 6 | 2/8 |
| 2017 | `control` | no | 0.4145 | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `refit_unchanged` | no | 0.4146 | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `bag3` | no | 0.4018 | 163 | 12 | 102 | 19566 | 0.6151 | [0.0000, 0.8217] | 0.9314 | [0.0000, 1.0000] | 0.9943 | 0.9866 | 175 | 9 | 0.8889 | 3 | 3/6 |
| 2017 | `bag3_member_1` | yes | 0.3508 | 170 | 28 | 95 | 19550 | 0.6415 | [0.0465, 0.8854] | 0.8586 | [0.0000, 0.9893] | 0.9938 | 0.9866 | 198 | 17 | 0.4118 | 4 | 2/6 |
| 2017 | `bag3_member_2` | yes | 0.4266 | 182 | 19 | 83 | 19559 | 0.6868 | [0.0000, 0.8790] | 0.9055 | [0.0000, 0.9834] | 0.9949 | 0.9866 | 201 | 13 | 0.4615 | 3 | 3/6 |
| 2017 | `bag3_member_3` | no | 0.5171 | 136 | 1 | 129 | 19577 | 0.5132 | [0.0000, 0.7325] | 0.9927 | [0.9545, 1.0000] | 0.9934 | 0.9866 | 137 | 5 | 1.0000 | 3 | 3/6 |
| 2022 | `control` | yes | 0.1570 | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `refit_unchanged` | yes | 0.1570 | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `bag3` | yes | 0.1363 | 1100 | 1405 | 1090 | 61998 | 0.5023 | [0.3678, 0.6152] | 0.4391 | [0.3299, 0.5532] | 0.9620 | 0.9666 | 2505 | 168 | 0.3393 | 48 | 24/72 |
| 2022 | `bag3_member_1` | yes | 0.1377 | 1051 | 1316 | 1139 | 62087 | 0.4799 | [0.3477, 0.5876] | 0.4440 | [0.3266, 0.5628] | 0.9626 | 0.9666 | 2367 | 202 | 0.2871 | 44 | 28/72 |
| 2022 | `bag3_member_2` | yes | 0.1517 | 1022 | 1211 | 1168 | 62192 | 0.4667 | [0.3384, 0.5689] | 0.4577 | [0.3380, 0.5822] | 0.9637 | 0.9666 | 2233 | 192 | 0.3802 | 47 | 25/72 |
| 2022 | `bag3_member_3` | yes | 0.1664 | 1023 | 1136 | 1167 | 62267 | 0.4671 | [0.3322, 0.5781] | 0.4738 | [0.3568, 0.5956] | 0.9649 | 0.9666 | 2159 | 160 | 0.3375 | 45 | 27/72 |
| 2023 | `control` | no | 0.2689 | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `refit_unchanged` | no | 0.2689 | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `bag3` | no | 0.2810 | 1387 | 1805 | 2704 | 91095 | 0.3390 | [0.2448, 0.4195] | 0.4345 | [0.3474, 0.5270] | 0.9535 | 0.9578 | 3192 | 285 | 0.4000 | 79 | 80/159 |
| 2023 | `bag3_member_1` | no | 0.2999 | 1309 | 1760 | 2782 | 91140 | 0.3200 | [0.2364, 0.3942] | 0.4265 | [0.3495, 0.5098] | 0.9532 | 0.9578 | 3069 | 354 | 0.4237 | 82 | 77/159 |
| 2023 | `bag3_member_2` | no | 0.2777 | 1349 | 1595 | 2742 | 91305 | 0.3297 | [0.2339, 0.4165] | 0.4582 | [0.3692, 0.5617] | 0.9553 | 0.9578 | 2944 | 314 | 0.4299 | 77 | 82/159 |
| 2023 | `bag3_member_3` | no | 0.3126 | 1151 | 1593 | 2940 | 91307 | 0.2813 | [0.1967, 0.3617] | 0.4195 | [0.3237, 0.5312] | 0.9533 | 0.9578 | 2744 | 291 | 0.4399 | 71 | 88/159 |

## Acceptance

`precision difference` is candidate minus control. `recall drop` is control recall minus candidate recall; a negative
value is a gain. The interval is the paired HARP-cluster bootstrap interval of the precision difference. A draw without
any alert window of either arm is skipped; in 2017 982 (`refit_unchanged`) and 949 (`bag3`) of the 1000 draws could be
used. The `refit_unchanged` intervals are [0.0000, 0.0000] because its alert windows equal those of the control.

| year | candidate | control fallback | candidate fallback | control precision | candidate precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs control | missed runs candidate | precision higher | missed runs not above | recall drop at most 0.02 | per-year primary met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `refit_unchanged` | no | no | 0.6825 | 0.6825 | 0.0000 | [0.0000, 0.0000] | 1000 | 0.0000 | 66 | 66 | no | yes | yes | no |
| 2014 | `bag3` | no | yes | 0.6825 | 0.6529 | -0.0296 | [-0.0880, 0.0317] | 1000 | -0.0164 | 66 | 64 | no | yes | yes | no |
| 2015 | `refit_unchanged` | no | no | 0.5439 | 0.5439 | 0.0000 | [0.0000, 0.0000] | 1000 | 0.0000 | 27 | 27 | no | yes | yes | no |
| 2015 | `bag3` | no | no | 0.5439 | 0.5932 | 0.0493 | [-0.0105, 0.1230] | 1000 | -0.0212 | 27 | 28 | yes | no | yes | no |
| 2016 | `refit_unchanged` | no | no | 0.4631 | 0.4631 | 0.0000 | [0.0000, 0.0000] | 1000 | 0.0000 | 3 | 3 | no | yes | yes | no |
| 2016 | `bag3` | no | no | 0.4631 | 0.4444 | -0.0186 | [-0.0930, 0.0549] | 1000 | 0.0280 | 3 | 2 | no | yes | no | no |
| 2017 | `refit_unchanged` | no | no | 0.8676 | 0.8676 | 0.0000 | [0.0000, 0.0000] | 982 | 0.0000 | 3 | 3 | no | yes | yes | no |
| 2017 | `bag3` | no | no | 0.8676 | 0.9314 | 0.0638 | [-0.0263, 0.2049] | 949 | 0.0528 | 3 | 3 | yes | yes | no | no |
| 2022 | `refit_unchanged` | yes | yes | 0.4727 | 0.4727 | 0.0000 | [0.0000, 0.0000] | 1000 | 0.0000 | 32 | 32 | no | yes | yes | no |
| 2022 | `bag3` | yes | yes | 0.4727 | 0.4391 | -0.0336 | [-0.0713, -0.0084] | 1000 | -0.0201 | 32 | 24 | no | yes | yes | no |
| 2023 | `refit_unchanged` | no | no | 0.4263 | 0.4263 | 0.0000 | [0.0000, 0.0000] | 1000 | 0.0000 | 68 | 68 | no | yes | yes | no |
| 2023 | `bag3` | no | no | 0.4263 | 0.4345 | 0.0083 | [-0.0145, 0.0319] | 1000 | 0.0489 | 68 | 80 | yes | no | no | no |

`bag3` against `refit_unchanged`, each at its own prior-year thresholds:

| year | `refit_unchanged` fallback | `bag3` fallback | `refit_unchanged` precision | `bag3` precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs `refit_unchanged` | missed runs `bag3` | beats `refit_unchanged` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | yes | 0.6825 | 0.6529 | -0.0296 | [-0.0880, 0.0317] | 1000 | -0.0164 | 66 | 64 | no |
| 2015 | no | no | 0.5439 | 0.5932 | 0.0493 | [-0.0105, 0.1230] | 1000 | -0.0212 | 27 | 28 | no |
| 2016 | no | no | 0.4631 | 0.4444 | -0.0186 | [-0.0930, 0.0549] | 1000 | 0.0280 | 3 | 2 | no |
| 2017 | no | no | 0.8676 | 0.9314 | 0.0638 | [-0.0263, 0.2049] | 949 | 0.0528 | 3 | 3 | no |
| 2022 | yes | yes | 0.4727 | 0.4391 | -0.0336 | [-0.0713, -0.0084] | 1000 | -0.0201 | 32 | 24 | no |
| 2023 | no | no | 0.4263 | 0.4345 | 0.0083 | [-0.0145, 0.0319] | 1000 | 0.0489 | 68 | 80 | no |

| candidate | years meeting per-year primary | all_year_primary | cycle25_primary | bootstrap lower bound above 0 in 2022 and 2023 | goal met against control | years beating `refit_unchanged` | alert fallback years | years with alert precision at least 0.50 (secondary) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  |  | 2022 | 2014, 2015, 2017 |
| `refit_unchanged` | none | no | no | no | no |  | 2022 | 2014, 2015, 2017 |
| `bag3` | none | no | no | no | no | none | 2014, 2022 | 2014, 2015, 2017 |
| `bag3_member_1` |  |  |  |  |  |  | 2017, 2022 | 2014, 2015, 2017 |
| `bag3_member_2` |  |  |  |  |  |  | 2014, 2017, 2022 | 2014, 2015, 2017 |
| `bag3_member_3` |  |  |  |  |  |  | 2014, 2022 | 2014, 2015, 2017 |

## Refit-noise band (descriptive)

Reported, not judged (`noise_band.csv`). Per year the alert precision of `refit_unchanged` and of each member at its own
prior-year thresholds, their minimum and maximum, the share of evaluation windows on which these four arms do not all
agree on an alert, and the mean absolute deviation of the member probabilities from their mean. `bag3` and `control`
are shown for reference. The band width (maximum minus minimum) is 0.1317, 0.0341, 0.1427, 0.1341, 0.0298 and 0.0387
(2014 to 2023). The members see only about 63 percent of the distinct training HARPs each, so this band mixes refit noise
with resampling variation and is wider than the variation of a full-data refit alone.

| year | `refit_unchanged` | `bag3_member_1` | `bag3_member_2` | `bag3_member_3` | band minimum | band maximum | `bag3` | `control` | alert disagreement share | member probability mean absolute deviation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 0.6825 | 0.6981 | 0.5664 | 0.5892 | 0.5664 | 0.6981 | 0.6529 | 0.6825 | 0.0129 | 0.005172 |
| 2015 | 0.5439 | 0.5735 | 0.5536 | 0.5780 | 0.5439 | 0.5780 | 0.5932 | 0.5439 | 0.0135 | 0.003811 |
| 2016 | 0.4631 | 0.4340 | 0.4857 | 0.3430 | 0.3430 | 0.4857 | 0.4444 | 0.4631 | 0.0054 | 0.002315 |
| 2017 | 0.8676 | 0.8586 | 0.9055 | 0.9927 | 0.8586 | 0.9927 | 0.9314 | 0.8676 | 0.0049 | 0.002481 |
| 2022 | 0.4727 | 0.4440 | 0.4577 | 0.4738 | 0.4440 | 0.4738 | 0.4391 | 0.4727 | 0.0206 | 0.003612 |
| 2023 | 0.4263 | 0.4265 | 0.4582 | 0.4195 | 0.4195 | 0.4582 | 0.4345 | 0.4263 | 0.0264 | 0.005911 |

## Ranking and origin of alert false positives (descriptive)

Average precision, region AP and within-flaring-HARP AP use evaluation labels and are descriptive. `precision at control
recall` is the arm's precision at the evaluation-year threshold that delivers the control's alert recall: an oracle
description that uses evaluation labels and is never deployable. `bag3` has a higher average precision than the control
in 2015, 2017 and 2022 and a lower one in 2014, 2016 and 2023; its oracle precision at the control recall is higher in
2015 (0.6035) and 2017 (0.9267) and lower in the other four years.

| year | arm | average precision | region AP | within-flaring-HARP AP | alert FP windows | alert FP share from never-flaring HARPs | alert FP share within 72 h of a positive window | precision at control recall (oracle) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 0.5015 | 0.7600 | 0.5528 | 320 | 0.1437 | 0.7063 | 0.6825 |
| 2014 | `refit_unchanged` | 0.5015 | 0.7600 | 0.5528 | 320 | 0.1437 | 0.7063 | 0.6846 |
| 2014 | `bag3` | 0.4993 | 0.7526 | 0.5504 | 387 | 0.1214 | 0.6977 | 0.6667 |
| 2014 | `bag3_member_1` | 0.4835 | 0.7573 | 0.5393 | 288 | 0.1424 | 0.7188 | 0.6964 |
| 2014 | `bag3_member_2` | 0.4695 | 0.7253 | 0.5272 | 624 | 0.1010 | 0.7468 | 0.6442 |
| 2014 | `bag3_member_3` | 0.4964 | 0.7554 | 0.5463 | 548 | 0.1405 | 0.6934 | 0.6221 |
| 2015 | `control` | 0.4823 | 0.8264 | 0.5331 | 457 | 0.0853 | 0.8249 | 0.5439 |
| 2015 | `refit_unchanged` | 0.4823 | 0.8264 | 0.5331 | 457 | 0.0853 | 0.8249 | 0.5439 |
| 2015 | `bag3` | 0.5004 | 0.8065 | 0.5536 | 395 | 0.0582 | 0.8810 | 0.6035 |
| 2015 | `bag3_member_1` | 0.4621 | 0.7807 | 0.5283 | 331 | 0.1390 | 0.7311 | 0.5401 |
| 2015 | `bag3_member_2` | 0.4547 | 0.7787 | 0.5200 | 387 | 0.1214 | 0.7933 | 0.5286 |
| 2015 | `bag3_member_3` | 0.5069 | 0.7968 | 0.5608 | 406 | 0.0517 | 0.8818 | 0.5779 |
| 2016 | `control` | 0.4060 | 0.6333 | 0.4853 | 109 | 0.2569 | 0.5688 | 0.4631 |
| 2016 | `refit_unchanged` | 0.4060 | 0.6333 | 0.4853 | 109 | 0.2569 | 0.5688 | 0.4631 |
| 2016 | `bag3` | 0.3985 | 0.8125 | 0.4496 | 110 | 0.1545 | 0.5273 | 0.4069 |
| 2016 | `bag3_member_1` | 0.3304 | 0.8026 | 0.4051 | 90 | 0.1444 | 0.6111 | 0.3900 |
| 2016 | `bag3_member_2` | 0.4033 | 0.6326 | 0.4967 | 90 | 0.2556 | 0.5333 | 0.4159 |
| 2016 | `bag3_member_3` | 0.3672 | 0.8167 | 0.4070 | 136 | 0.0074 | 0.4779 | 0.3208 |
| 2017 | `control` | 0.7975 | 1.0000 | 0.8727 | 27 | 0.1111 | 0.8889 | 0.8676 |
| 2017 | `refit_unchanged` | 0.7975 | 1.0000 | 0.8727 | 27 | 0.1111 | 0.8889 | 0.8762 |
| 2017 | `bag3` | 0.8082 | 1.0000 | 0.8784 | 12 | 0.0000 | 1.0000 | 0.9267 |
| 2017 | `bag3_member_1` | 0.7768 | 0.9167 | 0.8658 | 28 | 0.1786 | 0.8214 | 0.7973 |
| 2017 | `bag3_member_2` | 0.8177 | 0.7917 | 0.8822 | 19 | 0.4211 | 0.5789 | 0.9415 |
| 2017 | `bag3_member_3` | 0.7842 | 1.0000 | 0.8745 | 1 | 0.0000 | 1.0000 | 0.8082 |
| 2022 | `control` | 0.4622 | 0.8315 | 0.4968 | 1178 | 0.0823 | 0.7139 | 0.4727 |
| 2022 | `refit_unchanged` | 0.4622 | 0.8315 | 0.4968 | 1178 | 0.0823 | 0.7139 | 0.4752 |
| 2022 | `bag3` | 0.4803 | 0.8259 | 0.5193 | 1405 | 0.1473 | 0.6584 | 0.4648 |
| 2022 | `bag3_member_1` | 0.4737 | 0.8195 | 0.5132 | 1316 | 0.1322 | 0.6444 | 0.4391 |
| 2022 | `bag3_member_2` | 0.4456 | 0.8394 | 0.4917 | 1211 | 0.1734 | 0.6499 | 0.4469 |
| 2022 | `bag3_member_3` | 0.4869 | 0.8171 | 0.5267 | 1136 | 0.0977 | 0.7342 | 0.4615 |
| 2023 | `control` | 0.3626 | 0.8655 | 0.4057 | 2136 | 0.1320 | 0.7561 | 0.4263 |
| 2023 | `refit_unchanged` | 0.3626 | 0.8655 | 0.4057 | 2136 | 0.1320 | 0.7561 | 0.4263 |
| 2023 | `bag3` | 0.3563 | 0.8606 | 0.4006 | 1805 | 0.1313 | 0.7651 | 0.4164 |
| 2023 | `bag3_member_1` | 0.3532 | 0.8589 | 0.4001 | 1760 | 0.1392 | 0.7517 | 0.4101 |
| 2023 | `bag3_member_2` | 0.3562 | 0.8640 | 0.3990 | 1595 | 0.1072 | 0.7743 | 0.4386 |
| 2023 | `bag3_member_3` | 0.3371 | 0.8440 | 0.3855 | 1593 | 0.1481 | 0.7577 | 0.3931 |

Alert false-positive direction shares (72 hours) and alert delay in hours from the start of an alarmed positive run to its
first alert window, descriptive:

| year | arm | early | lingering | between | flaring_harp_other | never_flaring_harp | median alert delay (h) | maximum alert delay (h) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 0.1969 | 0.1875 | 0.3219 | 0.1500 | 0.1437 | 1.5000 | 28.0000 |
| 2014 | `refit_unchanged` | 0.1969 | 0.1875 | 0.3219 | 0.1500 | 0.1437 | 1.5000 | 28.0000 |
| 2014 | `bag3` | 0.1447 | 0.2506 | 0.3023 | 0.1809 | 0.1214 | 0.5000 | 37.0000 |
| 2014 | `bag3_member_1` | 0.2222 | 0.2083 | 0.2882 | 0.1389 | 0.1424 | 1.0000 | 38.0000 |
| 2014 | `bag3_member_2` | 0.1843 | 0.3798 | 0.1827 | 0.1522 | 0.1010 | 0.0000 | 25.0000 |
| 2014 | `bag3_member_3` | 0.1277 | 0.2409 | 0.3248 | 0.1661 | 0.1405 | 0.0000 | 39.0000 |
| 2015 | `control` | 0.1860 | 0.3873 | 0.2516 | 0.0897 | 0.0853 | 0.0000 | 30.0000 |
| 2015 | `refit_unchanged` | 0.1860 | 0.3873 | 0.2516 | 0.0897 | 0.0853 | 0.0000 | 30.0000 |
| 2015 | `bag3` | 0.2051 | 0.3696 | 0.3063 | 0.0608 | 0.0582 | 0.0000 | 28.0000 |
| 2015 | `bag3_member_1` | 0.1752 | 0.2749 | 0.2810 | 0.1299 | 0.1390 | 7.0000 | 23.0000 |
| 2015 | `bag3_member_2` | 0.2558 | 0.3566 | 0.1809 | 0.0853 | 0.1214 | 0.0000 | 27.0000 |
| 2015 | `bag3_member_3` | 0.1700 | 0.3768 | 0.3350 | 0.0665 | 0.0517 | 0.0000 | 35.0000 |
| 2016 | `control` | 0.0000 | 0.4862 | 0.0826 | 0.1743 | 0.2569 | 1.0000 | 14.0000 |
| 2016 | `refit_unchanged` | 0.0000 | 0.4862 | 0.0826 | 0.1743 | 0.2569 | 1.0000 | 14.0000 |
| 2016 | `bag3` | 0.0273 | 0.4182 | 0.0818 | 0.3182 | 0.1545 | 6.5000 | 26.0000 |
| 2016 | `bag3_member_1` | 0.0333 | 0.4778 | 0.1000 | 0.2444 | 0.1444 | 1.0000 | 12.0000 |
| 2016 | `bag3_member_2` | 0.0000 | 0.4333 | 0.1000 | 0.2111 | 0.2556 | 1.0000 | 15.0000 |
| 2016 | `bag3_member_3` | 0.1176 | 0.3235 | 0.0368 | 0.5147 | 0.0074 | 2.5000 | 20.0000 |
| 2017 | `control` | 0.0000 | 0.8889 | 0.0000 | 0.0000 | 0.1111 | 2.0000 | 21.0000 |
| 2017 | `refit_unchanged` | 0.0000 | 0.8889 | 0.0000 | 0.0000 | 0.1111 | 2.0000 | 21.0000 |
| 2017 | `bag3` | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 2.0000 | 26.0000 |
| 2017 | `bag3_member_1` | 0.0000 | 0.8214 | 0.0000 | 0.0000 | 0.1786 | 3.0000 | 36.0000 |
| 2017 | `bag3_member_2` | 0.0000 | 0.5789 | 0.0000 | 0.0000 | 0.4211 | 2.0000 | 21.0000 |
| 2017 | `bag3_member_3` | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 2.0000 | 36.0000 |
| 2022 | `control` | 0.1528 | 0.3132 | 0.2479 | 0.2037 | 0.0823 | 0.0000 | 35.0000 |
| 2022 | `refit_unchanged` | 0.1528 | 0.3132 | 0.2479 | 0.2037 | 0.0823 | 0.0000 | 35.0000 |
| 2022 | `bag3` | 0.1488 | 0.2890 | 0.2206 | 0.1943 | 0.1473 | 0.5000 | 35.0000 |
| 2022 | `bag3_member_1` | 0.1725 | 0.2538 | 0.2181 | 0.2234 | 0.1322 | 0.0000 | 30.0000 |
| 2022 | `bag3_member_2` | 0.1396 | 0.3361 | 0.1742 | 0.1767 | 0.1734 | 1.0000 | 38.0000 |
| 2022 | `bag3_member_3` | 0.1646 | 0.3063 | 0.2632 | 0.1681 | 0.0977 | 1.0000 | 35.0000 |
| 2023 | `control` | 0.2289 | 0.3305 | 0.1966 | 0.1119 | 0.1320 | 0.0000 | 44.0000 |
| 2023 | `refit_unchanged` | 0.2289 | 0.3305 | 0.1966 | 0.1119 | 0.1320 | 0.0000 | 44.0000 |
| 2023 | `bag3` | 0.2033 | 0.3546 | 0.2072 | 0.1036 | 0.1313 | 1.0000 | 39.0000 |
| 2023 | `bag3_member_1` | 0.2062 | 0.3670 | 0.1784 | 0.1091 | 0.1392 | 1.0000 | 32.0000 |
| 2023 | `bag3_member_2` | 0.1925 | 0.3674 | 0.2144 | 0.1185 | 0.1072 | 0.0000 | 44.0000 |
| 2023 | `bag3_member_3` | 0.2028 | 0.3490 | 0.2059 | 0.0942 | 0.1481 | 1.0000 | 37.0000 |

## Watch tier

Each arm at its own prior-year watch threshold. No watch threshold is a fallback. Watch-tier accuracy is below the
always-negative accuracy for every arm in every year.

| year | arm | fallback | threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | episode precision | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0.0311 | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `refit_unchanged` | no | 0.0311 | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `bag3` | no | 0.0307 | 2166 | 9858 | 270 | 66057 | 0.8892 | [0.8209, 0.9378] | 0.1801 | [0.1238, 0.2450] | 0.8707 | 0.9689 | 12024 | 513 | 0.1442 | 81 | 7/88 |
| 2014 | `bag3_member_1` | no | 0.0258 | 2199 | 10911 | 237 | 65004 | 0.9027 | [0.8400, 0.9468] | 0.1677 | [0.1155, 0.2281] | 0.8577 | 0.9689 | 13110 | 585 | 0.1214 | 84 | 4/88 |
| 2014 | `bag3_member_2` | no | 0.0300 | 2108 | 9854 | 328 | 66061 | 0.8654 | [0.7899, 0.9198] | 0.1762 | [0.1188, 0.2394] | 0.8700 | 0.9689 | 11962 | 590 | 0.1373 | 81 | 7/88 |
| 2014 | `bag3_member_3` | no | 0.0233 | 2208 | 11518 | 228 | 64397 | 0.9064 | [0.8411, 0.9513] | 0.1609 | [0.1100, 0.2201] | 0.8501 | 0.9689 | 13726 | 629 | 0.1145 | 82 | 6/88 |
| 2015 | `control` | no | 0.0364 | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `refit_unchanged` | no | 0.0364 | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `bag3` | no | 0.0399 | 1388 | 7646 | 73 | 61447 | 0.9500 | [0.8781, 0.9953] | 0.1536 | [0.0946, 0.2121] | 0.8906 | 0.9793 | 9034 | 421 | 0.1021 | 55 | 2/57 |
| 2015 | `bag3_member_1` | no | 0.0246 | 1423 | 12085 | 38 | 57008 | 0.9740 | [0.9276, 0.9978] | 0.1053 | [0.0635, 0.1513] | 0.8282 | 0.9793 | 13508 | 579 | 0.0743 | 56 | 1/57 |
| 2015 | `bag3_member_2` | no | 0.0393 | 1384 | 7246 | 77 | 61847 | 0.9473 | [0.8774, 0.9910] | 0.1604 | [0.0997, 0.2202] | 0.8962 | 0.9793 | 8630 | 552 | 0.0815 | 55 | 2/57 |
| 2015 | `bag3_member_3` | no | 0.0366 | 1384 | 7892 | 77 | 61201 | 0.9473 | [0.8757, 0.9904] | 0.1492 | [0.0923, 0.2063] | 0.8871 | 0.9793 | 9276 | 547 | 0.0878 | 56 | 1/57 |
| 2016 | `control` | no | 0.0471 | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `refit_unchanged` | no | 0.0471 | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `bag3` | no | 0.0492 | 193 | 1796 | 21 | 41132 | 0.9019 | [0.2727, 1.0000] | 0.0970 | [0.0000, 0.1776] | 0.9579 | 0.9950 | 1989 | 145 | 0.0483 | 8 | 0/8 |
| 2016 | `bag3_member_1` | no | 0.0510 | 200 | 1642 | 14 | 41286 | 0.9346 | [0.4091, 1.0000] | 0.1086 | [0.0000, 0.1941] | 0.9616 | 0.9950 | 1842 | 164 | 0.0488 | 8 | 0/8 |
| 2016 | `bag3_member_2` | no | 0.0453 | 198 | 1888 | 16 | 41040 | 0.9252 | [0.5455, 1.0000] | 0.0949 | [0.0000, 0.1707] | 0.9559 | 0.9950 | 2086 | 213 | 0.0329 | 8 | 0/8 |
| 2016 | `bag3_member_3` | no | 0.0450 | 191 | 2085 | 23 | 40843 | 0.8925 | [0.1818, 1.0000] | 0.0839 | [0.0000, 0.1581] | 0.9511 | 0.9950 | 2276 | 176 | 0.0284 | 8 | 0/8 |
| 2017 | `control` | no | 0.0270 | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `refit_unchanged` | no | 0.0270 | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `bag3` | no | 0.0344 | 242 | 937 | 23 | 18641 | 0.9132 | [0.7538, 1.0000] | 0.2053 | [0.0000, 0.5145] | 0.9516 | 0.9866 | 1179 | 60 | 0.0833 | 5 | 1/6 |
| 2017 | `bag3_member_1` | no | 0.0396 | 243 | 926 | 22 | 18652 | 0.9170 | [0.7692, 1.0000] | 0.2079 | [0.0000, 0.5219] | 0.9522 | 0.9866 | 1169 | 73 | 0.0685 | 5 | 1/6 |
| 2017 | `bag3_member_2` | no | 0.0286 | 242 | 969 | 23 | 18609 | 0.9132 | [0.7538, 1.0000] | 0.1998 | [0.0000, 0.4783] | 0.9500 | 0.9866 | 1211 | 72 | 0.0694 | 5 | 1/6 |
| 2017 | `bag3_member_3` | no | 0.0307 | 243 | 949 | 22 | 18629 | 0.9170 | [0.7538, 1.0000] | 0.2039 | [0.0000, 0.5033] | 0.9511 | 0.9866 | 1192 | 71 | 0.0845 | 5 | 1/6 |
| 2022 | `control` | no | 0.0183 | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `refit_unchanged` | no | 0.0183 | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `bag3` | no | 0.0222 | 2011 | 10648 | 179 | 52755 | 0.9183 | [0.8432, 0.9697] | 0.1589 | [0.1105, 0.2144] | 0.8349 | 0.9666 | 12659 | 515 | 0.0971 | 67 | 5/72 |
| 2022 | `bag3_member_1` | no | 0.0179 | 2043 | 12223 | 147 | 51180 | 0.9329 | [0.8594, 0.9809] | 0.1432 | [0.0993, 0.1927] | 0.8114 | 0.9666 | 14266 | 674 | 0.0757 | 67 | 5/72 |
| 2022 | `bag3_member_2` | no | 0.0227 | 1987 | 10229 | 203 | 53174 | 0.9073 | [0.8327, 0.9593] | 0.1627 | [0.1138, 0.2184] | 0.8410 | 0.9666 | 12216 | 490 | 0.1061 | 66 | 6/72 |
| 2022 | `bag3_member_3` | no | 0.0191 | 2019 | 11837 | 171 | 51566 | 0.9219 | [0.8456, 0.9748] | 0.1457 | [0.1008, 0.1974] | 0.8169 | 0.9666 | 13856 | 620 | 0.0790 | 66 | 6/72 |
| 2023 | `control` | no | 0.0405 | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `refit_unchanged` | no | 0.0405 | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `bag3` | no | 0.0415 | 3729 | 16081 | 362 | 76819 | 0.9115 | [0.8595, 0.9511] | 0.1882 | [0.1525, 0.2247] | 0.8305 | 0.9578 | 19810 | 716 | 0.1690 | 149 | 10/159 |
| 2023 | `bag3_member_1` | no | 0.0427 | 3704 | 16591 | 387 | 76309 | 0.9054 | [0.8521, 0.9459] | 0.1825 | [0.1469, 0.2172] | 0.8250 | 0.9578 | 20295 | 849 | 0.1496 | 150 | 9/159 |
| 2023 | `bag3_member_2` | no | 0.0370 | 3744 | 16483 | 347 | 76417 | 0.9152 | [0.8629, 0.9558] | 0.1851 | [0.1494, 0.2211] | 0.8265 | 0.9578 | 20227 | 741 | 0.1619 | 149 | 10/159 |
| 2023 | `bag3_member_3` | no | 0.0366 | 3735 | 16779 | 356 | 76121 | 0.9130 | [0.8612, 0.9529] | 0.1821 | [0.1471, 0.2175] | 0.8233 | 0.9578 | 20514 | 837 | 0.1493 | 152 | 7/159 |

## Selected thresholds

Selected once per arm, year and tier on the calibration-year probabilities, written and hashed before any evaluation
label was read. `prior-year recall` and `prior-year precision` are the calibration-year values at the threshold.

| year | arm | tier | threshold | prior-year recall | prior-year precision | fallback |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `watch` | 0.0311 |  |  | no |
| 2014 | `control` | `alert` | 0.4627 | 0.1326 | 0.5000 | no |
| 2014 | `refit_unchanged` | `watch` | 0.0311 |  |  | no |
| 2014 | `refit_unchanged` | `alert` | 0.4627 | 0.1326 | 0.5000 | no |
| 2014 | `bag3` | `watch` | 0.0307 |  |  | no |
| 2014 | `bag3` | `alert` | 0.3931 | 0.1368 | 0.4738 | yes |
| 2014 | `bag3_member_1` | `watch` | 0.0258 |  |  | no |
| 2014 | `bag3_member_1` | `alert` | 0.4143 | 0.1402 | 0.5000 | no |
| 2014 | `bag3_member_2` | `watch` | 0.0300 |  |  | no |
| 2014 | `bag3_member_2` | `alert` | 0.3179 | 0.2041 | 0.4329 | yes |
| 2014 | `bag3_member_3` | `watch` | 0.0233 |  |  | no |
| 2014 | `bag3_member_3` | `alert` | 0.4148 | 0.1471 | 0.4632 | yes |
| 2015 | `control` | `watch` | 0.0364 |  |  | no |
| 2015 | `control` | `alert` | 0.2631 | 0.4906 | 0.5000 | no |
| 2015 | `refit_unchanged` | `watch` | 0.0364 |  |  | no |
| 2015 | `refit_unchanged` | `alert` | 0.2631 | 0.4906 | 0.5000 | no |
| 2015 | `bag3` | `watch` | 0.0399 |  |  | no |
| 2015 | `bag3` | `alert` | 0.2604 | 0.4598 | 0.5000 | no |
| 2015 | `bag3_member_1` | `watch` | 0.0246 |  |  | no |
| 2015 | `bag3_member_1` | `alert` | 0.2631 | 0.4253 | 0.5000 | no |
| 2015 | `bag3_member_2` | `watch` | 0.0393 |  |  | no |
| 2015 | `bag3_member_2` | `alert` | 0.2774 | 0.4331 | 0.5000 | no |
| 2015 | `bag3_member_3` | `watch` | 0.0366 |  |  | no |
| 2015 | `bag3_member_3` | `alert` | 0.2729 | 0.4306 | 0.5000 | no |
| 2016 | `control` | `watch` | 0.0471 |  |  | no |
| 2016 | `control` | `alert` | 0.2564 | 0.4969 | 0.5000 | no |
| 2016 | `refit_unchanged` | `watch` | 0.0471 |  |  | no |
| 2016 | `refit_unchanged` | `alert` | 0.2564 | 0.4969 | 0.5000 | no |
| 2016 | `bag3` | `watch` | 0.0492 |  |  | no |
| 2016 | `bag3` | `alert` | 0.2658 | 0.4853 | 0.5000 | no |
| 2016 | `bag3_member_1` | `watch` | 0.0510 |  |  | no |
| 2016 | `bag3_member_1` | `alert` | 0.2838 | 0.4668 | 0.5000 | no |
| 2016 | `bag3_member_2` | `watch` | 0.0453 |  |  | no |
| 2016 | `bag3_member_2` | `alert` | 0.2766 | 0.4798 | 0.5000 | no |
| 2016 | `bag3_member_3` | `watch` | 0.0450 |  |  | no |
| 2016 | `bag3_member_3` | `alert` | 0.3076 | 0.3723 | 0.5000 | no |
| 2017 | `control` | `watch` | 0.0270 |  |  | no |
| 2017 | `control` | `alert` | 0.4145 | 0.2196 | 0.5000 | no |
| 2017 | `refit_unchanged` | `watch` | 0.0270 |  |  | no |
| 2017 | `refit_unchanged` | `alert` | 0.4146 | 0.2196 | 0.5000 | no |
| 2017 | `bag3` | `watch` | 0.0344 |  |  | no |
| 2017 | `bag3` | `alert` | 0.4018 | 0.1729 | 0.5000 | no |
| 2017 | `bag3_member_1` | `watch` | 0.0396 |  |  | no |
| 2017 | `bag3_member_1` | `alert` | 0.3508 | 0.1776 | 0.4419 | yes |
| 2017 | `bag3_member_2` | `watch` | 0.0286 |  |  | no |
| 2017 | `bag3_member_2` | `alert` | 0.4266 | 0.1028 | 0.4681 | yes |
| 2017 | `bag3_member_3` | `watch` | 0.0307 |  |  | no |
| 2017 | `bag3_member_3` | `alert` | 0.5171 | 0.1402 | 0.5000 | no |
| 2022 | `control` | `watch` | 0.0183 |  |  | no |
| 2022 | `control` | `alert` | 0.1570 | 0.2361 | 0.1996 | yes |
| 2022 | `refit_unchanged` | `watch` | 0.0183 |  |  | no |
| 2022 | `refit_unchanged` | `alert` | 0.1570 | 0.2361 | 0.1996 | yes |
| 2022 | `bag3` | `watch` | 0.0222 |  |  | no |
| 2022 | `bag3` | `alert` | 0.1363 | 0.3103 | 0.2049 | yes |
| 2022 | `bag3_member_1` | `watch` | 0.0179 |  |  | no |
| 2022 | `bag3_member_1` | `alert` | 0.1377 | 0.2759 | 0.1831 | yes |
| 2022 | `bag3_member_2` | `watch` | 0.0227 |  |  | no |
| 2022 | `bag3_member_2` | `alert` | 0.1517 | 0.3236 | 0.2302 | yes |
| 2022 | `bag3_member_3` | `watch` | 0.0191 |  |  | no |
| 2022 | `bag3_member_3` | `alert` | 0.1664 | 0.1910 | 0.1910 | yes |
| 2023 | `control` | `watch` | 0.0405 |  |  | no |
| 2023 | `control` | `alert` | 0.2689 | 0.4461 | 0.5000 | no |
| 2023 | `refit_unchanged` | `watch` | 0.0405 |  |  | no |
| 2023 | `refit_unchanged` | `alert` | 0.2689 | 0.4461 | 0.5000 | no |
| 2023 | `bag3` | `watch` | 0.0415 |  |  | no |
| 2023 | `bag3` | `alert` | 0.2810 | 0.4037 | 0.5000 | no |
| 2023 | `bag3_member_1` | `watch` | 0.0427 |  |  | no |
| 2023 | `bag3_member_1` | `alert` | 0.2999 | 0.3580 | 0.5000 | no |
| 2023 | `bag3_member_2` | `watch` | 0.0370 |  |  | no |
| 2023 | `bag3_member_2` | `alert` | 0.2777 | 0.4393 | 0.5000 | no |
| 2023 | `bag3_member_3` | `watch` | 0.0366 |  |  | no |
| 2023 | `bag3_member_3` | `alert` | 0.3126 | 0.3438 | 0.5000 | no |

## Frozen-label results

Kept visible for comparison, copied from [hard-negative training](hard-negative-years-20261029.md) (as also shown in
[near-miss weighting](near-miss-weighting-20261126.md)) and not recomputed: teacher-mined hard negatives with weight 3 on
frozen labels, thresholds at prior-year recall 0.95, XGBoost retrained only. It is a different basis and a different
tier; the values are never pooled with the tables above and are not comparable with them.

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
is not refitted; `refit_unchanged` is the refit-noise arm, and a gain is attributed to bagging only against it. In this
run `refit_unchanged` produced the same alarm windows as the control at both tiers, so it adds no separate reference
point at the alert tier. A single `refit_unchanged` is one draw of refit noise, so `bag3` against `refit_unchanged`
compares a mean of three resampled refits with one full-data refit, not with a distribution of refits; the three members
and `refit_unchanged` give only a four-point noise band. Three members is a small bag fixed by the fit budget; this null
result says nothing about larger bags, other seeds, stratified resampling or other aggregations, and none may be chosen
from these results. Each member leaves 36.1 to 37.6 percent of the training HARPs out and repeats others, and in early
years with few flaring training HARPs (60 in the 2014 fold, of which 36 to 41 were drawn) a member's positive share moves
noticeably (2726 to 3567 bootstrap positives in 2014 against 3161 in the full role). Members are calibrated before
averaging and the mean of calibrated probabilities is not recalibrated; `bag3` thresholds are selected on the `bag3`
calibration probabilities, and in 2014 that selection fell back. Consecutive hourly windows overlap in 23 of their 24
hours and HARPs repeat, so counts are windows and positive runs, never independent events, and intervals are
HARP-clustered. 2016 and 2017 have few positive runs (8 and 6) and wide intervals. The bootstrap intervals hold the
probabilities and thresholds fixed and omit training and calibration uncertainty. The relabelled labels are an
association by NOAA SGAS and JSOC `NOAA_ARS`, not ground truth.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.run_harp_bagging --config config/harp-bagging-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/harp-bagging-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `b679aa62c151fc32619445b804560697ba49b4aecfeacfef178db53fa2d3385e`; `phase1.json` sha256
`f335a8b6f6aa1745c94c00b02fadc8cf64bcc0d179e119995cbcf0fc53038187`; `report.json` sha256
`7fe06413732d5f099286c3b91a1cd076fb22b075d522baf35fb0c0c778022a39`. Use a new output directory; the runner refuses to
overwrite an existing one.
