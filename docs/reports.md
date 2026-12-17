# Raporlar / Reports

Her raporun Türkçe ve İngilizce sürümü aşağıdadır. İki sürüm aynı bulguları,
tabloları, sınırlamaları ve yeniden üretim adımlarını içerir. Deney tarihleri
tarihsel bağlamı korur; çeviri yeni bir değerlendirme sonucu değildir.

Every report has Turkish and English editions below, covering the same
findings, tables, limitations and reproduction steps. Experiment dates retain
their historical context; translation does not constitute a new evaluation.

| Rapor / Report | Türkçe | English |
| --- | --- | --- |
| İlk deney / First experiment | [Türkçe](first-experiment.tr.md) | [English](first-experiment.md) |
| Tam veri kalibrasyonu / Full-data calibration | [Türkçe](second-experiment.tr.md) | [English](second-experiment.md) |
| Zamansal özellikler / Temporal features | [Türkçe](third-experiment.tr.md) | [English](third-experiment.md) |
| Alarm ve olay incelemesi / Alarm and event audit | [Türkçe](event-audit.tr.md) | [English](event-audit.md) |
| Etiket kaynağı / Label provenance | [Türkçe](event-provenance.tr.md) | [English](event-provenance.md) |
| Birincil kaynak incelemesi / Primary-source review | [Türkçe](event-source-review.tr.md) | [English](event-source-review.md) |
| İlişkilendirme duyarlılığı / Association sensitivity | [Türkçe](label-sensitivity.tr.md) | [English](label-sensitivity.md) |
| Toplu metrikler / Consolidated metrics | [Türkçe](metrics-status-report.md) | [English](metrics-status-report.en.md) |
| Yakalama öncelikli deney / Recall-first experiment | [Türkçe](recall-first-results.md) | [English](recall-first-results.en.md) |
| Ölçüm uyumluluğu / Measurement compatibility | [Türkçe](measurement-compatibility-report.md) | [English](measurement-compatibility-report.en.md) |
| EPS ve kalite incelemesi / EPS and quality audit | [Türkçe](eps-quality-audit.tr.md) | [English](eps-quality-audit.md) |
| Olayların uzamsal incelemesi / Spatial event review | [Türkçe](spatial-event-review.tr.md) | [English](spatial-event-review.md) |
| Sonraki dönem protokolü / Later-period protocol | [Türkçe](fifth-experiment-protocol.tr.md) | [English](fifth-experiment-protocol.md) |
| V2 veri sözleşmesi denetimi / V2 data contract audit | [Türkçe](v2-data-contract-audit.tr.md) | [English](v2-data-contract-audit.md) |
| V2 geliştirme yerleşimi denetimi / V2 development layout audit | [Türkçe](v2-development-layout-audit.tr.md) | [English](v2-development-layout-audit.md) |
| V2 geliştirme kapsamı denetimi / V2 development coverage audit | [Türkçe](v2-development-coverage-audit.tr.md) | [English](v2-development-coverage-audit.md) |
| V2 etiket envanteri denetimi / V2 label inventory audit | [Türkçe](v2-label-inventory-audit.tr.md) | [English](v2-label-inventory-audit.md) |
| V2 ölçüm semantiği denetimi / V2 measurement semantics audit | [Türkçe](v2-measurement-semantics-audit.tr.md) | [English](v2-measurement-semantics-audit.md) |
| V2 precision geliştirme sonuçları / V2 precision development results | [Türkçe](v2-precision-development-results.tr.md) | [English](v2-precision-development-results.md) |
| Precision takip deneyi / Precision follow-up | [Türkçe](precision-followup-20261027.tr.md) | [English](precision-followup-20261027.md) |
| Precision özellik deneyleri / Precision feature experiments | [Türkçe](precision-features-20261027.tr.md) | [English](precision-features-20261027.md) |
| Extra Trees precision deneyi / Extra Trees precision experiment | [Türkçe](precision-extra-trees-20261027.tr.md) | [English](precision-extra-trees-20261027.md) |
| Kaçırılan pencerelerin bölge denetimi / Missed-window region audit | [Türkçe](missed-regions-audit-20261027.tr.md) | [English](missed-regions-audit-20261027.md) |

| Uzun geçmiş deneyi hazırlığı / Long-history experiment preparation | [Türkçe](long-history-preparation-20261028.tr.md) | [English](long-history-preparation-20261028.md) |

| Uzun geçmiş precision sonuçları / Long-history precision results | [Türkçe](precision-long-history-20261028.tr.md) | [English](precision-long-history-20261028.md) |

| Yıllık tahmin kararlılığı / Annual forecast stability | [Türkçe](walk-forward-20261028.tr.md) | [English](walk-forward-20261028.md) |

| Yanlış alarm denetimi ve model seçimi / False-alarm audit and model selection | [Türkçe](false-alarm-audit-20261029.tr.md) | [English](false-alarm-audit-20261029.md) |

| Çok dönemli zor negatif deneyi / Multi-period hard-negative experiment | [Türkçe](hard-negative-years-20261029.tr.md) | [English](hard-negative-years-20261029.md) |

| Ayrı kalibrasyon dönemleri / Separate calibration periods | [Türkçe](calibration-periods-20261030.tr.md) | [English](calibration-periods-20261030.md) |

| Kalibrasyon skorları ve bölge etkisi / Calibration scores and region influence | [Türkçe](calibration-score-audit-20261030.tr.md) | [English](calibration-score-audit-20261030.md) |

| Kalibrasyon süresi karşılaştırması / Calibration window comparison | [Türkçe](calibration-windows-20261030.tr.md) | [English](calibration-windows-20261030.md) |

| Zamansal eğitim ağırlıkları / Temporal training weights | [Türkçe](recency-training-20261031.tr.md) | [English](recency-training-20261031.md) |

| Hale arşiv karar yeniden oynatması / Hale archived-decision replay | [Türkçe](hale-replay-20261031.tr.md) | [English](hale-replay-20261031.md) |

## HTML çıktıları / HTML editions

```sh
python scripts/publish_reports.py
# Yeni sürüm / New revision:
python scripts/publish_reports.py --output artifacts/bilingual_reports_v2
```

Komut, her rapor için dil bağlantıları içeren iki bağımsız HTML sayfası ve
ortak `index.html` üretir. Özgün deney dosyalarını değiştirmez; mevcut çıktı
dizinine yazmayı reddeder. Sayısal tablolar veya çevirinin dayandığı kaynak
değişirse yayın durur ve iki sürümün gözden geçirilmesi gerekir.
Kaynak ve çıktı SHA-256 özetleri `manifest.json` içinde tutulur.

The command generates two standalone HTML document editions per report,
language links and a shared `index.html`. Original experiment artifacts stay
unchanged; an existing output directory is rejected. Publication stops when
numeric tables disagree or the translation's source has changed, requiring
review of both editions. `manifest.json` records source and output SHA-256 hashes.

Bu sayfalar rapor belgelerinin iki dilli sürümleridir. Önceki deneylerin
grafikli tek dilli HTML çıktıları tarihsel kanıt olarak yerinde korunur.
JSON/CSV sütunları, model kimlikleri ve komutlar teknik adlarını korur.
Sayısal tablolar kaynak belgenin sayı yazımını korur.

These pages are bilingual editions of the report documents. Earlier
single-language experiment HTML files with figures remain preserved as
historical evidence. JSON/CSV fields, model identifiers and commands retain
their technical names. Numeric tables retain the source document's number notation.

| Deneylerin toplu değerlendirmesi ve araştırma yönü / Experiment synthesis and research direction | [Türkçe](research-synthesis-20261031.tr.md) | [English](research-synthesis-20261031.md) |

| Zaman serisi hazırlığı ve TCN ön kontrolü / Sequence preparation and TCN preflight | [Türkçe](sequence-readiness-20261101.tr.md) | [English](sequence-readiness-20261101.md) |

| Yıllık TCN deneyinin başlatılması / Annual TCN experiment launch | [Türkçe](temporal-execution-20261101.tr.md) | [English](temporal-execution-20261101.md) |

| Yerel ortam kurtarma ve eğitime devam / Local runtime recovery and training resumption | [Türkçe](runtime-recovery-20261101.tr.md) | [English](runtime-recovery-20261101.md) |

| TCN ek yanlış alarm incelemesi / TCN additional false-alarm audit | [Türkçe](temporal-errors-20261102.tr.md) | [English](temporal-errors-20261102.md) |

| Yıllık TCN ara değerlendirmesi / Annual TCN interim evaluation | [Türkçe](temporal-evaluation-interim-20261102.tr.md) | [English](temporal-evaluation-interim-20261102.md) |

| Eğitim dosyalarının yerel erişimini kurtarma / Training storage recovery | [Türkçe](storage-recovery-20261103.tr.md) | [English](storage-recovery-20261103.md) |

| Doğrulanmış eğitim devamı / Verified training resumption | [Türkçe](training-resumption-20261104.tr.md) | [English](training-resumption-20261104.md) |

| Kalan zaman serisi eğitimleri / Remaining temporal fits | [Türkçe](temporal-queue-20261104.tr.md) | [English](temporal-queue-20261104.md) |

| Tamamlanan eğitimler ve referans kanıt kurtarma / Completed fits and reference evidence recovery | [Türkçe](evidence-recovery-20261105.tr.md) | [English](evidence-recovery-20261105.md) |

| Tamamlanmış yıllık TCN değerlendirmesi / Final annual TCN evaluation | [Türkçe](temporal-evaluation-final-20261106.tr.md) | [English](temporal-evaluation-final-20261106.md) |

| Yerel kanıt kurtarma ve koruma / Local evidence recovery and protection | [Türkçe](local-evidence-protection-20261106.tr.md) | [English](local-evidence-protection-20261106.md) |

| Sonraki araştırma yönü ve teslim durumu / Next research direction and delivery status | [Türkçe](research-next-20261106.tr.md) | [English](research-next-20261106.md) |

| Patlama geçmişi kaynak zamanları / Flare-history source timing probe | [Türkçe](history-publication-probe-20261107.tr.md) | [English](history-publication-probe-20261107.md) |

| Tüm yıllarda bölgesel yanlış alarm incelemesi / Final annual false-alarm localization | [Türkçe](final-alarm-regions-20261107.tr.md) | [English](final-alarm-regions-20261107.md) |

| Alarm dönemi analizi / Alarm episode analysis | [Türkçe](alarm-episodes-20261107.tr.md) | [English](alarm-episodes-20261107.md) |

| Alarm kalıcılığı protokolü / Alarm persistence protocol | [Türkçe](alarm-persistence-protocol-20261107.tr.md) | [English](alarm-persistence-protocol-20261107.md) |

| Alarm kalıcılığı sonuçları / Alarm persistence results | [Türkçe](alarm-persistence-results-20261107.tr.md) | [English](alarm-persistence-results-20261107.md) |

| Eşik ve kalıcılık protokolü / Threshold versus persistence protocol | [Türkçe](threshold-tradeoff-protocol-20261107.tr.md) | [English](threshold-tradeoff-protocol-20261107.md) |

| Eşik ve kalıcılık sonuçları / Threshold versus persistence results | [Türkçe](threshold-tradeoff-results-20261107.tr.md) | [English](threshold-tradeoff-results-20261107.md) |

| Eşik seçimi protokolü / Threshold selection protocol | [Türkçe](threshold-selection-protocol-20261107.tr.md) | [English](threshold-selection-protocol-20261107.md) |

| Eşik seçimi sonuçları / Threshold selection results | [Türkçe](threshold-selection-results-20261108.tr.md) | [English](threshold-selection-results-20261108.md) |

| Eşik seçimi v2 protokolü / Threshold selection v2 protocol | [Türkçe](threshold-selection-v2-protocol-20261108.tr.md) | [English](threshold-selection-v2-protocol-20261108.md) |

| Kanıt kurtarma / Evidence recovery | [Türkçe](evidence-recovery-20261108.tr.md) | [English](evidence-recovery-20261108.md) |

| Eşik seçimi v2 sonuçları / Threshold selection v2 results | [Türkçe](threshold-selection-v2-results-20261108.tr.md) | [English](threshold-selection-v2-results-20261108.md) |

| Kesinlik bağlamı protokolü / Precision context protocol | [Türkçe](precision-context-protocol-20261108.tr.md) | [English](precision-context-protocol-20261108.md) |

| Kesinlik bağlamı sonuçları / Precision context results | [Türkçe](precision-context-results-20261109.tr.md) | [English](precision-context-results-20261109.md) |

| Bölgesel bağlam kaynakları / Regional context sources | [Türkçe](region-context-sources-20261109.tr.md) | [English](region-context-sources-20261109.md) |

| Bölgesel bağlam protokolü / Regional context protocol | [Türkçe](region-context-protocol-20261109.tr.md) | [English](region-context-protocol-20261109.md) |

| Bölgesel bağlam sonuçları / Regional context results | [Türkçe](region-context-results-20261109.tr.md) | [English](region-context-results-20261109.md) |

| Çalışma noktası incelemesi / Operating point review | [Türkçe](operating-point-review-20261109.tr.md) | [English](operating-point-review-20261109.md) |

| Çalışma noktası kararı / Operating point decision | [Türkçe](operating-point-decision-20261109.tr.md) | [English](operating-point-decision-20261109.md) |

| Tam metrikler / Full metrics | [Türkçe](full-metrics-20261109.tr.md) | [English](full-metrics-20261109.md) |

| SGAS patlama geçmişi / SGAS flare history | [Türkçe](activity-history-20261109.tr.md) | [English](activity-history-20261109.md) |

| SHARP Br haritası CNN özellikleri / SHARP Br map CNN features | [Türkçe](image-features-20261110.tr.md) | [English](image-features-20261110.md) |

| İki kademeli çalışma noktası / Two-tier operating point | [Türkçe](two-tier-20261110.tr.md) | [English](two-tier-20261110.md) |

| 25. döngü sıralama teşhisi / Cycle-25 ranking diagnostic | [Türkçe](cycle25-diagnostic-20261110.tr.md) | [English](cycle25-diagnostic-20261110.md) |

| Etiket kapsamı denetimi / Label coverage audit | [Türkçe](label-coverage-20261110.tr.md) | [English](label-coverage-20261110.md) |

| Bağımsız M/X ilişkilendirmesiyle yeniden etiketleme / Relabelling with an independent M/X association | [Türkçe](relabel-20261111.tr.md) | [English](relabel-20261111.md) |

| Yeniden etiketlenmiş tabloda iki kademeli çalışma noktası / Two-tier operating point on the relabelled table | [Türkçe](two-tier-relabelled-20261111.tr.md) | [English](two-tier-relabelled-20261111.md) |

| Çalışma noktası v3 benimsemesi ve hattın yeniden kurulması / Operating point v3 adoption and pipeline rebuild | [Türkçe](operating-point-v3-adoption-20261112.tr.md) | [English](operating-point-v3-adoption-20261112.md) |

| Benimsenen hatta 25. döngü sıralama teşhisi / Cycle-25 ranking diagnostic on the adopted pipeline | [Türkçe](cycle25-diagnostic-relabelled-20261112.tr.md) | [English](cycle25-diagnostic-relabelled-20261112.md) |

| Benimsenen hatta SGAS patlama geçmişi / SGAS flare history on the adopted pipeline | [Türkçe](activity-history-relabelled-20261112.tr.md) | [English](activity-history-relabelled-20261112.md) |

| Zamanlama kaynağı taraması ve gecikmesiz geçmiş tavanı / Timing-source scan and zero-latency history ceiling | [Türkçe](history-latency-ceiling-20261112.tr.md) | [English](history-latency-ceiling-20261112.md) |

| Benimsenen hatta 72 saatlik tahmin ufku / 72-hour forecast horizon on the adopted pipeline | [Türkçe](horizon-72h-20261116.tr.md) | [English](horizon-72h-20261116.md) |

| Benimsenen hatta alarm soğuma süresi ve alarm yanlış pozitiflerinin yönü / Alert cooldown and direction of alert false positives on the adopted pipeline | [Türkçe](alert-cooldown-20261125.tr.md) | [English](alert-cooldown-20261125.md) |

| Benimsenen hatta alarm katmanında ramak kala eğitim ağırlıkları / Near-miss training weights at the alert tier on the adopted pipeline | [Türkçe](near-miss-weighting-20261126.tr.md) | [English](near-miss-weighting-20261126.md) |

| Benimsenen hatta alarm katmanında yayımlanan SRS bölge tanımının 24 saatlik değişimi / 24-hour evolution of the issued SRS region description at the alert tier on the adopted pipeline | [Türkçe](srs-evolution-20261127.tr.md) | [English](srs-evolution-20261127.md) |

| Benimsenen hatta HARP yaşam evresi özellikleri / HARP life-phase features on the adopted pipeline | [Türkçe](life-phase-20261126.tr.md) | [English](life-phase-20261126.md) |

| Benimsenen hatta alarm katmanında yörünge evresi ve disk konumu sistematikleri / Orbital phase and disk position systematics at the alert tier on the adopted pipeline | [Türkçe](orbital-disk-20261201.tr.md) | [English](orbital-disk-20261201.md) |

| Benimsenen hatta alarm yanlış pozitiflerinin tahmin aralığındaki SGAS etkinliği / SGAS activity in the prediction interval of alert false positives on the adopted pipeline | [Türkçe](alert-fp-activity-20261206.tr.md) | [English](alert-fp-activity-20261206.md) |

| Benimsenen hatta alarm katmanında geç pozitif eğitim ağırlıkları / Late positive training weights at the alert tier on the adopted pipeline | [Türkçe](late-positive-weighting-20261207.tr.md) | [English](late-positive-weighting-20261207.md) |

| Benimsenen hatta alarm katmanında saklı yeniden eğitim kollarının çoğunluk oylaması / Majority vote of the stored refit arms at the alert tier on the adopted pipeline | [Türkçe](refit-vote-20261210.tr.md) | [English](refit-vote-20261210.md) |

| Benimsenen hatta alarm katmanında bileşen logitlerinin ve nedensel skor eğiliminin önceki kat lojistik yığını / Prior-fold logistic stack of the constituent logits and the causal score trend at the alert tier on the adopted pipeline | [Türkçe](prior-fold-trend-stack-20261211.tr.md) | [English](prior-fold-trend-stack-20261211.md) |

| Benimsenen hatta 24 saatlik alarm katmanına karşı model eğitmeyen SGAS kalıcılık ve McIntosh Poisson referans tahminleri / Zero-fit SGAS persistence and McIntosh Poisson reference forecasts against the 24-hour alert tier on the adopted pipeline | [Türkçe](reference-forecasts-20261211.tr.md) | [English](reference-forecasts-20261211.md) |

| Benimsenen hatta alarm katmanında değiştirilmemiş tariflerin HARP bootstrap torbalaması ile tek yeniden eğitim gürültü kolunun karşılaştırması / HARP bootstrap bagging of the unchanged recipes against a single-refit noise arm at the alert tier on the adopted pipeline | [Türkçe](harp-bagging-20261212.tr.md) | [English](harp-bagging-20261212.md) |

| Benimsenen hatta alarm katmanının kaçırdığı pozitif koşuların olay düzeyinde denetimi / Event-level audit of the positive runs the alert tier misses on the adopted pipeline | [Türkçe](missed-run-audit-20261213.tr.md) | [English](missed-run-audit-20261213.md) |

| Benimsenen hatta saklı alarm olasılıklarının etiketsiz haftalık önsel kayma düzeltmesi / Label-free weekly prior-shift correction of the stored alert probabilities on the adopted pipeline | [Türkçe](label-shift-prior-20261214.tr.md) | [English](label-shift-prior-20261214.md) |

| Benimsenen hatta alarm katmanının kaçırdığı pozitif koşuların nedensel SGAS başlangıç durumu ve saklı skor düzeyi / Causal SGAS onset state and stored score level of the positive runs the alert tier misses on the adopted pipeline | [Türkçe](causal-onset-audit-20261216.tr.md) | [English](causal-onset-audit-20261216.md) |

| Benimsenen hatta nedensel SGAS sakin durumundaki pencereler için ayrı önceki yıl alarm eşiği / Separate prior-year alert threshold for windows in a causal SGAS quiet state on the adopted pipeline | [Türkçe](quiet-state-threshold-20261217.tr.md) | [English](quiet-state-threshold-20261217.md) |
