# Protocol ledger

One line per protocol execution by an agent, appended by the `experimenter` in its execution
PR. A protocol id appears once; a rerun (`_r2`) gets its own line with the reason. Never edit
or delete a line.

| Date (UTC) | Protocol | Main commit | Evidence | report.json sha256 (12) | Reading | Report |
|---|---|---|---|---|---|---|
| 2026-11-25 | alert-cooldown-v1 | 746de33 | artifacts/alert_cooldown_20261125_r1 | f3e45dde103a | C3_no_gain | docs/alert-cooldown-20261125.md |
| 2026-11-26 | near-miss-weighting-v1 | da5fae0 | artifacts/near_miss_weighting_20261126_r1 | 03ffa9b2bc52 | N3_no_gain | docs/near-miss-weighting-20261126.md |
| 2026-11-27 | srs-evolution-v1 | 2083796 | artifacts/srs_evolution_20261127_r1 | 2dbe1583c607 | S3_no_gain | docs/srs-evolution-20261127.md |
| 2026-11-26 | life-phase-v1 | da5fae0 | artifacts/life_phase_20261126_r1 | c305b5aa3f77 | L3_no_gain | docs/life-phase-20261126.md |
| 2026-12-01 | orbital-disk-v1 | a7ac843 | artifacts/orbital_disk_20261201_r1 | e8955a32e616 | S3_no_gain | docs/orbital-disk-20261201.md |
| 2026-12-06 | alert-fp-activity-v1 | 8e0f952 | artifacts/alert_fp_activity_20261206_r1 | cd130ead794d | K3_timing_stands | docs/alert-fp-activity-20261206.md |
| 2026-12-07 | late-positive-weighting-v1 | a6e1c64 | artifacts/late_positive_weighting_20261207_r1 | 76fddf5ec34d | L3_no_gain | docs/late-positive-weighting-20261207.md |
| 2026-12-08 | goes-scale-harmonization-v1 | 6d3275c | artifacts/goes_scale_harmonization_20261208_r1 | none | failed in phase 0 before any label or fit: 4 XRA 1-8A rows from observatory SDO (2012-03-24, 2012-03-25, 2013-09-21, 2014-05-06) stop the strict parse and the frozen G8 to G15 cutover check; no reading, needs a new protocol version | none |
| 2026-12-10 | refit-vote-v1 | 798368d | artifacts/refit_vote_20261210_r1 | 81ea7e091284 | V3_no_gain | docs/refit-vote-20261210.md |
| 2026-12-11 | prior-fold-trend-stack-v1 | 31b3c18 | artifacts/prior_fold_trend_stack_20261211_r1 | 9cd152e4af64 | T3_no_gain | docs/prior-fold-trend-stack-20261211.md |
| 2026-12-11 | reference-forecasts-v1 | 2157316 | artifacts/reference_forecasts_20261211_r1 | 0d7e27e366fd | R4_mixed | docs/reference-forecasts-20261211.md |
| 2026-12-12 | harp-bagging-v1 | 77c825b | artifacts/harp_bagging_20261212_r1 | 7fe06413732d | B3_no_gain | docs/harp-bagging-20261212.md |
| 2026-12-13 | missed-run-audit-v1 | 140b45c | artifacts/missed_run_audit_20261213_r1 | 7e06f2b06ba4 | E2_onset | docs/missed-run-audit-20261213.md |
| 2026-12-14 | label-shift-prior-v1 | 8f8b88a | artifacts/label_shift_prior_20261214_r1 | none | failed in phase 1 before any file was written or any label read: pandas refused the merge of the stored microsecond forecast_time with the nanosecond update times; fixed in f2a5cc2, no reading, rerun as _r2 | none |
| 2026-12-14 | label-shift-prior-v1 | 8f8b88a + branch fix f2a5cc2 | artifacts/label_shift_prior_20261214_r2 | none | rerun of _r1 after the runner fix; phase 1 hashed, then failed in phase 2 in 2016 after reading the 2014 to 2016 evaluation labels and before any measure was written: the shared alarm episode evaluation crashed for an arm without alert windows; fixed in a2372ec (moved into the runner in 02380ce), no reading, rerun as _r3 | none |
| 2026-12-14 | label-shift-prior-v1 | 8f8b88a + branch fixes f2a5cc2, a2372ec (all 19 outputs reproduced byte-identical at 02380ce) | artifacts/label_shift_prior_20261214_r3 | 293b6c0ce462 | P3_no_gain | docs/label-shift-prior-20261214.md |
| 2026-12-16 | causal-onset-audit-v1 | b8411b7 | artifacts/causal_onset_audit_20261216_r1 | ea467c9138e0 | Q1_threshold_route | docs/causal-onset-audit-20261216.md |
| 2026-12-17 | quiet-state-threshold-v1 | 2db5e56 | artifacts/quiet_state_threshold_20261217_r1 | e955c7e0135c | S3_no_gain | docs/quiet-state-threshold-20261217.md |
