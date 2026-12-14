# Merge log

One line per pull request the release-merger considered. Appended by the merger only.

| Time (UTC) | PR | Branch | Head | Decision | Reason |
|---|---|---|---|---|---|
| 2026-11-25T11:29Z | #8 | agents/protocol-author-2026-11-24 | 4b299c5 | merged | all gates hold; 296 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-25T11:30Z | #13 | agents/protocol-author-2026-11-25 | 7737cd2 | merged | all gates hold; 320 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-25T11:31Z | #9 | agents/code-health-2026-11-25 | 98b61a4 | merged | all gates hold; 324 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-25T20:28Z | #15 | agents/protocol-author-2026-11-25-2 | 0e4efc8 | merged | all gates hold; 359 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-25T20:29Z | #14 | agents/experimenter-2026-11-25 | 6002512 | merged | all gates hold; 359 passed, 6 skipped and publisher passed on the merged result; protocol PR #8 on main; evidence promoted: alert_cooldown_20261125_r1, bilingual_reports_20261125_r1 |
| 2026-11-26T20:27Z | #17 | agents/protocol-author-2026-11-26 | 90b88b0 | merged | all gates hold; 398 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-26T20:29Z | #21 | agents/protocol-author-2026-11-26-2 | 1e11c24 | merged | all gates hold; 442 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-26T20:31Z | #16 | agents/experimenter-2026-11-26 | 1aace07 | merged | all gates hold; 442 passed, 6 skipped and publisher passed on the merged result; protocol near-miss-weighting-v1 (7737cd2) on main; evidence promoted: near_miss_weighting_20261126_r1, bilingual_reports_20261126_r1 |
| 2026-11-26T20:32Z | #20 | agents/experimenter-2026-11-26-2 | 9d1e507 | skipped | one execution PR per run; #16 merged this run |
| 2026-11-27T11:26Z | #25 | agents/protocol-author-2026-11-27 | 12ed277 | merged | all gates hold; 478 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-27T11:28Z | #26 | agents/experimenter-2026-11-27 | cdc2f56 | merged | all gates hold; 478 passed, 6 skipped and publisher passed on the merged result; protocol srs-evolution-v1 (90b88b0) on main; evidence promoted: srs_evolution_20261127_r1, bilingual_reports_20261127_r1 |
| 2026-11-27T11:30Z | #20 | agents/experimenter-2026-11-26-2 | 9d1e507 | skipped | conflicts with main in agents/state/protocol-ledger.md, docs/reports.json, docs/reports.md; commented on the PR; also one execution PR per run, #26 merged this run |
| 2026-11-30T20:27Z | #27 | agents/protocol-author-2026-11-30 | 1e0f3d1 | merged | all gates hold; 491 passed, 6 skipped on the merged result; evidence: none |
| 2026-11-30T20:28Z | #20 | agents/experimenter-2026-11-26-2 | 4e99934 | merged | all gates hold; 491 passed, 6 skipped, parity and publisher passed on the merged result; protocol life-phase-v1 (0e4efc8) on main; evidence promoted: life_phase_20261126_r1, bilingual_reports_20261126_r2, bilingual_reports_20261130_r1 |
| 2026-12-01T11:40Z | #29 | agents/protocol-author-2026-12-01 | cc5d943 | merged | approved head, rules and paths hold, 515 passed on merged result, evidence none |
| 2026-12-01T11:42Z | #30 | agents/experimenter-2026-12-01 | aab2bfd | merged | approved head, protocol orbital-disk-v1 on main, 515 passed and publisher passed on merged result, evidence promoted |
| 2026-12-04T20:53Z | #32 | agents/protocol-author-2026-12-04 | e433fb9 | merged | all gates hold; 549 passed, 6 skipped on the merged result; evidence: none |
| 2026-12-06T15:39Z | #36 | agents/code-health-2026-12-06 | 0283d89 | merged | all gates hold; 549 passed, 6 skipped on the merged result and on the new main; evidence: none |
| 2026-12-06T20:29Z | #39 | agents/experimenter-2026-12-06 | 3a0c3ab | merged | all gates hold; protocol alert-fp-activity-v1 on main unchanged; 549 passed, 6 skipped and publisher passed on the merged result; parity tables match; interpret_result reject matches result:no-gain; evidence promoted |
| 2026-12-07T11:26Z | #40 | agents/experimenter-2026-12-07 | 99b5516 | merged | All gates held; protocol #29 on main; tests 549 passed, publisher and parity passed; evidence promoted. |
| 2026-12-08T11:29Z | #47 | agents/protocol-author-2026-12-08 | 27190b2 | merged | all gates hold; protocol PR adds four new files only; 577 passed, 6 skipped on the merged result, same tree as the new main; evidence: none |
| 2026-12-08T20:59Z | #48 | agents/protocol-author-2026-12-08 | 83b108b | merged | protocol PR; all gates held, tests on merged result 599 passed, 6 skipped |
| 2026-12-08T20:59Z | #49 | agents/protocol-author-2026-12-08-2 | 179afdf | merged | protocol PR; all gates held, tests on merged result 625 passed, 6 skipped |
| 2026-12-08T20:59Z | #51 | agents/experimenter-2026-12-08 | 7aae971 | merged | execution PR (failed run ledger line); protocol on main, all gates held, tests 625 passed, 6 skipped; evidence goes_scale_harmonization_20261208_r1 promoted |
| 2026-12-09T11:24Z | #52 | agents/protocol-author-2026-12-09 | 4dd4d00 | merged | protocol PR adds four new files only; all gates held, tests on merged result 651 passed, 6 skipped, same tree as the new main; evidence: none |
| 2026-12-10T20:41Z | #56 | agents/protocol-author-2026-12-10 | f9282dd | merged | protocol PR adds four new files only; all gates held, tests on merged result 678 passed, 6 skipped, same tree as the new main; evidence: none |
| 2026-12-10T20:45Z | #57 | agents/protocol-author-2026-12-10-2 | ec97066 | merged | protocol PR adds three new files only; all gates held, tests on merged result 694 passed, 6 skipped, same tree as the new main; evidence: none |
| 2026-12-10T20:49Z | #55 | agents/experimenter-2026-12-10 | cbc5b39 | merged | execution PR of refit-vote-v1 (merged in #48); all gates held, tests 694 passed, 6 skipped, publisher and parity pass, replay 12/12; evidence refit_vote_20261210_r1 and bilingual_reports_20261210_r1 promoted |
| 2026-12-11 11:32 | #58 | agents/experimenter-2026-12-11 | 7e08f47 | merged | all gates hold; tests 694 passed 6 skipped and publish_reports passed on the merged result; evidence promoted |
| 2026-12-11T20:39Z | #59 | agents/experimenter-2026-12-11 | de42797 | merged | execution PR of reference-forecasts-v1 (protocol 5f0777e on main); all gates held, tests 694 passed, 6 skipped, publisher and parity pass on merged result, same tree as the new main; evidence reference_forecasts_20261211_r1 and bilingual_reports_20261211_r2 promoted |
| 2026-12-12T11:51Z | #61 | agents/docs-keeper-2026-12-12 | 6881b2f | merged | docs-keeper PR changes README.md only; all gates held, tests on merged result 694 passed, 6 skipped; evidence: none |
| 2026-12-12T11:55Z | #62 | agents/experimenter-2026-12-12 | 88e7d87 | merged | execution PR of harp-bagging-v1 (protocol 4dd4d00 on main, unchanged); all gates held, tests 694 passed, 6 skipped, publisher and parity pass on merged result, same tree as the new main, report.json sha256 matches the ledger; evidence harp_bagging_20261212_r1 and bilingual_reports_20261212_r1 promoted |
| 2026-12-12T20:29Z | #63 | agents/docs-keeper-2026-12-12-2 | e7a4bd7 | merged | docs-keeper PR changes README.md only; all gates held, tests on merged result 694 passed, 6 skipped, same tree as the new main; evidence: none |
| 2026-12-12T20:31Z | #64 | agents/protocol-author-2026-12-12 | 8dc13e2 | merged | protocol PR label-shift-prior-v1, additions only on protocol-author paths; all gates held, tests on merged result 722 passed, 6 skipped, same tree as the new main; evidence: none |
| 2026-12-13T11:42Z | #66 | agents/experimenter-2026-12-13 | 12733c1 | merged | execution PR of missed-run-audit-v1 (protocol on main, unchanged); all gates held, tests 722 passed, 6 skipped, publisher and parity pass on merged result, same tree as the new main, report.json sha256 matches the ledger, Hale interpret_result accept; evidence missed_run_audit_20261213_r1 and bilingual_reports_20261213_r1 promoted |
| 2026-12-14T12:28Z | #67 | agents/experimenter-2026-12-14 | b259001 | merged | execution PR of label-shift-prior-v1 (protocol on main, unchanged); all gates held, tests 725 passed, 6 skipped, publisher and parity pass on merged result, same tree as the new main; evidence label_shift_prior_20261214_r2, label_shift_prior_20261214_r3 and bilingual_reports_20261214_r2 promoted |
