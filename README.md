# Helio24

A research prototype for estimating whether a solar active region will produce
an M- or X-class flare within the next 24 hours.

## Current status

All reports, in Turkish and English, are listed in the
[report index / rapor dizini](docs/reports.md).

### Development basis

Since 2026-11-12, development reports and protocols rest on the relabelled
development table and the adopted operating point
[`config/operating-point-v3.json`](config/operating-point-v3.json), with the
pipeline rebuilt under [`config/walk-forward-v2.json`](config/walk-forward-v2.json)
([adoption report](docs/operating-point-v3-adoption-20261112.md)). The operating
point has a watch tier (prior-year window recall 0.90) and an alert tier
(prior-year precision 0.50, recall floor 0.10, fallback flag). The basis changed
because only 29.6% (2022) and 28.9% (2023) of the mapped M/X flares fell inside a
positive window of the frozen labels ([label coverage audit](docs/label-coverage-20261110.md),
[relabelling report](docs/relabel-20261111.md)). The rebuilt pipeline reproduced
the relabelled walk-forward bit for bit in every evaluated year (2014, 2015, 2016,
2017, 2022, 2023).

The alert tier meets its 0.50 precision target in 2014, 2015 and 2017. 2022 is an
alert fallback year; there it delivers precision 0.4727 at recall 0.4822, and in
2023 precision 0.4263 at recall 0.3879. The adoption changed the development basis,
not the dashboard alert threshold in `app.py`. Evaluated years are adaptive
development evidence, not an independent test. The 2024 to 2025 period is reserved
as the final test and has not been read.

### Newest results

Each protocol was frozen before its result. Where it carries an `acceptance_rule`,
the outcome is Hale's `interpret_result`; the reading is the frozen rule.

- [SGAS activity of alert false positives](docs/alert-fp-activity-20261206.md):
  `K3_timing_stands`, `result:no-gain`. The share of alert false positives with a
  same-HARP C5.0 to C9.9 event in the prediction interval stays below the frozen
  0.25 bound in every year, so timing work stays the route and no class-tolerant
  protocol is justified.
- [Late positive weighting](docs/late-positive-weighting-20261207.md):
  `L3_no_gain`, `result:no-gain`. Weight 3 on late positive windows meets the
  per-year primary acceptance in 2016 only and in neither cycle-25 year.
- GOES scale harmonization (`goes-scale-harmonization-v1`): failed in phase 0,
  before any label or fit. 4 XRA 1-8A rows from observatory SDO stop the strict
  parse and the frozen G8 to G15 cutover check. There is no reading and no report;
  it needs a new protocol version ([protocol ledger](agents/state/protocol-ledger.md)).
- [Majority vote of the stored refit arms](docs/refit-vote-20261210.md):
  `V3_no_gain`, `result:no-gain`. Neither vote meets the goal; in the 2022
  fallback year both lower alert precision (0.4650 and 0.4661 against 0.4727)
  with paired intervals below 0.
- [Prior-fold trend stack](docs/prior-fold-trend-stack-20261211.md):
  `T3_no_gain`, `result:no-gain`. Only 2015, 2016, 2017 and 2023 are evaluable.
  In 2023 every stack lowers alert precision from 0.4263 to 0.3474, 0.3502 and
  0.3499.
- [Zero-fit reference forecasts](docs/reference-forecasts-20261211.md):
  `R4_mixed`; Hale returns `reject`, so the issue carries `result:no-gain`
  (the protocol's own table maps `R4_mixed` to `result:partial`). The stored alert
  tier beats SGAS persistence in four and McIntosh Poisson in five of six years,
  no reference beats it in any year, and in 2022 and 2023 every paired interval of
  reference minus control precision lies below 0. Its weak cycle-25 precision is
  therefore not a shared property of the period by the frozen drop rule.
- [HARP bootstrap bagging](docs/harp-bagging-20261212.md): `B3_no_gain`,
  `result:no-gain`; Hale returns `reject`. Neither the mean of 3 HARP-bootstrap
  refits of the unchanged recipes (`bag3`) nor a single refit (`refit_unchanged`)
  meets the per-year primary acceptance in any of the six years. In the 2022
  fallback year `bag3` lowers alert precision from 0.4727 to 0.4391 with a paired
  interval below 0.

Earlier results on the adopted basis are also negative:
[flare history at the alert tier](docs/activity-history-relabelled-20261112.md)
(`R3_no_gain`),
[zero-latency flare-history ceiling](docs/history-latency-ceiling-20261112.md)
(`L2_no_gain_at_zero_latency`),
[72-hour horizon](docs/horizon-72h-20261116.md) (`W3_no_gain`),
[alert cooldown](docs/alert-cooldown-20261125.md) (`C3_no_gain`),
[near-miss weighting](docs/near-miss-weighting-20261126.md) (`N3_no_gain`),
[HARP life phase](docs/life-phase-20261126.md) (`L3_no_gain`),
[SRS 24-hour evolution](docs/srs-evolution-20261127.md) (`S3_no_gain`) and
[orbital phase and disk position](docs/orbital-disk-20261201.md) (`S3_no_gain`).
No model, threshold, operating point or dashboard default has been adopted from
these results.

### Earlier work

The first real-data experiment and local Streamlit dashboard are implemented.
That experiment uses a deterministic 10% sample from partitions 1, 3 and 5.
A second experiment covers all five archives, with chronological probability
calibration, recall targets and whole-region uncertainty intervals.

See [the first experiment](docs/first-experiment.md) for measured results and
[the data contract](docs/data-contract.md) for label semantics and leakage controls.
See [the second experiment](docs/second-experiment.md) for the full-data audit.
The [third experiment protocol](docs/third-experiment-protocol.md) fixes the
temporal-feature comparison before its results are generated.
Its [measured results](docs/third-experiment.md) reject the fixed temporal
candidate under the preregistered development rule.
An [event and alarm audit](docs/event-audit.md) now measures persistent alarm
periods, covered catalog events and disagreements with benchmark labels.
The [provenance investigation](docs/event-provenance.md) traces one disagreement
to distinct association channels and checks annotation timestamp conventions.

## Setup

Requires Python 3.11 or newer and `curl`.
The current experiment was run with Python 3.14 on macOS.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On macOS, XGBoost also requires the OpenMP runtime: `brew install libomp`.

## Data

Source: [SWAN-SF on Harvard Dataverse](https://doi.org/10.7910/DVN/EBCFKM).

```sh
python scripts/download.py
```

The script downloads partitions 1, 3, and 5 (about 3.3 GB in total), verifies
archive checksums, and retains a deterministic 10% sample from each partition.
Sampling uses the HARP identifier and observation start, without using the label.
The full archives remain on disk. Interrupted downloads resume on the next run.

Use `--partitions 1 2 3 4 5 --fraction 1` to retain all records from all partitions.
This requires additional download time and disk space.
The first notebook still uses partitions 1, 3 and 5; downloading more partitions
does not automatically change its experimental design.

Datasets, local environments, generated outputs, and credentials are excluded
from Git. Downloaded data is not redistributed in this repository.

## Reports in Turkish and English

All research and evaluation report documents are available in both languages
through the [report index / rapor dizini](docs/reports.md).
Publish their paired HTML editions into a new directory for each revision, for
example `python scripts/publish_reports.py --output artifacts/bilingual_reports_<YYYYMMDD>_r<n>`,
and open its `index.html` to choose a report and language. Earlier outputs are not
overwritten.
The publisher verifies source hashes and numerical table parity and preserves
the original experiment artifacts. Future report revisions must update both editions.

## Recall-first development results

The [fourth experiment protocol](docs/fourth-experiment-protocol.md) fixes eight
XGBoost candidates and a recall target of 95%. The
[results report](docs/recall-first-results.en.md) compares every candidate, false
alarms, probability quality, and threshold transfer between periods. None of
the new candidates improved on the control. These are development results,
not an independent test or a dashboard model replacement.

```bash
python scripts/run_recall_experiment.py
python scripts/report_recall_experiment.py
```

Training requires verified original partition 1 to 4 feature tables and the frozen
experiment-2 report. It refuses to overwrite `artifacts/experiment4/`. The report
command can regenerate the standalone local HTML report without retraining.

## Run the experiment

```sh
python scripts/run_notebook.py
```

This executes [the notebook](notebooks/01_helio24_baseline.ipynb), inspects the
real files, builds observation-only features, fits three models, and reports
held-out metrics. Allow several minutes for the data inspection step.
The executed notebook, model, predictions, metrics, calibration bins, and error
analysis stay in the ignored `artifacts/` directory. Data-quality exclusions
are saved under `data/prepared/`.

The tracked notebook has no outputs, so raw measurement examples and local
execution details are not uploaded to GitHub. To work interactively, open it
with a notebook editor using the project's `.venv` interpreter.

## Open the dashboard

```sh
streamlit run app.py --server.address 127.0.0.1
```

Open http://localhost:8501. Select a HARP region and a historical date, inspect
the previous 12 hours, and reveal the next 24 hours' recorded outcome.
The performance tab compares the models and allows threshold exploration on
validation data without changing the fixed test evaluation.

Replay filters isolate misses, false alarms, hits, or correct quiet forecasts.
Only regions and times matching the selected outcome are offered. The evaluation
tab includes an error table and a CSV download without local paths or model inputs.
Outcome-based filtering is retrospective analysis; it does not change predictions.

The **Experiment progress** tab refreshes every 15 seconds. It shows saved fits,
current year/input order/seed/epoch, evaluated periods, the last saved record in UTC,
and the current fit's training-loss history. Process identity is checked against
local launch records; stopped, failed and unverifiable processes are distinguished.
An old failure does not override a verified resumed process. The tab also works
when replay-model artifacts are unavailable. It only reads records and never
starts or changes training. A live process with no checkpoint update for 15 minutes
is shown separately; this alone does not prove that the process is stuck.

**Türkçe:** **Experiment progress** sekmesi 15 saniyede bir yenilenir. Kaydedilmiş
eğitimleri, mevcut yıl/girdi sırası/tohum/epoch bilgisini, değerlendirilmiş dönemleri,
son kayıt zamanını (UTC) ve mevcut eğitimin kayıp geçmişini gösterir. Süreç kimliği
yerel başlatma kayıtlarıyla doğrulanır; durmuş, başarısız ve doğrulanamayan durumlar
ayrılır. Eski hata, doğrulanmış yeni sürecin durumunu değiştirmez. Geçmiş tahmin
modelinin çıktıları yokken de kullanılabilir. Yalnızca kayıtları okur; eğitim
başlatmaz veya değiştirmez. Canlı bir süreç 15 dakika checkpoint üretmezse ayrı
uyarı gösterilir; bu durum tek başına sürecin takıldığını kanıtlamaz.

## Commit style

Use short, descriptive English messages with a type, scope, and final period:
`fix(replay): preserve missing observation gaps.` Keep commits focused on one
verified change and exclude datasets, credentials, and generated artifacts.

## Verification

```sh
python -m pytest -q
```

Tests cover forecast boundaries, quality masking, exclusion of outcome features,
temporal and HARP separation, metric denominators, threshold selection, and
dashboard states. The real-data dashboard test is skipped if no local experiment
artifacts exist.

## Evaluation rules

- Training: partition 1; validation: partition 3; test: partition 5.
- No random train/test split; purge overlapping windows and shared HARP IDs.
- Fit imputation and scaling on training data only.
- Choose the model by validation average precision and its threshold by validation TSS.
- Report recall, precision, false alarms, Brier score, and calibration bins.
- Count forecast windows, not independent flare events.

The dashboard still shows experiment 1's raw model estimates. Experiment 2 adds
calibration and region-based uncertainty without automatically replacing that
model. The temporal-feature comparison and event audit are development analyses;
an untouched later-period evaluation remains future work. Reusing inspected test
records must not be presented as a fresh evaluation.

The first version uses historical data. Flare probability does not estimate
damage to a satellite or the impact on Earth.

## Experiment 2: full-data calibration

The [fixed protocol](docs/second-experiment-protocol.md) assigns partitions 1 and 2
to training, 3 to calibration, 4 to threshold selection, and 5 to a retrospective
audit. Partition 5 was already inspected; it is not an untouched final test.

```sh
python scripts/freeze_experiment.py
python scripts/download.py --partitions 1 2 3 4 5 --archives-only
python scripts/prepare_full.py --workers 2
python scripts/run_calibration.py
python scripts/report_calibration.py
```

Preparation streams compressed archives instead of extracting every raw file.
It writes bounded batches and verified per-partition feature caches; rerunning
preparation reuses complete caches when code, catalog and file hashes match.
The five compressed archives total about 5.7 GB. Feature tables and outputs need
additional space, but expanded raw archives are not required.

Results go to `artifacts/experiment2/`, including a standalone `report.html`,
PNG figures, metrics, probability-bin counts, frozen thresholds and HARP-cluster
intervals. Experiment 1 and the dashboard model remain unchanged. An existing
experiment 2 report is never silently replaced by the training command.

The comparison includes the frozen sample model, full-data raw XGBoost, its
sigmoid calibration and a constant reference. Calibration fits only on partition
3. Recall targets of 80%, 90% and 95% are selected on partition 4 before auditing
partition 5. A validation recall target is not guaranteed on a later period.
Strictly monotonic calibration preserves ordering; it cannot alone reduce false
alarms at an equivalent recall operating point.

Uncertainty uses 1,000 whole-HARP bootstrap resamples. These intervals account
for within-region window dependence but exclude model-fitting uncertainty and
do not capture every source of cross-region or solar-cycle dependence.

## Experiment 3: temporal discrimination

The fixed [temporal protocol](docs/third-experiment-protocol.md) compares the
existing 12-hour summaries with recent 1-, 3- and 6-hour slopes, changes and
change volatility. Generate its ignored feature caches without expanding the
archives:

```sh
python scripts/prepare_temporal.py --workers 2
python scripts/run_temporal_experiment.py
```

The command verifies every source archive and writes only bounded Parquet
batches under `data/temporal/`. It can safely reuse a complete cache whose data,
code and catalog hashes still match.
The experiment command first writes its development decision, then loads the
previously inspected fifth partition for a descriptive stability check. Results
stay under `artifacts/experiment3/`; an existing final report is not overwritten.

Render the standalone local report after a completed run:

```sh
python scripts/report_temporal.py
```

## Alarm periods and catalog event audit

After experiment 2, run the fixed [event audit protocol](docs/event-audit-protocol.md):

```sh
python scripts/prepare_event_mapping.py
python scripts/run_event_audit.py
python scripts/report_event_audit.py
```

Preparation scans the existing partition-4 archive for verified catalog/HARP
associations, including events omitted from strongest-window labels. The audit
uses frozen development predictions; no model fitting or threshold tuning occurs.
It preserves gaps in alarm periods, reports coverage-conditioned event recall,
and exports ambiguous, uncovered and conflicting associations separately.

Open `artifacts/event_audit/report.html` for the self-contained report or use the
dashboard's **Alarm & event audit** tab. Select a region, inspect probability and
magnetic measurements on a shared timeline, and explicitly reveal mapped peaks.
CSV downloads include region summaries, episodes and catalog coverage.

Durations use an explicit one-hour forecast-state convention. Region-hours sum
across regions. Event recall includes only uniquely mapped, forecast-covered
events; it is not a complete solar-event detection rate. Current data include ten
event/window label conflicts, detailed in the [results](docs/event-audit.md).

Investigate the association channels and timestamp conventions without changing
those results:

```sh
python scripts/investigate_event_provenance.py
```

Evidence stays under `artifacts/event_provenance/` and appears in the dashboard's
**Label provenance investigation** expander. The investigation preserves original
labels and explicitly distinguishes NOAA-based and location-based associations.

Compare timestamp and association conventions on those same frozen predictions:

```sh
python scripts/run_label_sensitivity.py
```

The [sensitivity protocol](docs/label-sensitivity-protocol.md) fixes six variants
before their comparison. The command verifies source hashes, reproduces the
original event audit, and writes a new `artifacts/label_sensitivity/` directory.
Existing outputs are never overwritten. Open its standalone `report.html` or
the **Label association sensitivity** expander in **Alarm & event audit** for
metrics and downloads. Results distinguish changing event eligibility from
performance on the same events and regions; benchmark labels remain unchanged.
See the [measured results and limitations](docs/label-sensitivity.md).

Review the three disputed events against separately retrieved NOAA and JSOC
records, preserving all existing labels and model outputs:

```sh
python scripts/fetch_source_review.py
python scripts/review_event_sources.py
```

The fetch command requires network access and saves small source snapshots under
ignored `data/source_review/`. The offline review writes verified evidence under
`artifacts/source_review/`. Both commands refuse to overwrite an existing run.
See the [source findings](docs/event-source-review.md) for the NOAA report conflict,
missing HARP associations, stronger support for HARP 4941, and transport/time-scale
limitations. This is a provenance review, not a new model evaluation or relabeling.

## Consolidated performance report

```sh
python scripts/report_metrics.py
```

Open `artifacts/metrics_summary/report.html` for the Turkish standalone report,
including all 50 saved operating points, derived accuracy/F1/balanced accuracy,
uncertainty intervals, calibration bins and event-association sensitivity.
Counts are checked before rendering; existing experiments are not modified.
The [tracked metrics summary](docs/metrics-status-report.en.md) explains the headline
results and their limits. The report does not turn previously inspected data
into a new final test.

The [next evaluation plan](docs/next-evaluation-plan.md) records the bounded V2
schema and old-period overlap checks. Matching feature names did not establish
numerical or quality-mask compatibility; a new-period evaluation is not ready yet.
