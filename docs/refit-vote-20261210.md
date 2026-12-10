# Majority vote of the stored refit arms at the alert tier on the adopted pipeline (2026-12-10)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test.

Reading `V3_no_gain`, outcome label `result:no-gain`, by the rule frozen in
[`config/refit-vote-v1.json`](../config/refit-vote-v1.json) before any vote was computed. The protocol carries an
`acceptance_rule` (`decision.vote_summaries_goal_met >= 1`); Hale `interpret_result` on `artifacts/refit_vote_20261210_r1` returns `reject` with
observed value 0. That decision is the outcome, and the frozen reading agrees with it: `vote_summaries` does not meet the
goal against the control (`V1_summaries_vote_helps` does not apply), and neither does `vote_all`
(`V2_all_vote_only` does not apply). A fixed strict majority of the stored refit arms, each at its own stored prior-year
alert threshold, does not raise 24-hour alert precision by the frozen rule.

- `vote_summaries` (3 of the 5 summary-only arms) meets the per-year primary acceptance in 2014 only; `vote_all`
  (7 of the 13 arms) meets it in 2014 and 2015. Neither meets `all_year_primary` or `cycle25_primary` (2022 and 2023).
- 2014: both votes drop more control alert windows than they add, and alert precision rises from 0.6825 to
  0.6950 (`vote_summaries`) and 0.6929 (`vote_all`) with the same 66 of 88 positive runs
  missed. The paired intervals of the precision difference, [-0.0001, 0.0270] and [-0.0002, 0.0207], include 0.
- 2015: `vote_all` raises precision from 0.5439 to 0.5544 with the same 27 of 57 missed runs;
  `vote_summaries` reaches 0.5574 but misses one more positive run (28 against 27).
- 2016: precision is 0.4573 and 0.4612 against 0.4631 for the control, lower for both votes.
- 2017: all four summary-only refit arms (`near_miss_w3`, `uniform_matched`, `late_positive_w3`,
  `uniform_positive_matched`) carry stored alert thresholds well below that of the control (0.2637, 0.2961, 0.2955, 0.2644 against 0.4145; `near_miss_w3` is a fallback), so the 3 of 5 majority adds
  70 alert windows to those of the control and drops none. Precision falls from
  0.8676 to 0.7263 while one more of the 6 positive runs is alarmed. `vote_all` adds
  10 windows and falls to 0.8551.
- Cycle 25. In the 2022 fallback year (all 13 members at their fallback alert thresholds) precision is 0.4650 and
  0.4661 against 0.4727; both paired intervals, [-0.0170, -0.0011] and [-0.0163, -0.0008], lie below 0. In 2023
  `vote_summaries` raises precision from 0.4263 to 0.4332 with a paired interval [0.0014, 0.0129] above 0, but it
  misses 71 of 159 positive runs against 68 for the control, so the per-year primary acceptance
  fails; `vote_all` reaches 0.4284 (interval [-0.0018, 0.0063]) and misses 70.
- Secondary, reported and not judged: alert precision is at least 0.50 in 2014, 2015 and 2017 for the control and for
  both votes. 2016, 2022 and 2023 stay below 0.50.
- Descriptive: the members agree on most windows. Of the control's alert windows, the share on which all 5 summary-only
  members alert is between 0.7134 (2023) and 1.0000 (2017), and the windows the votes change are at most
  225 of 3723 control alert windows (2023,
  `vote_summaries`). Positive windows the control does not alert are mostly alerted by no member.

Consequence: on this evidence a fixed majority vote of the stored refit arms is not a route to higher alert precision
at the prior-year thresholds of the adopted pipeline. No model is promoted and no alert, threshold, operating point or
dashboard setting is changed. The run used 0 fits and 0 new thresholds, the budget of the protocol, and downloaded
nothing. The reserved 2024 to 2025 test was not accessed.

## Why this was tried

Idea issue #43. Every refit arm on the adopted basis was judged alone against the stored control and none met the goal:
[near-miss weighting](near-miss-weighting-20261126.md) (`N3_no_gain`), [late positive weighting](late-positive-weighting-20261207.md)
(`L3_no_gain`), [orbital phase and disk position](orbital-disk-20261201.md) (`S3_no_gain`),
[SRS evolution](srs-evolution-20261127.md) (`S3_no_gain`) and [life phase](life-phase-20261126.md) (`L3_no_gain`). Each arm
stored its own evaluation-year probabilities and its own prior-year watch and alert thresholds. A committee that alerts
only when a fixed majority of members alert on the same window keeps the alerts the variants agree on and drops alerts
carried by one refit or one input set. No earlier protocol combined stored arms.

## What was run

One execution of the protocol exactly as merged (`config/refit-vote-v1.json`, issue #43), from `main` commit
`798368d`: 2 votes, 13 members, 6 years, 0 fits, 0 new thresholds, 0 downloads. The control and every member are stored
artifacts and were not refitted. Wall time 22 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_refit_vote --config config/refit-vote-v1.json --output artifacts/refit_vote_20261210_r1
```

| item | sha256 |
| --- | --- |
| `config/refit-vote-v1.json` | `f000fb12536a483209b31102b2b375f344e831929104bff8b499779c34607455` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/activity-history-v2.json` | `4c3da3f030a6154585c016e03277654e8ca1a86dd8275170deadd0b8d149064a` |
| `artifacts/near_miss_weighting_20261126_r1/report.json` | `03ffa9b2bc525fb3cf55855c71b0c9c60f6f41c5a50fd9667a4ea825f52dc5c4` |
| `artifacts/late_positive_weighting_20261207_r1/report.json` | `76fddf5ec34d9b4bc23df636ebc621f12af5cf664e82c4f95b3e07469e64f75b` |
| `artifacts/orbital_disk_20261201_r1/report.json` | `e8955a32e6166329004b0283506614a1138681b28c6920a7b168a173dd5b66ff` |
| `artifacts/srs_evolution_20261127_r1/report.json` | `2dbe1583c607646b7fa31c028d8dca1fce8d277099f5b8588812558bcb98b46d` |
| `artifacts/life_phase_20261126_r1/report.json` | `c305b5aa3f77024ef54b5e62518ec0d7fc96fbc80b7b6bcdead53fb167d4d129` |
| `artifacts/refit_vote_20261210_r1/phase1.json` | `c1dbd03bedd845d9ecc5a55064d3d84f56392ebe12dd7a8036275818fa0b6914` |
| `artifacts/refit_vote_20261210_r1/members.json` | `daf2c6888c3c5024df7af10e1d8384984eacdecb7aec3f9cbb0e37c45ee06960` |
| `artifacts/refit_vote_20261210_r1/member_alerts.csv` | `72b184dfcb9f6b1d5907f37f33788af95ac873c2dd871d3542f7529d915aece9` |
| `artifacts/refit_vote_20261210_r1/results.csv` | `b4f3c01da567c86ca8596bdda127649fe4bacc57617671cb851647f48db6af6b` |
| `artifacts/refit_vote_20261210_r1/intervals.csv` | `b5c4bcfebbf02f87e96d0c12ec9be1e4bfe093722568b41508d7158f7f0b03db` |
| `artifacts/refit_vote_20261210_r1/vote_distribution.csv` | `2c5dfc10556cfd81a18be1590fd2b0f1913dd4f6e5696e908ffa848a9b414774` |
| `artifacts/refit_vote_20261210_r1/report.json` | `81ea7e0912848c2aacc834cd8fd9920732b92f0d34003cdcb5e533e3b9cd9130` |

Before the run every input named by the protocol was checked against its sha256: the table report, the control report,
the pipeline protocol, the operating point, the acceptance source, and the `report.json`, `phase1.json` and
`thresholds.json` of every source with its protocol file. The runner checked the per-year control files against the
control's `artifact_hashes`, compared every stored member threshold with `frozen_thresholds` of the protocol, and found
the evaluation keys of every member equal to those of the control in every year. No `models.joblib` was opened. Vote
counts (`votes_<year>.parquet`), `members.json` and `member_alerts.csv` were written and hashed (`phase1.json`) before any
evaluation label was read, and still had the recorded hashes after the evaluation.

## Method

Population: the evaluation windows of the adopted pipeline, one per HARP and hour, for 2014, 2015, 2016, 2017, 2022 and
2023 (78351, 70554, 43142, 19843, 65593 and 96991 windows). 2018 to 2021 are skipped by the adopted pipeline and stay
out. 2022 is an alert fallback year of the control and of every member.

Members. `control`: the stored ensemble probabilities and stored thresholds of `artifacts/walk_forward_v2_20261112_r1`.
Four summary-only refit arms: `near_miss_w3`, `uniform_matched`, `late_positive_w3`, `uniform_positive_matched`. Eight
arms with added inputs: `srs_flag`, `orbital_phase`, `disk_position`, `both`, `srs_static`, `srs_evolution`, `age_only`,
`life_phase`. A member alarms on a window when its stored probability is at or above its own stored threshold of the
tier.

Votes, fixed before any result. `vote_summaries`: alert when at least 3 of the 5 summary-only members (the control and
the four summary-only arms) alert; no member uses the `NOAA_ARS` association. `vote_all`: alert when at least 7 of the 13
members alert. The watch tier is voted the same way with the stored watch thresholds. Every member has weight 1. A vote
year is marked alert fallback when at least one member's stored alert threshold is a fallback; `fallback members` gives
their number.

Acceptance, identical to [`config/activity-history-v2.json`](../config/activity-history-v2.json): a vote meets the
per-year primary acceptance when its alert precision is higher than the control, its missed positive runs are not above
the control and its window recall drops by at most 0.02. `all_year_primary`: this holds in all six years.
`cycle25_primary`: it holds in both 2022 and 2023. A vote meets the goal against the control when `all_year_primary`
holds, or when `cycle25_primary` holds and the lower bound of the paired HARP-cluster bootstrap interval of the
precision difference (1000 draws, seed 24, 2.5 and 97.5 percent quantiles) is above 0 in both 2022 and 2023.

Reading rule, applied in this order: `V1_summaries_vote_helps` if `vote_summaries` meets the goal against the control;
otherwise `V2_all_vote_only` if `vote_all` meets it; otherwise `V3_no_gain`.

Counts are overlapping hourly windows. A positive run is a contiguous group of positive windows of one HARP. An episode
is a contiguous group of alarm windows of one HARP. None of them is an independent event.

## Alert tier

Precision is given with the delivered window recall and the missed positive runs. Intervals are HARP-cluster bootstrap
intervals. `fallback` marks a control alert threshold or a vote year with at least one fallback member; `majority` is
the fixed vote rule.

| year | candidate | fallback | fallback members | majority | control threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | episode precision | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0/1 |  | 0.4627 | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `vote_summaries` | no | 0/5 | 3/5 |  | 679 | 298 | 1757 | 75617 | 0.2787 | [0.0955, 0.4367] | 0.6950 | [0.4398, 0.8544] | 0.9738 | 0.9689 | 977 | 90 | 0.6000 | 22 | 66/88 |
| 2014 | `vote_all` | yes | 1/13 | 7/13 |  | 677 | 300 | 1759 | 75615 | 0.2779 | [0.0935, 0.4352] | 0.6929 | [0.4334, 0.8566] | 0.9737 | 0.9689 | 977 | 87 | 0.5977 | 22 | 66/88 |
| 2015 | `control` | no | 0/1 |  | 0.2631 | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `vote_summaries` | no | 0/5 | 3/5 |  | 549 | 436 | 912 | 68657 | 0.3758 | [0.1729, 0.5324] | 0.5574 | [0.3406, 0.7308] | 0.9809 | 0.9793 | 985 | 91 | 0.4945 | 29 | 28/57 |
| 2015 | `vote_all` | no | 0/13 | 7/13 |  | 545 | 438 | 916 | 68655 | 0.3730 | [0.1679, 0.5295] | 0.5544 | [0.3351, 0.7269] | 0.9808 | 0.9793 | 983 | 92 | 0.4891 | 30 | 27/57 |
| 2016 | `control` | no | 0/1 |  | 0.2564 | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `vote_summaries` | no | 0/5 | 3/5 |  | 91 | 108 | 123 | 42820 | 0.4252 | [0.0000, 0.8276] | 0.4573 | [0.0000, 0.6130] | 0.9946 | 0.9950 | 199 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `vote_all` | no | 0/13 | 7/13 |  | 95 | 111 | 119 | 42817 | 0.4439 | [0.0000, 0.8506] | 0.4612 | [0.0000, 0.6269] | 0.9947 | 0.9950 | 206 | 22 | 0.2273 | 5 | 3/8 |
| 2017 | `control` | no | 0/1 |  | 0.4145 | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `vote_summaries` | yes | 1/5 | 3/5 |  | 199 | 75 | 66 | 19503 | 0.7509 | [0.1628, 0.9363] | 0.7263 | [0.0000, 0.9315] | 0.9929 | 0.9866 | 274 | 25 | 0.2400 | 4 | 2/6 |
| 2017 | `vote_all` | yes | 1/13 | 7/13 |  | 183 | 31 | 82 | 19547 | 0.6906 | [0.0000, 0.8790] | 0.8551 | [0.0000, 0.9857] | 0.9943 | 0.9866 | 214 | 11 | 0.5455 | 3 | 3/6 |
| 2022 | `control` | yes | 1/1 |  | 0.1570 | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `vote_summaries` | yes | 5/5 | 3/5 |  | 1070 | 1231 | 1120 | 62172 | 0.4886 | [0.3348, 0.6117] | 0.4650 | [0.3432, 0.5922] | 0.9642 | 0.9666 | 2301 | 142 | 0.3451 | 41 | 31/72 |
| 2022 | `vote_all` | yes | 13/13 | 7/13 |  | 1078 | 1235 | 1112 | 62168 | 0.4922 | [0.3381, 0.6145] | 0.4661 | [0.3436, 0.5933] | 0.9642 | 0.9666 | 2313 | 145 | 0.3448 | 40 | 32/72 |
| 2023 | `control` | no | 0/1 |  | 0.2689 | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `vote_summaries` | no | 0/5 | 3/5 |  | 1564 | 2046 | 2527 | 90854 | 0.3823 | [0.2848, 0.4631] | 0.4332 | [0.3568, 0.5159] | 0.9529 | 0.9578 | 3610 | 347 | 0.3746 | 88 | 71/159 |
| 2023 | `vote_all` | no | 0/13 | 7/13 |  | 1573 | 2099 | 2518 | 90801 | 0.3845 | [0.2886, 0.4622] | 0.4284 | [0.3507, 0.5094] | 0.9524 | 0.9578 | 3672 | 346 | 0.3728 | 89 | 70/159 |

## Acceptance

`precision difference` is vote minus control. `recall drop` is control recall minus vote recall; a negative value is a
gain. The interval is the paired HARP-cluster bootstrap interval of the precision difference. In 2017 982 of the 1000
draws could be used (a draw without any alert window of the control or of the vote is skipped).

| year | vote | control fallback | vote fallback members | control precision | vote precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs control | missed runs vote | precision higher | missed runs not above | recall drop at most 0.02 | per-year primary met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `vote_summaries` | no | 0/5 | 0.6825 | 0.6950 | 0.0124 | [-0.0001, 0.0270] | 1000 | 0.0037 | 66 | 66 | yes | yes | yes | yes |
| 2014 | `vote_all` | no | 1/13 | 0.6825 | 0.6929 | 0.0104 | [-0.0002, 0.0207] | 1000 | 0.0045 | 66 | 66 | yes | yes | yes | yes |
| 2015 | `vote_summaries` | no | 0/5 | 0.5439 | 0.5574 | 0.0134 | [-0.0033, 0.0348] | 1000 | -0.0027 | 27 | 28 | yes | no | yes | no |
| 2015 | `vote_all` | no | 0/13 | 0.5439 | 0.5544 | 0.0105 | [-0.0023, 0.0266] | 1000 | 0.0000 | 27 | 27 | yes | yes | yes | yes |
| 2016 | `vote_summaries` | no | 0/5 | 0.4631 | 0.4573 | -0.0058 | [-0.0202, 0.0025] | 1000 | 0.0140 | 3 | 3 | no | yes | yes | no |
| 2016 | `vote_all` | no | 0/13 | 0.4631 | 0.4612 | -0.0019 | [-0.0078, 0.0121] | 1000 | -0.0047 | 3 | 3 | no | yes | yes | no |
| 2017 | `vote_summaries` | no | 1/5 | 0.8676 | 0.7263 | -0.1414 | [-0.2887, 0.1530] | 982 | -0.0830 | 3 | 2 | no | yes | yes | no |
| 2017 | `vote_all` | no | 1/13 | 0.8676 | 0.8551 | -0.0125 | [-0.0499, 0.0077] | 982 | -0.0226 | 3 | 3 | no | yes | yes | no |
| 2022 | `vote_summaries` | yes | 5/5 | 0.4727 | 0.4650 | -0.0077 | [-0.0170, -0.0011] | 1000 | -0.0064 | 32 | 31 | no | yes | yes | no |
| 2022 | `vote_all` | yes | 13/13 | 0.4727 | 0.4661 | -0.0066 | [-0.0163, -0.0008] | 1000 | -0.0100 | 32 | 32 | no | yes | yes | no |
| 2023 | `vote_summaries` | no | 0/5 | 0.4263 | 0.4332 | 0.0070 | [0.0014, 0.0129] | 1000 | 0.0056 | 68 | 71 | yes | no | yes | no |
| 2023 | `vote_all` | no | 0/13 | 0.4263 | 0.4284 | 0.0021 | [-0.0018, 0.0063] | 1000 | 0.0034 | 68 | 70 | yes | no | yes | no |

| candidate | years meeting per-year primary | all_year_primary | cycle25_primary | bootstrap lower bound above 0 in 2022 and 2023 | goal met against control | alert fallback years | years with alert precision at least 0.50 (secondary) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  | 2022 | 2014, 2015, 2017 |
| `vote_summaries` | 2014 | no | no | no | no | 2017, 2022 | 2014, 2015, 2017 |
| `vote_all` | 2014, 2015 | no | no | no | no | 2014, 2017, 2022 | 2014, 2015, 2017 |

## Alert windows changed by the votes

| year | vote | control alert windows | vote alert windows | alert windows differing from control | control alert windows dropped | alert windows added to control |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `vote_summaries` | 1008 | 977 | 47 | 39 | 8 |
| 2014 | `vote_all` | 1008 | 977 | 37 | 34 | 3 |
| 2015 | `vote_summaries` | 1002 | 985 | 79 | 48 | 31 |
| 2015 | `vote_all` | 1002 | 983 | 45 | 32 | 13 |
| 2016 | `vote_summaries` | 203 | 199 | 10 | 7 | 3 |
| 2016 | `vote_all` | 203 | 206 | 7 | 2 | 5 |
| 2017 | `vote_summaries` | 204 | 274 | 70 | 0 | 70 |
| 2017 | `vote_all` | 204 | 214 | 10 | 0 | 10 |
| 2022 | `vote_summaries` | 2234 | 2301 | 113 | 23 | 90 |
| 2022 | `vote_all` | 2234 | 2313 | 93 | 7 | 86 |
| 2023 | `vote_summaries` | 3723 | 3610 | 225 | 169 | 56 |
| 2023 | `vote_all` | 3723 | 3672 | 123 | 87 | 36 |

## Number of alerting members (descriptive)

Reported, not judged. Per year, the number of evaluation windows by the number of members that alert at their own
stored alert threshold, on the control's alert true-positive windows (`control_alert_tp`), on the control's alert
false-positive windows (`control_alert_fp`) and on positive windows the control does not alert
(`control_no_alert_positive`). The control is one of the members.

`vote_summaries` (5 members, majority 3):

| year | subset | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control_alert_tp` | 0 | 7 | 8 | 36 | 61 | 576 |
| 2014 | `control_alert_fp` | 0 | 5 | 19 | 48 | 58 | 190 |
| 2014 | `control_no_alert_positive` | 1605 | 98 | 39 | 6 | 0 | 0 |
| 2015 | `control_alert_tp` | 0 | 1 | 7 | 14 | 58 | 465 |
| 2015 | `control_alert_fp` | 0 | 17 | 23 | 39 | 56 | 322 |
| 2015 | `control_no_alert_positive` | 792 | 79 | 33 | 10 | 2 | 0 |
| 2016 | `control_alert_tp` | 0 | 1 | 4 | 4 | 7 | 78 |
| 2016 | `control_alert_fp` | 0 | 0 | 2 | 4 | 12 | 91 |
| 2016 | `control_no_alert_positive` | 106 | 6 | 6 | 2 | 0 | 0 |
| 2017 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 177 |
| 2017 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 27 |
| 2017 | `control_no_alert_positive` | 61 | 4 | 1 | 5 | 17 | 0 |
| 2022 | `control_alert_tp` | 0 | 0 | 5 | 13 | 47 | 991 |
| 2022 | `control_alert_fp` | 0 | 2 | 16 | 35 | 114 | 1011 |
| 2022 | `control_no_alert_positive` | 1027 | 58 | 30 | 10 | 9 | 0 |
| 2023 | `control_alert_tp` | 0 | 8 | 34 | 65 | 250 | 1230 |
| 2023 | `control_alert_fp` | 0 | 40 | 87 | 198 | 385 | 1426 |
| 2023 | `control_no_alert_positive` | 2282 | 146 | 57 | 15 | 4 | 0 |

`vote_all` (13 members, majority 7):

| year | subset | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control_alert_tp` | 0 | 0 | 0 | 2 | 1 | 2 | 8 | 13 | 14 | 16 | 29 | 40 | 44 | 519 |
| 2014 | `control_alert_fp` | 0 | 0 | 0 | 1 | 2 | 8 | 10 | 15 | 19 | 16 | 24 | 36 | 36 | 153 |
| 2014 | `control_no_alert_positive` | 1538 | 93 | 53 | 40 | 16 | 5 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015 | `control_alert_tp` | 0 | 0 | 0 | 1 | 0 | 1 | 3 | 6 | 1 | 11 | 11 | 18 | 47 | 446 |
| 2015 | `control_alert_fp` | 0 | 0 | 1 | 2 | 4 | 7 | 13 | 13 | 14 | 17 | 27 | 33 | 32 | 294 |
| 2015 | `control_no_alert_positive` | 754 | 56 | 42 | 17 | 15 | 15 | 12 | 2 | 0 | 2 | 1 | 0 | 0 | 0 |
| 2016 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 1 | 1 | 3 | 6 | 5 | 75 |
| 2016 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 4 | 1 | 1 | 3 | 6 | 12 | 81 |
| 2016 | `control_no_alert_positive` | 100 | 6 | 4 | 4 | 1 | 0 | 3 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| 2017 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 6 | 167 |
| 2017 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 9 | 16 |
| 2017 | `control_no_alert_positive` | 60 | 5 | 0 | 2 | 7 | 3 | 5 | 3 | 1 | 2 | 0 | 0 | 0 | 0 |
| 2022 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 6 | 12 | 26 | 145 | 864 |
| 2022 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 6 | 22 | 42 | 50 | 69 | 105 | 879 |
| 2022 | `control_no_alert_positive` | 963 | 43 | 44 | 28 | 11 | 13 | 8 | 12 | 2 | 6 | 4 | 0 | 0 | 0 |
| 2023 | `control_alert_tp` | 0 | 0 | 1 | 2 | 4 | 3 | 13 | 21 | 25 | 54 | 101 | 146 | 174 | 1043 |
| 2023 | `control_alert_fp` | 0 | 0 | 0 | 0 | 6 | 15 | 43 | 49 | 90 | 112 | 164 | 185 | 290 | 1182 |
| 2023 | `control_no_alert_positive` | 2197 | 141 | 66 | 47 | 27 | 7 | 10 | 6 | 2 | 1 | 0 | 0 | 0 | 0 |

## Watch tier

Each vote with the stored watch thresholds of its members and the same majority. No stored watch threshold is a
fallback.

| year | candidate | fallback | fallback members | majority | control threshold | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | episode precision | alarmed positive runs | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | no | 0/1 |  | 0.0311 | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `vote_summaries` | no | 0/5 | 3/5 |  | 2163 | 9248 | 273 | 66667 | 0.8879 | [0.8170, 0.9402] | 0.1896 | [0.1304, 0.2560] | 0.8785 | 0.9689 | 11411 | 535 | 0.1514 | 82 | 6/88 |
| 2014 | `vote_all` | no | 0/13 | 7/13 |  | 2167 | 9251 | 269 | 66664 | 0.8896 | [0.8159, 0.9407] | 0.1898 | [0.1304, 0.2564] | 0.8785 | 0.9689 | 11418 | 537 | 0.1527 | 82 | 6/88 |
| 2015 | `control` | no | 0/1 |  | 0.0364 | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `vote_summaries` | no | 0/5 | 3/5 |  | 1399 | 8398 | 62 | 60695 | 0.9576 | [0.8947, 0.9971] | 0.1428 | [0.0873, 0.1995] | 0.8801 | 0.9793 | 9797 | 464 | 0.0948 | 56 | 1/57 |
| 2015 | `vote_all` | no | 0/13 | 7/13 |  | 1395 | 8077 | 66 | 61016 | 0.9548 | [0.8898, 0.9962] | 0.1473 | [0.0905, 0.2048] | 0.8846 | 0.9793 | 9472 | 457 | 0.0963 | 56 | 1/57 |
| 2016 | `control` | no | 0/1 |  | 0.0471 | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `vote_summaries` | no | 0/5 | 3/5 |  | 200 | 1725 | 14 | 41203 | 0.9346 | [0.4545, 1.0000] | 0.1039 | [0.0000, 0.1897] | 0.9597 | 0.9950 | 1925 | 148 | 0.0405 | 8 | 0/8 |
| 2016 | `vote_all` | no | 0/13 | 7/13 |  | 201 | 1711 | 13 | 41217 | 0.9393 | [0.4545, 1.0000] | 0.1051 | [0.0000, 0.1924] | 0.9600 | 0.9950 | 1912 | 146 | 0.0411 | 8 | 0/8 |
| 2017 | `control` | no | 0/1 |  | 0.0270 | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `vote_summaries` | no | 0/5 | 3/5 |  | 242 | 1064 | 23 | 18514 | 0.9132 | [0.7692, 1.0000] | 0.1853 | [0.0000, 0.4589] | 0.9452 | 0.9866 | 1306 | 78 | 0.0641 | 5 | 1/6 |
| 2017 | `vote_all` | no | 0/13 | 7/13 |  | 243 | 1093 | 22 | 18485 | 0.9170 | [0.7692, 1.0000] | 0.1819 | [0.0000, 0.4556] | 0.9438 | 0.9866 | 1336 | 85 | 0.0706 | 5 | 1/6 |
| 2022 | `control` | no | 0/1 |  | 0.0183 | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `vote_summaries` | no | 0/5 | 3/5 |  | 2023 | 11772 | 167 | 51631 | 0.9237 | [0.8489, 0.9728] | 0.1466 | [0.1013, 0.1988] | 0.8180 | 0.9666 | 13795 | 579 | 0.0933 | 67 | 5/72 |
| 2022 | `vote_all` | no | 0/13 | 7/13 |  | 2028 | 11819 | 162 | 51584 | 0.9260 | [0.8523, 0.9750] | 0.1465 | [0.1013, 0.1984] | 0.8173 | 0.9666 | 13847 | 573 | 0.0890 | 67 | 5/72 |
| 2023 | `control` | no | 0/1 |  | 0.0405 | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `vote_summaries` | no | 0/5 | 3/5 |  | 3701 | 16036 | 390 | 76864 | 0.9047 | [0.8497, 0.9441] | 0.1875 | [0.1518, 0.2231] | 0.8306 | 0.9578 | 19737 | 744 | 0.1626 | 149 | 10/159 |
| 2023 | `vote_all` | no | 0/13 | 7/13 |  | 3699 | 16012 | 392 | 76888 | 0.9042 | [0.8503, 0.9438] | 0.1877 | [0.1520, 0.2233] | 0.8309 | 0.9578 | 19711 | 751 | 0.1651 | 150 | 9/159 |

Watch-tier accuracy is below the always-negative accuracy for the control and both votes in every year.

## Member thresholds and alert windows (descriptive)

The stored prior-year thresholds of every member as copied in `frozen_thresholds` of the protocol, with the number of
watch and alert windows of each member at those thresholds (no label used).

| year | member | source | watch threshold | alert threshold | alert fallback | watch windows | alert windows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `control` | 0.0311 | 0.4627 | no | 11166 | 1008 |
| 2014 | `near_miss_w3` | `near_miss` | 0.0306 | 0.4460 | no | 11901 | 834 |
| 2014 | `uniform_matched` | `near_miss` | 0.0302 | 0.4924 | no | 11346 | 868 |
| 2014 | `late_positive_w3` | `late_positive` | 0.0281 | 0.3929 | no | 11896 | 1265 |
| 2014 | `uniform_positive_matched` | `late_positive` | 0.0302 | 0.4587 | no | 11454 | 1019 |
| 2014 | `srs_flag` | `orbital_disk` | 0.0307 | 0.4653 | no | 11251 | 999 |
| 2014 | `orbital_phase` | `orbital_disk` | 0.0313 | 0.4780 | no | 11118 | 954 |
| 2014 | `disk_position` | `orbital_disk` | 0.0289 | 0.4747 | no | 11848 | 939 |
| 2014 | `both` | `orbital_disk` | 0.0298 | 0.5049 | yes | 11678 | 823 |
| 2014 | `srs_static` | `srs_evolution` | 0.0262 | 0.4404 | no | 12352 | 958 |
| 2014 | `srs_evolution` | `srs_evolution` | 0.0251 | 0.4184 | no | 12735 | 953 |
| 2014 | `age_only` | `life_phase` | 0.0309 | 0.4538 | no | 11184 | 1039 |
| 2014 | `life_phase` | `life_phase` | 0.0269 | 0.4318 | no | 12403 | 1154 |
| 2015 | `control` | `control` | 0.0364 | 0.2631 | no | 9475 | 1002 |
| 2015 | `near_miss_w3` | `near_miss` | 0.0375 | 0.2601 | no | 9840 | 1037 |
| 2015 | `uniform_matched` | `near_miss` | 0.0343 | 0.2611 | no | 9949 | 997 |
| 2015 | `late_positive_w3` | `late_positive` | 0.0300 | 0.2634 | no | 11077 | 960 |
| 2015 | `uniform_positive_matched` | `late_positive` | 0.0368 | 0.2596 | no | 9134 | 1017 |
| 2015 | `srs_flag` | `orbital_disk` | 0.0363 | 0.2628 | no | 9500 | 1017 |
| 2015 | `orbital_phase` | `orbital_disk` | 0.0362 | 0.2635 | no | 9479 | 1000 |
| 2015 | `disk_position` | `orbital_disk` | 0.0378 | 0.2642 | no | 9213 | 966 |
| 2015 | `both` | `orbital_disk` | 0.0379 | 0.2642 | no | 9183 | 970 |
| 2015 | `srs_static` | `srs_evolution` | 0.0350 | 0.2639 | no | 9393 | 1024 |
| 2015 | `srs_evolution` | `srs_evolution` | 0.0360 | 0.2664 | no | 9151 | 1013 |
| 2015 | `age_only` | `life_phase` | 0.0365 | 0.2633 | no | 9428 | 981 |
| 2015 | `life_phase` | `life_phase` | 0.0405 | 0.2492 | no | 8601 | 1127 |
| 2016 | `control` | `control` | 0.0471 | 0.2564 | no | 1923 | 203 |
| 2016 | `near_miss_w3` | `near_miss` | 0.0507 | 0.2419 | no | 2019 | 233 |
| 2016 | `uniform_matched` | `near_miss` | 0.0478 | 0.2574 | no | 1897 | 203 |
| 2016 | `late_positive_w3` | `late_positive` | 0.0462 | 0.2516 | no | 1955 | 208 |
| 2016 | `uniform_positive_matched` | `late_positive` | 0.0470 | 0.2600 | no | 1945 | 198 |
| 2016 | `srs_flag` | `orbital_disk` | 0.0477 | 0.2533 | no | 1911 | 209 |
| 2016 | `orbital_phase` | `orbital_disk` | 0.0474 | 0.2579 | no | 1919 | 203 |
| 2016 | `disk_position` | `orbital_disk` | 0.0486 | 0.2660 | no | 1958 | 207 |
| 2016 | `both` | `orbital_disk` | 0.0484 | 0.2650 | no | 1967 | 208 |
| 2016 | `srs_static` | `srs_evolution` | 0.0476 | 0.2467 | no | 1807 | 202 |
| 2016 | `srs_evolution` | `srs_evolution` | 0.0495 | 0.2384 | no | 1749 | 212 |
| 2016 | `age_only` | `life_phase` | 0.0488 | 0.2525 | no | 1850 | 206 |
| 2016 | `life_phase` | `life_phase` | 0.0407 | 0.2505 | no | 2526 | 257 |
| 2017 | `control` | `control` | 0.0270 | 0.4145 | no | 1301 | 204 |
| 2017 | `near_miss_w3` | `near_miss` | 0.0277 | 0.2637 | yes | 1312 | 295 |
| 2017 | `uniform_matched` | `near_miss` | 0.0255 | 0.2961 | no | 1309 | 287 |
| 2017 | `late_positive_w3` | `late_positive` | 0.0236 | 0.2955 | no | 1308 | 274 |
| 2017 | `uniform_positive_matched` | `late_positive` | 0.0251 | 0.2644 | no | 1312 | 304 |
| 2017 | `srs_flag` | `orbital_disk` | 0.0239 | 0.4338 | no | 1354 | 198 |
| 2017 | `orbital_phase` | `orbital_disk` | 0.0268 | 0.4155 | no | 1304 | 202 |
| 2017 | `disk_position` | `orbital_disk` | 0.0193 | 0.3912 | no | 1470 | 212 |
| 2017 | `both` | `orbital_disk` | 0.0195 | 0.3958 | no | 1461 | 210 |
| 2017 | `srs_static` | `srs_evolution` | 0.0271 | 0.4308 | no | 1263 | 195 |
| 2017 | `srs_evolution` | `srs_evolution` | 0.0216 | 0.2594 | no | 1347 | 318 |
| 2017 | `age_only` | `life_phase` | 0.0241 | 0.4356 | no | 1353 | 202 |
| 2017 | `life_phase` | `life_phase` | 0.0235 | 0.3661 | no | 1325 | 245 |
| 2022 | `control` | `control` | 0.0183 | 0.1570 | yes | 13941 | 2234 |
| 2022 | `near_miss_w3` | `near_miss` | 0.0197 | 0.1401 | yes | 13883 | 2369 |
| 2022 | `uniform_matched` | `near_miss` | 0.0189 | 0.1549 | yes | 13630 | 2238 |
| 2022 | `late_positive_w3` | `late_positive` | 0.0172 | 0.1500 | yes | 14366 | 2316 |
| 2022 | `uniform_positive_matched` | `late_positive` | 0.0187 | 0.1494 | yes | 13665 | 2423 |
| 2022 | `srs_flag` | `orbital_disk` | 0.0186 | 0.1574 | yes | 13832 | 2205 |
| 2022 | `orbital_phase` | `orbital_disk` | 0.0185 | 0.1439 | yes | 13836 | 2477 |
| 2022 | `disk_position` | `orbital_disk` | 0.0184 | 0.1573 | yes | 14220 | 2202 |
| 2022 | `both` | `orbital_disk` | 0.0184 | 0.1584 | yes | 14232 | 2185 |
| 2022 | `srs_static` | `srs_evolution` | 0.0176 | 0.1333 | yes | 14208 | 2587 |
| 2022 | `srs_evolution` | `srs_evolution` | 0.0168 | 0.1216 | yes | 14502 | 2887 |
| 2022 | `age_only` | `life_phase` | 0.0193 | 0.1515 | yes | 13588 | 2373 |
| 2022 | `life_phase` | `life_phase` | 0.0218 | 0.1641 | yes | 12504 | 1970 |
| 2023 | `control` | `control` | 0.0405 | 0.2689 | no | 19717 | 3723 |
| 2023 | `near_miss_w3` | `near_miss` | 0.0447 | 0.2935 | no | 19495 | 2931 |
| 2023 | `uniform_matched` | `near_miss` | 0.0410 | 0.2777 | no | 19816 | 3445 |
| 2023 | `late_positive_w3` | `late_positive` | 0.0378 | 0.2617 | no | 20381 | 4051 |
| 2023 | `uniform_positive_matched` | `late_positive` | 0.0397 | 0.2710 | no | 19617 | 3755 |
| 2023 | `srs_flag` | `orbital_disk` | 0.0413 | 0.2689 | no | 19554 | 3728 |
| 2023 | `orbital_phase` | `orbital_disk` | 0.0400 | 0.2697 | no | 19859 | 3681 |
| 2023 | `disk_position` | `orbital_disk` | 0.0404 | 0.2626 | no | 19917 | 3852 |
| 2023 | `both` | `orbital_disk` | 0.0409 | 0.2622 | no | 19814 | 3885 |
| 2023 | `srs_static` | `srs_evolution` | 0.0431 | 0.2857 | no | 18943 | 3404 |
| 2023 | `srs_evolution` | `srs_evolution` | 0.0427 | 0.3058 | no | 19111 | 2900 |
| 2023 | `age_only` | `life_phase` | 0.0407 | 0.2648 | no | 19797 | 3829 |
| 2023 | `life_phase` | `life_phase` | 0.0410 | 0.2749 | no | 19581 | 3322 |

## Frozen-label results

Kept visible for comparison, copied from [activity history on the relabelled table](activity-history-relabelled-20261112.md)
(which copies them from `artifacts/activity_history_20261109_r1`) and not recomputed: the control of the first activity
history test on frozen labels at the prior-year window recall 0.90 threshold. It is a different basis, label set and
tier; the values are never pooled with the tables above and are not comparable with them.

| year | candidate | TP | FP | recall | precision | AP |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 2007 | 7634 | 0.8688 | 0.2082 | 0.5079 |
| 2015 | `control` | 1308 | 6294 | 0.9653 | 0.1721 | 0.4924 |
| 2016 | `control` | 162 | 1303 | 0.8950 | 0.1106 | 0.3664 |
| 2017 | `control` | 235 | 1035 | 0.9289 | 0.1850 | 0.8117 |
| 2022 | `control` | 414 | 8949 | 0.9834 | 0.0442 | 0.2800 |
| 2023 | `control` | 653 | 4852 | 0.8361 | 0.1186 | 0.2206 |

## Limits

Already inspected years: adaptive development evidence, not an independent test. Every member year was read and
reported in the five member reports before this protocol, and the idea was motivated by those results; the fixed member
list, the fixed strict majorities and the stored thresholds guard against picking winners but do not make the years
independent. The members share the 96 summaries, the recipes, the folds and the calibration years, so their errors are
strongly correlated and a vote can only remove alerts on which they disagree; it cannot find a flare that most members
miss. The control is a member of both votes and also the reference. Each member keeps its own prior-year threshold, so
members with a fallback threshold (all in 2022, `near_miss_w3` in 2017, `both` in 2014) vote at their best-precision
fallback. The two majorities were fixed in advance; this null result says nothing about other majorities, weights or
member sets, and none may be chosen from these results. `srs_flag`, `disk_position`, `both`, `srs_static` and
`srs_evolution` use the `NOAA_ARS` association fixed after the fact, which the relabelled labels also rest on, so
`vote_all` inherits that channel and `vote_summaries` does not; `age_only` and `life_phase` use the stored HARP record.
Consecutive hourly windows overlap in 23 of their 24 hours and HARPs repeat, so counts are windows and positive runs,
never independent events, and intervals are HARP-clustered. 2016 and 2017 have few positive runs (8 and 6) and wide
intervals. The bootstrap intervals hold the stored probabilities and thresholds fixed and omit training and calibration
uncertainty. The relabelled labels are an association by NOAA SGAS and JSOC `NOAA_ARS`, not ground truth.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_refit_vote --config config/refit-vote-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/refit-vote-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `f000fb12536a483209b31102b2b375f344e831929104bff8b499779c34607455`; `phase1.json` sha256
`c1dbd03bedd845d9ecc5a55064d3d84f56392ebe12dd7a8036275818fa0b6914`; `report.json` sha256 `81ea7e0912848c2aacc834cd8fd9920732b92f0d34003cdcb5e533e3b9cd9130`. Use a new output directory; the runner refuses to
overwrite an existing one.
