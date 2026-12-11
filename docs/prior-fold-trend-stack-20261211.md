# Prior-fold logistic stack of the constituent logits and the causal score trend at the alert tier on the adopted pipeline (2026-12-11)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test.

Reading `T3_no_gain`, outcome label `result:no-gain`, by the rule frozen in
[`config/prior-fold-trend-stack-v1.json`](../config/prior-fold-trend-stack-v1.json) before any stack was fitted. The
protocol carries an `acceptance_rule` (`decision.specific_candidates_meeting_goal >= 1`); Hale `interpret_result` on
`artifacts/prior_fold_trend_stack_20261211_r1` returns `reject` with observed value 0. That decision is the outcome, and
the frozen reading agrees with it: neither `restack_constituents` nor `trend_stack` meets `specific_goal`
(`T1_stack_helps` does not apply), and no candidate, `restack_control` included, meets the goal against the control
(`T2_restack_or_unattributed` does not apply). A prior-fold logistic stack of the stored constituent logits, with or
without the causal 6 and 24 hour change of the control logit, does not raise 24-hour alert precision by the frozen rule.

- Evaluable years are 2015, 2016, 2017 and 2023. 2014 and 2022 are not evaluable here: the 2014 stack would need stored
  2013 predictions and the 2022 stack stored 2021 predictions, and neither exists (2013 is no evaluation year of the
  adopted pipeline and its 2021 fold was skipped). 2018 to 2021 are skipped by the adopted pipeline.
- Per-year primary acceptance against the control is met by `restack_control` in 2015 only (precision 0.5444 against
  0.5439 with the same 27 of 57 positive runs missed, paired interval [-0.0118, 0.0143]) and by `trend_stack` in 2016
  only (0.4658 against 0.4631, 2 against 3 of 8 runs missed, interval [-0.0283, 0.0697]). `restack_constituents` meets it
  in no year. No candidate meets `all_year_primary`.
- 2015: both new stacks raise recall (0.4134 and 0.3977 against 0.3730) and miss fewer runs (24 and 25 against 27), but
  their precision falls to 0.4931 and 0.4846; both paired intervals lie below 0.
- 2017: every stack alerts more windows than the control at lower thresholds; precision falls from 0.8676 to 0.7805
  (`restack_control`), 0.6273 and 0.6139, while one more of the 6 positive runs is alarmed.
- Cycle 25, the one-year path on 2023. 2023 is the only evaluable cycle-25 year, so this path rests on one year with a
  HARP-cluster bootstrap and is weaker evidence than the two-year (2022 and 2023) paths of earlier protocols. In 2023
  every stack roughly doubles the control's 3723 alert windows (7308, 7254 and 7247) at thresholds close to the
  control's: recall rises from 0.3879 to about 0.62 and missed runs fall from 68 to 43 to 47 of 159, but precision
  falls from 0.4263 to 0.3474, 0.3502 and 0.3499, and all three paired intervals lie below 0. `cycle25_primary` fails
  for every candidate.
- Against `restack_control`, both new stacks win in 2016 only. In 2023 their precision is higher by 0.0027 and 0.0025
  but they miss 47 runs against 43. The score trend adds nothing measurable to learned blend weights:
  `trend_stack` beats `restack_constituents` in 2016 only, and every paired interval of their difference includes 0.
- Secondary, reported and not judged: alert precision is at least 0.50 in 2015 and 2017 for the control and
  `restack_control`, and in 2017 only for the two new stacks. No stored or stacked alert threshold is a fallback.

Consequence: on this evidence a prior-fold stack of the stored constituent logits, and the causal score trend on top of
it, are not routes to higher alert precision at prior-year thresholds of the adopted pipeline. The stacks inherit the
change between the model of the training year and the evaluated model; in 2023 that change moves the alert tier to a
much lower precision and higher recall point, which the frozen rule does not count as a gain. No model is promoted and
no alert, threshold, ensemble weight, operating point or dashboard setting is changed. The run used 12 stack fits, 0
recipe fits and 0 control refits, the budget of the protocol, and downloaded nothing. The reserved 2024 to 2025 test
was not accessed.

## Why this was tried

Idea issue #45. The alert uses a fixed 0.45/0.55 blend of the two calibrated constituents
([`config/walk-forward-v1.json`](../config/walk-forward-v1.json), never re-estimated) and the score of the current hour
alone. [Alert cooldown](alert-cooldown-20261125.md) found lingering windows the largest class of control alert false
positives in 2015, 2016, 2017, 2022 and 2023, while cutting long alert episodes did not help (`C3_no_gain`). This
protocol therefore tested the direction of the score (its change over 6 and 24 hours) and learned blend weights, fitted
on the previous fold's stored out-of-sample predictions, with no new recipe fit and no `models.joblib` opened.

## What was run

One execution of the protocol exactly as merged (`config/prior-fold-trend-stack-v1.json`, issue #45, merged in
`179afdf`), from `main` commit `31b3c18`: 3 candidates and the control, 4 years, 12 stack fits, 0 recipe fits, 0
control refits, 0 downloads. Wall time 35 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_trend_stack --config config/prior-fold-trend-stack-v1.json --output artifacts/prior_fold_trend_stack_20261211_r1
```

| item | sha256 |
| --- | --- |
| `config/prior-fold-trend-stack-v1.json` | `a47845e8657431605552c7005880ecc02a5b13373adee7ceeb219d97b08a2545` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/activity-history-v2.json` | `4c3da3f030a6154585c016e03277654e8ca1a86dd8275170deadd0b8d149064a` |
| `config/alert-cooldown-v1.json` | `ebae981393830c7b53ed1ff4cce68f8e9a4ebfcdb4b25c8e701fe76224053690` |
| `artifacts/prior_fold_trend_stack_20261211_r1/phase1.json` | `60661aaf581eba52dc8c140c7481cc222ad1f147b1bb964bc774767b06ca98f7` |
| `artifacts/prior_fold_trend_stack_20261211_r1/thresholds.json` | `ae77c03696483391fb931da1a85c155e8d82a53c6f51337ee47897dd6a2d9a5a` |
| `artifacts/prior_fold_trend_stack_20261211_r1/stacks.json` | `f554439a81ad9e866b9ed45adada257ba2976612f5540318b5d1a64dc58f68f2` |
| `artifacts/prior_fold_trend_stack_20261211_r1/population.csv` | `5c9612b37f78e17c7400800855f9b6bf35f9b236af252ff3125568fab75fc747` |
| `artifacts/prior_fold_trend_stack_20261211_r1/results.csv` | `4d29f9c65c0ee510fb7a6621ccf67c237e13d1fe6bffc35caf34d34b846f8387` |
| `artifacts/prior_fold_trend_stack_20261211_r1/intervals.csv` | `de8687180b53332cd5034ed46b102ee5d6269a25f0fa742b1b300ff56b9bcd39` |
| `artifacts/prior_fold_trend_stack_20261211_r1/report.json` | `9cd152e4af64de0133af65a61c75b4769a48bfa70c02800f693fddd13fde7761` |

Before the run every input named by the protocol was checked against its sha256: the table report, the control
report, the pipeline and base protocols, the operating point, the acceptance source and the direction source. The
runner checked the per-year control files against the control's `artifact_hashes`, the stored ensemble identity
(0.45 logistic plus 0.55 xgboost within 1e-12), the fold identity (the stored Y-1 windows equal the calibration windows
of control fold Y, with stored targets equal to the relabelled labels and no shared HARP) and every population count
of the protocol. No `models.joblib` was opened. Stack inputs, the 12 stack fits, their thresholds and the evaluation
probabilities were written and hashed (`phase1.json`) before any evaluation label was read, and still had the
recorded hashes after the evaluation.

## Method

Population: for each evaluable year Y, the stored out-of-sample predictions of year Y-1 (stack training) and of year Y
(evaluation), one window per HARP and hour. `d6` and `d24` exist when a window of the same HARP exactly 6 or 24 hours
earlier is in the same stored year.

| year | stack training year | training rows | training positives | training HARPs | training d6 available | training d24 available | evaluation rows | evaluation HARPs | evaluation d6 available | evaluation d24 available | shared HARPs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | 2014 | 78351 | 2436 | 637 | 70772 | 61685 | 70554 | 600 | 64088 | 55582 | 0 |
| 2016 | 2015 | 70554 | 1461 | 600 | 64088 | 55582 | 43142 | 357 | 39338 | 34331 | 0 |
| 2017 | 2016 | 43142 | 214 | 357 | 39338 | 34331 | 19843 | 163 | 18153 | 15928 | 0 |
| 2023 | 2022 | 65593 | 2190 | 544 | 59501 | 50430 | 96991 | 751 | 88786 | 76472 | 0 |

Candidates, fixed before any result. `control`: the stored ensemble probabilities and stored watch and alert
thresholds of `artifacts/walk_forward_v2_20261112_r1`. `restack_control`: a prior-fold logistic stack of the control
logit alone, the matched control for the stacking and threshold step. `restack_constituents`: a stack of
`logit_logistic` and `logit_xgboost`, which learns the blend weights. `trend_stack`: a stack of `logit_logistic`,
`logit_xgboost`, `d6`, `d24`, `missing_d6` and `missing_d24`, where `d6` and `d24` are the control logit at t minus the
control logit of the same HARP at t - 6 and t - 24 hours (0 with a missing indicator of 1 when absent). Each stack is
StandardScaler then LogisticRegression (C 1.0, lbfgs, max_iter 2000, random_state 24), fitted on every window of year
Y-1 with its stored target. Its watch (window recall 0.90) and alert (precision 0.50, recall floor 0.10,
best-precision fallback with flag) thresholds are selected on its own stacked probabilities of year Y-1 and applied
unchanged to year Y.

Acceptance, identical to [`config/activity-history-v2.json`](../config/activity-history-v2.json): a candidate meets the
per-year primary acceptance when its alert precision is higher than the control, its missed positive runs are not
above the control and its window recall drops by at most 0.02. `all_year_primary`: this holds in all four evaluable
years. `cycle25_primary`: it holds in 2023. A candidate meets the goal against the control by `all_year_primary`, or by
`cycle25_primary` with the lower bound of the paired HARP-cluster bootstrap interval of the precision difference (1000
draws, seed 24, 2.5 and 97.5 percent quantiles) above 0 in 2023. `specific_goal`: `restack_constituents` or
`trend_stack` meets the goal against the control by a path and beats `restack_control` (the same per-year rule with
`restack_control` as reference) in every year of that path.

Reading rule, applied in this order: `T1_stack_helps` if `restack_constituents` or `trend_stack` meets `specific_goal`;
otherwise `T2_restack_or_unattributed` if any candidate meets the goal against the control; otherwise `T3_no_gain`.

Counts are overlapping hourly windows. A positive run is a contiguous group of positive windows of one HARP. An episode
is a contiguous group of alarm windows of one HARP. None of them is an independent event.

## Alert tier

Precision is given with the delivered window recall and the missed positive runs. Intervals are HARP-cluster bootstrap
intervals. `threshold` is the candidate's alert threshold: stored for the control, selected on the stack training year
for the stacks. `training-year recall` and `training-year precision` are the values at that threshold on the year it
was selected on (for the control, its stored calibration values). No year is an alert fallback year for any
candidate.

| year | candidate | threshold | training-year recall | training-year precision | fallback | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | hit episodes | episode precision | median delay hours | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 0.2631 | 0.4906 | 0.5000 | no | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 47 | 0.4747 | 0.0 | 27/57 |
| 2015 | `restack_control` | 0.2929 | 0.4598 | 0.5000 | no | 576 | 482 | 885 | 68611 | 0.3943 | [0.1858, 0.5517] | 0.5444 | [0.3303, 0.7128] | 0.9806 | 0.9793 | 1058 | 101 | 48 | 0.4752 | 0.0 | 27/57 |
| 2015 | `restack_constituents` | 0.3111 | 0.4651 | 0.5000 | no | 604 | 621 | 857 | 68472 | 0.4134 | [0.1973, 0.5701] | 0.4931 | [0.2812, 0.6580] | 0.9791 | 0.9793 | 1225 | 129 | 58 | 0.4496 | 0.0 | 24/57 |
| 2015 | `trend_stack` | 0.3145 | 0.4635 | 0.5000 | no | 581 | 618 | 880 | 68475 | 0.3977 | [0.1717, 0.5676] | 0.4846 | [0.2542, 0.6546] | 0.9788 | 0.9793 | 1199 | 122 | 46 | 0.3770 | 0.0 | 25/57 |
| 2016 | `control` | 0.2564 | 0.4969 | 0.5000 | no | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 6 | 0.2857 | 1.0 | 3/8 |
| 2016 | `restack_control` | 0.3055 | 0.4661 | 0.5000 | no | 104 | 142 | 110 | 42786 | 0.4860 | [0.0000, 0.8966] | 0.4228 | [0.0000, 0.5757] | 0.9942 | 0.9950 | 246 | 37 | 9 | 0.2432 | 2.5 | 2/8 |
| 2016 | `restack_constituents` | 0.2984 | 0.4764 | 0.5000 | no | 106 | 125 | 108 | 42803 | 0.4953 | [0.0000, 0.9080] | 0.4589 | [0.0000, 0.6155] | 0.9946 | 0.9950 | 231 | 29 | 8 | 0.2759 | 2.5 | 2/8 |
| 2016 | `trend_stack` | 0.2893 | 0.4894 | 0.5000 | no | 102 | 117 | 112 | 42811 | 0.4766 | [0.0000, 0.8966] | 0.4658 | [0.0000, 0.6667] | 0.9947 | 0.9950 | 219 | 25 | 8 | 0.3200 | 4.0 | 2/8 |
| 2017 | `control` | 0.4145 | 0.2196 | 0.5000 | no | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 7 | 0.6364 | 2.0 | 3/6 |
| 2017 | `restack_control` | 0.3467 | 0.3224 | 0.5000 | no | 192 | 54 | 73 | 19524 | 0.7245 | [0.0698, 0.9172] | 0.7805 | [0.0000, 0.9536] | 0.9936 | 0.9866 | 246 | 21 | 8 | 0.3810 | 2.0 | 2/6 |
| 2017 | `restack_constituents` | 0.2834 | 0.4159 | 0.5000 | no | 202 | 120 | 63 | 19458 | 0.7623 | [0.1860, 0.9363] | 0.6273 | [0.0000, 0.8941] | 0.9908 | 0.9866 | 322 | 28 | 6 | 0.2143 | 1.5 | 2/6 |
| 2017 | `trend_stack` | 0.2700 | 0.4065 | 0.5000 | no | 194 | 122 | 71 | 19456 | 0.7321 | [0.2326, 0.9236] | 0.6139 | [0.0000, 0.9183] | 0.9903 | 0.9866 | 316 | 27 | 7 | 0.2593 | 1.5 | 2/6 |
| 2023 | `control` | 0.2689 | 0.4461 | 0.5000 | no | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 137 | 0.3827 | 0.0 | 68/159 |
| 2023 | `restack_control` | 0.2684 | 0.4662 | 0.5000 | no | 2539 | 4769 | 1552 | 88131 | 0.6206 | [0.5173, 0.7058] | 0.3474 | [0.2904, 0.4077] | 0.9348 | 0.9578 | 7308 | 470 | 161 | 0.3426 | 0.0 | 43/159 |
| 2023 | `restack_constituents` | 0.2750 | 0.4667 | 0.5000 | no | 2540 | 4714 | 1551 | 88186 | 0.6209 | [0.5196, 0.7038] | 0.3502 | [0.2940, 0.4104] | 0.9354 | 0.9578 | 7254 | 472 | 157 | 0.3326 | 0.0 | 47/159 |
| 2023 | `trend_stack` | 0.2775 | 0.4685 | 0.5000 | no | 2536 | 4711 | 1555 | 88189 | 0.6199 | [0.5212, 0.7030] | 0.3499 | [0.2937, 0.4087] | 0.9354 | 0.9578 | 7247 | 437 | 157 | 0.3593 | 0.0 | 47/159 |

## Acceptance against the control

`precision difference` is candidate minus reference. `recall drop` is reference recall minus candidate recall; a
negative value is a gain. The interval is the paired HARP-cluster bootstrap interval of the precision difference. In
2017 982 of the 1000 draws against the control could be used (a draw without any alert window of one side is skipped).

| year | candidate | reference | reference precision | candidate precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs reference | missed runs candidate | precision higher | missed runs not above | recall drop at most 0.02 | per-year primary met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `restack_control` | `control` | 0.5439 | 0.5444 | 0.0005 | [-0.0118, 0.0143] | 1000 | -0.0212 | 27 | 27 | yes | yes | yes | yes |
| 2015 | `restack_constituents` | `control` | 0.5439 | 0.4931 | -0.0509 | [-0.1071, -0.0157] | 1000 | -0.0404 | 27 | 24 | no | yes | yes | no |
| 2015 | `trend_stack` | `control` | 0.5439 | 0.4846 | -0.0593 | [-0.1205, -0.0252] | 1000 | -0.0246 | 27 | 25 | no | yes | yes | no |
| 2016 | `restack_control` | `control` | 0.4631 | 0.4228 | -0.0403 | [-0.1382, 0.0110] | 1000 | -0.0467 | 3 | 2 | no | yes | yes | no |
| 2016 | `restack_constituents` | `control` | 0.4631 | 0.4589 | -0.0042 | [-0.0547, 0.0377] | 1000 | -0.0561 | 3 | 2 | no | yes | yes | no |
| 2016 | `trend_stack` | `control` | 0.4631 | 0.4658 | 0.0027 | [-0.0283, 0.0697] | 1000 | -0.0374 | 3 | 2 | yes | yes | yes | yes |
| 2017 | `restack_control` | `control` | 0.8676 | 0.7805 | -0.0872 | [-0.1953, 0.0968] | 982 | -0.0566 | 3 | 2 | no | yes | yes | no |
| 2017 | `restack_constituents` | `control` | 0.8676 | 0.6273 | -0.2403 | [-0.4141, 0.1155] | 982 | -0.0943 | 3 | 2 | no | yes | yes | no |
| 2017 | `trend_stack` | `control` | 0.8676 | 0.6139 | -0.2537 | [-0.4475, 0.1568] | 982 | -0.0642 | 3 | 2 | no | yes | yes | no |
| 2023 | `restack_control` | `control` | 0.4263 | 0.3474 | -0.0788 | [-0.1229, -0.0408] | 1000 | -0.2327 | 68 | 43 | no | yes | yes | no |
| 2023 | `restack_constituents` | `control` | 0.4263 | 0.3502 | -0.0761 | [-0.1203, -0.0378] | 1000 | -0.2330 | 68 | 47 | no | yes | yes | no |
| 2023 | `trend_stack` | `control` | 0.4263 | 0.3499 | -0.0763 | [-0.1210, -0.0379] | 1000 | -0.2320 | 68 | 47 | no | yes | yes | no |

## Against restack_control

The same per-year rule with `restack_control` as reference (`beats_restack`). Each candidate uses its own prior-fold
thresholds.

| year | candidate | reference | reference precision | candidate precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs reference | missed runs candidate | precision higher | missed runs not above | recall drop at most 0.02 | per-year primary met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `restack_constituents` | `restack_control` | 0.5444 | 0.4931 | -0.0514 | [-0.1022, -0.0221] | 1000 | -0.0192 | 27 | 24 | no | yes | yes | no |
| 2015 | `trend_stack` | `restack_control` | 0.5444 | 0.4846 | -0.0599 | [-0.1189, -0.0279] | 1000 | -0.0034 | 27 | 25 | no | yes | yes | no |
| 2016 | `restack_constituents` | `restack_control` | 0.4228 | 0.4589 | 0.0361 | [0.0000, 0.1246] | 1000 | -0.0093 | 2 | 2 | yes | yes | yes | yes |
| 2016 | `trend_stack` | `restack_control` | 0.4228 | 0.4658 | 0.0430 | [0.0000, 0.1803] | 1000 | 0.0093 | 2 | 2 | yes | yes | yes | yes |
| 2017 | `restack_constituents` | `restack_control` | 0.7805 | 0.6273 | -0.1532 | [-0.2280, 0.0183] | 1000 | -0.0377 | 2 | 2 | no | yes | yes | no |
| 2017 | `trend_stack` | `restack_control` | 0.7805 | 0.6139 | -0.1666 | [-0.2736, 0.0583] | 1000 | -0.0075 | 2 | 2 | no | yes | yes | no |
| 2023 | `restack_constituents` | `restack_control` | 0.3474 | 0.3502 | 0.0027 | [-0.0017, 0.0078] | 1000 | -0.0002 | 43 | 47 | yes | no | yes | no |
| 2023 | `trend_stack` | `restack_control` | 0.3474 | 0.3499 | 0.0025 | [-0.0048, 0.0102] | 1000 | 0.0007 | 43 | 47 | yes | no | yes | no |

## Score trend against learned blend weights (descriptive)

Named in advance as descriptive (`trend_beats_constituents`); it never changes the reading.

| year | candidate | reference | reference precision | candidate precision | precision difference | difference 95% interval | bootstrap draws used | recall drop | missed runs reference | missed runs candidate | precision higher | missed runs not above | recall drop at most 0.02 | per-year primary met |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `trend_stack` | `restack_constituents` | 0.4931 | 0.4846 | -0.0085 | [-0.0412, 0.0149] | 1000 | 0.0157 | 24 | 25 | no | no | yes | no |
| 2016 | `trend_stack` | `restack_constituents` | 0.4589 | 0.4658 | 0.0069 | [-0.0148, 0.0760] | 1000 | 0.0187 | 2 | 2 | yes | yes | yes | yes |
| 2017 | `trend_stack` | `restack_constituents` | 0.6273 | 0.6139 | -0.0134 | [-0.0662, 0.0714] | 1000 | 0.0302 | 2 | 2 | no | yes | no | no |
| 2023 | `trend_stack` | `restack_constituents` | 0.3502 | 0.3499 | -0.0002 | [-0.0060, 0.0055] | 1000 | 0.0010 | 47 | 47 | no | yes | yes | no |

## Summary per candidate

| candidate | years meeting per-year primary against control | all_year_primary | cycle25_primary | bootstrap lower bound above 0 in 2023 | goal met against control | years beating restack_control | specific_goal | alert fallback years | years with alert precision at least 0.50 (secondary) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  |  |  |  | 2015, 2017 |
| `restack_control` | 2015 | no | no | no | no |  |  |  | 2015, 2017 |
| `restack_constituents` |  | no | no | no | no | 2016 | no |  | 2017 |
| `trend_stack` | 2016 | no | no | no | no | 2016 | no |  | 2017 |

## Alert windows changed by the stacks

| year | candidate | control alert windows | candidate alert windows | alert windows differing from control |
| --- | --- | --- | --- | --- |
| 2015 | `restack_control` | 1002 | 1058 | 56 |
| 2015 | `restack_constituents` | 1002 | 1225 | 295 |
| 2015 | `trend_stack` | 1002 | 1199 | 311 |
| 2016 | `restack_control` | 203 | 246 | 43 |
| 2016 | `restack_constituents` | 203 | 231 | 38 |
| 2016 | `trend_stack` | 203 | 219 | 34 |
| 2017 | `restack_control` | 204 | 246 | 42 |
| 2017 | `restack_constituents` | 204 | 322 | 118 |
| 2017 | `trend_stack` | 204 | 316 | 122 |
| 2023 | `restack_control` | 3723 | 7308 | 3585 |
| 2023 | `restack_constituents` | 3723 | 7254 | 3535 |
| 2023 | `trend_stack` | 3723 | 7247 | 3540 |

`restack_control` is monotone in the control logit, so its alerts differ from the control's only through its threshold.
In 2023 the 2022 stack maps the 2023 control scores upward: its threshold (0.2684) is close to the control's (0.2689),
but it alerts 7308 windows against 3723.

## Watch tier

Each candidate with its own watch threshold. No watch threshold is a fallback.

| year | candidate | threshold | training-year recall | training-year precision | fallback | TP | FP | FN | TN | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | alarm windows | episodes | hit episodes | episode precision | median delay hours | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 0.0364 |  |  | no | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 44 | 0.0957 | 0.0 | 1/57 |
| 2015 | `restack_control` | 0.0389 |  |  | no | 1402 | 9903 | 59 | 59190 | 0.9596 | [0.8985, 0.9973] | 0.1240 | [0.0754, 0.1756] | 0.8588 | 0.9793 | 11305 | 473 | 42 | 0.0888 | 0.0 | 1/57 |
| 2015 | `restack_constituents` | 0.0357 |  |  | no | 1400 | 9034 | 61 | 60059 | 0.9582 | [0.8960, 0.9974] | 0.1342 | [0.0812, 0.1890] | 0.8711 | 0.9793 | 10434 | 427 | 43 | 0.1007 | 0.0 | 1/57 |
| 2015 | `trend_stack` | 0.0361 |  |  | no | 1397 | 8858 | 64 | 60235 | 0.9562 | [0.8918, 0.9955] | 0.1362 | [0.0830, 0.1915] | 0.8735 | 0.9793 | 10255 | 453 | 44 | 0.0971 | 0.0 | 1/57 |
| 2016 | `control` | 0.0471 |  |  | no | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 6 | 0.0400 | 0.0 | 0/8 |
| 2016 | `restack_control` | 0.0513 |  |  | no | 192 | 1249 | 22 | 41679 | 0.8972 | [0.2273, 1.0000] | 0.1332 | [0.0000, 0.2448] | 0.9705 | 0.9950 | 1441 | 123 | 7 | 0.0569 | 0.0 | 0/8 |
| 2016 | `restack_constituents` | 0.0517 |  |  | no | 192 | 1128 | 22 | 41800 | 0.8972 | [0.2727, 1.0000] | 0.1455 | [0.0000, 0.2569] | 0.9733 | 0.9950 | 1320 | 122 | 8 | 0.0656 | 0.0 | 0/8 |
| 2016 | `trend_stack` | 0.0517 |  |  | no | 192 | 1074 | 22 | 41854 | 0.8972 | [0.2273, 1.0000] | 0.1517 | [0.0000, 0.2668] | 0.9746 | 0.9950 | 1266 | 108 | 7 | 0.0648 | 0.0 | 0/8 |
| 2017 | `control` | 0.0270 |  |  | no | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 6 | 0.0741 | 0.0 | 1/6 |
| 2017 | `restack_control` | 0.0222 |  |  | no | 240 | 669 | 25 | 18909 | 0.9057 | [0.7538, 0.9767] | 0.2640 | [0.0000, 0.6174] | 0.9650 | 0.9866 | 909 | 49 | 6 | 0.1224 | 0.0 | 1/6 |
| 2017 | `restack_constituents` | 0.0226 |  |  | no | 239 | 617 | 26 | 18961 | 0.9019 | [0.7538, 0.9767] | 0.2792 | [0.0000, 0.6425] | 0.9676 | 0.9866 | 856 | 52 | 6 | 0.1154 | 0.0 | 1/6 |
| 2017 | `trend_stack` | 0.0325 |  |  | no | 235 | 559 | 30 | 19019 | 0.8868 | [0.7231, 0.9554] | 0.2960 | [0.0000, 0.6861] | 0.9703 | 0.9866 | 794 | 45 | 8 | 0.1778 | 0.0 | 1/6 |
| 2023 | `control` | 0.0405 |  |  | no | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 122 | 0.1620 | 0.0 | 10/159 |
| 2023 | `restack_control` | 0.0384 |  |  | no | 3774 | 19408 | 317 | 73492 | 0.9225 | [0.8719, 0.9599] | 0.1628 | [0.1308, 0.1951] | 0.7966 | 0.9578 | 23182 | 792 | 122 | 0.1540 | 0.0 | 6/159 |
| 2023 | `restack_constituents` | 0.0365 |  |  | no | 3778 | 19449 | 313 | 73451 | 0.9235 | [0.8736, 0.9609] | 0.1627 | [0.1308, 0.1949] | 0.7962 | 0.9578 | 23227 | 795 | 125 | 0.1572 | 0.0 | 4/159 |
| 2023 | `trend_stack` | 0.0360 |  |  | no | 3760 | 19384 | 331 | 73516 | 0.9191 | [0.8663, 0.9583] | 0.1625 | [0.1305, 0.1941] | 0.7967 | 0.9578 | 23144 | 741 | 117 | 0.1579 | 0.0 | 8/159 |

Watch-tier accuracy is below the always-negative accuracy for every candidate in every year.

## Ranking measures (descriptive)

Average precision, within-flaring-HARP AP and region AP (`scripts.audit_cycle25.decomposition`).
`restack_control` is monotone in the control score and so has the control's ranking. `precision at control recall`
uses the evaluation-year threshold that delivers the control's alert recall: it is oracle-matched, uses evaluation
labels and is never deployable.

| year | candidate | average precision | within-flaring-HARP AP | region AP | precision at control recall (oracle) |
| --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 0.4823 | 0.5331 | 0.8264 | 0.5439 |
| 2015 | `restack_control` | 0.4823 | 0.5331 | 0.8264 | 0.5439 |
| 2015 | `restack_constituents` | 0.4636 | 0.5169 | 0.7865 | 0.5181 |
| 2015 | `trend_stack` | 0.4676 | 0.5178 | 0.7993 | 0.5137 |
| 2016 | `control` | 0.4060 | 0.4853 | 0.6333 | 0.4631 |
| 2016 | `restack_control` | 0.4060 | 0.4853 | 0.6333 | 0.4631 |
| 2016 | `restack_constituents` | 0.4181 | 0.4932 | 0.8269 | 0.4585 |
| 2016 | `trend_stack` | 0.4229 | 0.4940 | 0.7644 | 0.4563 |
| 2017 | `control` | 0.7975 | 0.8727 | 1.0000 | 0.8676 |
| 2017 | `restack_control` | 0.7975 | 0.8727 | 1.0000 | 0.8762 |
| 2017 | `restack_constituents` | 0.7904 | 0.8668 | 1.0000 | 0.8349 |
| 2017 | `trend_stack` | 0.7742 | 0.8530 | 1.0000 | 0.7564 |
| 2023 | `control` | 0.3626 | 0.4057 | 0.8655 | 0.4263 |
| 2023 | `restack_control` | 0.3626 | 0.4057 | 0.8655 | 0.4263 |
| 2023 | `restack_constituents` | 0.3589 | 0.4009 | 0.8706 | 0.4247 |
| 2023 | `trend_stack` | 0.3624 | 0.4052 | 0.8788 | 0.4186 |

## Origin of alert false positives (descriptive)

Shares of alert false-positive windows by direction class (`scripts.audit_alert_cooldown.direction_classes`), within
72 hours of a positive window of the same HARP, and from never-flaring HARPs
(`scripts.audit_cycle25_relabelled.alert_false_positive_origin`). Shares are of each candidate's own alert FP count,
which differs between candidates.

| year | candidate | alert FP | early | lingering | between | flaring_harp_other | never_flaring_harp | within 72 h of a positive window | from never-flaring HARPs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 457 | 0.1860 | 0.3873 | 0.2516 | 0.0897 | 0.0853 | 0.8249 | 0.0853 |
| 2015 | `restack_control` | 482 | 0.1909 | 0.3797 | 0.2427 | 0.0892 | 0.0975 | 0.8133 | 0.0975 |
| 2015 | `restack_constituents` | 621 | 0.1433 | 0.3543 | 0.2367 | 0.1143 | 0.1514 | 0.7343 | 0.1514 |
| 2015 | `trend_stack` | 618 | 0.1424 | 0.3673 | 0.2492 | 0.1278 | 0.1133 | 0.7589 | 0.1133 |
| 2016 | `control` | 109 | 0.0000 | 0.4862 | 0.0826 | 0.1743 | 0.2569 | 0.5688 | 0.2569 |
| 2016 | `restack_control` | 142 | 0.0070 | 0.3803 | 0.0704 | 0.2042 | 0.3380 | 0.4577 | 0.3380 |
| 2016 | `restack_constituents` | 125 | 0.0000 | 0.4320 | 0.0720 | 0.2320 | 0.2640 | 0.5040 | 0.2640 |
| 2016 | `trend_stack` | 117 | 0.0000 | 0.4615 | 0.0769 | 0.2308 | 0.2308 | 0.5385 | 0.2308 |
| 2017 | `control` | 27 | 0.0000 | 0.8889 | 0.0000 | 0.0000 | 0.1111 | 0.8889 | 0.1111 |
| 2017 | `restack_control` | 54 | 0.0000 | 0.5926 | 0.0000 | 0.0000 | 0.4074 | 0.5926 | 0.4074 |
| 2017 | `restack_constituents` | 120 | 0.0417 | 0.3333 | 0.0000 | 0.0167 | 0.6083 | 0.3750 | 0.6083 |
| 2017 | `trend_stack` | 122 | 0.0410 | 0.3852 | 0.0000 | 0.0000 | 0.5738 | 0.4262 | 0.5738 |
| 2023 | `control` | 2136 | 0.2289 | 0.3305 | 0.1966 | 0.1119 | 0.1320 | 0.7561 | 0.1320 |
| 2023 | `restack_control` | 4769 | 0.1952 | 0.2940 | 0.1673 | 0.1573 | 0.1862 | 0.6565 | 0.1862 |
| 2023 | `restack_constituents` | 4714 | 0.1966 | 0.2953 | 0.1691 | 0.1591 | 0.1799 | 0.6610 | 0.1799 |
| 2023 | `trend_stack` | 4711 | 0.2025 | 0.2880 | 0.1685 | 0.1603 | 0.1806 | 0.6591 | 0.1806 |

## Stack coefficients

Coefficients are on standardized inputs (StandardScaler fitted on the stack training year).

| year | candidate | input | coefficient (standardized) | input mean | input scale | intercept |
| --- | --- | --- | --- | --- | --- | --- |
| 2015 | `restack_control` | `control_logit` | 2.3550 | -6.5472 | 2.4969 | -6.0535 |
| 2015 | `restack_constituents` | `logit_logistic` | 0.3674 | -8.1229 | 3.8184 | -5.9339 |
| 2015 | `restack_constituents` | `logit_xgboost` | 1.9001 | -6.3281 | 2.2765 |  |
| 2015 | `trend_stack` | `logit_logistic` | 0.3775 | -8.1229 | 3.8184 | -5.9798 |
| 2015 | `trend_stack` | `logit_xgboost` | 1.9363 | -6.3281 | 2.2765 |  |
| 2015 | `trend_stack` | `d6` | 0.0430 | -0.0033 | 0.4866 |  |
| 2015 | `trend_stack` | `d24` | -0.1266 | -0.0385 | 0.8531 |  |
| 2015 | `trend_stack` | `missing_d6` | 0.0865 | 0.0967 | 0.2956 |  |
| 2015 | `trend_stack` | `missing_d24` | 0.0048 | 0.2127 | 0.4092 |  |
| 2016 | `restack_control` | `control_logit` | 3.1263 | -6.1242 | 2.0825 | -8.1321 |
| 2016 | `restack_constituents` | `logit_logistic` | 1.4303 | -6.0831 | 2.2487 | -8.0720 |
| 2016 | `restack_constituents` | `logit_xgboost` | 1.6514 | -6.3648 | 1.9997 |  |
| 2016 | `trend_stack` | `logit_logistic` | 1.5178 | -6.0831 | 2.2487 | -8.1575 |
| 2016 | `trend_stack` | `logit_xgboost` | 1.6342 | -6.3648 | 1.9997 |  |
| 2016 | `trend_stack` | `d6` | -0.0393 | 0.0017 | 0.5242 |  |
| 2016 | `trend_stack` | `d24` | -0.0851 | -0.0706 | 0.7935 |  |
| 2016 | `trend_stack` | `missing_d6` | 0.0539 | 0.0916 | 0.2885 |  |
| 2016 | `trend_stack` | `missing_d24` | -0.0272 | 0.2122 | 0.4089 |  |
| 2017 | `restack_control` | `control_logit` | 3.4364 | -7.1324 | 2.1570 | -10.8914 |
| 2017 | `restack_constituents` | `logit_logistic` | 0.9694 | -7.2481 | 2.3811 | -11.5142 |
| 2017 | `restack_constituents` | `logit_xgboost` | 2.6755 | -7.3068 | 2.1218 |  |
| 2017 | `trend_stack` | `logit_logistic` | 0.9559 | -7.2481 | 2.3811 | -12.0199 |
| 2017 | `trend_stack` | `logit_xgboost` | 2.9153 | -7.3068 | 2.1218 |  |
| 2017 | `trend_stack` | `d6` | -0.2026 | 0.0123 | 0.6289 |  |
| 2017 | `trend_stack` | `d24` | -0.2223 | -0.0321 | 0.8847 |  |
| 2017 | `trend_stack` | `missing_d6` | -0.2790 | 0.0882 | 0.2835 |  |
| 2017 | `trend_stack` | `missing_d24` | 0.1655 | 0.2042 | 0.4031 |  |
| 2023 | `restack_control` | `control_logit` | 2.3304 | -5.7608 | 2.0194 | -5.8130 |
| 2023 | `restack_constituents` | `logit_logistic` | 0.6593 | -5.6976 | 2.0250 | -5.8535 |
| 2023 | `restack_constituents` | `logit_xgboost` | 1.6901 | -5.9621 | 2.0932 |  |
| 2023 | `trend_stack` | `logit_logistic` | 0.6419 | -5.6976 | 2.0250 | -5.8798 |
| 2023 | `trend_stack` | `logit_xgboost` | 1.7143 | -5.9621 | 2.0932 |  |
| 2023 | `trend_stack` | `d6` | -0.2167 | 0.0006 | 0.4478 |  |
| 2023 | `trend_stack` | `d24` | 0.1106 | -0.0322 | 0.6702 |  |
| 2023 | `trend_stack` | `missing_d6` | -0.0593 | 0.0929 | 0.2903 |  |
| 2023 | `trend_stack` | `missing_d24` | 0.0976 | 0.2312 | 0.4216 |  |

## Frozen-label results

Kept visible for comparison, copied from [activity history on the relabelled table](activity-history-relabelled-20261112.md)
(which copies them from `artifacts/activity_history_20261109_r1`) and not recomputed: the control of the first activity
history test on frozen labels at the prior-year window recall 0.90 threshold. It is a different basis, label set and
tier; the values are never pooled with the tables above and are not comparable with them. 2014 and 2022 are listed for
completeness and are not evaluated in this protocol.

| year | candidate | TP | FP | recall | precision | AP | evaluated here |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 2007 | 7634 | 0.8688 | 0.2082 | 0.5079 | no |
| 2015 | `control` | 1308 | 6294 | 0.9653 | 0.1721 | 0.4924 | yes |
| 2016 | `control` | 162 | 1303 | 0.8950 | 0.1106 | 0.3664 | yes |
| 2017 | `control` | 235 | 1035 | 0.9289 | 0.1850 | 0.8117 | yes |
| 2022 | `control` | 414 | 8949 | 0.9834 | 0.0442 | 0.2800 | no |
| 2023 | `control` | 653 | 4852 | 0.8361 | 0.1186 | 0.2206 | yes |

## Limits

Already inspected years: adaptive development evidence, not an independent test. Every evaluable year was read and
reported by earlier protocols on the same pipeline before this one. Each stack is trained on the previous fold's
out-of-sample predictions, made by a model one year older than the evaluated one, so it is applied across a model
change; `restack_control` carries the same shift and isolates it, and the 2023 result shows that shift moves the alert
tier. The thresholds of every stack are chosen in sample on its own training year, for a model of at most 6
coefficients; the control's thresholds were chosen on the same calendar year with the newer model's calibrated scores,
so the candidates and the control differ in this step too. The 2017 stack is trained on 2016, which holds 214 positive
windows. Only four years are evaluable and only 2023 in cycle 25; the control's fallback year 2022 is not evaluated, so
the cycle-25 path rests on one year with a HARP-cluster bootstrap and is weaker evidence than the two-year paths of
earlier protocols. `d6` and `d24` are missing at the start of every HARP, after data gaps and in the first hours of each
year, by construction. One stack setting per candidate was fixed in advance; this null result says nothing about other
trend windows, other stackers or other inputs, and none may be chosen from these results. Consecutive hourly windows
overlap in 23 of their 24 hours and HARPs repeat, so counts are windows and positive runs, never independent events,
and intervals are HARP-clustered. 2016 and 2017 have few positive runs (8 and 6) and wide intervals. The bootstrap
intervals hold the stacks and thresholds fixed and omit training uncertainty. The relabelled labels are an association
by NOAA SGAS and JSOC `NOAA_ARS`, not ground truth.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_trend_stack --config config/prior-fold-trend-stack-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/prior-fold-trend-stack-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `a47845e8657431605552c7005880ecc02a5b13373adee7ceeb219d97b08a2545`; `phase1.json` sha256 `60661aaf581eba52dc8c140c7481cc222ad1f147b1bb964bc774767b06ca98f7`; `report.json` sha256 `9cd152e4af64de0133af65a61c75b4769a48bfa70c02800f693fddd13fde7761`. Use a new
output directory; the runner refuses to overwrite an existing one.
