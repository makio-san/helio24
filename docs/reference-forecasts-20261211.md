# Zero-fit SGAS persistence and McIntosh Poisson reference forecasts against the 24-hour alert tier on the adopted pipeline (2026-12-11)

## Decision

Development basis: the relabelled table `artifacts/relabelled_development_20261111_r1` and the adopted pipeline
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). The basis changed on 2026-11-12 because the frozen
labels covered under 30% of the mapped 2022 to 2023 M/X flares. Already inspected years: adaptive development evidence,
not an independent test. 2022 is the alert fallback year of the control.

Reading `R4_mixed` by the rule frozen in [`config/reference-forecasts-v1.json`](../config/reference-forecasts-v1.json)
before any reference result existed. The protocol carries an `acceptance_rule`
(`decision.control_beats_both_references_all_years >= 1`); Hale `interpret_result` on
`artifacts/reference_forecasts_20261211_r1` returns `reject` with observed value 0. That decision is the outcome: by the orchestra's mapping
(`agents/experimenter.md`, reject is `result:no-gain`) the issue carries `result:no-gain`. The protocol's own reading
table maps `R4_mixed` to `result:partial`; the two mappings differ for this result and the owner may relabel the issue.
No reading adopts anything.

- The stored control alert tier does not beat both references in all six years, so `R1_control_beats_references` does
  not hold. It beats `persistence_sgas` in 2015, 2017, 2022 and 2023 and `mcintosh_poisson` in 2015, 2016, 2017, 2022
  and 2023.
- No reference beats the control in any year (`R3_reference_beats_control_cycle25` does not hold). In 2022 and 2023 the
  control has higher alert precision than both references and misses fewer positive runs, and every paired
  HARP-cluster interval of the precision difference reference minus control lies below 0.
- The two years without a control win are 2014 and 2016. In 2014 the control has the highest precision (0.6825 against
  0.4319 and 0.3324) but misses 66 of 88 positive runs against 57 (`persistence_sgas`) and 58 (`mcintosh_poisson`). In
  2016 `persistence_sgas` has a higher precision than the control (0.4813 against 0.4631) but misses 4 of 8 runs against
  3. In both years neither side beats the other by the frozen rule.
- Neither reference drops in cycle 25 by the frozen rule, so `R2_shared_cycle25_weakness` does not hold:
  `persistence_sgas` has 0.3275 in 2022, above its lowest cycle-24 precision 0.3173 (2015); `mcintosh_poisson` has a
  lowest cycle-24 precision of 0.0000 (2016, 42 alert windows and no true positive). The control does not drop either
  (descriptive): 0.4727 in 2022 is above its lowest cycle-24 precision 0.4631 (2016).
- The McIntosh alert threshold is a best-precision fallback in 2014, 2016, 2017, 2022 and 2023: on the calibration
  year no threshold reached precision 0.50 at recall 0.10. In 2023 it alerts 655 windows at recall 0.0345 and misses
  149 of 159 positive runs.

Consequence: on the adopted basis the stored alert tier is better than both zero-fit operational references in alert
precision at no more missed runs in four (persistence) and five (McIntosh) of six years, and in both cycle-25 years
with intervals below 0. Its weak 2022 and 2023 precision is therefore not explained as a property of the period that
the references share by the frozen drop rule; the references are themselves weaker in absolute precision in cycle 25
than in 2014, but not below their cycle-24 minimum. The result does not say the control dominates: in 2014 it buys
precision with more missed runs, and in 2016 the persistence forecast reaches a higher precision with one more missed
run. No model is fitted, promoted or changed; no reference, threshold, operating point or dashboard default is adopted.
The run used 0 model fits and 0 downloads. The reserved 2024 to 2025 test was not accessed.

## Why this was tried

Idea issue #53. Every earlier protocol judged candidates only against the adopted control, so the project could not
say whether the weak 2022 and 2023 alert precision belongs to the model or to the period. The protocol cites
Camporeale and Berger 2025 (arXiv:2508.01114), Bloomfield et al. 2012 (ApJL 747 L41) and Park et al. 2020 (ApJ,
arXiv:2001.02808) for persistence and McIntosh-class Poisson climatology as reference forecasts, and
[region context sources](region-context-sources-20261109.md) for the issued SRS and SGAS products. No earlier report
scored a reference forecast on its own.

## What was run

One execution of the protocol exactly as merged (`config/reference-forecasts-v1.json`, issue #53, merged in `5f0777e`),
from `main` commit `2157316`: the control and 2 references, 6 years, 0 model fits, 6 rate tables, 1 McIntosh alert
threshold per year, 0 downloads. Wall time 17 seconds.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_reference_forecasts --config config/reference-forecasts-v1.json --output artifacts/reference_forecasts_20261211_r1
```

| item | sha256 |
| --- | --- |
| `config/reference-forecasts-v1.json` | `d28ea19ed81bebd086f794c42316cbfde6678e22bab7a13c001533c9bef5feb8` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (control) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (labels) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `data/activity_summaries_20261109_r1/manifest.json` (SGAS) | `bc41aee04ac893da9278ed1b4fd3f97b90e90e28a956f93b0e1125a5dd1eb91d` |
| `data/region_summaries_20261109_r1/manifest.json` (SRS) | `36c9ba1c475e32cf171b199a4905225d5525fdda21d9ccbaff25610e1eac3c49` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` (NOAA_ARS) | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `artifacts/reference_forecasts_20261211_r1/phase1.json` | `bc4c4fa9934b7a7ed2e3653da66982544014549ed3627d52bc129a5b530b2fc7` |
| `artifacts/reference_forecasts_20261211_r1/thresholds.json` | `87b08bfa15c5fb7a8d8007dbd5c4bd3a92a3141db2304e9a10b430478a1c3c5a` |
| `artifacts/reference_forecasts_20261211_r1/rates.csv` | `5c6b6454c19c3f03685cfe2b98fb56952aeaec0c07ed288267b52f791d62edaf` |
| `artifacts/reference_forecasts_20261211_r1/rate_summary.csv` | `547fe5cb7666db93033eb9fea4053a187a19cf21c1993f0957cf628e982c5388` |
| `artifacts/reference_forecasts_20261211_r1/coverage.csv` | `5d771da9869dc5777c3dbfc2f7065b07a0eb73fd86d633559e477e82cc6910b7` |
| `artifacts/reference_forecasts_20261211_r1/results.csv` | `1edf368b6623cf45ce693aeabb708797fe20e509db8a3f43177ae4a30d084082` |
| `artifacts/reference_forecasts_20261211_r1/intervals.csv` | `abdb30c544fb1b875d14957d04a40f0ff0922fc30c5119cbc905066ea35c8208` |
| `artifacts/reference_forecasts_20261211_r1/report.json` | `0d7e27e366fd416102e92248a92042d8885b9e4b1e6f22d9fc374089f319dba0` |

Before the run every input named by the protocol was checked against its sha256. The runner checked the stored control
files of each year against the control's `artifact_hashes` and the stored alert fallback years (2022) against the
protocol; `models.joblib` was not opened. SGAS and SRS files were read through their manifests with every file checked
against its sha256; no record dated or issued on or after 2024-01-01 exists among those read (0 skipped). Rate tables,
unmapped rates, McIntosh probabilities and thresholds and persistence alerts were written and hashed (`phase1.json`)
before any evaluation label was read, and still had the recorded hashes afterwards. The evaluation keys of each year equal
the stored control keys and the relabelled labels equal the stored targets.

## Method

Population: exactly the stored control evaluation windows of each year (which exclude windows by label status), one
window per HARP and hour. `control`: stored ensemble probabilities and stored alert thresholds of
`artifacts/walk_forward_v2_20261112_r1`. `persistence_sgas`: alert when the latest SGAS issued at least 30 minutes and at
most 27.5 hours before the forecast time lists an M or X event (log10 flux at or above -5.0) of a NOAA region mapped to
the HARP through JSOC `NOAA_ARS`; no threshold. `mcintosh_poisson`: P = 1 - exp(-rate), the rate summed over the
mapped section I rows of the latest SRS under the same issue-time rule, with 24-hour M/X rates per McIntosh class from
SRS listings from 2010-05-01 to 30 December of the year before and SGAS events of the same region and day; a window
with an issued SRS and no matched row gets the unmapped rate. Its alert threshold is the unchanged rule of
`config/operating-point-v3.json` (precision 0.50, recall floor 0.10, best-precision fallback with flag) applied to the
calibration-year windows. Windows without an issued product do not alert.

Per year, the control beats a reference when its alert precision is higher (a reference without alert windows is
beaten) and its missed positive runs are not more; a reference beats the control by the same rule with the roles
swapped. A reference drops in cycle 25 when its precision in each of 2022 and 2023 is below its lowest 2014 to 2017
precision. Reading, applied in order: `R1_control_beats_references` if the control beats both references in all six
years; otherwise `R3_reference_beats_control_cycle25` if a reference beats the control in 2022 or 2023; otherwise
`R2_shared_cycle25_weakness` if the control beats both references in 2014 to 2017 and both references drop; otherwise
`R4_mixed`.

Counts are overlapping hourly windows. A positive run is a contiguous group of positive windows of one HARP. None of
them is an independent event.

## Alert tier

Precision is given with the delivered window recall and the missed positive runs. Intervals are HARP-cluster bootstrap
intervals. Calibration recall and precision are the values at the threshold on the calibration year (stored for the
control; none for `persistence_sgas`, which has no threshold). `fallback` marks a best-precision fallback threshold.

| year | arm | threshold | calibration recall | calibration precision | fallback | TP | FP | FN | TN | alert windows | recall | recall 95% interval | precision | precision 95% interval | accuracy | always-negative accuracy | missed / positive runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 0.4627 | 0.1326 | 0.5000 | no | 688 | 320 | 1748 | 75595 | 1008 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 66/88 |
| 2014 | `persistence_sgas` | 0.5000 | n/a | n/a | no | 808 | 1063 | 1628 | 74852 | 1871 | 0.3317 | [0.1775, 0.4417] | 0.4319 | [0.2500, 0.5606] | 0.9657 | 0.9689 | 57/88 |
| 2014 | `mcintosh_poisson` | 0.3049 | 0.2763 | 0.2416 | yes | 1026 | 2061 | 1410 | 73854 | 3087 | 0.4212 | [0.2687, 0.5353] | 0.3324 | [0.1962, 0.4696] | 0.9557 | 0.9689 | 58/88 |
| 2015 | `control` | 0.2631 | 0.4906 | 0.5000 | no | 545 | 457 | 916 | 68636 | 1002 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 27/57 |
| 2015 | `persistence_sgas` | 0.5000 | n/a | n/a | no | 408 | 878 | 1053 | 68215 | 1286 | 0.2793 | [0.0922, 0.4375] | 0.3173 | [0.1047, 0.4964] | 0.9726 | 0.9793 | 32/57 |
| 2015 | `mcintosh_poisson` | 0.3837 | 0.2861 | 0.5018 | no | 257 | 892 | 1204 | 68201 | 1149 | 0.1759 | [0.0568, 0.2846] | 0.2237 | [0.0801, 0.4280] | 0.9703 | 0.9793 | 44/57 |
| 2016 | `control` | 0.2564 | 0.4969 | 0.5000 | no | 94 | 109 | 120 | 42819 | 203 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 3/8 |
| 2016 | `persistence_sgas` | 0.5000 | n/a | n/a | no | 90 | 97 | 124 | 42831 | 187 | 0.4206 | [0.0000, 0.5977] | 0.4813 | [0.0000, 0.7712] | 0.9949 | 0.9950 | 4/8 |
| 2016 | `mcintosh_poisson` | 0.2835 | 0.4374 | 0.2586 | yes | 0 | 42 | 214 | 42886 | 42 | 0.0000 | [0.0000, 0.0000] | 0.0000 | [0.0000, 0.0000] | 0.9941 | 0.9950 | 8/8 |
| 2017 | `control` | 0.4145 | 0.2196 | 0.5000 | no | 177 | 27 | 88 | 19551 | 204 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 3/6 |
| 2017 | `persistence_sgas` | 0.5000 | n/a | n/a | no | 164 | 105 | 101 | 19473 | 269 | 0.6189 | [0.0000, 0.8153] | 0.6097 | [0.0000, 1.0000] | 0.9896 | 0.9866 | 4/6 |
| 2017 | `mcintosh_poisson` | 0.2444 | 0.5140 | 0.4280 | yes | 168 | 502 | 97 | 19076 | 670 | 0.6340 | [0.2154, 0.8280] | 0.2507 | [0.0000, 0.6935] | 0.9698 | 0.9866 | 3/6 |
| 2022 | `control` | 0.1570 | 0.2361 | 0.1996 | yes | 1056 | 1178 | 1134 | 62225 | 2234 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 32/72 |
| 2022 | `persistence_sgas` | 0.5000 | n/a | n/a | no | 600 | 1232 | 1590 | 62171 | 1832 | 0.2740 | [0.1669, 0.3703] | 0.3275 | [0.2005, 0.4378] | 0.9570 | 0.9666 | 44/72 |
| 2022 | `mcintosh_poisson` | 0.1306 | 0.3210 | 0.1340 | yes | 766 | 1946 | 1424 | 61457 | 2712 | 0.3498 | [0.2254, 0.4495] | 0.2824 | [0.1820, 0.3870] | 0.9486 | 0.9666 | 42/72 |
| 2023 | `control` | 0.2689 | 0.4461 | 0.5000 | no | 1587 | 2136 | 2504 | 90764 | 3723 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 68/159 |
| 2023 | `persistence_sgas` | 0.5000 | n/a | n/a | no | 1355 | 2952 | 2736 | 89948 | 4307 | 0.3312 | [0.2528, 0.4065] | 0.3146 | [0.2416, 0.3874] | 0.9414 | 0.9578 | 89/159 |
| 2023 | `mcintosh_poisson` | 0.3935 | 0.1379 | 0.4402 | yes | 141 | 514 | 3950 | 92386 | 655 | 0.0345 | [0.0090, 0.0649] | 0.2153 | [0.0774, 0.4041] | 0.9540 | 0.9578 | 149/159 |

## Control against each reference

The paired interval is the HARP-cluster bootstrap of the alert precision difference reference minus control (1000
draws, seed 24, 2.5 and 97.5 percent quantiles); draws without an alert in one arm are dropped, so fewer than 1000 may be
used. It is reported, not judged.

| year | reference | control precision | reference precision | control missed runs | reference missed runs | control beats reference | reference beats control | paired difference reference minus control 95% interval | draws used |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `persistence_sgas` | 0.6825 | 0.4319 | 66 | 57 | no | no | [-0.3878, -0.0946] | 1000 |
| 2014 | `mcintosh_poisson` | 0.6825 | 0.3324 | 66 | 58 | no | no | [-0.4674, -0.1816] | 1000 |
| 2015 | `persistence_sgas` | 0.5439 | 0.3173 | 27 | 32 | yes | no | [-0.3815, -0.1181] | 1000 |
| 2015 | `mcintosh_poisson` | 0.5439 | 0.2237 | 27 | 44 | yes | no | [-0.4875, -0.1693] | 1000 |
| 2016 | `persistence_sgas` | 0.4631 | 0.4813 | 3 | 4 | no | no | [-0.1304, 0.3237] | 973 |
| 2016 | `mcintosh_poisson` | 0.4631 | 0.0000 | 3 | 8 | yes | no | [-0.6154, 0.0000] | 638 |
| 2017 | `persistence_sgas` | 0.8676 | 0.6097 | 3 | 4 | yes | no | [-0.3978, 0.0000] | 964 |
| 2017 | `mcintosh_poisson` | 0.8676 | 0.2507 | 3 | 3 | yes | no | [-0.7538, 0.0836] | 982 |
| 2022 | `persistence_sgas` | 0.4727 | 0.3275 | 32 | 44 | yes | no | [-0.2347, -0.0663] | 1000 |
| 2022 | `mcintosh_poisson` | 0.4727 | 0.2824 | 32 | 42 | yes | no | [-0.2870, -0.1058] | 1000 |
| 2023 | `persistence_sgas` | 0.4263 | 0.3146 | 68 | 89 | yes | no | [-0.1781, -0.0514] | 1000 |
| 2023 | `mcintosh_poisson` | 0.4263 | 0.2153 | 68 | 149 | yes | no | [-0.3617, -0.0349] | 1000 |

## Cycle-25 drop

| arm | lowest precision 2014 to 2017 | year of lowest | precision 2022 | precision 2023 | drops in cycle 25 | judged |
| --- | --- | --- | --- | --- | --- | --- |
| `control` | 0.4631 | 2016 | 0.4727 | 0.4263 | no | no |
| `persistence_sgas` | 0.3173 | 2015 | 0.3275 | 0.3146 | no | yes |
| `mcintosh_poisson` | 0.0000 | 2016 | 0.2824 | 0.2153 | no | yes |

The drop of the control is descriptive and not part of the reading.

## Issued forecasts and ranking measures (descriptive)

Average precision and Brier skill against the calibration-year base rate are computed on the windows with an issued
forecast of each arm. They are descriptive and not judged. `persistence_sgas` is binary, so its average precision and
Brier skill describe a 0/1 forecast.

| year | arm | windows with an issued forecast | share | average precision | Brier skill vs calibration base rate |
| --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 78351 | 1.0000 | 0.5015 | 0.3044 |
| 2014 | `persistence_sgas` | 78351 | 1.0000 | 0.1640 | -0.1346 |
| 2014 | `mcintosh_poisson` | 78256 | 0.9988 | 0.3067 | 0.1477 |
| 2015 | `control` | 70554 | 1.0000 | 0.4823 | 0.2863 |
| 2015 | `persistence_sgas` | 70383 | 0.9976 | 0.1036 | -0.3427 |
| 2015 | `mcintosh_poisson` | 70541 | 0.9998 | 0.1846 | -0.0094 |
| 2016 | `control` | 43142 | 1.0000 | 0.4060 | 0.2754 |
| 2016 | `persistence_sgas` | 43142 | 1.0000 | 0.2053 | 0.0118 |
| 2016 | `mcintosh_poisson` | 43023 | 0.9972 | 0.2834 | 0.1987 |
| 2017 | `control` | 19843 | 1.0000 | 0.7975 | 0.5980 |
| 2017 | `persistence_sgas` | 19822 | 0.9989 | 0.3824 | 0.2163 |
| 2017 | `mcintosh_poisson` | 19843 | 1.0000 | 0.1776 | -0.0702 |
| 2022 | `control` | 65593 | 1.0000 | 0.4622 | 0.2587 |
| 2022 | `persistence_sgas` | 65073 | 0.9921 | 0.1145 | -0.3174 |
| 2022 | `mcintosh_poisson` | 65354 | 0.9964 | 0.2146 | 0.1095 |
| 2023 | `control` | 96991 | 1.0000 | 0.3626 | 0.2226 |
| 2023 | `persistence_sgas` | 96988 | 1.0000 | 0.1324 | -0.4488 |
| 2023 | `mcintosh_poisson` | 96991 | 1.0000 | 0.1898 | 0.0717 |

## Coverage of the issued products

Shares of windows with an issued SRS, with an SRS region mapped to the HARP, and with an issued SGAS, per year and role.
`n/a` marks measures not computed for the calibration role.

| year | role | windows | issued SRS share | matched SRS region share | rows of classes absent from the rate table | issued SGAS share | persistence alert windows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | calibration | 76710 | 0.9984 | 0.4685 | 0 | n/a | n/a |
| 2014 | evaluation | 78351 | 0.9988 | 0.4090 | 39 | 1.0000 | 1871 |
| 2015 | calibration | 78351 | 0.9988 | 0.4090 | 0 | n/a | n/a |
| 2015 | evaluation | 70554 | 0.9998 | 0.3963 | 0 | 0.9976 | 1286 |
| 2016 | calibration | 70554 | 0.9998 | 0.3963 | 0 | n/a | n/a |
| 2016 | evaluation | 43142 | 0.9972 | 0.3973 | 0 | 1.0000 | 187 |
| 2017 | calibration | 43142 | 0.9972 | 0.3973 | 0 | n/a | n/a |
| 2017 | evaluation | 19843 | 1.0000 | 0.4664 | 0 | 0.9989 | 269 |
| 2022 | calibration | 29887 | 0.9995 | 0.4642 | 0 | n/a | n/a |
| 2022 | evaluation | 65593 | 0.9964 | 0.4454 | 0 | 0.9921 | 1832 |
| 2023 | calibration | 65593 | 0.9964 | 0.4454 | 0 | n/a | n/a |
| 2023 | evaluation | 96991 | 1.0000 | 0.4292 | 0 | 1.0000 | 4307 |

## Rate tables

Per evaluation year, the McIntosh rates come from SRS listings from 2010-05-01 to the last listing day of the year
before. The unmapped rate is fitted on relabelled-table windows ending at or before 1 January of the evaluation year with
an issued SRS and no matched region. In 2014, 39 evaluation rows had a McIntosh class without a listing in the rate
period and took the pooled rate.

| evaluation year | last listing day | listings | M/X events | pooled rate | listings dropped for a missing SGAS day | classes | unmapped windows | unmapped positives | unmapped share | unmapped rate | evaluation rows of absent classes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 2013-12-30 | 6197 | 283 | 0.0457 | 11 | 58 | 122558 | 310 | 0.0025 | 0.0025 | 39 |
| 2015 | 2014-12-30 | 8632 | 462 | 0.0535 | 11 | 59 | 169101 | 624 | 0.0037 | 0.0037 | 0 |
| 2016 | 2015-12-30 | 10173 | 573 | 0.0563 | 19 | 59 | 212139 | 750 | 0.0035 | 0.0035 | 0 |
| 2017 | 2016-12-29 | 11080 | 586 | 0.0529 | 19 | 59 | 238184 | 772 | 0.0032 | 0.0032 | 0 |
| 2022 | 2021-12-30 | 12765 | 646 | 0.0506 | 25 | 59 | 278430 | 823 | 0.0030 | 0.0030 | 0 |
| 2023 | 2022-12-30 | 14523 | 785 | 0.0541 | 49 | 59 | 314567 | 1028 | 0.0033 | 0.0033 | 0 |

Per class, events over listings and the rate. `n/a` marks a class without a listing in that year's rate period.

| McIntosh class | 2014 events/listings (rate) | 2015 events/listings (rate) | 2016 events/listings (rate) | 2017 events/listings (rate) | 2022 events/listings (rate) | 2023 events/listings (rate) |
| --- | --- | --- | --- | --- | --- | --- |
| `Axx` | 1/564 (0.0018) | 2/771 (0.0026) | 2/939 (0.0021) | 2/1025 (0.0020) | 2/1281 (0.0016) | 4/1438 (0.0028) |
| `Bxi` | 0/4 (0.0000) | 0/6 (0.0000) | 0/9 (0.0000) | 0/11 (0.0000) | 0/14 (0.0000) | 0/15 (0.0000) |
| `Bxo` | 4/691 (0.0058) | 5/925 (0.0054) | 6/1099 (0.0055) | 6/1229 (0.0049) | 6/1464 (0.0041) | 8/1658 (0.0048) |
| `Cai` | 2/24 (0.0833) | 2/53 (0.0377) | 3/77 (0.0390) | 3/83 (0.0361) | 4/94 (0.0426) | 4/105 (0.0381) |
| `Cao` | 9/322 (0.0280) | 12/550 (0.0218) | 12/686 (0.0175) | 12/769 (0.0156) | 13/855 (0.0152) | 16/954 (0.0168) |
| `Chi` | 0/2 (0.0000) | 0/2 (0.0000) | 0/2 (0.0000) | 0/2 (0.0000) | 0/2 (0.0000) | 0/4 (0.0000) |
| `Cho` | 0/22 (0.0000) | 0/27 (0.0000) | 0/32 (0.0000) | 0/41 (0.0000) | 0/48 (0.0000) | 2/56 (0.0357) |
| `Cki` | 0/3 (0.0000) | 0/3 (0.0000) | 0/6 (0.0000) | 0/6 (0.0000) | 0/7 (0.0000) | 1/9 (0.1111) |
| `Cko` | 1/29 (0.0345) | 1/34 (0.0294) | 2/36 (0.0556) | 2/47 (0.0426) | 2/55 (0.0364) | 2/56 (0.0357) |
| `Cri` | 0/8 (0.0000) | 0/19 (0.0000) | 0/27 (0.0000) | 0/29 (0.0000) | 0/31 (0.0000) | 0/36 (0.0000) |
| `Cro` | 2/326 (0.0061) | 4/455 (0.0088) | 9/591 (0.0152) | 9/666 (0.0135) | 11/793 (0.0139) | 15/957 (0.0157) |
| `Csi` | 3/19 (0.1579) | 4/28 (0.1429) | 4/32 (0.1250) | 4/33 (0.1212) | 5/41 (0.1220) | 8/49 (0.1633) |
| `Cso` | 8/579 (0.0138) | 12/713 (0.0168) | 14/796 (0.0176) | 14/844 (0.0166) | 15/945 (0.0159) | 20/1063 (0.0188) |
| `Dac` | 4/27 (0.1481) | 11/98 (0.1122) | 21/132 (0.1591) | 21/143 (0.1469) | 21/150 (0.1400) | 34/159 (0.2138) |
| `Dai` | 9/227 (0.0396) | 16/350 (0.0457) | 17/430 (0.0395) | 17/478 (0.0356) | 20/519 (0.0385) | 22/570 (0.0386) |
| `Dao` | 11/404 (0.0272) | 17/578 (0.0294) | 21/657 (0.0320) | 23/735 (0.0313) | 23/811 (0.0284) | 32/910 (0.0352) |
| `Dhc` | 1/9 (0.1111) | 2/15 (0.1333) | 4/16 (0.2500) | 4/16 (0.2500) | 4/16 (0.2500) | 4/17 (0.2353) |
| `Dhi` | 3/19 (0.1579) | 3/21 (0.1429) | 3/21 (0.1429) | 3/23 (0.1304) | 6/30 (0.2000) | 8/36 (0.2222) |
| `Dho` | 1/42 (0.0238) | 1/48 (0.0208) | 1/50 (0.0200) | 1/53 (0.0189) | 1/61 (0.0164) | 3/72 (0.0417) |
| `Dkc` | 14/51 (0.2745) | 22/108 (0.2037) | 40/117 (0.3419) | 40/117 (0.3419) | 54/131 (0.4122) | 73/151 (0.4834) |
| `Dki` | 8/38 (0.2105) | 11/59 (0.1864) | 11/64 (0.1719) | 13/69 (0.1884) | 13/86 (0.1512) | 13/98 (0.1327) |
| `Dko` | 10/58 (0.1724) | 14/67 (0.2090) | 15/70 (0.2143) | 18/72 (0.2500) | 19/79 (0.2405) | 19/87 (0.2184) |
| `Dri` | 0/8 (0.0000) | 0/15 (0.0000) | 0/19 (0.0000) | 0/20 (0.0000) | 0/21 (0.0000) | 1/29 (0.0345) |
| `Dro` | 1/80 (0.0125) | 1/111 (0.0090) | 1/137 (0.0073) | 1/149 (0.0067) | 1/167 (0.0060) | 1/192 (0.0052) |
| `Dsc` | 1/9 (0.1111) | 5/17 (0.2941) | 5/17 (0.2941) | 5/19 (0.2632) | 12/21 (0.5714) | 12/22 (0.5455) |
| `Dsi` | 2/110 (0.0182) | 4/133 (0.0301) | 4/139 (0.0288) | 4/144 (0.0278) | 5/162 (0.0309) | 8/169 (0.0473) |
| `Dso` | 27/453 (0.0596) | 37/534 (0.0693) | 38/562 (0.0676) | 38/583 (0.0652) | 39/637 (0.0612) | 46/725 (0.0634) |
| `Eac` | 4/28 (0.1429) | 16/66 (0.2424) | 24/87 (0.2759) | 28/96 (0.2917) | 28/98 (0.2857) | 29/101 (0.2871) |
| `Eai` | 7/70 (0.1000) | 12/110 (0.1091) | 13/123 (0.1057) | 13/126 (0.1032) | 14/133 (0.1053) | 16/145 (0.1103) |
| `Eao` | 3/42 (0.0714) | 4/63 (0.0635) | 4/72 (0.0556) | 4/77 (0.0519) | 9/86 (0.1047) | 9/98 (0.0918) |
| `Ehc` | 4/11 (0.3636) | 4/14 (0.2857) | 4/16 (0.2500) | 4/16 (0.2500) | 4/18 (0.2222) | 9/27 (0.3333) |
| `Ehi` | 0/25 (0.0000) | 0/33 (0.0000) | 0/33 (0.0000) | 0/34 (0.0000) | 1/40 (0.0250) | 2/52 (0.0385) |
| `Eho` | 0/25 (0.0000) | 0/29 (0.0000) | 0/32 (0.0000) | 0/34 (0.0000) | 0/35 (0.0000) | 0/57 (0.0000) |
| `Ekc` | 63/120 (0.5250) | 84/204 (0.4118) | 104/261 (0.3985) | 104/264 (0.3939) | 116/282 (0.4113) | 123/310 (0.3968) |
| `Eki` | 10/61 (0.1639) | 10/79 (0.1266) | 12/90 (0.1333) | 13/99 (0.1313) | 14/108 (0.1296) | 25/149 (0.1678) |
| `Eko` | 3/27 (0.1111) | 3/37 (0.0811) | 3/49 (0.0612) | 3/54 (0.0556) | 3/56 (0.0536) | 12/85 (0.1412) |
| `Eri` | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) |
| `Ero` | 0/4 (0.0000) | 0/4 (0.0000) | 0/4 (0.0000) | 0/4 (0.0000) | 0/4 (0.0000) | 0/4 (0.0000) |
| `Esc` | 0/5 (0.0000) | 1/12 (0.0833) | 1/12 (0.0833) | 1/12 (0.0833) | 1/12 (0.0833) | 1/13 (0.0769) |
| `Esi` | 1/50 (0.0200) | 1/64 (0.0156) | 1/67 (0.0149) | 1/67 (0.0149) | 1/71 (0.0141) | 4/85 (0.0471) |
| `Eso` | 2/63 (0.0317) | 2/78 (0.0256) | 2/88 (0.0227) | 3/98 (0.0306) | 3/104 (0.0288) | 4/117 (0.0342) |
| `Fac` | 1/4 (0.2500) | 2/7 (0.2857) | 2/9 (0.2222) | 2/9 (0.2222) | 2/9 (0.2222) | 2/11 (0.1818) |
| `Fai` | 0/1 (0.0000) | 0/1 (0.0000) | 0/9 (0.0000) | 0/9 (0.0000) | 0/11 (0.0000) | 0/15 (0.0000) |
| `Fao` | 0/4 (0.0000) | 1/6 (0.1667) | 1/6 (0.1667) | 1/6 (0.1667) | 1/6 (0.1667) | 1/8 (0.1250) |
| `Fhc` | 3/3 (1.0000) | 3/4 (0.7500) | 7/10 (0.7000) | 7/10 (0.7000) | 7/12 (0.5833) | 7/12 (0.5833) |
| `Fhi` | 0/2 (0.0000) | 0/2 (0.0000) | 0/2 (0.0000) | 0/2 (0.0000) | 0/5 (0.0000) | 0/5 (0.0000) |
| `Fho` | 1/9 (0.1111) | 1/9 (0.1111) | 1/9 (0.1111) | 1/9 (0.1111) | 1/9 (0.1111) | 2/14 (0.1429) |
| `Fkc` | 42/47 (0.8936) | 106/92 (1.1522) | 127/132 (0.9621) | 127/132 (0.9621) | 129/140 (0.9214) | 132/150 (0.8800) |
| `Fki` | 5/7 (0.7143) | 5/10 (0.5000) | 5/15 (0.3333) | 5/15 (0.3333) | 5/17 (0.2941) | 13/26 (0.5000) |
| `Fko` | 4/10 (0.4000) | 4/16 (0.2500) | 5/22 (0.2273) | 5/22 (0.2273) | 5/29 (0.1724) | 5/32 (0.1562) |
| `Fsc` | n/a | 3/2 (1.5000) | 3/3 (1.0000) | 3/3 (1.0000) | 3/3 (1.0000) | 3/3 (1.0000) |
| `Fsi` | 0/3 (0.0000) | 2/4 (0.5000) | 2/4 (0.5000) | 2/4 (0.5000) | 2/7 (0.2857) | 2/8 (0.2500) |
| `Fso` | 0/13 (0.0000) | 0/14 (0.0000) | 0/15 (0.0000) | 0/15 (0.0000) | 0/16 (0.0000) | 0/17 (0.0000) |
| `Hax` | 0/165 (0.0000) | 1/345 (0.0029) | 1/440 (0.0023) | 1/481 (0.0021) | 1/547 (0.0018) | 5/600 (0.0083) |
| `Hhx` | 0/33 (0.0000) | 0/36 (0.0000) | 0/41 (0.0000) | 0/58 (0.0000) | 0/70 (0.0000) | 2/74 (0.0270) |
| `Hkx` | 0/17 (0.0000) | 1/25 (0.0400) | 1/26 (0.0385) | 1/33 (0.0303) | 1/45 (0.0222) | 1/48 (0.0208) |
| `Hrx` | 0/171 (0.0000) | 0/232 (0.0000) | 1/280 (0.0036) | 1/300 (0.0033) | 1/372 (0.0027) | 1/409 (0.0024) |
| `Hso` | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) | 0/1 (0.0000) |
| `Hsx` | 8/1047 (0.0076) | 10/1292 (0.0077) | 16/1451 (0.0110) | 16/1583 (0.0101) | 18/1897 (0.0095) | 19/2209 (0.0086) |

## Sources

| product | products | not available | without an issue time | skipped as reserved | rows |
| --- | --- | --- | --- | --- | --- |
| SGAS | 4979 | 13 | 1 | 0 | 12189 event rows, 1319 M/X |
| SRS | 4987 | 4 | 2 | 0 | 17283 region rows |
| NOAA_ARS | n/a | 0 | n/a | n/a | 28630 mapping rows |

## Frozen-label results

Kept visible for comparison, copied from [the multi-period hard-negative comparison](hard-negative-years-20261029.md)
and not recomputed: the `baseline_unweighted` arm on frozen labels at its calibration-year recall 0.95 threshold. It is a
different basis, label set and tier; the values are never pooled with the tables above and are not comparable with them.

| year | arm | n | positives | threshold | TP | FP | FN | recall | precision | AP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `baseline_unweighted` | 75228 | 2310 | 0.011475 | 2184 | 13886 | 126 | 0.945455 | 0.135905 | 0.507930 |
| 2015 | `baseline_unweighted` | 69138 | 1355 | 0.018839 | 1346 | 11453 | 9 | 0.993358 | 0.105164 | 0.492441 |
| 2016 | `baseline_unweighted` | 42987 | 181 | 0.030831 | 176 | 2289 | 5 | 0.972376 | 0.071400 | 0.366443 |
| 2017 | `baseline_unweighted` | 19529 | 253 | 0.012000 | 237 | 1287 | 16 | 0.936759 | 0.155512 | 0.811694 |
| 2022 | `baseline_unweighted` | 50756 | 421 | 0.008994 | 415 | 10072 | 6 | 0.985748 | 0.039573 | 0.280023 |
| 2023 | `baseline_unweighted` | 60366 | 781 | 0.018203 | 691 | 5992 | 90 | 0.884763 | 0.103397 | 0.220619 |

## Limits

Already inspected years: adaptive development evidence, not an independent test. The references are scored on the
control's stored population, which excludes windows by label status. The relabelled M/X labels were recovered from the
same SGAS rows that `persistence_sgas` reads; the reference uses only products issued at least 30 minutes before the
forecast time, so it sees past events of the same region at their issue latency, never the event it forecasts.
`NOAA_ARS` is a definitive-series association fixed after the fact, a known optimism of both references and of the
relabelled labels. SGAS classes are SWPC operational classes as issued, scaled before the GOES-16 XRS cutover of
2019-12-09 and true after it, so the 2022 and 2023 rate tables mix both scales; SGAS rows carry no observatory, so the
SDO XRA question of issue #50 cannot be checked here. The McIntosh threshold is selected on calibration-year
probabilities whose rates include that calibration year, and it is a fallback in five of six years. The class rate
follows the SRS issue day, not the exact 24 hours after each forecast time. Regions listed only in section IA of the SRS
count as unmatched. Windows without an issued product do not alert. The frozen beat rule needs both higher precision and
no more missed runs, so a year where one side trades precision for missed runs (2014, 2016) counts for neither. 2016 and
2017 have few positive runs (8 and 6) and wide intervals. Consecutive hourly windows overlap in 23 of their 24 hours and
HARPs repeat, so counts are windows and positive runs, never independent events, and intervals are HARP-clustered. The
relabelled labels are an association by NOAA SGAS and JSOC `NOAA_ARS`, not ground truth.

## Reproduction

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_reference_forecasts --config config/reference-forecasts-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/reference-forecasts-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `d28ea19ed81bebd086f794c42316cbfde6678e22bab7a13c001533c9bef5feb8`; `phase1.json` sha256 `bc4c4fa9934b7a7ed2e3653da66982544014549ed3627d52bc129a5b530b2fc7`; `report.json` sha256 `0d7e27e366fd416102e92248a92042d8885b9e4b1e6f22d9fc374089f319dba0`. Use a new output
directory; the runner refuses to overwrite an existing one.
