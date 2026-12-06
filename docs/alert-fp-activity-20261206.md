# SGAS activity in the prediction interval of alert false positives on the adopted pipeline (2026-12-06)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test.

Reading `K3_timing_stands`, outcome label `result:no-gain`, by the rule frozen in
[`config/alert-fp-activity-v1.json`](../config/alert-fp-activity-v1.json) before any count. The protocol carries an
`acceptance_rule` (`decision.cycle25_years_meeting_class_condition >= 2`); Hale `interpret_result` on
`artifacts/alert_fp_activity_20261206_r1` returns `reject` with observed value 0. That decision is the outcome, and the
frozen reading agrees with it: the class condition holds in no year (`years_meeting_class_condition` is empty), so
neither `K1_class_route` (both 2022 and 2023) nor `K2_partial` (exactly one of 2022 and 2023, or at least three of six
years) applies. The case where the reading would be `K2_partial` while Hale returns `reject` does not arise in this run.

- The `class_near_miss` share of classified alert false-positive windows (an SGAS event of C5.0 to C9.9 of a region of
  the same HARP in the 24-hour prediction interval) is 0.0608 (2014), 0.1291 (2015), 0.0000 (2016), 0.0000 (2017),
  0.0350 (2022, alert fallback year) and 0.1223 (2023). It is below the frozen bound of 0.25 in every year.
- The share is higher than among the classified true-negative windows of flaring HARPs (`tn_flaring_harp`) in 2015 and
  2023, where the HARP-cluster bootstrap interval of the difference lies above 0 (2015: 0.1130, [0.0085, 0.2395];
  2023: 0.0773, [0.0260, 0.1330]). In 2022 the difference is 0.0161 with interval [-0.0090, 0.0541]. Near-miss classes
  are thus over-represented among alert false positives in two years, but they account for at most about one eighth of
  them.
- `none` (no SGAS event of the three kinds in the interval) is the largest category of classified alert false
  positives in 2014 (0.5034), 2015 (0.4508), 2016 (0.6168) and 2022 (0.6402). In 2023 it is `other_region_mx` (0.3833,
  an M/X event of another numbered region in the interval) and in 2017 `weak_activity` (0.5556, 15 of 27 windows from 2
  HARPs). `weak_activity` (same-region events below C5.0 or without a class) is over-represented against the base rate
  with intervals above 0 in 2014, 2015 and 2023.
- 4227 control alert false-positive windows over six years (320, 457, 109, 27, 1178, 2136), equal to the control
  counts of [the alert cooldown report](alert-cooldown-20261125.md). 36 of them are unmapped (24 in 2014, 2 in 2016, 8 in
  2022, 2 in 2023).
- Flags, not categories: 133 alert false-positive windows of 2023 and 7 of 2022 carry a same-region M/X event in their
  interval, label-time edge cases since the relabelled labels use GOES peak times.
- Background: the alert false-positive rate rises from the low to the high X-ray background tercile in every year
  (2022: 0.0043, 0.0094, 0.0442; 2023: 0.0105, 0.0230, 0.0381); alert precision does not rise consistently with it
  (2022: 0.4250, 0.6039, 0.4362).

Consequence: as far as SGAS shows, the near-flare alert false alarms are not mainly sub-M class activity of the same
region, and timing work stays the route. No class-tolerant protocol (for example a C5 auxiliary target) is justified by
this audit. No model, label, threshold, operating point or dashboard setting is changed. The run made 0 fits and 0
downloads. The reserved 2024 to 2025 test was not accessed.

## Why this was tried

Idea issue #23. Earlier timing studies split alert false positives only by time to the nearest positive window of the
same HARP: the [relabelled cycle-25 diagnostic](cycle25-diagnostic-relabelled-20261112.md) found that 0.7139 and 0.7561
of the 2022 and 2023 alert false-positive windows lie within 72 hours of a positive window of the same HARP, and the
[alert cooldown report](alert-cooldown-20261125.md) split the 4227 control alert false-positive windows by direction.
None looked at the class of the activity inside the false-positive window. Williams et al. 2025 (arXiv:2512.14840)
report that false positives of a SHARP-based model cluster in regions with frequent C-class flaring; Goodwin, Sadykov and
Martens 2024 (arXiv:2402.05288) relate the false positive rate to the soft X-ray background. Here SGAS only describes
evaluation errors and is never a feature.

## What was run

One execution of the protocol exactly as merged, from `main` commit `8e0f952`: zero-fit audit, 0 model fits, 0 new
thresholds, 0 downloads. Wall time 7 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_alert_fp_activity --config config/alert-fp-activity-v1.json --output artifacts/alert_fp_activity_20261206_r1
```

| item | sha256 |
| --- | --- |
| `config/alert-fp-activity-v1.json` | `7b4b10ed1e4ada321197dea3e941d50176b2f504f451a7965210824b5cc32b5a` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `data/activity_summaries_20261109_r1/manifest.json` (SGAS) | `bc41aee04ac893da9278ed1b4fd3f97b90e90e28a956f93b0e1125a5dd1eb91d` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` (HARP to NOAA) | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `config/walk-forward-v2.json` (pipeline protocol) | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` (operating point) | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/alert-cooldown-v1.json` (direction classes) | `ebae981393830c7b53ed1ff4cce68f8e9a4ebfcdb4b25c8e701fe76224053690` |
| `artifacts/alert_fp_activity_20261206_r1/selections.json` | `b0e56229b30315e4957323d8924b28e7aa00a974d0ac73f02815348c07035396` |
| `artifacts/alert_fp_activity_20261206_r1/categories.csv` | `2857cf477d4ec01dad6d6b75141d91457827b620c3fd5b6a7c2134b7adead66b` |
| `artifacts/alert_fp_activity_20261206_r1/differences.csv` | `f4f626bb9063056d9478dc41af1b94d607b77713bea7105cae032b8b1234b88a` |
| `artifacts/alert_fp_activity_20261206_r1/directions.csv` | `d7702f49681c04f0fda502200069e248b8b328eafe0df57f8e6661be09711de9` |
| `artifacts/alert_fp_activity_20261206_r1/background_terciles.csv` | `b2cc107fd91026ec53bb77249d4427b8c90f4f8e60d37edc977e294383428ee7` |
| `artifacts/alert_fp_activity_20261206_r1/report.json` | `cd130ead794d6e441c4a7b119e1910a920698c6f1d133a5561654a0c3415e947` |

Before the run the runner checked the control report, the SGAS and mapping manifests and the per-year
`predictions.parquet` and `thresholds.json` of the control against their sha256, and every SGAS file against its
manifest. Both manifests end on or before 2023-12-31; only SGAS records with date and issue time before 2024-01-01 were
opened (0 records skipped as reserved). `models.joblib` was never opened. The stored alert state equals `ensemble` at
or above the stored alert threshold for every window, the window and positive counts per year equal the protocol, and
the stored alert fallback years are exactly 2022. Phase 1 wrote the category, flags, background and tercile of every
window to `categories_<year>.parquet` and their hashes to `selections.json` before any label was read; phase 2 checked
those hashes, read the labels and found the stored target equal to the relabelled table for every window.

SGAS input: 4979 products read, 12286 event rows; 13 manifest records not ok and 1 product without an issue time
(`sgas_problems` in `report.json`).

## Method

Population: the evaluation windows of the adopted pipeline, one per HARP and hour, for 2014, 2015, 2016, 2017, 2022 and
2023. `alert_fp`: stored `alert_alarm` on and target 0. `tn_flaring_harp` (base rate): stored `alert_alarm` off, target
0 and the HARP has at least one positive window in the same evaluation year. 2022 is an alert fallback year: its stored
alert threshold comes from the fallback rule of `config/walk-forward-v2.json`.

Category of a window at forecast time t, over the interval [t, t + 24 h), first match: `unmapped` (the HARP has no NOAA
number on the UT date of t or of the last instant of the interval, reason `no_region`, or a UT day of the interval has no
SGAS product, reason `no_sgas`); `class_near_miss` (an SGAS event of a region of the HARP with class C5.0 to C9.9);
`other_region_mx` (an event of another numbered region with class M1.0 or above); `weak_activity` (an event of a region of
the HARP below C5.0 or without a class); `none`. Flags per window, never used for the category: same-region M/X events,
M/X events without a NOAA number, and `edge_only` (every qualifying event within one hour of an interval edge).

Class condition of a year: the `class_near_miss` share of classified `alert_fp` windows is at least 0.25 and the lower
bound of its HARP-cluster bootstrap difference to the `tn_flaring_harp` share (1000 draws, seed 24, 2.5 and 97.5 percent
quantiles) is above 0.

Reading rule, applied in this order: `K1_class_route` when the class condition holds in both 2022 and 2023
(`result:goal-met`); otherwise `K2_partial` when it holds in exactly one of 2022 and 2023 or in at least three of the six
years (`result:partial`); otherwise `K3_timing_stands` (`result:no-gain`). Hale's `acceptance_rule` accepts only
`K1_class_route`.

## Development basis: control at the alert tier

Copied from the control rows of [the alert cooldown report](alert-cooldown-20261125.md) and not recomputed, as the
protocol says: precision with delivered recall and missed positive runs per year. This audit adds no candidate.

| year | fallback | alert threshold | TP | FP | recall | precision | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | 0.4627 | 688 | 320 | 0.2824 | 0.6825 | 66/88 |
| 2015 | no | 0.2631 | 545 | 457 | 0.3730 | 0.5439 | 27/57 |
| 2016 | no | 0.2564 | 94 | 109 | 0.4393 | 0.4631 | 3/8 |
| 2017 | no | 0.4145 | 177 | 27 | 0.6679 | 0.8676 | 3/6 |
| 2022 | yes | 0.1570 | 1056 | 1178 | 0.4822 | 0.4727 | 32/72 |
| 2023 | no | 0.2689 | 1587 | 2136 | 0.3879 | 0.4263 | 68/159 |

## Class condition and differences to the base rate

`class condition` is given on the `class_near_miss` rows only. Share columns are shares of classified windows.

| year | fallback | category | alert_fp classified | tn_flaring_harp classified | alert_fp share | tn_flaring_harp share | difference | 95% interval | draws used | class condition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `class_near_miss` | 296 | 7940 | 0.0608 | 0.0217 | 0.0391 | [-0.0201, 0.1140] | 1000 | no |
| 2014 | no | `other_region_mx` | 296 | 7940 | 0.1520 | 0.2314 | -0.0793 | [-0.2108, 0.1108] | 1000 |  |
| 2014 | no | `weak_activity` | 296 | 7940 | 0.2838 | 0.0698 | 0.2140 | [0.0349, 0.3630] | 1000 |  |
| 2014 | no | `none` | 296 | 7940 | 0.5034 | 0.6772 | -0.1738 | [-0.3104, -0.0105] | 1000 |  |
| 2015 | no | `class_near_miss` | 457 | 5477 | 0.1291 | 0.0161 | 0.1130 | [0.0085, 0.2395] | 1000 | no |
| 2015 | no | `other_region_mx` | 457 | 5477 | 0.0306 | 0.1050 | -0.0743 | [-0.1274, -0.0163] | 1000 |  |
| 2015 | no | `weak_activity` | 457 | 5477 | 0.3895 | 0.1211 | 0.2684 | [0.0349, 0.4880] | 1000 |  |
| 2015 | no | `none` | 457 | 5477 | 0.4508 | 0.7579 | -0.3071 | [-0.5838, 0.0021] | 1000 |  |
| 2016 | no | `class_near_miss` | 107 | 889 | 0.0000 | 0.0472 | -0.0472 | [-0.0932, 0.0000] | 998 | no |
| 2016 | no | `other_region_mx` | 107 | 889 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 998 |  |
| 2016 | no | `weak_activity` | 107 | 889 | 0.3832 | 0.3802 | 0.0030 | [-0.3527, 0.3266] | 998 |  |
| 2016 | no | `none` | 107 | 889 | 0.6168 | 0.5726 | 0.0443 | [-0.2812, 0.3868] | 998 |  |
| 2017 | no | `class_near_miss` | 27 | 459 | 0.0000 | 0.0523 | -0.0523 | [-0.1171, 0.0000] | 993 | no |
| 2017 | no | `other_region_mx` | 27 | 459 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 993 |  |
| 2017 | no | `weak_activity` | 27 | 459 | 0.5556 | 0.3115 | 0.2440 | [-0.4353, 0.9114] | 993 |  |
| 2017 | no | `none` | 27 | 459 | 0.4444 | 0.6362 | -0.1917 | [-0.9114, 0.5523] | 993 |  |
| 2022 | yes | `class_near_miss` | 1170 | 7121 | 0.0350 | 0.0190 | 0.0161 | [-0.0090, 0.0541] | 1000 | no |
| 2022 | yes | `other_region_mx` | 1170 | 7121 | 0.1701 | 0.1958 | -0.0257 | [-0.0908, 0.0452] | 1000 |  |
| 2022 | yes | `weak_activity` | 1170 | 7121 | 0.1547 | 0.1126 | 0.0421 | [-0.0364, 0.1538] | 1000 |  |
| 2022 | yes | `none` | 1170 | 7121 | 0.6402 | 0.6727 | -0.0325 | [-0.1562, 0.0590] | 1000 |  |
| 2023 | no | `class_near_miss` | 2134 | 13914 | 0.1223 | 0.0450 | 0.0773 | [0.0260, 0.1330] | 1000 | no |
| 2023 | no | `other_region_mx` | 2134 | 13914 | 0.3833 | 0.4375 | -0.0542 | [-0.1580, 0.0353] | 1000 |  |
| 2023 | no | `weak_activity` | 2134 | 13914 | 0.1687 | 0.0603 | 0.1084 | [0.0527, 0.1614] | 1000 |  |
| 2023 | no | `none` | 2134 | 13914 | 0.3257 | 0.4572 | -0.1316 | [-0.2260, -0.0332] | 1000 |  |

| year | class condition met |
| --- | --- |
| 2014 | no |
| 2015 | no |
| 2016 | no |
| 2017 | no |
| 2022 | no |
| 2023 | no |

`decision`: `years_meeting_class_condition` empty, `n_years_meeting_class_condition` 0,
`cycle25_years_meeting_class_condition` 0; `reading` `K3_timing_stands`; `outcome_label` `result:no-gain`.

## Categories of alert false positives

| year | fallback | category | windows | HARPs | share of population | share of classified | edge_only windows | edge_only share | same-region M/X windows | unnumbered M/X windows | unmapped no_region | unmapped no_sgas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `class_near_miss` | 18 | 3 | 0.0563 | 0.0608 | 1 | 0.0556 | 0 | 0 | 0 | 0 |
| 2014 | no | `other_region_mx` | 45 | 7 | 0.1406 | 0.1520 | 5 | 0.1111 | 2 | 0 | 0 | 0 |
| 2014 | no | `weak_activity` | 84 | 7 | 0.2625 | 0.2838 | 4 | 0.0476 | 1 | 0 | 0 | 0 |
| 2014 | no | `none` | 149 | 14 | 0.4656 | 0.5034 | 0 | n/a | 1 | 0 | 0 | 0 |
| 2014 | no | `unmapped` | 24 | 2 | 0.0750 | n/a | 0 | n/a | 0 | 0 | 24 | 0 |
| 2015 | no | `class_near_miss` | 59 | 6 | 0.1291 | 0.1291 | 3 | 0.0508 | 0 | 0 | 0 | 0 |
| 2015 | no | `other_region_mx` | 14 | 3 | 0.0306 | 0.0306 | 1 | 0.0714 | 0 | 0 | 0 | 0 |
| 2015 | no | `weak_activity` | 178 | 9 | 0.3895 | 0.3895 | 8 | 0.0449 | 1 | 0 | 0 | 0 |
| 2015 | no | `none` | 206 | 15 | 0.4508 | 0.4508 | 0 | n/a | 3 | 0 | 0 | 0 |
| 2015 | no | `unmapped` | 0 | 0 | 0.0000 | n/a | 0 | n/a | 0 | 0 | 0 | 0 |
| 2016 | no | `class_near_miss` | 0 | 0 | 0.0000 | 0.0000 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2016 | no | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2016 | no | `weak_activity` | 41 | 5 | 0.3761 | 0.3832 | 4 | 0.0976 | 0 | 0 | 0 | 0 |
| 2016 | no | `none` | 66 | 6 | 0.6055 | 0.6168 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2016 | no | `unmapped` | 2 | 2 | 0.0183 | n/a | 0 | n/a | 0 | 0 | 2 | 0 |
| 2017 | no | `class_near_miss` | 0 | 0 | 0.0000 | 0.0000 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2017 | no | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2017 | no | `weak_activity` | 15 | 2 | 0.5556 | 0.5556 | 0 | 0.0000 | 0 | 0 | 0 | 0 |
| 2017 | no | `none` | 12 | 1 | 0.4444 | 0.4444 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2017 | no | `unmapped` | 0 | 0 | 0.0000 | n/a | 0 | n/a | 0 | 0 | 0 | 0 |
| 2022 | yes | `class_near_miss` | 41 | 7 | 0.0348 | 0.0350 | 2 | 0.0488 | 0 | 0 | 0 | 0 |
| 2022 | yes | `other_region_mx` | 199 | 18 | 0.1689 | 0.1701 | 15 | 0.0754 | 0 | 0 | 0 | 0 |
| 2022 | yes | `weak_activity` | 181 | 16 | 0.1537 | 0.1547 | 12 | 0.0663 | 1 | 1 | 0 | 0 |
| 2022 | yes | `none` | 749 | 26 | 0.6358 | 0.6402 | 0 | n/a | 6 | 6 | 0 | 0 |
| 2022 | yes | `unmapped` | 8 | 1 | 0.0068 | n/a | 0 | n/a | 0 | 0 | 0 | 8 |
| 2023 | no | `class_near_miss` | 261 | 23 | 0.1222 | 0.1223 | 22 | 0.0843 | 37 | 2 | 0 | 0 |
| 2023 | no | `other_region_mx` | 818 | 47 | 0.3830 | 0.3833 | 35 | 0.0428 | 38 | 30 | 0 | 0 |
| 2023 | no | `weak_activity` | 360 | 24 | 0.1685 | 0.1687 | 20 | 0.0556 | 36 | 0 | 0 | 0 |
| 2023 | no | `none` | 695 | 36 | 0.3254 | 0.3257 | 0 | n/a | 22 | 0 | 0 | 0 |
| 2023 | no | `unmapped` | 2 | 1 | 0.0009 | n/a | 0 | n/a | 0 | 0 | 2 | 0 |

## Categories of true negatives of flaring HARPs (base rate)

| year | fallback | category | windows | HARPs | share of population | share of classified | edge_only windows | edge_only share | same-region M/X windows | unnumbered M/X windows | unmapped no_region | unmapped no_sgas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `class_near_miss` | 172 | 13 | 0.0194 | 0.0217 | 13 | 0.0756 | 1 | 0 | 0 | 0 |
| 2014 | no | `other_region_mx` | 1837 | 34 | 0.2074 | 0.2314 | 111 | 0.0604 | 3 | 0 | 0 | 0 |
| 2014 | no | `weak_activity` | 554 | 24 | 0.0625 | 0.0698 | 38 | 0.0686 | 2 | 0 | 0 | 0 |
| 2014 | no | `none` | 5377 | 39 | 0.6070 | 0.6772 | 0 | n/a | 4 | 3 | 0 | 0 |
| 2014 | no | `unmapped` | 919 | 8 | 0.1037 | n/a | 0 | n/a | 0 | 0 | 919 | 0 |
| 2015 | no | `class_near_miss` | 88 | 8 | 0.0157 | 0.0161 | 9 | 0.1023 | 0 | 0 | 0 | 0 |
| 2015 | no | `other_region_mx` | 575 | 19 | 0.1027 | 0.1050 | 48 | 0.0835 | 14 | 0 | 0 | 0 |
| 2015 | no | `weak_activity` | 663 | 19 | 0.1185 | 0.1211 | 42 | 0.0633 | 2 | 0 | 0 | 0 |
| 2015 | no | `none` | 4151 | 28 | 0.7416 | 0.7579 | 0 | n/a | 3 | 0 | 0 | 0 |
| 2015 | no | `unmapped` | 120 | 5 | 0.0214 | n/a | 0 | n/a | 0 | 0 | 1 | 119 |
| 2016 | no | `class_near_miss` | 42 | 3 | 0.0472 | 0.0472 | 4 | 0.0952 | 0 | 0 | 0 | 0 |
| 2016 | no | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2016 | no | `weak_activity` | 338 | 3 | 0.3802 | 0.3802 | 17 | 0.0503 | 1 | 0 | 0 | 0 |
| 2016 | no | `none` | 509 | 4 | 0.5726 | 0.5726 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2016 | no | `unmapped` | 0 | 0 | 0.0000 | n/a | 0 | n/a | 0 | 0 | 0 | 0 |
| 2017 | no | `class_near_miss` | 24 | 1 | 0.0501 | 0.0523 | 2 | 0.0833 | 0 | 0 | 0 | 0 |
| 2017 | no | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2017 | no | `weak_activity` | 143 | 3 | 0.2985 | 0.3115 | 9 | 0.0629 | 1 | 0 | 0 | 0 |
| 2017 | no | `none` | 292 | 3 | 0.6096 | 0.6362 | 0 | n/a | 0 | 0 | 0 | 0 |
| 2017 | no | `unmapped` | 20 | 2 | 0.0418 | n/a | 0 | n/a | 0 | 0 | 1 | 19 |
| 2022 | yes | `class_near_miss` | 135 | 9 | 0.0189 | 0.0190 | 13 | 0.0963 | 0 | 0 | 0 | 0 |
| 2022 | yes | `other_region_mx` | 1394 | 30 | 0.1949 | 0.1958 | 81 | 0.0581 | 0 | 32 | 0 | 0 |
| 2022 | yes | `weak_activity` | 802 | 30 | 0.1122 | 0.1126 | 52 | 0.0648 | 0 | 0 | 0 | 0 |
| 2022 | yes | `none` | 4790 | 39 | 0.6698 | 0.6727 | 0 | n/a | 29 | 52 | 0 | 0 |
| 2022 | yes | `unmapped` | 30 | 3 | 0.0042 | n/a | 0 | n/a | 0 | 0 | 0 | 30 |
| 2023 | no | `class_near_miss` | 626 | 35 | 0.0450 | 0.0450 | 50 | 0.0799 | 16 | 4 | 0 | 0 |
| 2023 | no | `other_region_mx` | 6087 | 72 | 0.4373 | 0.4375 | 238 | 0.0391 | 35 | 44 | 0 | 0 |
| 2023 | no | `weak_activity` | 839 | 39 | 0.0603 | 0.0603 | 69 | 0.0822 | 36 | 0 | 0 | 0 |
| 2023 | no | `none` | 6362 | 70 | 0.4570 | 0.4572 | 0 | n/a | 127 | 72 | 0 | 0 |
| 2023 | no | `unmapped` | 6 | 1 | 0.0004 | n/a | 0 | n/a | 0 | 0 | 0 | 6 |

## Direction of alert false positives by category (descriptive)

Direction classes of `scripts.audit_alert_cooldown.direction_classes` with 72 hours, crossed with the category. The share
is the `class_near_miss` share of the classified windows of the row. `never_flaring_harp` windows are in `alert_fp` but
have no counterpart in the base rate.

| year | fallback | direction | class_near_miss | other_region_mx | weak_activity | none | unmapped | all | class_near_miss share of classified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `early` | 0 | 0 | 10 | 40 | 13 | 63 | 0.0000 |
| 2014 | no | `lingering` | 2 | 7 | 3 | 47 | 1 | 60 | 0.0339 |
| 2014 | no | `between` | 6 | 34 | 12 | 41 | 10 | 103 | 0.0645 |
| 2014 | no | `flaring_harp_other` | 0 | 0 | 40 | 8 | 0 | 48 | 0.0000 |
| 2014 | no | `never_flaring_harp` | 10 | 4 | 19 | 13 | 0 | 46 | 0.2174 |
| 2015 | no | `early` | 0 | 7 | 43 | 35 | 0 | 85 | 0.0000 |
| 2015 | no | `lingering` | 36 | 2 | 41 | 98 | 0 | 177 | 0.2034 |
| 2015 | no | `between` | 11 | 5 | 76 | 23 | 0 | 115 | 0.0957 |
| 2015 | no | `flaring_harp_other` | 0 | 0 | 14 | 27 | 0 | 41 | 0.0000 |
| 2015 | no | `never_flaring_harp` | 12 | 0 | 4 | 23 | 0 | 39 | 0.3077 |
| 2016 | no | `early` | 0 | 0 | 0 | 0 | 0 | 0 | n/a |
| 2016 | no | `lingering` | 0 | 0 | 20 | 33 | 0 | 53 | 0.0000 |
| 2016 | no | `between` | 0 | 0 | 4 | 5 | 0 | 9 | 0.0000 |
| 2016 | no | `flaring_harp_other` | 0 | 0 | 11 | 8 | 0 | 19 | 0.0000 |
| 2016 | no | `never_flaring_harp` | 0 | 0 | 6 | 20 | 2 | 28 | 0.0000 |
| 2017 | no | `early` | 0 | 0 | 0 | 0 | 0 | 0 | n/a |
| 2017 | no | `lingering` | 0 | 0 | 12 | 12 | 0 | 24 | 0.0000 |
| 2017 | no | `between` | 0 | 0 | 0 | 0 | 0 | 0 | n/a |
| 2017 | no | `flaring_harp_other` | 0 | 0 | 0 | 0 | 0 | 0 | n/a |
| 2017 | no | `never_flaring_harp` | 0 | 0 | 3 | 0 | 0 | 3 | 0.0000 |
| 2022 | yes | `early` | 4 | 18 | 11 | 147 | 0 | 180 | 0.0222 |
| 2022 | yes | `lingering` | 13 | 53 | 114 | 181 | 8 | 369 | 0.0360 |
| 2022 | yes | `between` | 17 | 36 | 36 | 203 | 0 | 292 | 0.0582 |
| 2022 | yes | `flaring_harp_other` | 7 | 75 | 12 | 146 | 0 | 240 | 0.0292 |
| 2022 | yes | `never_flaring_harp` | 0 | 17 | 8 | 72 | 0 | 97 | 0.0000 |
| 2023 | no | `early` | 52 | 171 | 61 | 205 | 0 | 489 | 0.1063 |
| 2023 | no | `lingering` | 73 | 276 | 92 | 265 | 0 | 706 | 0.1034 |
| 2023 | no | `between` | 82 | 154 | 108 | 76 | 0 | 420 | 0.1952 |
| 2023 | no | `flaring_harp_other` | 12 | 140 | 45 | 42 | 0 | 239 | 0.0502 |
| 2023 | no | `never_flaring_harp` | 42 | 77 | 54 | 107 | 2 | 282 | 0.1500 |

## X-ray background terciles (descriptive)

Tercile edges of `xray_background_log` per year, computed without labels and written to `selections.json` before any
label was read:

| year | fallback | alert threshold | first tercile edge | second tercile edge |
| --- | --- | --- | --- | --- |
| 2014 | no | 0.4627 | -6.2518 | -6.0655 |
| 2015 | no | 0.2631 | -6.4559 | -6.2840 |
| 2016 | no | 0.2564 | -6.9586 | -6.6778 |
| 2017 | no | 0.4145 | -7.2366 | -7.0605 |
| 2022 | yes | 0.1570 | -6.3665 | -6.1192 |
| 2023 | no | 0.2689 | -6.0506 | -5.9208 |

| year | fallback | tercile | windows | negative windows | alert windows | alert FP | alert TP | alert FP rate | alert precision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `low` | 26894 | 26620 | 10 | 10 | 0 | 0.0004 | 0.0000 |
| 2014 | no | `middle` | 25365 | 24823 | 215 | 108 | 107 | 0.0044 | 0.4977 |
| 2014 | no | `high` | 26082 | 24462 | 783 | 202 | 581 | 0.0083 | 0.7420 |
| 2014 | no | `missing` | 10 | 10 | 0 | 0 | 0 | 0.0000 | n/a |
| 2015 | no | `low` | 24608 | 24464 | 31 | 31 | 0 | 0.0013 | 0.0000 |
| 2015 | no | `middle` | 22222 | 21830 | 269 | 92 | 177 | 0.0042 | 0.6580 |
| 2015 | no | `high` | 23391 | 22481 | 693 | 325 | 368 | 0.0145 | 0.5310 |
| 2015 | no | `missing` | 333 | 318 | 9 | 9 | 0 | 0.0283 | 0.0000 |
| 2016 | no | `low` | 14467 | 14466 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | no | `middle` | 15020 | 14999 | 20 | 20 | 0 | 0.0013 | 0.0000 |
| 2016 | no | `high` | 13655 | 13463 | 183 | 89 | 94 | 0.0066 | 0.5137 |
| 2016 | no | `missing` | 0 | 0 | 0 | 0 | 0 | n/a | n/a |
| 2017 | no | `low` | 6943 | 6943 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `middle` | 5907 | 5907 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `high` | 6390 | 6125 | 204 | 27 | 177 | 0.0044 | 0.8676 |
| 2017 | no | `missing` | 603 | 603 | 0 | 0 | 0 | 0.0000 | n/a |
| 2022 | yes | `low` | 21734 | 21491 | 160 | 92 | 68 | 0.0043 | 0.4250 |
| 2022 | yes | `middle` | 22203 | 21508 | 510 | 202 | 308 | 0.0094 | 0.6039 |
| 2022 | yes | `high` | 21136 | 19898 | 1559 | 879 | 680 | 0.0442 | 0.4362 |
| 2022 | yes | `missing` | 520 | 506 | 5 | 5 | 0 | 0.0099 | 0.0000 |
| 2023 | no | `low` | 31890 | 31391 | 489 | 329 | 160 | 0.0105 | 0.3272 |
| 2023 | no | `middle` | 34354 | 32981 | 1282 | 759 | 523 | 0.0230 | 0.4080 |
| 2023 | no | `high` | 29328 | 27109 | 1936 | 1032 | 904 | 0.0381 | 0.4669 |
| 2023 | no | `missing` | 1419 | 1419 | 16 | 16 | 0 | 0.0113 | 0.0000 |

## Frozen-label results

Kept visible for comparison, copied from the frozen-label table of [the alert cooldown report](alert-cooldown-20261125.md)
(the `alert_0.5` rows of [the frozen-label two-tier report](two-tier-20261110.md)) and not recomputed. No activity
audit was run on frozen labels, and the values are not comparable with the tables above because the labels differ.

| year | fallback | threshold | TP | FP | FN | recall | precision | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | 0.4743 | 644 | 248 | 1666 | 0.2788 | 0.7220 | 63/83 |
| 2015 | no | 0.2578 | 551 | 476 | 804 | 0.4066 | 0.5365 | 24/51 |
| 2016 | no | 0.2515 | 76 | 112 | 105 | 0.4199 | 0.4043 | 2/7 |
| 2017 | no | 0.3397 | 182 | 43 | 71 | 0.7194 | 0.8089 | 2/6 |
| 2022 | yes | 0.0931 | 221 | 1111 | 200 | 0.5249 | 0.1659 | 2/16 |
| 2023 | no | 0.3538 | 79 | 106 | 702 | 0.1012 | 0.4270 | 30/38 |

## Limits

Descriptive audit: it decides only which route the next protocol takes and changes no model, label, threshold or
default. SGAS lists energetic events, not every C-class flare, so `class_near_miss` and `weak_activity` are lower bounds
and `none` is an upper bound. The SGAS event time is End (else Max, else Begin) on the UT day before issue, so events
near an interval edge can fall on the wrong side; `edge_only` counts are reported. NOAA numbers come from `NOAA_ARS`, a
definitive association fixed after the fact. The relabelled M/X labels were recovered from the same SGAS rows and
`NOAA_ARS`, so same-region M/X events in target-0 windows can only be timing edge cases and are flagged, not classified;
there are 133 such alert false-positive windows in 2023. Thirteen days have no SGAS file and one product has no issue
time; windows touching such days are unmapped, as are windows whose interval reaches 2023-12-31. The base rate uses only
flaring HARPs while `alert_fp` also contains HARPs that never flare in the year; the direction table shows this split.
2016 and 2017 have few alert false positives (109 and 27 windows from few HARPs) and wide intervals. Consecutive hourly
windows overlap in 23 of their 24 interval hours and HARPs repeat, so counts are windows, never independent events, and
intervals are HARP-clustered. The bootstrap holds the stored predictions and thresholds fixed. Already inspected years:
adaptive development evidence, not an independent test. This audit must not feed any later selection on the same years
without a new protocol.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_alert_fp_activity --config config/alert-fp-activity-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/alert-fp-activity-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `7b4b10ed1e4ada321197dea3e941d50176b2f504f451a7965210824b5cc32b5a`; `selections.json` sha256
`b0e56229b30315e4957323d8924b28e7aa00a974d0ac73f02815348c07035396`; `report.json` sha256
`cd130ead794d6e441c4a7b119e1910a920698c6f1d133a5561654a0c3415e947`. Use a new output directory; the runner refuses to
overwrite an existing one.
