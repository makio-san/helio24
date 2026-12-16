# Causal SGAS onset state and stored score level of the positive runs the alert tier misses on the adopted pipeline (2026-12-16)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Already inspected years: adaptive development
evidence, not an independent test.

Reading `Q1_threshold_route`, outcome label `result:goal-met`, by the rule frozen in
[`config/causal-onset-audit-v1.json`](../config/causal-onset-audit-v1.json) before any count. The protocol carries an
`acceptance_rule` (`decision.causal_onset_with_agreed_route >= 1`); Hale `interpret_result` on
`artifacts/causal_onset_audit_20261216_r1` returns `accept` with observed value 1. That decision is the outcome, and the
frozen reading agrees with it: the causal onset condition holds in both 2022 and 2023 and the route is `threshold` in
both, so `Q1_threshold_route` is the first rule that holds.

- Causal onset: among classified missed runs the `causal_quiet` share (no SGAS M/X event of the HARP's `NOAA_ARS` in the
  products issued in the 75 hours up to run start minus 30 minutes) is 0.8125 in 2022 (alert fallback year) and 0.7500
  in 2023, against 0.5000 and 0.5495 among classified alarmed runs. The differences are 0.3125 (HARP-cluster 95% interval
  [0.0368, 0.5502]) and 0.2005 ([0.0317, 0.3370]), with 32 and 68 classified missed runs and 40 and 91 classified alarmed
  runs. No run in 2022 or 2023 is `no_history`.
- Route: of the missed `causal_quiet` runs, 24 of 26 in 2022 (`watch_share` 0.9231) and 42 of 51 in 2023 (0.8235) have
  at least one stored window at or above the stored watch threshold between run start minus 24 hours and the run's last
  window. Both are at least the frozen bound 0.5, so the route is `threshold` in both years. Over the run's own windows
  only (`watch_reached_in_run`) the counts are 22 of 26 and 41 of 51.
- Score level (descriptive): the median of the highest stored `ensemble` of a missed `causal_quiet` run divided by the
  stored alert threshold is 0.6039 in 2022 and 0.4115 in 2023; 9 of 26 and 11 of 51 of these runs lie in
  `0.75_to_1.00`, 6 of 26 and 14 of 51 below 0.25.
- Agreement with the retrospective onset flag of [the missed-run audit](missed-run-audit-20261213.md): among runs
  classified on both sides, `first_event` pairs with `causal_quiet` and `follow_up` with `causal_active` in 0.9355 of
  missed and 0.9487 of alarmed runs in 2022, and in 0.9412 and 0.8462 in 2023.
- 2014 and 2015 are assessable but the condition does not hold (intervals [-0.1445, 0.5778] and [-0.2667, 0.3215]);
  2016 and 2017 are not assessable. Their watch shares are 0.8864, 0.9412, 1.0000 and 0.6667. The protocol reports
  these years and never reads them.

Consequence: the onset concentration of the missed runs found retrospectively on 2026-12-13 is also found with an SGAS
state available at forecast time (up to the after-the-fact `NOAA_ARS` association, see Limits), and most of the missed
forecast-time quiet runs already reach the stored watch tier. The frozen follow-up of `Q1_threshold_route` is a protocol
on how quiet-state runs above the watch threshold are escalated (for example a state-aware alert rule), with no new
input; writing it is a later decision. Caution for that protocol: the stored watch tier reaches most positive runs of
any state (67 of 72 in 2022, 149 of 159 in 2023) at a window precision of 0.1452 and 0.1874, and the missed
`causal_active` runs reach it as well (5 of 6, 17 of 17), so reaching the watch tier is common and not by itself a sign
that escalation would keep precision. No model, label, threshold, operating point or dashboard setting is changed. The
run made 0 fits and 0 downloads. The reserved 2024 to 2025 test was not accessed.

## Why this was tried

Idea issue #69. The `E2_onset` reading of [the missed-run audit](missed-run-audit-20261213.md) (`result:goal-met`) rests
on a retrospective onset flag: SGAS events up to run start without any issue delay, attributed through `NOAA_ARS` after
the fact; its Limits say the flag is not available at forecast time.
[`config/activity-history-v1.json`](../config/activity-history-v1.json) already defines a causal SGAS state (products
issued at or before t - 30 min, 75-hour span, `history_available`, `reg_mx_3d`). [The alert cooldown
report](alert-cooldown-20261125.md) shows that the stored watch tier misses far fewer positive runs than the alert tier,
so a missed run can still sit above the watch threshold. Park, Leka, Kusano et al. 2020 (arXiv:2001.02808) evaluate the
first event of an active period separately; Camporeale and Berger 2025 (arXiv:2508.01114) report weak detection of the
first flare after quiet periods. SGAS here only describes evaluation positives of the stored control and is never a
model input, a threshold input or a label.

## What was run

One execution of the protocol exactly as merged, from `main` commit `b8411b7`
(`b8411b7656f159ecda86e72eb6098e28bdbfe299`), which contains the protocol commit `487ce99`: zero-fit audit, 0 model
fits, 0 new thresholds, 0 downloads. Wall time 16 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_causal_onset --config config/causal-onset-audit-v1.json --output artifacts/causal_onset_audit_20261216_r1
```

| item | sha256 |
| --- | --- |
| `config/causal-onset-audit-v1.json` | `7e12bec62cbdf6f0aaaf9697162998b11ee6912511f841251df3d8eade2b50a0` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `artifacts/missed_run_audit_20261213_r1/report.json` | `7e06f2b06ba4bbd2ea0ab244de0fe208d95ec6e2590365e0b6d2d30d112fc77b` |
| `config/missed-run-audit-v1.json` | `7a0e5eb0a0860051fa83764f8cc24f36cb5ae8384f0a683d06fc64dc10613536` |
| `data/activity_summaries_20261109_r1/manifest.json` | `bc41aee04ac893da9278ed1b4fd3f97b90e90e28a956f93b0e1125a5dd1eb91d` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `config/activity-history-v1.json` | `f8797376e56bf6be386181fd160f3fde21e8fa9797efe5274316b577cf195d40` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `artifacts/causal_onset_audit_20261216_r1/selections.json` | `db96c57fb4bb36833c35acf183171886507309e6901ad50ee4b5c4fd4974b662` |
| `artifacts/causal_onset_audit_20261216_r1/states.csv` | `780fafba2b30083d0ee2039ddcd7a75cf4c5d2ab1e6fdbd76542077ed3c92c99` |
| `artifacts/causal_onset_audit_20261216_r1/differences.csv` | `98b4609ac5f1739c68337c9fd29d45dbd5415e66a3321cbc68ecf565907e6fed` |
| `artifacts/causal_onset_audit_20261216_r1/score_scale.csv` | `ee313ce1f49895d2b025df6d8383a270cfec6d0165746313890f03b0389dc798` |
| `artifacts/causal_onset_audit_20261216_r1/agreement.csv` | `34dc6309ff84e48cd6253a3cf6d95a55601509d4b2f910df2a44b317a322fcf5` |
| `artifacts/causal_onset_audit_20261216_r1/control.csv` | `531987acaddca27a7c547360a842af2b81bf579acf576af2378e9003f405ddd6` |
| `artifacts/causal_onset_audit_20261216_r1/report.json` | `ea467c9138e098da5135e44c31e0642a65b55c4c15a83bb1f19a951d0b565eba` |

Before the run every input path and sha256 named by the protocol was checked after reading the protocol with Hale
`get_experiment`, and the test suite passed (776 passed, 6 skipped). The runner checked the control, table and run audit
reports, the SGAS and mapping manifests, the per-year `predictions.parquet`, `thresholds.json` and `runs_<year>.parquet`
against their sha256, and every SGAS file against its manifest; `models.joblib` was never opened. Only SGAS records dated
and issued before 2024-01-01 were opened (0 skipped as reserved). The window and positive window counts, the positive
runs and the alarmed positive runs per year equal the protocol, the stored alert state equals `ensemble` at or above the
stored alert threshold, and the stored alert fallback years are exactly 2022. Phase 1 wrote the causal state, alert
state, watch state and alert ratio of every window with their hashes to `selections.json` before any label was read;
phase 2 checked those hashes, found the stored target equal to the relabelled table, and recomputed the positive runs
equal to the stored run list (harp, run_start, run_last, status).

SGAS input: 4979 products read, 12286 event rows, 13 manifest records not ok, 1 product without an issue time, 0
unparsed event lines.

## Method

A positive run is a maximal sequence of evaluation windows of one HARP with target 1 at consecutive hours, as stored in
the run audit; it is `alarmed` when at least one window has the stored `alert_alarm` on, else `missed`. The causal state
is taken at the run's first window (harp, run_start) with `scripts.audit_activity_history.attach_history`: only SGAS
products issued at or before run_start - 30 min and within 75 hours on issue time, regional events through the HARP's
`NOAA_ARS` on the UT date of run_start. `causal_quiet`: `history_available` 1 and `reg_mx_3d` 0. `causal_active`:
`history_available` 1 and `reg_mx_3d` above 0. `no_history`: `history_available` 0; it is excluded from every share and
never counted as quiet. The retrospective onset bin is read only for the agreement table.

`watch_reached`: at least one stored window of the run's HARP with forecast time in [run_start - 24 h, run_last] has
`ensemble` at or above the stored watch threshold of the year; windows before 1 January of the year are not read
(`lookback_truncated`). `alert_ratio`: highest stored `ensemble` over the run's own windows divided by the stored alert
threshold, binned half-open.

Causal onset condition in a year: at least 10 classified missed and 10 classified alarmed runs, a `causal_quiet` share
among classified missed runs above the share among classified alarmed runs, and the lower bound of the HARP-cluster
bootstrap interval of the difference (1000 draws, seed 24, 2.5 and 97.5 percent quantiles) above 0. Route of a year:
`threshold` when `watch_share` (missed `causal_quiet` runs with `watch_reached` over missed `causal_quiet` runs) is at
least 0.5, else `input`. Reading rule, in this order: `Q1_threshold_route` (condition in both 2022 and 2023, route
`threshold` in both, `result:goal-met`), `Q2_input_route` (condition in both, route `input` in both, `result:goal-met`),
`Q3_mixed_route` (condition in both, routes differ, `result:partial`), `Q4_partial` (condition in exactly one,
`result:partial`), `Q5_no_causal_onset` (`result:no-gain`). Only 2022 and 2023 are read.

## Development basis: control at the watch and alert tiers

Recomputed from the stored states in `control.csv`: precision with delivered recall and missed positive runs per year
and tier, with HARP-cluster 95% intervals. 2022 is the alert fallback year. This audit adds no candidate.

| year | fallback | tier | threshold | TP | FP | recall | recall 95% interval | precision | precision 95% interval | positive runs | alarmed runs | missed runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `watch` | 0.0311 | 2146 | 9020 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 88 | 82 | 6 |
| 2014 | no | `alert` | 0.4627 | 688 | 320 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 88 | 22 | 66 |
| 2015 | no | `watch` | 0.0364 | 1396 | 8079 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 57 | 56 | 1 |
| 2015 | no | `alert` | 0.2631 | 545 | 457 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 57 | 30 | 27 |
| 2016 | no | `watch` | 0.0471 | 201 | 1722 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 8 | 8 | 0 |
| 2016 | no | `alert` | 0.2564 | 94 | 109 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 8 | 5 | 3 |
| 2017 | no | `watch` | 0.0270 | 243 | 1058 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 6 | 5 | 1 |
| 2017 | no | `alert` | 0.4145 | 177 | 27 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 6 | 3 | 3 |
| 2022 | no | `watch` | 0.0183 | 2024 | 11917 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 72 | 67 | 5 |
| 2022 | yes | `alert` | 0.1570 | 1056 | 1178 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 72 | 40 | 32 |
| 2023 | no | `watch` | 0.0405 | 3695 | 16022 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 159 | 149 | 10 |
| 2023 | no | `alert` | 0.2689 | 1587 | 2136 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 159 | 91 | 68 |

## Positive runs by causal state

| year | positive runs | alarmed | missed | `causal_quiet` | `causal_active` | `no_history` | `lookback_truncated` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 88 | 22 | 66 | 53 | 24 | 11 | 1 |
| 2015 | 57 | 30 | 27 | 34 | 21 | 2 | 0 |
| 2016 | 8 | 5 | 3 | 6 | 2 | 0 | 0 |
| 2017 | 6 | 3 | 3 | 6 | 0 | 0 | 0 |
| 2022 | 72 | 40 | 32 | 46 | 26 | 0 | 0 |
| 2023 | 159 | 91 | 68 | 101 | 58 | 0 | 0 |

`share of classified` is n/a for `no_history`.

| year | fallback | status | causal state | runs | positive windows | alarmed positive windows | HARPs | share of status | share of classified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `missed` | `causal_quiet` | 44 | 925 | 0 | 33 | 0.6667 | 0.7586 |
| 2014 | no | `missed` | `causal_active` | 14 | 325 | 0 | 11 | 0.2121 | 0.2414 |
| 2014 | no | `missed` | `no_history` | 8 | 95 | 0 | 5 | 0.1212 | n/a |
| 2014 | no | `alarmed` | `causal_quiet` | 9 | 470 | 252 | 8 | 0.4091 | 0.4737 |
| 2014 | no | `alarmed` | `causal_active` | 10 | 558 | 415 | 4 | 0.4545 | 0.5263 |
| 2014 | no | `alarmed` | `no_history` | 3 | 63 | 21 | 2 | 0.1364 | n/a |
| 2015 | no | `missed` | `causal_quiet` | 17 | 332 | 0 | 13 | 0.6296 | 0.6538 |
| 2015 | no | `missed` | `causal_active` | 9 | 161 | 0 | 7 | 0.3333 | 0.3462 |
| 2015 | no | `missed` | `no_history` | 1 | 20 | 0 | 1 | 0.0370 | n/a |
| 2015 | no | `alarmed` | `causal_quiet` | 17 | 658 | 311 | 16 | 0.5667 | 0.5862 |
| 2015 | no | `alarmed` | `causal_active` | 12 | 266 | 232 | 3 | 0.4000 | 0.4138 |
| 2015 | no | `alarmed` | `no_history` | 1 | 24 | 2 | 1 | 0.0333 | n/a |
| 2016 | no | `missed` | `causal_quiet` | 3 | 73 | 0 | 3 | 1.0000 | 1.0000 |
| 2016 | no | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | no | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | no | `alarmed` | `causal_quiet` | 3 | 67 | 45 | 2 | 0.6000 | 0.6000 |
| 2016 | no | `alarmed` | `causal_active` | 2 | 74 | 49 | 2 | 0.4000 | 0.4000 |
| 2016 | no | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `missed` | `causal_quiet` | 3 | 46 | 0 | 2 | 1.0000 | 1.0000 |
| 2017 | no | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | no | `alarmed` | `causal_quiet` | 3 | 219 | 177 | 2 | 1.0000 | 1.0000 |
| 2017 | no | `alarmed` | `causal_active` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | no | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2022 | yes | `missed` | `causal_quiet` | 26 | 607 | 0 | 22 | 0.8125 | 0.8125 |
| 2022 | yes | `missed` | `causal_active` | 6 | 126 | 0 | 5 | 0.1875 | 0.1875 |
| 2022 | yes | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2022 | yes | `alarmed` | `causal_quiet` | 20 | 692 | 445 | 17 | 0.5000 | 0.5000 |
| 2022 | yes | `alarmed` | `causal_active` | 20 | 765 | 611 | 11 | 0.5000 | 0.5000 |
| 2022 | yes | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | no | `missed` | `causal_quiet` | 51 | 1098 | 0 | 43 | 0.7500 | 0.7500 |
| 2023 | no | `missed` | `causal_active` | 17 | 272 | 0 | 11 | 0.2500 | 0.2500 |
| 2023 | no | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | no | `alarmed` | `causal_quiet` | 50 | 1644 | 930 | 42 | 0.5495 | 0.5495 |
| 2023 | no | `alarmed` | `causal_active` | 41 | 1077 | 657 | 22 | 0.4505 | 0.4505 |
| 2023 | no | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | n/a |

## Conditions, differences and routes

| year | fallback | missed classified | alarmed classified | missed share | alarmed share | difference | 95% interval | draws used | assessable | condition met | missed causal_quiet | with watch_reached | watch_share | route |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | 58 | 19 | 0.7586 | 0.4737 | 0.2849 | [-0.1445, 0.5778] | 1000 | yes | no | 44 | 39 | 0.8864 | `threshold` |
| 2015 | no | 26 | 29 | 0.6538 | 0.5862 | 0.0676 | [-0.2667, 0.3215] | 1000 | yes | no | 17 | 16 | 0.9412 | `threshold` |
| 2016 | no | 3 | 5 | 1.0000 | 0.6000 | 0.4000 | [0.3333, 0.5000] | 942 | no | no | 3 | 3 | 1.0000 | `threshold` |
| 2017 | no | 3 | 3 | 1.0000 | 1.0000 | 0.0000 | [0.0000, 0.0000] | 920 | no | no | 3 | 2 | 0.6667 | `threshold` |
| 2022 | yes | 32 | 40 | 0.8125 | 0.5000 | 0.3125 | [0.0368, 0.5502] | 1000 | yes | yes | 26 | 24 | 0.9231 | `threshold` |
| 2023 | no | 68 | 91 | 0.7500 | 0.5495 | 0.2005 | [0.0317, 0.3370] | 1000 | yes | yes | 51 | 42 | 0.8235 | `threshold` |

| year | 2014 | 2015 | 2016 | 2017 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| condition met | no | no | no | no | yes | yes |
| route | `threshold` | `threshold` | `threshold` | `threshold` | `threshold` | `threshold` |

`decision`: `causal_onset_years_in_cycle25` 2, `causal_onset_with_agreed_route` 1; `reading` `Q1_threshold_route`;
`outcome_label` `result:goal-met`.

## Stored score scale (descriptive except `watch_reached` of missed `causal_quiet` runs)

Runs per status and causal state with `watch_reached`, `watch_reached_in_run` and `lookback_truncated`, and runs per
`alert_ratio` bin.

| year | fallback | status | causal state | runs | `watch_reached` | `watch_reached_in_run` | `lookback_truncated` | `below_0.25` | `0.25_to_0.50` | `0.50_to_0.75` | `0.75_to_1.00` | `1.00_and_above` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `missed` | `causal_quiet` | 44 | 39 | 38 | 0 | 21 | 12 | 5 | 6 | 0 |
| 2014 | no | `missed` | `causal_active` | 14 | 14 | 14 | 0 | 2 | 7 | 1 | 4 | 0 |
| 2014 | no | `missed` | `no_history` | 8 | 8 | 8 | 0 | 4 | 1 | 2 | 1 | 0 |
| 2014 | no | `alarmed` | `causal_quiet` | 9 | 9 | 9 | 1 | 0 | 0 | 0 | 0 | 9 |
| 2014 | no | `alarmed` | `causal_active` | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 10 |
| 2014 | no | `alarmed` | `no_history` | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| 2015 | no | `missed` | `causal_quiet` | 17 | 16 | 16 | 0 | 3 | 6 | 4 | 4 | 0 |
| 2015 | no | `missed` | `causal_active` | 9 | 9 | 9 | 0 | 0 | 2 | 2 | 5 | 0 |
| 2015 | no | `missed` | `no_history` | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| 2015 | no | `alarmed` | `causal_quiet` | 17 | 17 | 17 | 0 | 0 | 0 | 0 | 0 | 17 |
| 2015 | no | `alarmed` | `causal_active` | 12 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 12 |
| 2015 | no | `alarmed` | `no_history` | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| 2016 | no | `missed` | `causal_quiet` | 3 | 3 | 3 | 0 | 0 | 1 | 1 | 1 | 0 |
| 2016 | no | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016 | no | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016 | no | `alarmed` | `causal_quiet` | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| 2016 | no | `alarmed` | `causal_active` | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| 2016 | no | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `missed` | `causal_quiet` | 3 | 2 | 2 | 0 | 1 | 1 | 0 | 1 | 0 |
| 2017 | no | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `alarmed` | `causal_quiet` | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| 2017 | no | `alarmed` | `causal_active` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | no | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2022 | yes | `missed` | `causal_quiet` | 26 | 24 | 22 | 0 | 6 | 3 | 8 | 9 | 0 |
| 2022 | yes | `missed` | `causal_active` | 6 | 5 | 5 | 0 | 3 | 0 | 0 | 3 | 0 |
| 2022 | yes | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2022 | yes | `alarmed` | `causal_quiet` | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 20 |
| 2022 | yes | `alarmed` | `causal_active` | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 20 |
| 2022 | yes | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2023 | no | `missed` | `causal_quiet` | 51 | 42 | 41 | 0 | 14 | 14 | 12 | 11 | 0 |
| 2023 | no | `missed` | `causal_active` | 17 | 17 | 17 | 0 | 1 | 7 | 5 | 4 | 0 |
| 2023 | no | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2023 | no | `alarmed` | `causal_quiet` | 50 | 50 | 50 | 0 | 0 | 0 | 0 | 0 | 50 |
| 2023 | no | `alarmed` | `causal_active` | 41 | 41 | 41 | 0 | 0 | 0 | 0 | 0 | 41 |
| 2023 | no | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Quantiles of `alert_ratio` (groups with at least one run):

| year | fallback | status | causal state | runs | q0 | q0.10 | q0.25 | q0.50 | q0.75 | q0.90 | q1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `missed` | `causal_quiet` | 44 | 0.0019 | 0.0600 | 0.1423 | 0.2736 | 0.5088 | 0.8123 | 0.9899 |
| 2014 | no | `missed` | `causal_active` | 14 | 0.0725 | 0.1405 | 0.3289 | 0.3677 | 0.7329 | 0.8486 | 0.9863 |
| 2014 | no | `missed` | `no_history` | 8 | 0.1357 | 0.1389 | 0.1523 | 0.3275 | 0.5473 | 0.7314 | 0.8903 |
| 2014 | no | `alarmed` | `causal_quiet` | 9 | 1.0154 | 1.0621 | 1.1351 | 1.3754 | 1.6675 | 1.7285 | 1.8376 |
| 2014 | no | `alarmed` | `causal_active` | 10 | 1.0627 | 1.1390 | 1.3645 | 1.6547 | 1.7743 | 1.8400 | 1.8405 |
| 2014 | no | `alarmed` | `no_history` | 3 | 1.1042 | 1.1112 | 1.1216 | 1.1391 | 1.2155 | 1.2614 | 1.2920 |
| 2015 | no | `missed` | `causal_quiet` | 17 | 0.0240 | 0.1828 | 0.3055 | 0.4633 | 0.7016 | 0.8615 | 0.9204 |
| 2015 | no | `missed` | `causal_active` | 9 | 0.4242 | 0.4530 | 0.5395 | 0.7511 | 0.8587 | 0.9488 | 0.9696 |
| 2015 | no | `missed` | `no_history` | 1 | 0.7636 | 0.7636 | 0.7636 | 0.7636 | 0.7636 | 0.7636 | 0.7636 |
| 2015 | no | `alarmed` | `causal_quiet` | 17 | 1.0281 | 1.0902 | 1.2796 | 1.3322 | 1.7396 | 2.0849 | 2.5190 |
| 2015 | no | `alarmed` | `causal_active` | 12 | 1.3364 | 1.4687 | 1.5505 | 1.9731 | 2.4165 | 2.5501 | 2.9749 |
| 2015 | no | `alarmed` | `no_history` | 1 | 1.0352 | 1.0352 | 1.0352 | 1.0352 | 1.0352 | 1.0352 | 1.0352 |
| 2016 | no | `missed` | `causal_quiet` | 3 | 0.3875 | 0.4340 | 0.5037 | 0.6200 | 0.7724 | 0.8639 | 0.9249 |
| 2016 | no | `alarmed` | `causal_quiet` | 3 | 1.4422 | 1.4886 | 1.5583 | 1.6745 | 2.0048 | 2.2030 | 2.3351 |
| 2016 | no | `alarmed` | `causal_active` | 2 | 1.6759 | 1.7960 | 1.9763 | 2.2767 | 2.5771 | 2.7574 | 2.8775 |
| 2017 | no | `missed` | `causal_quiet` | 3 | 0.0126 | 0.1059 | 0.2460 | 0.4794 | 0.6809 | 0.8018 | 0.8825 |
| 2017 | no | `alarmed` | `causal_quiet` | 3 | 2.2780 | 2.2867 | 2.2997 | 2.3213 | 2.3609 | 2.3847 | 2.4006 |
| 2022 | yes | `missed` | `causal_quiet` | 26 | 0.0144 | 0.0792 | 0.3201 | 0.6039 | 0.8365 | 0.9152 | 0.9996 |
| 2022 | yes | `missed` | `causal_active` | 6 | 0.0380 | 0.0821 | 0.1393 | 0.5041 | 0.8581 | 0.9091 | 0.9505 |
| 2022 | yes | `alarmed` | `causal_quiet` | 20 | 1.1366 | 1.3253 | 1.7002 | 2.3244 | 3.3132 | 3.6694 | 5.3480 |
| 2022 | yes | `alarmed` | `causal_active` | 20 | 1.0313 | 1.2461 | 1.6265 | 2.1807 | 2.7038 | 4.5308 | 4.9067 |
| 2023 | no | `missed` | `causal_quiet` | 51 | 0.0220 | 0.1058 | 0.2242 | 0.4115 | 0.7093 | 0.8711 | 0.9397 |
| 2023 | no | `missed` | `causal_active` | 17 | 0.2452 | 0.3674 | 0.4139 | 0.5737 | 0.7437 | 0.9575 | 0.9896 |
| 2023 | no | `alarmed` | `causal_quiet` | 50 | 1.0139 | 1.1854 | 1.3213 | 1.5246 | 1.9801 | 2.3507 | 3.2753 |
| 2023 | no | `alarmed` | `causal_active` | 41 | 1.0057 | 1.1686 | 1.2923 | 1.7784 | 2.0909 | 2.6119 | 3.1611 |

## Agreement with the retrospective onset flag (descriptive)

Rows: retrospective onset bin of the stored run list; columns: causal state. The agreement share counts runs classified
on both sides (`first_event` or `follow_up`, and `causal_quiet` or `causal_active`) where `first_event` pairs with
`causal_quiet` or `follow_up` with `causal_active`.

| year | fallback | status | retrospective onset | `causal_quiet` | `causal_active` | `no_history` | classified on both sides | agreement share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | `missed` | `first_event` | 41 | 1 | 0 | 58 | 0.9310 |
| 2014 | no | `missed` | `follow_up` | 3 | 13 | 0 | 58 | 0.9310 |
| 2014 | no | `missed` | `unknown` | 0 | 0 | 8 | 58 | 0.9310 |
| 2014 | no | `alarmed` | `first_event` | 7 | 0 | 0 | 19 | 0.8947 |
| 2014 | no | `alarmed` | `follow_up` | 2 | 10 | 0 | 19 | 0.8947 |
| 2014 | no | `alarmed` | `unknown` | 0 | 0 | 3 | 19 | 0.8947 |
| 2015 | no | `missed` | `first_event` | 14 | 2 | 0 | 25 | 0.8400 |
| 2015 | no | `missed` | `follow_up` | 2 | 7 | 1 | 25 | 0.8400 |
| 2015 | no | `missed` | `unknown` | 1 | 0 | 0 | 25 | 0.8400 |
| 2015 | no | `alarmed` | `first_event` | 15 | 0 | 0 | 29 | 0.9310 |
| 2015 | no | `alarmed` | `follow_up` | 2 | 12 | 1 | 29 | 0.9310 |
| 2015 | no | `alarmed` | `unknown` | 0 | 0 | 0 | 29 | 0.9310 |
| 2016 | no | `missed` | `first_event` | 2 | 0 | 0 | 3 | 0.6667 |
| 2016 | no | `missed` | `follow_up` | 1 | 0 | 0 | 3 | 0.6667 |
| 2016 | no | `missed` | `unknown` | 0 | 0 | 0 | 3 | 0.6667 |
| 2016 | no | `alarmed` | `first_event` | 2 | 0 | 0 | 5 | 0.8000 |
| 2016 | no | `alarmed` | `follow_up` | 1 | 2 | 0 | 5 | 0.8000 |
| 2016 | no | `alarmed` | `unknown` | 0 | 0 | 0 | 5 | 0.8000 |
| 2017 | no | `missed` | `first_event` | 2 | 0 | 0 | 2 | 1.0000 |
| 2017 | no | `missed` | `follow_up` | 0 | 0 | 0 | 2 | 1.0000 |
| 2017 | no | `missed` | `unknown` | 1 | 0 | 0 | 2 | 1.0000 |
| 2017 | no | `alarmed` | `first_event` | 2 | 0 | 0 | 3 | 0.6667 |
| 2017 | no | `alarmed` | `follow_up` | 1 | 0 | 0 | 3 | 0.6667 |
| 2017 | no | `alarmed` | `unknown` | 0 | 0 | 0 | 3 | 0.6667 |
| 2022 | yes | `missed` | `first_event` | 23 | 0 | 0 | 31 | 0.9355 |
| 2022 | yes | `missed` | `follow_up` | 2 | 6 | 0 | 31 | 0.9355 |
| 2022 | yes | `missed` | `unknown` | 1 | 0 | 0 | 31 | 0.9355 |
| 2022 | yes | `alarmed` | `first_event` | 19 | 1 | 0 | 39 | 0.9487 |
| 2022 | yes | `alarmed` | `follow_up` | 1 | 18 | 0 | 39 | 0.9487 |
| 2022 | yes | `alarmed` | `unknown` | 0 | 1 | 0 | 39 | 0.9487 |
| 2023 | no | `missed` | `first_event` | 47 | 0 | 0 | 68 | 0.9412 |
| 2023 | no | `missed` | `follow_up` | 4 | 17 | 0 | 68 | 0.9412 |
| 2023 | no | `missed` | `unknown` | 0 | 0 | 0 | 68 | 0.9412 |
| 2023 | no | `alarmed` | `first_event` | 39 | 3 | 0 | 91 | 0.8462 |
| 2023 | no | `alarmed` | `follow_up` | 11 | 38 | 0 | 91 | 0.8462 |
| 2023 | no | `alarmed` | `unknown` | 0 | 0 | 0 | 91 | 0.8462 |

## Frozen-label results

Kept visible for comparison, copied from the frozen-label table of [the missed-run audit](missed-run-audit-20261213.md)
(itself copied from [the alert cooldown report](alert-cooldown-20261125.md)) and not recomputed. No causal onset audit
was made on frozen labels, and the values are not comparable with the tables above because the labels differ.

| year | fallback | threshold | TP | FP | FN | recall | precision | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | no | 0.4743 | 644 | 248 | 1666 | 0.2788 | 0.7220 | 63/83 |
| 2015 | no | 0.2578 | 551 | 476 | 804 | 0.4066 | 0.5365 | 24/51 |
| 2016 | no | 0.2515 | 76 | 112 | 105 | 0.4199 | 0.4043 | 2/7 |
| 2017 | no | 0.3397 | 182 | 43 | 71 | 0.7194 | 0.8089 | 2/6 |
| 2022 | yes | 0.0931 | 221 | 1111 | 200 | 0.5249 | 0.1659 | 2/16 |
| 2023 | no | 0.3538 | 79 | 106 | 702 | 0.1012 | 0.4270 | 30/38 |

## Limits

Descriptive audit: it decides only which route the next onset protocol takes and changes no model, label, threshold or
default. The causal state is forecast-time with respect to SGAS issue times, but `NOAA_ARS` on the forecast date is the
definitive JSOC association fixed after the fact, accepted as in `config/activity-history-v1.json`. `reg_mx_3d` counts
M/X events listed in products issued in the last 75 hours, which cover roughly the previous three UT days, so
`causal_quiet` and the retrospective `first_event` (72 hours, no issue delay) differ by construction; the agreement table
shows how much. SGAS lists energetic events with a reported region, not every flare, and archived text may differ from
the bytes first issued; thirteen days have no SGAS file and one product has no issue time. The route rule looks only at
missed `causal_quiet` runs and has no contrast group: the stored watch tier reaches most positive runs of every state
at low window precision (0.1452 in 2022, 0.1874 in 2023), and `watch_reached` includes up to 24 hours before run start,
so `threshold` says that these runs sit between the stored watch and alert thresholds, not that an escalation rule would
keep precision. The run list depends on evaluation labels, which is acceptable only for a descriptive audit; this result
must not select anything on 2022 or 2023 later without a new protocol. Positive runs, not flares: runs and windows are
counted, never independent events, and intervals are HARP-clustered with stored predictions and thresholds held fixed.
The watch lookback does not cross 1 January of the evaluation year (1 truncated run in 2014). 2022 is an alert fallback
year. 2016 and 2017 have very few positive runs and are not assessable. Already inspected years: adaptive development
evidence, not an independent test.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_causal_onset --config config/causal-onset-audit-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/causal-onset-audit-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `7e12bec62cbdf6f0aaaf9697162998b11ee6912511f841251df3d8eade2b50a0`; `selections.json` sha256
`db96c57fb4bb36833c35acf183171886507309e6901ad50ee4b5c4fd4974b662`; `report.json` sha256
`ea467c9138e098da5135e44c31e0642a65b55c4c15a83bb1f19a951d0b565eba`. Use a new output directory; the runner refuses to
overwrite an existing one.
