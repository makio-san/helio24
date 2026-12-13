# Event-level audit of the positive runs the alert tier misses on the adopted pipeline (2026-12-13)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Already inspected years: adaptive development
evidence, not an independent test.

Reading `E2_onset`, outcome label `result:goal-met`, by the rule frozen in
[`config/missed-run-audit-v1.json`](../config/missed-run-audit-v1.json) before any count. The protocol carries an
`acceptance_rule` (`decision.factors_met_in_both_cycle25_years >= 1`); Hale `interpret_result` on
`artifacts/missed_run_audit_20261213_r1` returns `accept` with observed value 1. That decision is the outcome, and the
frozen reading agrees with it: the onset condition holds in both 2022 and 2023, the class condition only in 2023, the
disk condition in neither, so `E1_near_threshold` does not apply and `E2_onset` is the first rule that holds.

- Onset: among classified missed runs the `first_event` share (no SGAS M/X event of the same HARP in the 72 hours before
  run start) is 0.7419 in 2022 (alert fallback year) and 0.6912 in 2023, against 0.5128 and 0.4615 among classified
  alarmed runs. The differences are 0.2291 (HARP-cluster 95% interval [0.0083, 0.4228]) and 0.2296 ([0.0756, 0.3817]),
  with 31 and 68 classified missed runs and 39 and 91 classified alarmed runs.
- Class: the `M1.0_M1.9` share among classified missed runs is 0.5312 in 2022 and 0.6716 in 2023, against 0.4211 and
  0.3846 among classified alarmed runs. The condition holds in 2023 (difference 0.2870, interval [0.1405, 0.4341]) but
  not in 2022 (0.1102, [-0.0940, 0.3447]). `report.json` lists `class` under `factors_met_in_one_cycle25_year`.
- Disk: the `cmd_over_60` share among classified missed runs (0.1600 in 2022, 0.1837 in 2023) is below its share among
  classified alarmed runs (0.2812, 0.2533). Missed runs are not concentrated near the limb as far as the causal SRS
  position at run start shows.
- In 2014 all three conditions hold, on the scaled GOES 8 to 15 class scale; 2015 meets none, 2016 and 2017 are not
  assessable. The protocol reports these years and never reads them.
- Lead time (descriptive): over alarmed runs with a matched event, the median first-alert lead time to the first SGAS
  peak is 22.64 hours in 2022 (38 runs, 3 below 0) and 15.43 hours in 2023 (91 runs, 9 below 0). The median delay from
  run start to the first alert is 0.0000 hours in both years.

Consequence: as far as SGAS and SRS show, the positive runs the control alert tier misses in cycle 25 are concentrated
in first events of a region after at least 72 quiet hours. The frozen follow-up of `E2_onset` is an onset-focused
protocol (for example a separate first-event evaluation or quiet-region inputs); writing it is a later decision. The
onset factor is retrospective (it uses SGAS events up to run start without issue delay and the after-the-fact
`NOAA_ARS` association), so it describes the misses and is not a forecast-time input. No model, label, threshold,
operating point or dashboard setting is changed. The run made 0 fits and 0 downloads. The reserved 2024 to 2025 test was
not accessed.

## Why this was tried

Idea issue #54. The project audited the alert false positives ([`config/alert-fp-activity-v1.json`](../config/alert-fp-activity-v1.json),
[the alert false-positive activity report](alert-fp-activity-20261206.md), reading `K3_timing_stands`) but never the
positive runs the control alert tier misses: [the alert cooldown report](alert-cooldown-20261125.md) lists 66/88,
27/57, 3/8, 3/6, 32/72 and 68/159 missed / positive runs in 2014, 2015, 2016, 2017, 2022 and 2023.
[The missed regions audit](missed-regions-audit-20261027.md) recommended an event-level assessment with matching and
merging rules fixed before evaluation. Park, Leka, Kusano et al. 2020 (arXiv:2001.02808) evaluate the first flare of an
active period separately; Camporeale and Berger 2025 (arXiv:2508.01114) report weak detection of the first flare after
quiet periods; Williams, Prior, MacTaggart and Bloomfield 2025 (arXiv:2512.14840) report projection-related errors near
the limb. SGAS and SRS here only describe evaluation positives of the stored control and are never a model input.

## What was run

One execution of the protocol exactly as merged, from `main` commit `140b45c`
(`140b45c8212ce7ed621a2138cf5e332f1f56e894`): zero-fit audit, 0 model fits, 0 new thresholds, 0 downloads. Wall time
9 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_missed_runs --config config/missed-run-audit-v1.json --output artifacts/missed_run_audit_20261213_r1
```

| item | sha256 |
| --- | --- |
| `config/missed-run-audit-v1.json` | `7a0e5eb0a0860051fa83764f8cc24f36cb5ae8384f0a683d06fc64dc10613536` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `data/activity_summaries_20261109_r1/manifest.json` | `bc41aee04ac893da9278ed1b4fd3f97b90e90e28a956f93b0e1125a5dd1eb91d` |
| `data/region_summaries_20261109_r1/manifest.json` | `36c9ba1c475e32cf171b199a4905225d5525fdda21d9ccbaff25610e1eac3c49` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `artifacts/missed_run_audit_20261213_r1/selections.json` | `f513c5e625aeafb3f0bb6df4b174250870244261b365fa4c15450da3655a5745` |
| `artifacts/missed_run_audit_20261213_r1/events.parquet` | `3243cc6cb579d3fbe5631381678e4eb251fa90b1d9e7f82e763d032cacb92e94` |
| `artifacts/missed_run_audit_20261213_r1/event_harps.parquet` | `7d22a96ccd058d13bbe2305db10c054fc027306357dafb55a4710266edccda3c` |
| `artifacts/missed_run_audit_20261213_r1/bins.csv` | `36cb68ed8ebf59fc0c6e1c62f986415b9fed0edad0e94ac827a9176247ed5da4` |
| `artifacts/missed_run_audit_20261213_r1/differences.csv` | `c73982c43e20d26da08b2b59b21450024e0d6032fb4bbf43b22b918499d85d35` |
| `artifacts/missed_run_audit_20261213_r1/lead_times.csv` | `31260a4997ab59b165d3fa88e044d0f8993abf7777c7d7b1c79ba7fe5f80921a` |
| `artifacts/missed_run_audit_20261213_r1/report.json` | `7e06f2b06ba4bbd2ea0ab244de0fe208d95ec6e2590365e0b6d2d30d112fc77b` |

Before the run all input hashes named by the protocol were checked against Hale `get_experiment`. The runner checked
the control report, the table report, the SGAS, SRS and mapping manifests and the per-year `predictions.parquet` and
`thresholds.json` of the control against their sha256, and every SGAS file against its manifest; `models.joblib` was
never opened. Only SGAS records issued before 2024-01-01 were opened (0 skipped as reserved). The SRS recount equals
the protocol (4987 products, 17283 section I rows). The window and positive counts per year, the positive runs and the
alarmed positive runs equal the protocol, the stored alert state equals `ensemble` at or above the stored alert
threshold, every prediction interval is 24 hours and the stored alert fallback years are exactly 2022. Phase 1 wrote
the events and the per-window alert state, episode start and SRS disk position with their hashes to `selections.json`
before any label was read; phase 2 checked those hashes, found the stored target equal to the relabelled table and the
positive runs equal to `positive_run_stats`.

SGAS input: 4979 products read, 1319 M/X rows, 1 merged duplicate row, 1318 events, peak source `max` for all 1318;
13 manifest records not ok, 1 product without an issue time, 0 M/X rows without a Begin clock. Attribution: 1172
`single`, 9 `multiple`, 41 `unmapped`, 96 `no_region`. SRS: 4 records unavailable, 2 without an issue time.

## Method

A positive run is a maximal sequence of evaluation windows of one HARP with target 1 at consecutive hours; its interval
is [run_start, run_last + 24 h). A run is `alarmed` when at least one window has the stored `alert_alarm` on, else
`missed`. An SGAS M/X event (Max clock, else End, else Begin, on the UT day before issue) is attributed through
`NOAA_ARS` on its peak date and matches a run of its HARP when its peak lies within the run interval widened by 5 minutes
on both sides. The largest matched event gives the run class (`M1.0_M1.9`, `M2.0_M4.9`, `M5.0_plus`, else `unmatched`).
Onset is `follow_up` when an attributed M/X event of the HARP peaks in [run_start - 72 h, run_start - 5 min), else
`first_event`, with `unknown` checked first. The disk bin is the central meridian distance of the latest SRS issued at
or before run_start - 30 min, rotated to run_start (`cmd_0_30`, `cmd_30_60`, `cmd_over_60`, else `no_srs_location`).

Condition of a factor in a year: at least 10 classified missed and 10 classified alarmed runs, a focus-bin share among
missed runs above the share among alarmed runs, and the lower bound of the HARP-cluster bootstrap interval of the
difference (1000 draws, seed 24, 2.5 and 97.5 percent quantiles) above 0. Reading rule, in this order: `E1_near_threshold`
(class condition in both 2022 and 2023), `E2_onset` (onset condition in both), `E3_limb` (disk condition in both), all
`result:goal-met`; `E4_partial` (a condition in exactly one of 2022 and 2023, `result:partial`); `E5_timing_stands`
(`result:no-gain`). Only 2022 and 2023, which share the GOES-16 true-flux class scale, are read.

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

## Positive runs and matching

| year | fallback | class scale | positive runs | alarmed | missed | matched | edge matches | runs with several matched events |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `scaled_goes15` | 88 | 22 | 66 | 73 | 0 | 29 |
| 2015 | no | `scaled_goes15` | 57 | 30 | 27 | 54 | 0 | 24 |
| 2016 | no | `scaled_goes15` | 8 | 5 | 3 | 8 | 0 | 5 |
| 2017 | no | `scaled_goes15` | 6 | 3 | 3 | 6 | 0 | 3 |
| 2022 | yes | `true_goes16` | 72 | 40 | 32 | 70 | 0 | 27 |
| 2023 | no | `true_goes16` | 159 | 91 | 68 | 158 | 0 | 77 |

Unmatched runs by reason (runs with no matched SGAS event; they are never re-attached through another source):

| year | fallback | status | `no_region` | `no_sgas` | `no_event` |
| --- | --- | --- | --- | --- | --- |
| 2014 | no | `missed` | 8 | 0 | 4 |
| 2014 | no | `alarmed` | 3 | 0 | 0 |
| 2015 | no | `missed` | 0 | 0 | 2 |
| 2015 | no | `alarmed` | 0 | 0 | 1 |
| 2016 | no | `missed` | 0 | 0 | 0 |
| 2016 | no | `alarmed` | 0 | 0 | 0 |
| 2017 | no | `missed` | 0 | 0 | 0 |
| 2017 | no | `alarmed` | 0 | 0 | 0 |
| 2022 | yes | `missed` | 0 | 0 | 0 |
| 2022 | yes | `alarmed` | 0 | 0 | 2 |
| 2023 | no | `missed` | 0 | 0 | 1 |
| 2023 | no | `alarmed` | 0 | 0 | 0 |

## Conditions and differences

| year | fallback | class scale | factor | focus bin | missed classified | alarmed classified | missed share | alarmed share | difference | 95% interval | draws used | assessable | condition met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `scaled_goes15` | `class` | `M1.0_M1.9` | 54 | 19 | 0.5926 | 0.1579 | 0.4347 | [0.1880, 0.6875] | 1000 | yes | yes |
| 2014 | no | `scaled_goes15` | `onset` | `first_event` | 58 | 19 | 0.7241 | 0.3684 | 0.3557 | [0.0192, 0.6204] | 1000 | yes | yes |
| 2014 | no | `scaled_goes15` | `disk` | `cmd_over_60` | 50 | 17 | 0.3000 | 0.0588 | 0.2412 | [0.0414, 0.4195] | 1000 | yes | yes |
| 2015 | no | `scaled_goes15` | `class` | `M1.0_M1.9` | 25 | 29 | 0.5200 | 0.2759 | 0.2441 | [-0.0695, 0.5191] | 1000 | yes | no |
| 2015 | no | `scaled_goes15` | `onset` | `first_event` | 26 | 30 | 0.6154 | 0.5000 | 0.1154 | [-0.2501, 0.3695] | 1000 | yes | no |
| 2015 | no | `scaled_goes15` | `disk` | `cmd_over_60` | 21 | 25 | 0.3333 | 0.1200 | 0.2133 | [-0.1200, 0.5052] | 1000 | yes | no |
| 2016 | no | `scaled_goes15` | `class` | `M1.0_M1.9` | 3 | 5 | 0.3333 | 0.8000 | -0.4667 | [-1.0000, 0.0000] | 942 | no | no |
| 2016 | no | `scaled_goes15` | `onset` | `first_event` | 3 | 5 | 0.6667 | 0.4000 | 0.2667 | [-0.4000, 0.6667] | 942 | no | no |
| 2016 | no | `scaled_goes15` | `disk` | `cmd_over_60` | 2 | 5 | 0.0000 | 0.2000 | -0.2000 | [-0.5000, 0.0000] | 920 | no | no |
| 2017 | no | `scaled_goes15` | `class` | `M1.0_M1.9` | 3 | 3 | 0.6667 | 0.0000 | 0.6667 | [0.5000, 1.0000] | 920 | no | no |
| 2017 | no | `scaled_goes15` | `onset` | `first_event` | 2 | 3 | 1.0000 | 0.6667 | 0.3333 | [0.0000, 0.5000] | 920 | no | no |
| 2017 | no | `scaled_goes15` | `disk` | `cmd_over_60` | 3 | 3 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 920 | no | no |
| 2022 | yes | `true_goes16` | `class` | `M1.0_M1.9` | 32 | 38 | 0.5312 | 0.4211 | 0.1102 | [-0.0940, 0.3447] | 1000 | yes | no |
| 2022 | yes | `true_goes16` | `onset` | `first_event` | 31 | 39 | 0.7419 | 0.5128 | 0.2291 | [0.0083, 0.4228] | 1000 | yes | yes |
| 2022 | yes | `true_goes16` | `disk` | `cmd_over_60` | 25 | 32 | 0.1600 | 0.2812 | -0.1212 | [-0.3268, 0.0790] | 1000 | yes | no |
| 2023 | no | `true_goes16` | `class` | `M1.0_M1.9` | 67 | 91 | 0.6716 | 0.3846 | 0.2870 | [0.1405, 0.4341] | 1000 | yes | yes |
| 2023 | no | `true_goes16` | `onset` | `first_event` | 68 | 91 | 0.6912 | 0.4615 | 0.2296 | [0.0756, 0.3817] | 1000 | yes | yes |
| 2023 | no | `true_goes16` | `disk` | `cmd_over_60` | 49 | 75 | 0.1837 | 0.2533 | -0.0697 | [-0.1953, 0.0667] | 1000 | yes | no |

| factor | 2014 | 2015 | 2016 | 2017 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| `class` | yes | no | no | no | no | yes |
| `onset` | yes | no | no | no | yes | yes |
| `disk` | yes | no | no | no | no | no |

`decision`: `factors_met_in_both_cycle25_years` 1 (`onset`), `factors_met_in_one_cycle25_year` `class`; `reading`
`E2_onset`; `outcome_label` `result:goal-met`.

## Runs by factor, bin and status

`share of classified` is n/a for the excluded bins (`unmatched`, `unknown`, `no_srs_location`). Class bins are compared
only within a year; `class_scale` is `scaled_goes15` in 2014 to 2017 and `true_goes16` in 2022 and 2023.

| year | fallback | factor | bin | status | runs | positive windows | alarmed positive windows | HARPs | share of status | share of classified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `class` | `M1.0_M1.9` | `missed` | 32 | 576 | 0 | 19 | 0.4848 | 0.5926 |
| 2014 | no | `class` | `M2.0_M4.9` | `missed` | 10 | 227 | 0 | 7 | 0.1515 | 0.1852 |
| 2014 | no | `class` | `M5.0_plus` | `missed` | 12 | 356 | 0 | 11 | 0.1818 | 0.2222 |
| 2014 | no | `class` | `unmatched` | `missed` | 12 | 186 | 0 | 9 | 0.1818 | n/a |
| 2014 | no | `class` | `M1.0_M1.9` | `alarmed` | 3 | 94 | 10 | 2 | 0.1364 | 0.1579 |
| 2014 | no | `class` | `M2.0_M4.9` | `alarmed` | 8 | 345 | 249 | 5 | 0.3636 | 0.4211 |
| 2014 | no | `class` | `M5.0_plus` | `alarmed` | 8 | 589 | 408 | 7 | 0.3636 | 0.4211 |
| 2014 | no | `class` | `unmatched` | `alarmed` | 3 | 63 | 21 | 2 | 0.1364 | n/a |
| 2014 | no | `onset` | `first_event` | `missed` | 42 | 844 | 0 | 31 | 0.6364 | 0.7241 |
| 2014 | no | `onset` | `follow_up` | `missed` | 16 | 406 | 0 | 11 | 0.2424 | 0.2759 |
| 2014 | no | `onset` | `unknown` | `missed` | 8 | 95 | 0 | 5 | 0.1212 | n/a |
| 2014 | no | `onset` | `first_event` | `alarmed` | 7 | 345 | 193 | 6 | 0.3182 | 0.3684 |
| 2014 | no | `onset` | `follow_up` | `alarmed` | 12 | 683 | 474 | 6 | 0.5455 | 0.6316 |
| 2014 | no | `onset` | `unknown` | `alarmed` | 3 | 63 | 21 | 2 | 0.1364 | n/a |
| 2014 | no | `disk` | `cmd_0_30` | `missed` | 20 | 523 | 0 | 16 | 0.3030 | 0.4000 |
| 2014 | no | `disk` | `cmd_30_60` | `missed` | 15 | 231 | 0 | 11 | 0.2273 | 0.3000 |
| 2014 | no | `disk` | `cmd_over_60` | `missed` | 15 | 348 | 0 | 13 | 0.2273 | 0.3000 |
| 2014 | no | `disk` | `no_srs_location` | `missed` | 16 | 243 | 0 | 11 | 0.2424 | n/a |
| 2014 | no | `disk` | `cmd_0_30` | `alarmed` | 7 | 480 | 343 | 4 | 0.3182 | 0.4118 |
| 2014 | no | `disk` | `cmd_30_60` | `alarmed` | 9 | 390 | 237 | 8 | 0.4091 | 0.5294 |
| 2014 | no | `disk` | `cmd_over_60` | `alarmed` | 1 | 24 | 3 | 1 | 0.0455 | 0.0588 |
| 2014 | no | `disk` | `no_srs_location` | `alarmed` | 5 | 197 | 105 | 4 | 0.2273 | n/a |
| 2015 | no | `class` | `M1.0_M1.9` | `missed` | 13 | 214 | 0 | 10 | 0.4815 | 0.5200 |
| 2015 | no | `class` | `M2.0_M4.9` | `missed` | 8 | 190 | 0 | 8 | 0.2963 | 0.3200 |
| 2015 | no | `class` | `M5.0_plus` | `missed` | 4 | 76 | 0 | 3 | 0.1481 | 0.1600 |
| 2015 | no | `class` | `unmatched` | `missed` | 2 | 33 | 0 | 1 | 0.0741 | n/a |
| 2015 | no | `class` | `M1.0_M1.9` | `alarmed` | 8 | 203 | 101 | 7 | 0.2667 | 0.2759 |
| 2015 | no | `class` | `M2.0_M4.9` | `alarmed` | 14 | 452 | 211 | 10 | 0.4667 | 0.4828 |
| 2015 | no | `class` | `M5.0_plus` | `alarmed` | 7 | 269 | 216 | 4 | 0.2333 | 0.2414 |
| 2015 | no | `class` | `unmatched` | `alarmed` | 1 | 24 | 17 | 1 | 0.0333 | n/a |
| 2015 | no | `onset` | `first_event` | `missed` | 16 | 323 | 0 | 12 | 0.5926 | 0.6154 |
| 2015 | no | `onset` | `follow_up` | `missed` | 10 | 166 | 0 | 7 | 0.3704 | 0.3846 |
| 2015 | no | `onset` | `unknown` | `missed` | 1 | 24 | 0 | 1 | 0.0370 | n/a |
| 2015 | no | `onset` | `first_event` | `alarmed` | 15 | 623 | 295 | 15 | 0.5000 | 0.5000 |
| 2015 | no | `onset` | `follow_up` | `alarmed` | 15 | 325 | 250 | 5 | 0.5000 | 0.5000 |
| 2015 | no | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2015 | no | `disk` | `cmd_0_30` | `missed` | 8 | 180 | 0 | 7 | 0.2963 | 0.3810 |
| 2015 | no | `disk` | `cmd_30_60` | `missed` | 6 | 153 | 0 | 6 | 0.2222 | 0.2857 |
| 2015 | no | `disk` | `cmd_over_60` | `missed` | 7 | 89 | 0 | 5 | 0.2593 | 0.3333 |
| 2015 | no | `disk` | `no_srs_location` | `missed` | 6 | 91 | 0 | 5 | 0.2222 | n/a |
| 2015 | no | `disk` | `cmd_0_30` | `alarmed` | 9 | 325 | 251 | 5 | 0.3000 | 0.3600 |
| 2015 | no | `disk` | `cmd_30_60` | `alarmed` | 13 | 418 | 210 | 8 | 0.4333 | 0.5200 |
| 2015 | no | `disk` | `cmd_over_60` | `alarmed` | 3 | 83 | 24 | 3 | 0.1000 | 0.1200 |
| 2015 | no | `disk` | `no_srs_location` | `alarmed` | 5 | 122 | 60 | 5 | 0.1667 | n/a |
| 2016 | no | `class` | `M1.0_M1.9` | `missed` | 1 | 22 | 0 | 1 | 0.3333 | 0.3333 |
| 2016 | no | `class` | `M2.0_M4.9` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | no | `class` | `M5.0_plus` | `missed` | 2 | 51 | 0 | 2 | 0.6667 | 0.6667 |
| 2016 | no | `class` | `unmatched` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | no | `class` | `M1.0_M1.9` | `alarmed` | 4 | 106 | 84 | 2 | 0.8000 | 0.8000 |
| 2016 | no | `class` | `M2.0_M4.9` | `alarmed` | 1 | 35 | 10 | 1 | 0.2000 | 0.2000 |
| 2016 | no | `class` | `M5.0_plus` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | no | `class` | `unmatched` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | no | `onset` | `first_event` | `missed` | 2 | 46 | 0 | 2 | 0.6667 | 0.6667 |
| 2016 | no | `onset` | `follow_up` | `missed` | 1 | 27 | 0 | 1 | 0.3333 | 0.3333 |
| 2016 | no | `onset` | `unknown` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | no | `onset` | `first_event` | `alarmed` | 2 | 43 | 25 | 2 | 0.4000 | 0.4000 |
| 2016 | no | `onset` | `follow_up` | `alarmed` | 3 | 98 | 69 | 2 | 0.6000 | 0.6000 |
| 2016 | no | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | no | `disk` | `cmd_0_30` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | no | `disk` | `cmd_30_60` | `missed` | 2 | 51 | 0 | 2 | 0.6667 | 1.0000 |
| 2016 | no | `disk` | `cmd_over_60` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | no | `disk` | `no_srs_location` | `missed` | 1 | 22 | 0 | 1 | 0.3333 | n/a |
| 2016 | no | `disk` | `cmd_0_30` | `alarmed` | 2 | 48 | 35 | 1 | 0.4000 | 0.4000 |
| 2016 | no | `disk` | `cmd_30_60` | `alarmed` | 2 | 58 | 49 | 2 | 0.4000 | 0.4000 |
| 2016 | no | `disk` | `cmd_over_60` | `alarmed` | 1 | 35 | 10 | 1 | 0.2000 | 0.2000 |
| 2016 | no | `disk` | `no_srs_location` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `class` | `M1.0_M1.9` | `missed` | 2 | 27 | 0 | 2 | 0.6667 | 0.6667 |
| 2017 | no | `class` | `M2.0_M4.9` | `missed` | 1 | 19 | 0 | 1 | 0.3333 | 0.3333 |
| 2017 | no | `class` | `M5.0_plus` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `class` | `unmatched` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `class` | `M1.0_M1.9` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `class` | `M2.0_M4.9` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `class` | `M5.0_plus` | `alarmed` | 3 | 219 | 177 | 2 | 1.0000 | 1.0000 |
| 2017 | no | `class` | `unmatched` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `onset` | `first_event` | `missed` | 2 | 22 | 0 | 2 | 0.6667 | 1.0000 |
| 2017 | no | `onset` | `follow_up` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `onset` | `unknown` | `missed` | 1 | 24 | 0 | 1 | 0.3333 | n/a |
| 2017 | no | `onset` | `first_event` | `alarmed` | 2 | 79 | 55 | 2 | 0.6667 | 0.6667 |
| 2017 | no | `onset` | `follow_up` | `alarmed` | 1 | 140 | 122 | 1 | 0.3333 | 0.3333 |
| 2017 | no | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `disk` | `cmd_0_30` | `missed` | 2 | 22 | 0 | 2 | 0.6667 | 0.6667 |
| 2017 | no | `disk` | `cmd_30_60` | `missed` | 1 | 24 | 0 | 1 | 0.3333 | 0.3333 |
| 2017 | no | `disk` | `cmd_over_60` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `disk` | `no_srs_location` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `disk` | `cmd_0_30` | `alarmed` | 2 | 154 | 134 | 1 | 0.6667 | 0.6667 |
| 2017 | no | `disk` | `cmd_30_60` | `alarmed` | 1 | 65 | 43 | 1 | 0.3333 | 0.3333 |
| 2017 | no | `disk` | `cmd_over_60` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `disk` | `no_srs_location` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2022 | yes | `class` | `M1.0_M1.9` | `missed` | 17 | 428 | 0 | 15 | 0.5312 | 0.5312 |
| 2022 | yes | `class` | `M2.0_M4.9` | `missed` | 11 | 246 | 0 | 11 | 0.3438 | 0.3438 |
| 2022 | yes | `class` | `M5.0_plus` | `missed` | 4 | 59 | 0 | 3 | 0.1250 | 0.1250 |
| 2022 | yes | `class` | `unmatched` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2022 | yes | `class` | `M1.0_M1.9` | `alarmed` | 16 | 366 | 255 | 13 | 0.4000 | 0.4211 |
| 2022 | yes | `class` | `M2.0_M4.9` | `alarmed` | 10 | 405 | 309 | 8 | 0.2500 | 0.2632 |
| 2022 | yes | `class` | `M5.0_plus` | `alarmed` | 12 | 645 | 471 | 10 | 0.3000 | 0.3158 |
| 2022 | yes | `class` | `unmatched` | `alarmed` | 2 | 41 | 21 | 2 | 0.0500 | n/a |
| 2022 | yes | `onset` | `first_event` | `missed` | 23 | 550 | 0 | 21 | 0.7188 | 0.7419 |
| 2022 | yes | `onset` | `follow_up` | `missed` | 8 | 166 | 0 | 7 | 0.2500 | 0.2581 |
| 2022 | yes | `onset` | `unknown` | `missed` | 1 | 17 | 0 | 1 | 0.0312 | n/a |
| 2022 | yes | `onset` | `first_event` | `alarmed` | 20 | 722 | 482 | 17 | 0.5000 | 0.5128 |
| 2022 | yes | `onset` | `follow_up` | `alarmed` | 19 | 711 | 554 | 11 | 0.4750 | 0.4872 |
| 2022 | yes | `onset` | `unknown` | `alarmed` | 1 | 24 | 20 | 1 | 0.0250 | n/a |
| 2022 | yes | `disk` | `cmd_0_30` | `missed` | 12 | 319 | 0 | 11 | 0.3750 | 0.4800 |
| 2022 | yes | `disk` | `cmd_30_60` | `missed` | 9 | 219 | 0 | 9 | 0.2812 | 0.3600 |
| 2022 | yes | `disk` | `cmd_over_60` | `missed` | 4 | 57 | 0 | 3 | 0.1250 | 0.1600 |
| 2022 | yes | `disk` | `no_srs_location` | `missed` | 7 | 138 | 0 | 7 | 0.2188 | n/a |
| 2022 | yes | `disk` | `cmd_0_30` | `alarmed` | 13 | 550 | 413 | 9 | 0.3250 | 0.4062 |
| 2022 | yes | `disk` | `cmd_30_60` | `alarmed` | 10 | 302 | 238 | 10 | 0.2500 | 0.3125 |
| 2022 | yes | `disk` | `cmd_over_60` | `alarmed` | 9 | 351 | 258 | 7 | 0.2250 | 0.2812 |
| 2022 | yes | `disk` | `no_srs_location` | `alarmed` | 8 | 254 | 147 | 8 | 0.2000 | n/a |
| 2023 | no | `class` | `M1.0_M1.9` | `missed` | 45 | 879 | 0 | 34 | 0.6618 | 0.6716 |
| 2023 | no | `class` | `M2.0_M4.9` | `missed` | 17 | 325 | 0 | 16 | 0.2500 | 0.2537 |
| 2023 | no | `class` | `M5.0_plus` | `missed` | 5 | 142 | 0 | 4 | 0.0735 | 0.0746 |
| 2023 | no | `class` | `unmatched` | `missed` | 1 | 24 | 0 | 1 | 0.0147 | n/a |
| 2023 | no | `class` | `M1.0_M1.9` | `alarmed` | 35 | 778 | 441 | 30 | 0.3846 | 0.3846 |
| 2023 | no | `class` | `M2.0_M4.9` | `alarmed` | 29 | 802 | 362 | 19 | 0.3187 | 0.3187 |
| 2023 | no | `class` | `M5.0_plus` | `alarmed` | 27 | 1141 | 784 | 20 | 0.2967 | 0.2967 |
| 2023 | no | `class` | `unmatched` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | no | `onset` | `first_event` | `missed` | 47 | 980 | 0 | 41 | 0.6912 | 0.6912 |
| 2023 | no | `onset` | `follow_up` | `missed` | 21 | 390 | 0 | 15 | 0.3088 | 0.3088 |
| 2023 | no | `onset` | `unknown` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | no | `onset` | `first_event` | `alarmed` | 42 | 1229 | 660 | 34 | 0.4615 | 0.4615 |
| 2023 | no | `onset` | `follow_up` | `alarmed` | 49 | 1492 | 927 | 30 | 0.5385 | 0.5385 |
| 2023 | no | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | no | `disk` | `cmd_0_30` | `missed` | 20 | 409 | 0 | 18 | 0.2941 | 0.4082 |
| 2023 | no | `disk` | `cmd_30_60` | `missed` | 20 | 415 | 0 | 15 | 0.2941 | 0.4082 |
| 2023 | no | `disk` | `cmd_over_60` | `missed` | 9 | 144 | 0 | 8 | 0.1324 | 0.1837 |
| 2023 | no | `disk` | `no_srs_location` | `missed` | 19 | 402 | 0 | 18 | 0.2794 | n/a |
| 2023 | no | `disk` | `cmd_0_30` | `alarmed` | 23 | 712 | 381 | 19 | 0.2527 | 0.3067 |
| 2023 | no | `disk` | `cmd_30_60` | `alarmed` | 33 | 1021 | 631 | 27 | 0.3626 | 0.4400 |
| 2023 | no | `disk` | `cmd_over_60` | `alarmed` | 19 | 449 | 224 | 16 | 0.2088 | 0.2533 |
| 2023 | no | `disk` | `no_srs_location` | `alarmed` | 16 | 539 | 351 | 15 | 0.1758 | n/a |

## Lead times of alarmed runs (descriptive)

`lead_hours`: first matched peak minus first alert time. `lead_from_episode_hours`: first matched peak minus the start
of the alert episode that contains the first alarmed window, which may begin before run start. `delay_hours`: first
alert time minus run start. Lead times cover alarmed runs with a matched event, delays all alarmed runs. Hours; bins are
half-open. Lead times enter no reading rule.

| year | fallback | measure | group | runs | min | q10 | q25 | median | q75 | q90 | max | below_0 | 0_to_6 | 6_to_12 | 12_to_24 | 24_and_above |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `lead_hours` | `all` | 19 | -19.3569 | -2.3569 | 0.9764 | 16.0931 | 23.4431 | 23.8864 | 28.3931 | 4 | 4 | 1 | 9 | 1 |
| 2014 | no | `lead_hours` | `M1.0_M1.9` | 3 | 2.8597 | 3.2831 | 3.9181 | 4.9764 | 14.1597 | 19.6697 | 23.3431 | 0 | 2 | 0 | 1 | 0 |
| 2014 | no | `lead_hours` | `M2.0_M4.9` | 8 | -0.8736 | 0.2464 | 1.1014 | 13.8264 | 23.5056 | 25.3131 | 28.3931 | 1 | 2 | 1 | 3 | 1 |
| 2014 | no | `lead_hours` | `M5.0_plus` | 8 | -19.3569 | -8.7169 | -2.4694 | 20.3931 | 23.6056 | 23.8131 | 23.8597 | 3 | 0 | 0 | 5 | 0 |
| 2014 | no | `lead_hours` | `first_event` | 7 | -4.1569 | -2.8069 | -1.3903 | 2.8597 | 14.6681 | 20.2097 | 23.8597 | 3 | 1 | 1 | 2 | 0 |
| 2014 | no | `lead_hours` | `follow_up` | 12 | -19.3569 | 0.7764 | 4.0389 | 23.1764 | 23.6056 | 23.9731 | 28.3931 | 1 | 3 | 0 | 7 | 1 |
| 2014 | no | `lead_from_episode_hours` | `all` | 19 | -19.3569 | -2.3569 | 0.9764 | 16.0931 | 27.4681 | 56.0731 | 97.0097 | 4 | 4 | 1 | 3 | 7 |
| 2014 | no | `lead_from_episode_hours` | `M1.0_M1.9` | 3 | 2.8597 | 3.2831 | 3.9181 | 4.9764 | 14.6597 | 20.4697 | 24.3431 | 0 | 2 | 0 | 0 | 1 |
| 2014 | no | `lead_from_episode_hours` | `M2.0_M4.9` | 8 | -0.8736 | 0.2464 | 1.1014 | 13.8264 | 34.6306 | 57.4381 | 66.9931 | 1 | 2 | 1 | 1 | 3 |
| 2014 | no | `lead_from_episode_hours` | `M5.0_plus` | 8 | -19.3569 | -8.7169 | -2.4694 | 20.7847 | 28.3722 | 52.8047 | 97.0097 | 3 | 0 | 0 | 2 | 3 |
| 2014 | no | `lead_from_episode_hours` | `first_event` | 7 | -4.1569 | -2.8069 | -1.3903 | 2.8597 | 14.6681 | 24.2097 | 33.8597 | 3 | 1 | 1 | 1 | 1 |
| 2014 | no | `lead_from_episode_hours` | `follow_up` | 12 | -19.3569 | 0.7764 | 4.0389 | 24.0681 | 34.6306 | 65.6281 | 97.0097 | 1 | 3 | 0 | 2 | 6 |
| 2014 | no | `delay_hours` | `all` | 22 | 0.0000 | 0.0000 | 0.0000 | 1.5000 | 20.7500 | 24.9000 | 28.0000 | 0 | 12 | 2 | 4 | 4 |
| 2014 | no | `delay_hours` | `M1.0_M1.9` | 3 | 0.0000 | 3.8000 | 9.5000 | 19.0000 | 20.0000 | 20.6000 | 21.0000 | 0 | 1 | 0 | 2 | 0 |
| 2014 | no | `delay_hours` | `M2.0_M4.9` | 8 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 10.7500 | 22.6000 | 24.0000 | 0 | 5 | 1 | 1 | 1 |
| 2014 | no | `delay_hours` | `M5.0_plus` | 8 | 0.0000 | 0.0000 | 0.0000 | 3.0000 | 25.5000 | 27.3000 | 28.0000 | 0 | 4 | 1 | 0 | 3 |
| 2014 | no | `delay_hours` | `first_event` | 7 | 0.0000 | 1.2000 | 4.0000 | 21.0000 | 24.5000 | 26.2000 | 28.0000 | 0 | 2 | 1 | 1 | 3 |
| 2014 | no | `delay_hours` | `follow_up` | 12 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 10.0000 | 21.7000 | 27.0000 | 0 | 8 | 1 | 2 | 1 |
| 2015 | no | `lead_hours` | `all` | 29 | -6.8069 | 0.8831 | 4.0767 | 12.0931 | 23.1600 | 23.6764 | 23.9764 | 3 | 9 | 2 | 15 | 0 |
| 2015 | no | `lead_hours` | `M1.0_M1.9` | 8 | 4.0597 | 4.0716 | 4.2767 | 11.2014 | 16.5098 | 23.2199 | 23.2431 | 0 | 3 | 1 | 4 | 0 |
| 2015 | no | `lead_hours` | `M2.0_M4.9` | 14 | -6.0900 | -3.0584 | 3.8265 | 11.3264 | 22.3431 | 23.5364 | 23.8767 | 2 | 4 | 1 | 7 | 0 |
| 2015 | no | `lead_hours` | `M5.0_plus` | 7 | -6.8069 | -0.0269 | 4.4931 | 15.1597 | 23.4183 | 23.7966 | 23.9764 | 1 | 2 | 0 | 4 | 0 |
| 2015 | no | `lead_hours` | `first_event` | 15 | -6.8069 | -5.8233 | 3.8599 | 4.3433 | 16.1347 | 23.1497 | 23.6767 | 3 | 5 | 1 | 6 | 0 |
| 2015 | no | `lead_hours` | `follow_up` | 14 | 2.4597 | 4.4931 | 5.8014 | 17.7515 | 23.2099 | 23.8166 | 23.9764 | 0 | 4 | 1 | 9 | 0 |
| 2015 | no | `lead_from_episode_hours` | `all` | 29 | -6.8069 | 0.8831 | 4.0767 | 12.0931 | 24.2431 | 28.3033 | 55.2097 | 3 | 9 | 2 | 6 | 9 |
| 2015 | no | `lead_from_episode_hours` | `M1.0_M1.9` | 8 | 4.0597 | 4.0716 | 4.2767 | 11.2014 | 16.7681 | 24.8331 | 26.2100 | 0 | 3 | 1 | 2 | 2 |
| 2015 | no | `lead_from_episode_hours` | `M2.0_M4.9` | 14 | -6.0900 | -3.0584 | 3.8265 | 11.3264 | 23.0931 | 43.7166 | 55.2097 | 2 | 4 | 1 | 3 | 4 |
| 2015 | no | `lead_from_episode_hours` | `M5.0_plus` | 7 | -6.8069 | -0.0269 | 4.4931 | 15.1597 | 25.5682 | 30.3667 | 36.6767 | 1 | 2 | 0 | 1 | 3 |
| 2015 | no | `lead_from_episode_hours` | `first_event` | 15 | -6.8069 | -5.8233 | 3.8599 | 4.3433 | 16.1347 | 24.1497 | 36.6767 | 3 | 5 | 1 | 3 | 3 |
| 2015 | no | `lead_from_episode_hours` | `follow_up` | 14 | 2.4597 | 4.4931 | 5.8014 | 17.7515 | 25.8641 | 44.1767 | 55.2097 | 0 | 4 | 1 | 3 | 6 |
| 2015 | no | `delay_hours` | `all` | 30 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 12.5000 | 19.1000 | 30.0000 | 0 | 19 | 3 | 7 | 1 |
| 2015 | no | `delay_hours` | `M1.0_M1.9` | 8 | 0.0000 | 0.0000 | 0.0000 | 5.0000 | 19.0000 | 19.0000 | 19.0000 | 0 | 4 | 1 | 3 | 0 |
| 2015 | no | `delay_hours` | `M2.0_M4.9` | 14 | 0.0000 | 0.0000 | 0.0000 | 3.5000 | 15.2500 | 20.0000 | 30.0000 | 0 | 8 | 1 | 4 | 1 |
| 2015 | no | `delay_hours` | `M5.0_plus` | 7 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 2.0000 | 6.8000 | 11.0000 | 0 | 6 | 1 | 0 | 0 |
| 2015 | no | `delay_hours` | `first_event` | 15 | 0.0000 | 0.0000 | 7.0000 | 13.0000 | 19.0000 | 20.0000 | 30.0000 | 0 | 4 | 3 | 7 | 1 |
| 2015 | no | `delay_hours` | `follow_up` | 15 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.8000 | 4.0000 | 0 | 15 | 0 | 0 | 0 |
| 2016 | no | `lead_hours` | `all` | 5 | 9.5433 | 11.4833 | 14.3933 | 22.9767 | 23.0100 | 23.0300 | 23.0433 | 0 | 0 | 1 | 4 | 0 |
| 2016 | no | `lead_hours` | `M1.0_M1.9` | 4 | 14.3933 | 16.9683 | 20.8308 | 22.9933 | 23.0183 | 23.0333 | 23.0433 | 0 | 0 | 0 | 4 | 0 |
| 2016 | no | `lead_hours` | `M2.0_M4.9` | 1 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 0 | 0 | 1 | 0 | 0 |
| 2016 | no | `lead_hours` | `M5.0_plus` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2016 | no | `lead_hours` | `first_event` | 2 | 14.3933 | 15.2517 | 16.5392 | 18.6850 | 20.8308 | 22.1183 | 22.9767 | 0 | 0 | 0 | 2 | 0 |
| 2016 | no | `lead_hours` | `follow_up` | 3 | 9.5433 | 12.2367 | 16.2767 | 23.0100 | 23.0267 | 23.0367 | 23.0433 | 0 | 0 | 1 | 2 | 0 |
| 2016 | no | `lead_from_episode_hours` | `all` | 5 | 9.5433 | 11.4833 | 14.3933 | 22.9767 | 35.0433 | 39.8233 | 43.0100 | 0 | 0 | 1 | 2 | 2 |
| 2016 | no | `lead_from_episode_hours` | `M1.0_M1.9` | 4 | 14.3933 | 16.9683 | 20.8308 | 29.0100 | 37.0350 | 40.6200 | 43.0100 | 0 | 0 | 0 | 2 | 2 |
| 2016 | no | `lead_from_episode_hours` | `M2.0_M4.9` | 1 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 0 | 0 | 1 | 0 | 0 |
| 2016 | no | `lead_from_episode_hours` | `M5.0_plus` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2016 | no | `lead_from_episode_hours` | `first_event` | 2 | 14.3933 | 15.2517 | 16.5392 | 18.6850 | 20.8308 | 22.1183 | 22.9767 | 0 | 0 | 0 | 2 | 0 |
| 2016 | no | `lead_from_episode_hours` | `follow_up` | 3 | 9.5433 | 14.6433 | 22.2933 | 35.0433 | 39.0267 | 41.4167 | 43.0100 | 0 | 0 | 1 | 0 | 2 |
| 2016 | no | `delay_hours` | `all` | 5 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 9.0000 | 12.0000 | 14.0000 | 0 | 3 | 1 | 1 | 0 |
| 2016 | no | `delay_hours` | `M1.0_M1.9` | 4 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 3.0000 | 6.6000 | 9.0000 | 0 | 3 | 1 | 0 | 0 |
| 2016 | no | `delay_hours` | `M2.0_M4.9` | 1 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 0 | 0 | 0 | 1 | 0 |
| 2016 | no | `delay_hours` | `M5.0_plus` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2016 | no | `delay_hours` | `first_event` | 2 | 1.0000 | 1.8000 | 3.0000 | 5.0000 | 7.0000 | 8.2000 | 9.0000 | 0 | 1 | 1 | 0 | 0 |
| 2016 | no | `delay_hours` | `follow_up` | 3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 7.0000 | 11.2000 | 14.0000 | 0 | 2 | 0 | 1 | 0 |
| 2017 | no | `lead_hours` | `all` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | no | `lead_hours` | `M1.0_M1.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `lead_hours` | `M2.0_M4.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `lead_hours` | `M5.0_plus` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | no | `lead_hours` | `first_event` | 2 | 2.4103 | 3.0519 | 4.0144 | 5.6186 | 7.2228 | 8.1853 | 8.8269 | 0 | 1 | 1 | 0 | 0 |
| 2017 | no | `lead_hours` | `follow_up` | 1 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 0 | 1 | 0 | 0 | 0 |
| 2017 | no | `lead_from_episode_hours` | `all` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | no | `lead_from_episode_hours` | `M1.0_M1.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `lead_from_episode_hours` | `M2.0_M4.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `lead_from_episode_hours` | `M5.0_plus` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | no | `lead_from_episode_hours` | `first_event` | 2 | 2.4103 | 3.0519 | 4.0144 | 5.6186 | 7.2228 | 8.1853 | 8.8269 | 0 | 1 | 1 | 0 | 0 |
| 2017 | no | `lead_from_episode_hours` | `follow_up` | 1 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 0 | 1 | 0 | 0 | 0 |
| 2017 | no | `delay_hours` | `all` | 3 | 0.0000 | 0.4000 | 1.0000 | 2.0000 | 11.5000 | 17.2000 | 21.0000 | 0 | 2 | 0 | 1 | 0 |
| 2017 | no | `delay_hours` | `M1.0_M1.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `delay_hours` | `M2.0_M4.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `delay_hours` | `M5.0_plus` | 3 | 0.0000 | 0.4000 | 1.0000 | 2.0000 | 11.5000 | 17.2000 | 21.0000 | 0 | 2 | 0 | 1 | 0 |
| 2017 | no | `delay_hours` | `first_event` | 2 | 2.0000 | 3.9000 | 6.7500 | 11.5000 | 16.2500 | 19.1000 | 21.0000 | 0 | 1 | 0 | 1 | 0 |
| 2017 | no | `delay_hours` | `follow_up` | 1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 | 1 | 0 | 0 | 0 |
| 2022 | yes | `lead_hours` | `all` | 38 | -11.7564 | 2.6819 | 12.9019 | 22.6353 | 23.5811 | 23.8253 | 23.9436 | 3 | 5 | 1 | 29 | 0 |
| 2022 | yes | `lead_hours` | `M1.0_M1.9` | 16 | 5.1103 | 10.1519 | 19.6603 | 23.0686 | 23.4811 | 23.7103 | 23.8603 | 0 | 1 | 1 | 14 | 0 |
| 2022 | yes | `lead_hours` | `M2.0_M4.9` | 10 | -11.7564 | 2.5686 | 14.7019 | 22.9186 | 23.8353 | 23.9136 | 23.9436 | 1 | 1 | 0 | 8 | 0 |
| 2022 | yes | `lead_hours` | `M5.0_plus` | 12 | -7.8231 | -0.2114 | 2.8061 | 18.4186 | 23.3394 | 23.5869 | 23.8103 | 2 | 3 | 0 | 7 | 0 |
| 2022 | yes | `lead_hours` | `first_event` | 20 | -11.7564 | -1.0881 | 4.6894 | 18.4936 | 23.0561 | 23.6636 | 23.9103 | 3 | 3 | 1 | 13 | 0 |
| 2022 | yes | `lead_hours` | `follow_up` | 17 | 4.1603 | 10.1669 | 22.2436 | 23.5269 | 23.7269 | 23.8736 | 23.9436 | 0 | 2 | 0 | 15 | 0 |
| 2022 | yes | `lead_from_episode_hours` | `all` | 38 | -11.7564 | 2.6819 | 13.4019 | 23.0769 | 37.0686 | 57.6536 | 98.6936 | 3 | 5 | 1 | 11 | 18 |
| 2022 | yes | `lead_from_episode_hours` | `M1.0_M1.9` | 16 | 5.1103 | 11.1519 | 19.6603 | 31.1603 | 41.5561 | 64.0186 | 98.6936 | 0 | 1 | 1 | 4 | 10 |
| 2022 | yes | `lead_from_episode_hours` | `M2.0_M4.9` | 10 | -11.7564 | 2.5686 | 14.7019 | 23.0769 | 29.3603 | 42.4986 | 56.9436 | 1 | 1 | 0 | 4 | 4 |
| 2022 | yes | `lead_from_episode_hours` | `M5.0_plus` | 12 | -7.8231 | -0.2114 | 2.8061 | 18.4186 | 28.8978 | 46.7303 | 67.5269 | 2 | 3 | 0 | 3 | 4 |
| 2022 | yes | `lead_from_episode_hours` | `first_event` | 20 | -11.7564 | -1.0881 | 4.6894 | 18.4936 | 25.0978 | 39.4486 | 98.6936 | 3 | 3 | 1 | 8 | 5 |
| 2022 | yes | `lead_from_episode_hours` | `follow_up` | 17 | 4.1603 | 11.3669 | 22.2436 | 29.8603 | 41.8103 | 61.1769 | 68.7269 | 0 | 2 | 0 | 3 | 12 |
| 2022 | yes | `delay_hours` | `all` | 40 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 4.7500 | 19.1000 | 35.0000 | 0 | 30 | 3 | 4 | 3 |
| 2022 | yes | `delay_hours` | `M1.0_M1.9` | 16 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 2.0000 | 5.5000 | 12.0000 | 0 | 14 | 1 | 1 | 0 |
| 2022 | yes | `delay_hours` | `M2.0_M4.9` | 10 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.5000 | 13.4000 | 35.0000 | 0 | 8 | 1 | 0 | 1 |
| 2022 | yes | `delay_hours` | `M5.0_plus` | 12 | 0.0000 | 0.0000 | 0.0000 | 4.5000 | 19.2500 | 25.4000 | 31.0000 | 0 | 6 | 1 | 3 | 2 |
| 2022 | yes | `delay_hours` | `first_event` | 20 | 0.0000 | 0.0000 | 0.0000 | 3.0000 | 12.5000 | 26.5000 | 35.0000 | 0 | 11 | 3 | 3 | 3 |
| 2022 | yes | `delay_hours` | `follow_up` | 19 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.4000 | 19.0000 | 0 | 18 | 0 | 1 | 0 |
| 2023 | no | `lead_hours` | `all` | 91 | -20.4897 | 0.0103 | 7.6019 | 15.4269 | 23.3769 | 23.8603 | 23.9769 | 9 | 11 | 18 | 53 | 0 |
| 2023 | no | `lead_hours` | `M1.0_M1.9` | 35 | -20.4897 | 3.5503 | 11.5353 | 21.4769 | 23.7519 | 23.8703 | 23.9769 | 2 | 3 | 5 | 25 | 0 |
| 2023 | no | `lead_hours` | `M2.0_M4.9` | 29 | -8.8397 | 1.8503 | 7.6769 | 12.8103 | 22.3436 | 23.8003 | 23.9769 | 2 | 4 | 7 | 16 | 0 |
| 2023 | no | `lead_hours` | `M5.0_plus` | 27 | -10.2731 | -2.0064 | 0.9186 | 11.6436 | 21.1853 | 23.4636 | 23.9103 | 5 | 4 | 6 | 12 | 0 |
| 2023 | no | `lead_hours` | `first_event` | 42 | -20.4897 | -0.7247 | 7.5644 | 16.3519 | 23.3853 | 23.8436 | 23.9769 | 5 | 4 | 7 | 26 | 0 |
| 2023 | no | `lead_hours` | `follow_up` | 49 | -8.8397 | 1.0836 | 8.6603 | 15.2436 | 23.2936 | 23.8636 | 23.9103 | 4 | 7 | 11 | 27 | 0 |
| 2023 | no | `lead_from_episode_hours` | `all` | 91 | -20.4897 | 0.0103 | 7.6019 | 15.4269 | 24.7269 | 45.3603 | 168.7936 | 9 | 11 | 18 | 28 | 25 |
| 2023 | no | `lead_from_episode_hours` | `M1.0_M1.9` | 35 | -20.4897 | 3.5503 | 11.5353 | 21.4769 | 28.9769 | 45.9503 | 168.7936 | 2 | 3 | 5 | 11 | 14 |
| 2023 | no | `lead_from_episode_hours` | `M2.0_M4.9` | 29 | -8.8397 | 1.8503 | 7.6769 | 12.8103 | 22.3436 | 43.4403 | 81.7769 | 2 | 4 | 7 | 9 | 7 |
| 2023 | no | `lead_from_episode_hours` | `M5.0_plus` | 27 | -10.2731 | -2.0064 | 0.9186 | 11.6436 | 21.1853 | 33.7836 | 110.9103 | 5 | 4 | 6 | 8 | 4 |
| 2023 | no | `lead_from_episode_hours` | `first_event` | 42 | -20.4897 | -0.7247 | 7.5644 | 16.3519 | 25.3061 | 42.9503 | 50.4603 | 5 | 4 | 7 | 14 | 12 |
| 2023 | no | `lead_from_episode_hours` | `follow_up` | 49 | -8.8397 | 1.0836 | 8.6603 | 15.2436 | 24.5603 | 60.2036 | 168.7936 | 4 | 7 | 11 | 14 | 13 |
| 2023 | no | `delay_hours` | `all` | 91 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 7.5000 | 13.0000 | 44.0000 | 0 | 63 | 14 | 10 | 4 |
| 2023 | no | `delay_hours` | `M1.0_M1.9` | 35 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 6.0000 | 14.6000 | 44.0000 | 0 | 25 | 6 | 3 | 1 |
| 2023 | no | `delay_hours` | `M2.0_M4.9` | 29 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 10.0000 | 13.6000 | 32.0000 | 0 | 18 | 5 | 4 | 2 |
| 2023 | no | `delay_hours` | `M5.0_plus` | 27 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 5.5000 | 12.0000 | 29.0000 | 0 | 20 | 3 | 3 | 1 |
| 2023 | no | `delay_hours` | `first_event` | 42 | 0.0000 | 0.0000 | 0.0000 | 2.5000 | 10.0000 | 16.9000 | 44.0000 | 0 | 25 | 10 | 5 | 2 |
| 2023 | no | `delay_hours` | `follow_up` | 49 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 3.0000 | 12.0000 | 32.0000 | 0 | 38 | 4 | 5 | 2 |

## Frozen-label results

Kept visible for comparison, copied from the frozen-label table of [the alert cooldown report](alert-cooldown-20261125.md)
and not recomputed. No run audit was made on frozen labels, and the values are not comparable with the tables above
because the labels differ.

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
default. Positive runs, not flares: one run can hold several events (77 runs in 2023) and one event can touch two runs or
two HARPs; counts are runs and windows, never independent events, and intervals are HARP-clustered. The bootstrap holds
the stored predictions and thresholds fixed. The relabelled labels come from SWAN-SF V2 GOES events and the SGAS and
`NOAA_ARS` recovery of `config/relabel-v1.json`, so a run can be positive through an event that SGAS lists with another
region or not at all; such runs stay unmatched (21 over six years, see the table above). SGAS peak times are whole
minutes and can differ from the GOES peak behind the label; no edge match occurred. Classes are issued classes on two
XRS scales; near M1.0 the class bins are scale-sensitive, which is why only 2022 and 2023 are read. `first_event` uses
SGAS events up to run start without issue delay and `NOAA_ARS`, a definitive association fixed after the fact: it is
retrospective and not available at forecast time, so the onset result says where misses sit, not that an onset input
would be causal. SGAS lists only events with a region it reports; quiet hours before a run therefore mean no reported
M/X event of the HARP, not no flaring at all. The disk position is the causal SRS position at run start, not at the
flare peak. Thirteen days have no SGAS file and one product has no issue time; runs touching such days can be unmatched
or unknown. 2022 is an alert fallback year. 2016 and 2017 have very few positive runs and are not assessable. Already
inspected years: adaptive development evidence, not an independent test. This audit must not feed any later selection
on the same years without a new protocol.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_missed_runs --config config/missed-run-audit-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/missed-run-audit-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `7a0e5eb0a0860051fa83764f8cc24f36cb5ae8384f0a683d06fc64dc10613536`; `selections.json` sha256
`f513c5e625aeafb3f0bb6df4b174250870244261b365fa4c15450da3655a5745`; `report.json` sha256
`7e06f2b06ba4bbd2ea0ab244de0fe208d95ec6e2590365e0b6d2d30d112fc77b`. Use a new output directory; the runner refuses to
overwrite an existing one.
