# Benimsenen hatta alarm katmanının kaçırdığı pozitif koşuların olay düzeyinde denetimi (2026-12-13)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Daha önce incelenmiş yıllar: uyarlanabilir
geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `E2_onset`, sonuç etiketi `result:goal-met`; kural, hiçbir sayım yapılmadan önce
[`config/missed-run-audit-v1.json`](../config/missed-run-audit-v1.json) içinde donduruldu. Protokol bir
`acceptance_rule` taşır (`decision.factors_met_in_both_cycle25_years >= 1`); Hale `interpret_result`,
`artifacts/missed_run_audit_20261213_r1` üzerinde gözlenen değer 1 ile `accept` döndürür. Sonuç bu karardır ve
dondurulmuş okuma da onunla uyuşur: başlangıç koşulu hem 2022 hem 2023'te sağlanır, sınıf koşulu yalnız 2023'te, disk
koşulu hiçbirinde; dolayısıyla `E1_near_threshold` geçerli değildir ve sağlanan ilk kural `E2_onset` olur.

- Başlangıç: sınıflanan kaçırılan koşular içinde `first_event` payı (koşu başlangıcından önceki 72 saatte aynı HARP'ın
  hiçbir SGAS M/X olayı yok) 2022'de (alarm yedek kural yılı) 0.7419, 2023'te 0.6912 olur; sınıflanan alarmlı koşularda
  bu pay 0.5128 ve 0.4615'tir. Farklar 0.2291 (HARP kümeli %95 aralık [0.0083, 0.4228]) ve 0.2296 ([0.0756, 0.3817]);
  sınıflanan kaçırılan koşu sayısı 31 ve 68, sınıflanan alarmlı koşu sayısı 39 ve 91'dir.
- Sınıf: sınıflanan kaçırılan koşular içinde `M1.0_M1.9` payı 2022'de 0.5312, 2023'te 0.6716; sınıflanan alarmlı
  koşularda 0.4211 ve 0.3846'dır. Koşul 2023'te sağlanır (fark 0.2870, aralık [0.1405, 0.4341]), 2022'de sağlanmaz
  (0.1102, [-0.0940, 0.3447]). `report.json`, `class` etkenini `factors_met_in_one_cycle25_year` altında listeler.
- Disk: sınıflanan kaçırılan koşular içinde `cmd_over_60` payı (2022'de 0.1600, 2023'te 0.1837), sınıflanan alarmlı
  koşulardaki payın (0.2812, 0.2533) altındadır. Koşu başlangıcındaki nedensel SRS konumunun gösterdiği kadarıyla
  kaçırılan koşular kenar (limb) yakınında yoğunlaşmaz.
- 2014'te üç koşulun üçü de, ölçeklenmiş GOES 8 ile 15 sınıf ölçeğinde sağlanır; 2015 hiçbirini sağlamaz, 2016 ve 2017
  değerlendirilemez. Protokol bu yılları raporlar ve hiçbir zaman okumaz.
- Öncü süre (betimsel): eşleşen olayı olan alarmlı koşularda ilk alarmdan ilk SGAS tepesine kadar geçen öncü sürenin
  medyanı 2022'de 22.64 saat (38 koşu, 3'ü 0'ın altında), 2023'te 15.43 saattir (91 koşu, 9'u 0'ın altında). Koşu
  başlangıcından ilk alarma kadar geçen gecikmenin medyanı iki yılda da 0.0000 saattir.

Sonuç: SGAS ve SRS'in gösterebildiği kadarıyla, kontrol alarm katmanının 25. çevrimde kaçırdığı pozitif koşular, bir
bölgenin en az 72 sakin saatten sonraki ilk olaylarında yoğunlaşır. `E2_onset` için dondurulmuş izleme adımı, başlangıca
odaklı bir protokoldür (örneğin ayrı bir ilk olay değerlendirmesi ya da sakin bölge girdileri); onu yazmak sonraki bir
karardır. Başlangıç etkeni geriye dönüktür (koşu başlangıcına kadarki SGAS olaylarını yayın gecikmesi olmadan ve sonradan
belirlenen `NOAA_ARS` eşlemesiyle kullanır); bu yüzden kaçırmaları betimler ve tahmin anında kullanılabilir bir girdi
değildir. Hiçbir model, etiket, eşik, çalışma noktası ya da pano ayarı değiştirilmez. Çalıştırma 0 model eğitimi ve 0
indirme yaptı. Ayrılmış 2024 ile 2025 testine erişilmedi.

## Neden denendi

Fikir kaydı #54. Proje alarm yanlış pozitiflerini denetledi ([`config/alert-fp-activity-v1.json`](../config/alert-fp-activity-v1.json),
[alarm yanlış pozitif etkinlik raporu](alert-fp-activity-20261206.tr.md), okuma `K3_timing_stands`), ama kontrol alarm
katmanının kaçırdığı pozitif koşuları hiç denetlemedi: [alarm soğuma süresi raporu](alert-cooldown-20261125.tr.md)
2014, 2015, 2016, 2017, 2022 ve 2023 için 66/88, 27/57, 3/8, 3/6, 32/72 ve 68/159 kaçırılan / pozitif koşu listeler.
[Kaçırılan bölgeler denetimi](missed-regions-audit-20261027.tr.md), eşleme ve birleştirme kuralları değerlendirmeden
önce sabitlenmiş olay düzeyinde bir değerlendirme önerdi. Park, Leka, Kusano ve diğerleri 2020 (arXiv:2001.02808) bir
etkin dönemin ilk patlamasını ayrı değerlendirir; Camporeale ve Berger 2025 (arXiv:2508.01114) sakin dönemlerden sonraki
ilk patlamanın zayıf tespit edildiğini bildirir; Williams, Prior, MacTaggart ve Bloomfield 2025 (arXiv:2512.14840) kenar
yakınında izdüşümle ilgili hatalar bildirir. Burada SGAS ve SRS yalnızca saklanan kontrolün değerlendirme pozitiflerini
betimler ve hiçbir zaman model girdisi değildir.

## Ne çalıştırıldı

Protokolün birleştirildiği haliyle tek çalıştırması, `main` commit `140b45c`
(`140b45c8212ce7ed621a2138cf5e332f1f56e894`) üzerinden: model eğitmeyen denetim, 0 model eğitimi, 0 yeni eşik,
0 indirme. Duvar saati süresi 9 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_missed_runs --config config/missed-run-audit-v1.json --output artifacts/missed_run_audit_20261213_r1
```

| öğe | sha256 |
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

Çalıştırmadan önce protokolün adlandırdığı tüm girdi özetleri Hale `get_experiment` ile karşılaştırıldı. Çalıştırıcı
kontrol raporunu, tablo raporunu, SGAS, SRS ve eşleme manifestlerini, kontrolün yıllık `predictions.parquet` ve
`thresholds.json` dosyalarını sha256 değerlerine, her SGAS dosyasını da manifestine göre denetledi; `models.joblib` hiç
açılmadı. Yalnızca 2024-01-01'den önce yayımlanmış SGAS kayıtları açıldı (ayrılmış dönem nedeniyle atlanan 0). SRS
yeniden sayımı protokole eşittir (4987 ürün, 17283 I. bölüm satırı). Yıllık pencere ve pozitif sayıları, pozitif koşular
ve alarmlı pozitif koşular protokole eşittir; saklanan alarm durumu, `ensemble` değerinin saklanan alarm eşiğine eşit ya
da üstünde olmasına eşittir; her tahmin aralığı 24 saattir ve saklanan alarm yedek kural yılları tam olarak 2022'dir.
1. aşama olayları ve pencere başına alarm durumunu, epizot başlangıcını ve SRS disk konumunu, özetleriyle birlikte
herhangi bir etiket okunmadan önce `selections.json` dosyasına yazdı; 2. aşama bu özetleri denetledi, saklanan hedefi
yeniden etiketlenmiş tabloya, pozitif koşuları da `positive_run_stats` sonucuna eşit buldu.

SGAS girdisi: 4979 ürün okundu, 1319 M/X satırı, 1 birleştirilen yinelenen satır, 1318 olay; 1318 olayın tümünde tepe
kaynağı `max`; 13 manifest kaydı sorunlu, 1 ürünün yayın zamanı yok, Begin saati olmayan 0 M/X satırı. Atama: 1172
`single`, 9 `multiple`, 41 `unmapped`, 96 `no_region`. SRS: 4 kayıt kullanılamıyor, 2 kaydın yayın zamanı yok.

## Yöntem

Pozitif koşu, bir HARP'ın ardışık saatlerdeki hedefi 1 olan değerlendirme pencerelerinin en uzun dizisidir; aralığı
[run_start, run_last + 24 h) olur. En az bir penceresinde saklanan `alert_alarm` açıksa koşu `alarmed`, değilse
`missed` olur. Bir SGAS M/X olayı (yayından önceki UT gününde Max saati, yoksa End, yoksa Begin) tepe tarihindeki
`NOAA_ARS` üzerinden atanır ve tepesi iki yandan 5 dakika genişletilmiş koşu aralığına düşüyorsa kendi HARP'ının
koşusuyla eşleşir. Eşleşen en büyük olay koşunun sınıfını verir (`M1.0_M1.9`, `M2.0_M4.9`, `M5.0_plus`, yoksa
`unmatched`). Başlangıç, HARP'a atanmış bir M/X olayının tepesi [run_start - 72 h, run_start - 5 min) içindeyse
`follow_up`, değilse `first_event` olur; `unknown` önce denetlenir. Disk dilimi, run_start - 30 min anında ya da öncesinde
yayımlanmış en son SRS'in run_start anına döndürülmüş merkezi meridyen uzaklığıdır (`cmd_0_30`, `cmd_30_60`,
`cmd_over_60`, yoksa `no_srs_location`).

Bir etkenin bir yıldaki koşulu: en az 10 sınıflanan kaçırılan ve 10 sınıflanan alarmlı koşu, kaçırılan koşulardaki odak
dilim payının alarmlı koşulardaki paydan yüksek olması ve farkın HARP kümeli bootstrap aralığının (1000 çekiliş, tohum
24, yüzde 2.5 ve 97.5 nicelikleri) alt sınırının 0'ın üstünde olması. Okuma kuralı, bu sırayla: `E1_near_threshold`
(sınıf koşulu hem 2022 hem 2023'te), `E2_onset` (başlangıç koşulu ikisinde de), `E3_limb` (disk koşulu ikisinde de),
hepsi `result:goal-met`; `E4_partial` (bir koşul 2022 ve 2023'ten tam birinde, `result:partial`); `E5_timing_stands`
(`result:no-gain`). Yalnızca GOES-16 gerçek akı sınıf ölçeğini paylaşan 2022 ve 2023 okunur.

## Geliştirme temeli: alarm katmanında kontrol

Protokolün dediği gibi [alarm soğuma süresi raporunun](alert-cooldown-20261125.tr.md) kontrol satırlarından kopyalandı,
yeniden hesaplanmadı: yıllık precision, verilen recall ve kaçırılan pozitif koşular. Bu denetim aday eklemez.

| yıl | yedek kural | alarm eşiği | TP | FP | recall | precision | kaçırılan / pozitif koşu |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | 0.4627 | 688 | 320 | 0.2824 | 0.6825 | 66/88 |
| 2015 | hayır | 0.2631 | 545 | 457 | 0.3730 | 0.5439 | 27/57 |
| 2016 | hayır | 0.2564 | 94 | 109 | 0.4393 | 0.4631 | 3/8 |
| 2017 | hayır | 0.4145 | 177 | 27 | 0.6679 | 0.8676 | 3/6 |
| 2022 | evet | 0.1570 | 1056 | 1178 | 0.4822 | 0.4727 | 32/72 |
| 2023 | hayır | 0.2689 | 1587 | 2136 | 0.3879 | 0.4263 | 68/159 |

## Pozitif koşular ve eşleme

| yıl | yedek kural | sınıf ölçeği | pozitif koşu | alarmlı | kaçırılan | eşleşen | kenar eşleşmesi | birden çok eşleşen olaylı koşu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `scaled_goes15` | 88 | 22 | 66 | 73 | 0 | 29 |
| 2015 | hayır | `scaled_goes15` | 57 | 30 | 27 | 54 | 0 | 24 |
| 2016 | hayır | `scaled_goes15` | 8 | 5 | 3 | 8 | 0 | 5 |
| 2017 | hayır | `scaled_goes15` | 6 | 3 | 3 | 6 | 0 | 3 |
| 2022 | evet | `true_goes16` | 72 | 40 | 32 | 70 | 0 | 27 |
| 2023 | hayır | `true_goes16` | 159 | 91 | 68 | 158 | 0 | 77 |

Nedene göre eşleşmeyen koşular (eşleşen SGAS olayı olmayan koşular; hiçbir zaman başka bir kaynak üzerinden yeniden
bağlanmaz):

| yıl | yedek kural | durum | `no_region` | `no_sgas` | `no_event` |
| --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `missed` | 8 | 0 | 4 |
| 2014 | hayır | `alarmed` | 3 | 0 | 0 |
| 2015 | hayır | `missed` | 0 | 0 | 2 |
| 2015 | hayır | `alarmed` | 0 | 0 | 1 |
| 2016 | hayır | `missed` | 0 | 0 | 0 |
| 2016 | hayır | `alarmed` | 0 | 0 | 0 |
| 2017 | hayır | `missed` | 0 | 0 | 0 |
| 2017 | hayır | `alarmed` | 0 | 0 | 0 |
| 2022 | evet | `missed` | 0 | 0 | 0 |
| 2022 | evet | `alarmed` | 0 | 0 | 2 |
| 2023 | hayır | `missed` | 0 | 0 | 1 |
| 2023 | hayır | `alarmed` | 0 | 0 | 0 |

## Koşullar ve farklar

| yıl | yedek kural | sınıf ölçeği | etken | odak dilim | sınıflanan kaçırılan | sınıflanan alarmlı | kaçırılan payı | alarmlı payı | fark | %95 aralık | kullanılan çekiliş | değerlendirilebilir | koşul sağlandı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `scaled_goes15` | `class` | `M1.0_M1.9` | 54 | 19 | 0.5926 | 0.1579 | 0.4347 | [0.1880, 0.6875] | 1000 | evet | evet |
| 2014 | hayır | `scaled_goes15` | `onset` | `first_event` | 58 | 19 | 0.7241 | 0.3684 | 0.3557 | [0.0192, 0.6204] | 1000 | evet | evet |
| 2014 | hayır | `scaled_goes15` | `disk` | `cmd_over_60` | 50 | 17 | 0.3000 | 0.0588 | 0.2412 | [0.0414, 0.4195] | 1000 | evet | evet |
| 2015 | hayır | `scaled_goes15` | `class` | `M1.0_M1.9` | 25 | 29 | 0.5200 | 0.2759 | 0.2441 | [-0.0695, 0.5191] | 1000 | evet | hayır |
| 2015 | hayır | `scaled_goes15` | `onset` | `first_event` | 26 | 30 | 0.6154 | 0.5000 | 0.1154 | [-0.2501, 0.3695] | 1000 | evet | hayır |
| 2015 | hayır | `scaled_goes15` | `disk` | `cmd_over_60` | 21 | 25 | 0.3333 | 0.1200 | 0.2133 | [-0.1200, 0.5052] | 1000 | evet | hayır |
| 2016 | hayır | `scaled_goes15` | `class` | `M1.0_M1.9` | 3 | 5 | 0.3333 | 0.8000 | -0.4667 | [-1.0000, 0.0000] | 942 | hayır | hayır |
| 2016 | hayır | `scaled_goes15` | `onset` | `first_event` | 3 | 5 | 0.6667 | 0.4000 | 0.2667 | [-0.4000, 0.6667] | 942 | hayır | hayır |
| 2016 | hayır | `scaled_goes15` | `disk` | `cmd_over_60` | 2 | 5 | 0.0000 | 0.2000 | -0.2000 | [-0.5000, 0.0000] | 920 | hayır | hayır |
| 2017 | hayır | `scaled_goes15` | `class` | `M1.0_M1.9` | 3 | 3 | 0.6667 | 0.0000 | 0.6667 | [0.5000, 1.0000] | 920 | hayır | hayır |
| 2017 | hayır | `scaled_goes15` | `onset` | `first_event` | 2 | 3 | 1.0000 | 0.6667 | 0.3333 | [0.0000, 0.5000] | 920 | hayır | hayır |
| 2017 | hayır | `scaled_goes15` | `disk` | `cmd_over_60` | 3 | 3 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 920 | hayır | hayır |
| 2022 | evet | `true_goes16` | `class` | `M1.0_M1.9` | 32 | 38 | 0.5312 | 0.4211 | 0.1102 | [-0.0940, 0.3447] | 1000 | evet | hayır |
| 2022 | evet | `true_goes16` | `onset` | `first_event` | 31 | 39 | 0.7419 | 0.5128 | 0.2291 | [0.0083, 0.4228] | 1000 | evet | evet |
| 2022 | evet | `true_goes16` | `disk` | `cmd_over_60` | 25 | 32 | 0.1600 | 0.2812 | -0.1212 | [-0.3268, 0.0790] | 1000 | evet | hayır |
| 2023 | hayır | `true_goes16` | `class` | `M1.0_M1.9` | 67 | 91 | 0.6716 | 0.3846 | 0.2870 | [0.1405, 0.4341] | 1000 | evet | evet |
| 2023 | hayır | `true_goes16` | `onset` | `first_event` | 68 | 91 | 0.6912 | 0.4615 | 0.2296 | [0.0756, 0.3817] | 1000 | evet | evet |
| 2023 | hayır | `true_goes16` | `disk` | `cmd_over_60` | 49 | 75 | 0.1837 | 0.2533 | -0.0697 | [-0.1953, 0.0667] | 1000 | evet | hayır |

| etken | 2014 | 2015 | 2016 | 2017 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| `class` | evet | hayır | hayır | hayır | hayır | evet |
| `onset` | evet | hayır | hayır | hayır | evet | evet |
| `disk` | evet | hayır | hayır | hayır | hayır | hayır |

`decision`: `factors_met_in_both_cycle25_years` 1 (`onset`), `factors_met_in_one_cycle25_year` `class`; `reading`
`E2_onset`; `outcome_label` `result:goal-met`.

## Etken, dilim ve duruma göre koşular

Dışlanan dilimler (`unmatched`, `unknown`, `no_srs_location`) için `sınıflananlar içindeki pay` n/a olur. Sınıf
dilimleri yalnızca bir yıl içinde karşılaştırılır; `class_scale` 2014 ile 2017 arasında `scaled_goes15`, 2022 ve 2023'te
`true_goes16` olur.

| yıl | yedek kural | etken | dilim | durum | koşu | pozitif pencere | alarmlı pozitif pencere | HARP | durum içindeki pay | sınıflananlar içindeki pay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `class` | `M1.0_M1.9` | `missed` | 32 | 576 | 0 | 19 | 0.4848 | 0.5926 |
| 2014 | hayır | `class` | `M2.0_M4.9` | `missed` | 10 | 227 | 0 | 7 | 0.1515 | 0.1852 |
| 2014 | hayır | `class` | `M5.0_plus` | `missed` | 12 | 356 | 0 | 11 | 0.1818 | 0.2222 |
| 2014 | hayır | `class` | `unmatched` | `missed` | 12 | 186 | 0 | 9 | 0.1818 | n/a |
| 2014 | hayır | `class` | `M1.0_M1.9` | `alarmed` | 3 | 94 | 10 | 2 | 0.1364 | 0.1579 |
| 2014 | hayır | `class` | `M2.0_M4.9` | `alarmed` | 8 | 345 | 249 | 5 | 0.3636 | 0.4211 |
| 2014 | hayır | `class` | `M5.0_plus` | `alarmed` | 8 | 589 | 408 | 7 | 0.3636 | 0.4211 |
| 2014 | hayır | `class` | `unmatched` | `alarmed` | 3 | 63 | 21 | 2 | 0.1364 | n/a |
| 2014 | hayır | `onset` | `first_event` | `missed` | 42 | 844 | 0 | 31 | 0.6364 | 0.7241 |
| 2014 | hayır | `onset` | `follow_up` | `missed` | 16 | 406 | 0 | 11 | 0.2424 | 0.2759 |
| 2014 | hayır | `onset` | `unknown` | `missed` | 8 | 95 | 0 | 5 | 0.1212 | n/a |
| 2014 | hayır | `onset` | `first_event` | `alarmed` | 7 | 345 | 193 | 6 | 0.3182 | 0.3684 |
| 2014 | hayır | `onset` | `follow_up` | `alarmed` | 12 | 683 | 474 | 6 | 0.5455 | 0.6316 |
| 2014 | hayır | `onset` | `unknown` | `alarmed` | 3 | 63 | 21 | 2 | 0.1364 | n/a |
| 2014 | hayır | `disk` | `cmd_0_30` | `missed` | 20 | 523 | 0 | 16 | 0.3030 | 0.4000 |
| 2014 | hayır | `disk` | `cmd_30_60` | `missed` | 15 | 231 | 0 | 11 | 0.2273 | 0.3000 |
| 2014 | hayır | `disk` | `cmd_over_60` | `missed` | 15 | 348 | 0 | 13 | 0.2273 | 0.3000 |
| 2014 | hayır | `disk` | `no_srs_location` | `missed` | 16 | 243 | 0 | 11 | 0.2424 | n/a |
| 2014 | hayır | `disk` | `cmd_0_30` | `alarmed` | 7 | 480 | 343 | 4 | 0.3182 | 0.4118 |
| 2014 | hayır | `disk` | `cmd_30_60` | `alarmed` | 9 | 390 | 237 | 8 | 0.4091 | 0.5294 |
| 2014 | hayır | `disk` | `cmd_over_60` | `alarmed` | 1 | 24 | 3 | 1 | 0.0455 | 0.0588 |
| 2014 | hayır | `disk` | `no_srs_location` | `alarmed` | 5 | 197 | 105 | 4 | 0.2273 | n/a |
| 2015 | hayır | `class` | `M1.0_M1.9` | `missed` | 13 | 214 | 0 | 10 | 0.4815 | 0.5200 |
| 2015 | hayır | `class` | `M2.0_M4.9` | `missed` | 8 | 190 | 0 | 8 | 0.2963 | 0.3200 |
| 2015 | hayır | `class` | `M5.0_plus` | `missed` | 4 | 76 | 0 | 3 | 0.1481 | 0.1600 |
| 2015 | hayır | `class` | `unmatched` | `missed` | 2 | 33 | 0 | 1 | 0.0741 | n/a |
| 2015 | hayır | `class` | `M1.0_M1.9` | `alarmed` | 8 | 203 | 101 | 7 | 0.2667 | 0.2759 |
| 2015 | hayır | `class` | `M2.0_M4.9` | `alarmed` | 14 | 452 | 211 | 10 | 0.4667 | 0.4828 |
| 2015 | hayır | `class` | `M5.0_plus` | `alarmed` | 7 | 269 | 216 | 4 | 0.2333 | 0.2414 |
| 2015 | hayır | `class` | `unmatched` | `alarmed` | 1 | 24 | 17 | 1 | 0.0333 | n/a |
| 2015 | hayır | `onset` | `first_event` | `missed` | 16 | 323 | 0 | 12 | 0.5926 | 0.6154 |
| 2015 | hayır | `onset` | `follow_up` | `missed` | 10 | 166 | 0 | 7 | 0.3704 | 0.3846 |
| 2015 | hayır | `onset` | `unknown` | `missed` | 1 | 24 | 0 | 1 | 0.0370 | n/a |
| 2015 | hayır | `onset` | `first_event` | `alarmed` | 15 | 623 | 295 | 15 | 0.5000 | 0.5000 |
| 2015 | hayır | `onset` | `follow_up` | `alarmed` | 15 | 325 | 250 | 5 | 0.5000 | 0.5000 |
| 2015 | hayır | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2015 | hayır | `disk` | `cmd_0_30` | `missed` | 8 | 180 | 0 | 7 | 0.2963 | 0.3810 |
| 2015 | hayır | `disk` | `cmd_30_60` | `missed` | 6 | 153 | 0 | 6 | 0.2222 | 0.2857 |
| 2015 | hayır | `disk` | `cmd_over_60` | `missed` | 7 | 89 | 0 | 5 | 0.2593 | 0.3333 |
| 2015 | hayır | `disk` | `no_srs_location` | `missed` | 6 | 91 | 0 | 5 | 0.2222 | n/a |
| 2015 | hayır | `disk` | `cmd_0_30` | `alarmed` | 9 | 325 | 251 | 5 | 0.3000 | 0.3600 |
| 2015 | hayır | `disk` | `cmd_30_60` | `alarmed` | 13 | 418 | 210 | 8 | 0.4333 | 0.5200 |
| 2015 | hayır | `disk` | `cmd_over_60` | `alarmed` | 3 | 83 | 24 | 3 | 0.1000 | 0.1200 |
| 2015 | hayır | `disk` | `no_srs_location` | `alarmed` | 5 | 122 | 60 | 5 | 0.1667 | n/a |
| 2016 | hayır | `class` | `M1.0_M1.9` | `missed` | 1 | 22 | 0 | 1 | 0.3333 | 0.3333 |
| 2016 | hayır | `class` | `M2.0_M4.9` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | hayır | `class` | `M5.0_plus` | `missed` | 2 | 51 | 0 | 2 | 0.6667 | 0.6667 |
| 2016 | hayır | `class` | `unmatched` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | hayır | `class` | `M1.0_M1.9` | `alarmed` | 4 | 106 | 84 | 2 | 0.8000 | 0.8000 |
| 2016 | hayır | `class` | `M2.0_M4.9` | `alarmed` | 1 | 35 | 10 | 1 | 0.2000 | 0.2000 |
| 2016 | hayır | `class` | `M5.0_plus` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | hayır | `class` | `unmatched` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | hayır | `onset` | `first_event` | `missed` | 2 | 46 | 0 | 2 | 0.6667 | 0.6667 |
| 2016 | hayır | `onset` | `follow_up` | `missed` | 1 | 27 | 0 | 1 | 0.3333 | 0.3333 |
| 2016 | hayır | `onset` | `unknown` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | hayır | `onset` | `first_event` | `alarmed` | 2 | 43 | 25 | 2 | 0.4000 | 0.4000 |
| 2016 | hayır | `onset` | `follow_up` | `alarmed` | 3 | 98 | 69 | 2 | 0.6000 | 0.6000 |
| 2016 | hayır | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2016 | hayır | `disk` | `cmd_0_30` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | hayır | `disk` | `cmd_30_60` | `missed` | 2 | 51 | 0 | 2 | 0.6667 | 1.0000 |
| 2016 | hayır | `disk` | `cmd_over_60` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | hayır | `disk` | `no_srs_location` | `missed` | 1 | 22 | 0 | 1 | 0.3333 | n/a |
| 2016 | hayır | `disk` | `cmd_0_30` | `alarmed` | 2 | 48 | 35 | 1 | 0.4000 | 0.4000 |
| 2016 | hayır | `disk` | `cmd_30_60` | `alarmed` | 2 | 58 | 49 | 2 | 0.4000 | 0.4000 |
| 2016 | hayır | `disk` | `cmd_over_60` | `alarmed` | 1 | 35 | 10 | 1 | 0.2000 | 0.2000 |
| 2016 | hayır | `disk` | `no_srs_location` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | hayır | `class` | `M1.0_M1.9` | `missed` | 2 | 27 | 0 | 2 | 0.6667 | 0.6667 |
| 2017 | hayır | `class` | `M2.0_M4.9` | `missed` | 1 | 19 | 0 | 1 | 0.3333 | 0.3333 |
| 2017 | hayır | `class` | `M5.0_plus` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `class` | `unmatched` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | hayır | `class` | `M1.0_M1.9` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `class` | `M2.0_M4.9` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `class` | `M5.0_plus` | `alarmed` | 3 | 219 | 177 | 2 | 1.0000 | 1.0000 |
| 2017 | hayır | `class` | `unmatched` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | hayır | `onset` | `first_event` | `missed` | 2 | 22 | 0 | 2 | 0.6667 | 1.0000 |
| 2017 | hayır | `onset` | `follow_up` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `onset` | `unknown` | `missed` | 1 | 24 | 0 | 1 | 0.3333 | n/a |
| 2017 | hayır | `onset` | `first_event` | `alarmed` | 2 | 79 | 55 | 2 | 0.6667 | 0.6667 |
| 2017 | hayır | `onset` | `follow_up` | `alarmed` | 1 | 140 | 122 | 1 | 0.3333 | 0.3333 |
| 2017 | hayır | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | hayır | `disk` | `cmd_0_30` | `missed` | 2 | 22 | 0 | 2 | 0.6667 | 0.6667 |
| 2017 | hayır | `disk` | `cmd_30_60` | `missed` | 1 | 24 | 0 | 1 | 0.3333 | 0.3333 |
| 2017 | hayır | `disk` | `cmd_over_60` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `disk` | `no_srs_location` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2017 | hayır | `disk` | `cmd_0_30` | `alarmed` | 2 | 154 | 134 | 1 | 0.6667 | 0.6667 |
| 2017 | hayır | `disk` | `cmd_30_60` | `alarmed` | 1 | 65 | 43 | 1 | 0.3333 | 0.3333 |
| 2017 | hayır | `disk` | `cmd_over_60` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `disk` | `no_srs_location` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2022 | evet | `class` | `M1.0_M1.9` | `missed` | 17 | 428 | 0 | 15 | 0.5312 | 0.5312 |
| 2022 | evet | `class` | `M2.0_M4.9` | `missed` | 11 | 246 | 0 | 11 | 0.3438 | 0.3438 |
| 2022 | evet | `class` | `M5.0_plus` | `missed` | 4 | 59 | 0 | 3 | 0.1250 | 0.1250 |
| 2022 | evet | `class` | `unmatched` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2022 | evet | `class` | `M1.0_M1.9` | `alarmed` | 16 | 366 | 255 | 13 | 0.4000 | 0.4211 |
| 2022 | evet | `class` | `M2.0_M4.9` | `alarmed` | 10 | 405 | 309 | 8 | 0.2500 | 0.2632 |
| 2022 | evet | `class` | `M5.0_plus` | `alarmed` | 12 | 645 | 471 | 10 | 0.3000 | 0.3158 |
| 2022 | evet | `class` | `unmatched` | `alarmed` | 2 | 41 | 21 | 2 | 0.0500 | n/a |
| 2022 | evet | `onset` | `first_event` | `missed` | 23 | 550 | 0 | 21 | 0.7188 | 0.7419 |
| 2022 | evet | `onset` | `follow_up` | `missed` | 8 | 166 | 0 | 7 | 0.2500 | 0.2581 |
| 2022 | evet | `onset` | `unknown` | `missed` | 1 | 17 | 0 | 1 | 0.0312 | n/a |
| 2022 | evet | `onset` | `first_event` | `alarmed` | 20 | 722 | 482 | 17 | 0.5000 | 0.5128 |
| 2022 | evet | `onset` | `follow_up` | `alarmed` | 19 | 711 | 554 | 11 | 0.4750 | 0.4872 |
| 2022 | evet | `onset` | `unknown` | `alarmed` | 1 | 24 | 20 | 1 | 0.0250 | n/a |
| 2022 | evet | `disk` | `cmd_0_30` | `missed` | 12 | 319 | 0 | 11 | 0.3750 | 0.4800 |
| 2022 | evet | `disk` | `cmd_30_60` | `missed` | 9 | 219 | 0 | 9 | 0.2812 | 0.3600 |
| 2022 | evet | `disk` | `cmd_over_60` | `missed` | 4 | 57 | 0 | 3 | 0.1250 | 0.1600 |
| 2022 | evet | `disk` | `no_srs_location` | `missed` | 7 | 138 | 0 | 7 | 0.2188 | n/a |
| 2022 | evet | `disk` | `cmd_0_30` | `alarmed` | 13 | 550 | 413 | 9 | 0.3250 | 0.4062 |
| 2022 | evet | `disk` | `cmd_30_60` | `alarmed` | 10 | 302 | 238 | 10 | 0.2500 | 0.3125 |
| 2022 | evet | `disk` | `cmd_over_60` | `alarmed` | 9 | 351 | 258 | 7 | 0.2250 | 0.2812 |
| 2022 | evet | `disk` | `no_srs_location` | `alarmed` | 8 | 254 | 147 | 8 | 0.2000 | n/a |
| 2023 | hayır | `class` | `M1.0_M1.9` | `missed` | 45 | 879 | 0 | 34 | 0.6618 | 0.6716 |
| 2023 | hayır | `class` | `M2.0_M4.9` | `missed` | 17 | 325 | 0 | 16 | 0.2500 | 0.2537 |
| 2023 | hayır | `class` | `M5.0_plus` | `missed` | 5 | 142 | 0 | 4 | 0.0735 | 0.0746 |
| 2023 | hayır | `class` | `unmatched` | `missed` | 1 | 24 | 0 | 1 | 0.0147 | n/a |
| 2023 | hayır | `class` | `M1.0_M1.9` | `alarmed` | 35 | 778 | 441 | 30 | 0.3846 | 0.3846 |
| 2023 | hayır | `class` | `M2.0_M4.9` | `alarmed` | 29 | 802 | 362 | 19 | 0.3187 | 0.3187 |
| 2023 | hayır | `class` | `M5.0_plus` | `alarmed` | 27 | 1141 | 784 | 20 | 0.2967 | 0.2967 |
| 2023 | hayır | `class` | `unmatched` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | hayır | `onset` | `first_event` | `missed` | 47 | 980 | 0 | 41 | 0.6912 | 0.6912 |
| 2023 | hayır | `onset` | `follow_up` | `missed` | 21 | 390 | 0 | 15 | 0.3088 | 0.3088 |
| 2023 | hayır | `onset` | `unknown` | `missed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | hayır | `onset` | `first_event` | `alarmed` | 42 | 1229 | 660 | 34 | 0.4615 | 0.4615 |
| 2023 | hayır | `onset` | `follow_up` | `alarmed` | 49 | 1492 | 927 | 30 | 0.5385 | 0.5385 |
| 2023 | hayır | `onset` | `unknown` | `alarmed` | 0 | 0 | 0 | 0 | 0.0000 | n/a |
| 2023 | hayır | `disk` | `cmd_0_30` | `missed` | 20 | 409 | 0 | 18 | 0.2941 | 0.4082 |
| 2023 | hayır | `disk` | `cmd_30_60` | `missed` | 20 | 415 | 0 | 15 | 0.2941 | 0.4082 |
| 2023 | hayır | `disk` | `cmd_over_60` | `missed` | 9 | 144 | 0 | 8 | 0.1324 | 0.1837 |
| 2023 | hayır | `disk` | `no_srs_location` | `missed` | 19 | 402 | 0 | 18 | 0.2794 | n/a |
| 2023 | hayır | `disk` | `cmd_0_30` | `alarmed` | 23 | 712 | 381 | 19 | 0.2527 | 0.3067 |
| 2023 | hayır | `disk` | `cmd_30_60` | `alarmed` | 33 | 1021 | 631 | 27 | 0.3626 | 0.4400 |
| 2023 | hayır | `disk` | `cmd_over_60` | `alarmed` | 19 | 449 | 224 | 16 | 0.2088 | 0.2533 |
| 2023 | hayır | `disk` | `no_srs_location` | `alarmed` | 16 | 539 | 351 | 15 | 0.1758 | n/a |

## Alarmlı koşuların öncü süreleri (betimsel)

`lead_hours`: eşleşen ilk tepe eksi ilk alarm zamanı. `lead_from_episode_hours`: eşleşen ilk tepe eksi ilk alarmlı
pencereyi içeren alarm epizodunun başlangıcı; epizot koşu başlangıcından önce başlayabilir. `delay_hours`: ilk alarm
zamanı eksi koşu başlangıcı. Öncü süreler eşleşen olayı olan alarmlı koşuları, gecikmeler tüm alarmlı koşuları kapsar.
Birim saattir; dilimler yarı açıktır. Öncü süreler hiçbir okuma kuralına girmez.

| yıl | yedek kural | ölçü | grup | koşu | en küçük | q10 | q25 | medyan | q75 | q90 | en büyük | below_0 | 0_to_6 | 6_to_12 | 12_to_24 | 24_and_above |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `lead_hours` | `all` | 19 | -19.3569 | -2.3569 | 0.9764 | 16.0931 | 23.4431 | 23.8864 | 28.3931 | 4 | 4 | 1 | 9 | 1 |
| 2014 | hayır | `lead_hours` | `M1.0_M1.9` | 3 | 2.8597 | 3.2831 | 3.9181 | 4.9764 | 14.1597 | 19.6697 | 23.3431 | 0 | 2 | 0 | 1 | 0 |
| 2014 | hayır | `lead_hours` | `M2.0_M4.9` | 8 | -0.8736 | 0.2464 | 1.1014 | 13.8264 | 23.5056 | 25.3131 | 28.3931 | 1 | 2 | 1 | 3 | 1 |
| 2014 | hayır | `lead_hours` | `M5.0_plus` | 8 | -19.3569 | -8.7169 | -2.4694 | 20.3931 | 23.6056 | 23.8131 | 23.8597 | 3 | 0 | 0 | 5 | 0 |
| 2014 | hayır | `lead_hours` | `first_event` | 7 | -4.1569 | -2.8069 | -1.3903 | 2.8597 | 14.6681 | 20.2097 | 23.8597 | 3 | 1 | 1 | 2 | 0 |
| 2014 | hayır | `lead_hours` | `follow_up` | 12 | -19.3569 | 0.7764 | 4.0389 | 23.1764 | 23.6056 | 23.9731 | 28.3931 | 1 | 3 | 0 | 7 | 1 |
| 2014 | hayır | `lead_from_episode_hours` | `all` | 19 | -19.3569 | -2.3569 | 0.9764 | 16.0931 | 27.4681 | 56.0731 | 97.0097 | 4 | 4 | 1 | 3 | 7 |
| 2014 | hayır | `lead_from_episode_hours` | `M1.0_M1.9` | 3 | 2.8597 | 3.2831 | 3.9181 | 4.9764 | 14.6597 | 20.4697 | 24.3431 | 0 | 2 | 0 | 0 | 1 |
| 2014 | hayır | `lead_from_episode_hours` | `M2.0_M4.9` | 8 | -0.8736 | 0.2464 | 1.1014 | 13.8264 | 34.6306 | 57.4381 | 66.9931 | 1 | 2 | 1 | 1 | 3 |
| 2014 | hayır | `lead_from_episode_hours` | `M5.0_plus` | 8 | -19.3569 | -8.7169 | -2.4694 | 20.7847 | 28.3722 | 52.8047 | 97.0097 | 3 | 0 | 0 | 2 | 3 |
| 2014 | hayır | `lead_from_episode_hours` | `first_event` | 7 | -4.1569 | -2.8069 | -1.3903 | 2.8597 | 14.6681 | 24.2097 | 33.8597 | 3 | 1 | 1 | 1 | 1 |
| 2014 | hayır | `lead_from_episode_hours` | `follow_up` | 12 | -19.3569 | 0.7764 | 4.0389 | 24.0681 | 34.6306 | 65.6281 | 97.0097 | 1 | 3 | 0 | 2 | 6 |
| 2014 | hayır | `delay_hours` | `all` | 22 | 0.0000 | 0.0000 | 0.0000 | 1.5000 | 20.7500 | 24.9000 | 28.0000 | 0 | 12 | 2 | 4 | 4 |
| 2014 | hayır | `delay_hours` | `M1.0_M1.9` | 3 | 0.0000 | 3.8000 | 9.5000 | 19.0000 | 20.0000 | 20.6000 | 21.0000 | 0 | 1 | 0 | 2 | 0 |
| 2014 | hayır | `delay_hours` | `M2.0_M4.9` | 8 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 10.7500 | 22.6000 | 24.0000 | 0 | 5 | 1 | 1 | 1 |
| 2014 | hayır | `delay_hours` | `M5.0_plus` | 8 | 0.0000 | 0.0000 | 0.0000 | 3.0000 | 25.5000 | 27.3000 | 28.0000 | 0 | 4 | 1 | 0 | 3 |
| 2014 | hayır | `delay_hours` | `first_event` | 7 | 0.0000 | 1.2000 | 4.0000 | 21.0000 | 24.5000 | 26.2000 | 28.0000 | 0 | 2 | 1 | 1 | 3 |
| 2014 | hayır | `delay_hours` | `follow_up` | 12 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 10.0000 | 21.7000 | 27.0000 | 0 | 8 | 1 | 2 | 1 |
| 2015 | hayır | `lead_hours` | `all` | 29 | -6.8069 | 0.8831 | 4.0767 | 12.0931 | 23.1600 | 23.6764 | 23.9764 | 3 | 9 | 2 | 15 | 0 |
| 2015 | hayır | `lead_hours` | `M1.0_M1.9` | 8 | 4.0597 | 4.0716 | 4.2767 | 11.2014 | 16.5098 | 23.2199 | 23.2431 | 0 | 3 | 1 | 4 | 0 |
| 2015 | hayır | `lead_hours` | `M2.0_M4.9` | 14 | -6.0900 | -3.0584 | 3.8265 | 11.3264 | 22.3431 | 23.5364 | 23.8767 | 2 | 4 | 1 | 7 | 0 |
| 2015 | hayır | `lead_hours` | `M5.0_plus` | 7 | -6.8069 | -0.0269 | 4.4931 | 15.1597 | 23.4183 | 23.7966 | 23.9764 | 1 | 2 | 0 | 4 | 0 |
| 2015 | hayır | `lead_hours` | `first_event` | 15 | -6.8069 | -5.8233 | 3.8599 | 4.3433 | 16.1347 | 23.1497 | 23.6767 | 3 | 5 | 1 | 6 | 0 |
| 2015 | hayır | `lead_hours` | `follow_up` | 14 | 2.4597 | 4.4931 | 5.8014 | 17.7515 | 23.2099 | 23.8166 | 23.9764 | 0 | 4 | 1 | 9 | 0 |
| 2015 | hayır | `lead_from_episode_hours` | `all` | 29 | -6.8069 | 0.8831 | 4.0767 | 12.0931 | 24.2431 | 28.3033 | 55.2097 | 3 | 9 | 2 | 6 | 9 |
| 2015 | hayır | `lead_from_episode_hours` | `M1.0_M1.9` | 8 | 4.0597 | 4.0716 | 4.2767 | 11.2014 | 16.7681 | 24.8331 | 26.2100 | 0 | 3 | 1 | 2 | 2 |
| 2015 | hayır | `lead_from_episode_hours` | `M2.0_M4.9` | 14 | -6.0900 | -3.0584 | 3.8265 | 11.3264 | 23.0931 | 43.7166 | 55.2097 | 2 | 4 | 1 | 3 | 4 |
| 2015 | hayır | `lead_from_episode_hours` | `M5.0_plus` | 7 | -6.8069 | -0.0269 | 4.4931 | 15.1597 | 25.5682 | 30.3667 | 36.6767 | 1 | 2 | 0 | 1 | 3 |
| 2015 | hayır | `lead_from_episode_hours` | `first_event` | 15 | -6.8069 | -5.8233 | 3.8599 | 4.3433 | 16.1347 | 24.1497 | 36.6767 | 3 | 5 | 1 | 3 | 3 |
| 2015 | hayır | `lead_from_episode_hours` | `follow_up` | 14 | 2.4597 | 4.4931 | 5.8014 | 17.7515 | 25.8641 | 44.1767 | 55.2097 | 0 | 4 | 1 | 3 | 6 |
| 2015 | hayır | `delay_hours` | `all` | 30 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 12.5000 | 19.1000 | 30.0000 | 0 | 19 | 3 | 7 | 1 |
| 2015 | hayır | `delay_hours` | `M1.0_M1.9` | 8 | 0.0000 | 0.0000 | 0.0000 | 5.0000 | 19.0000 | 19.0000 | 19.0000 | 0 | 4 | 1 | 3 | 0 |
| 2015 | hayır | `delay_hours` | `M2.0_M4.9` | 14 | 0.0000 | 0.0000 | 0.0000 | 3.5000 | 15.2500 | 20.0000 | 30.0000 | 0 | 8 | 1 | 4 | 1 |
| 2015 | hayır | `delay_hours` | `M5.0_plus` | 7 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 2.0000 | 6.8000 | 11.0000 | 0 | 6 | 1 | 0 | 0 |
| 2015 | hayır | `delay_hours` | `first_event` | 15 | 0.0000 | 0.0000 | 7.0000 | 13.0000 | 19.0000 | 20.0000 | 30.0000 | 0 | 4 | 3 | 7 | 1 |
| 2015 | hayır | `delay_hours` | `follow_up` | 15 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.8000 | 4.0000 | 0 | 15 | 0 | 0 | 0 |
| 2016 | hayır | `lead_hours` | `all` | 5 | 9.5433 | 11.4833 | 14.3933 | 22.9767 | 23.0100 | 23.0300 | 23.0433 | 0 | 0 | 1 | 4 | 0 |
| 2016 | hayır | `lead_hours` | `M1.0_M1.9` | 4 | 14.3933 | 16.9683 | 20.8308 | 22.9933 | 23.0183 | 23.0333 | 23.0433 | 0 | 0 | 0 | 4 | 0 |
| 2016 | hayır | `lead_hours` | `M2.0_M4.9` | 1 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 0 | 0 | 1 | 0 | 0 |
| 2016 | hayır | `lead_hours` | `M5.0_plus` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2016 | hayır | `lead_hours` | `first_event` | 2 | 14.3933 | 15.2517 | 16.5392 | 18.6850 | 20.8308 | 22.1183 | 22.9767 | 0 | 0 | 0 | 2 | 0 |
| 2016 | hayır | `lead_hours` | `follow_up` | 3 | 9.5433 | 12.2367 | 16.2767 | 23.0100 | 23.0267 | 23.0367 | 23.0433 | 0 | 0 | 1 | 2 | 0 |
| 2016 | hayır | `lead_from_episode_hours` | `all` | 5 | 9.5433 | 11.4833 | 14.3933 | 22.9767 | 35.0433 | 39.8233 | 43.0100 | 0 | 0 | 1 | 2 | 2 |
| 2016 | hayır | `lead_from_episode_hours` | `M1.0_M1.9` | 4 | 14.3933 | 16.9683 | 20.8308 | 29.0100 | 37.0350 | 40.6200 | 43.0100 | 0 | 0 | 0 | 2 | 2 |
| 2016 | hayır | `lead_from_episode_hours` | `M2.0_M4.9` | 1 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 9.5433 | 0 | 0 | 1 | 0 | 0 |
| 2016 | hayır | `lead_from_episode_hours` | `M5.0_plus` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2016 | hayır | `lead_from_episode_hours` | `first_event` | 2 | 14.3933 | 15.2517 | 16.5392 | 18.6850 | 20.8308 | 22.1183 | 22.9767 | 0 | 0 | 0 | 2 | 0 |
| 2016 | hayır | `lead_from_episode_hours` | `follow_up` | 3 | 9.5433 | 14.6433 | 22.2933 | 35.0433 | 39.0267 | 41.4167 | 43.0100 | 0 | 0 | 1 | 0 | 2 |
| 2016 | hayır | `delay_hours` | `all` | 5 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 9.0000 | 12.0000 | 14.0000 | 0 | 3 | 1 | 1 | 0 |
| 2016 | hayır | `delay_hours` | `M1.0_M1.9` | 4 | 0.0000 | 0.0000 | 0.0000 | 0.5000 | 3.0000 | 6.6000 | 9.0000 | 0 | 3 | 1 | 0 | 0 |
| 2016 | hayır | `delay_hours` | `M2.0_M4.9` | 1 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 14.0000 | 0 | 0 | 0 | 1 | 0 |
| 2016 | hayır | `delay_hours` | `M5.0_plus` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2016 | hayır | `delay_hours` | `first_event` | 2 | 1.0000 | 1.8000 | 3.0000 | 5.0000 | 7.0000 | 8.2000 | 9.0000 | 0 | 1 | 1 | 0 | 0 |
| 2016 | hayır | `delay_hours` | `follow_up` | 3 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 7.0000 | 11.2000 | 14.0000 | 0 | 2 | 0 | 1 | 0 |
| 2017 | hayır | `lead_hours` | `all` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | hayır | `lead_hours` | `M1.0_M1.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `lead_hours` | `M2.0_M4.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `lead_hours` | `M5.0_plus` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | hayır | `lead_hours` | `first_event` | 2 | 2.4103 | 3.0519 | 4.0144 | 5.6186 | 7.2228 | 8.1853 | 8.8269 | 0 | 1 | 1 | 0 | 0 |
| 2017 | hayır | `lead_hours` | `follow_up` | 1 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 0 | 1 | 0 | 0 | 0 |
| 2017 | hayır | `lead_from_episode_hours` | `all` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | hayır | `lead_from_episode_hours` | `M1.0_M1.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `lead_from_episode_hours` | `M2.0_M4.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `lead_from_episode_hours` | `M5.0_plus` | 3 | 2.3769 | 2.3836 | 2.3936 | 2.4103 | 5.6186 | 7.5436 | 8.8269 | 0 | 2 | 1 | 0 | 0 |
| 2017 | hayır | `lead_from_episode_hours` | `first_event` | 2 | 2.4103 | 3.0519 | 4.0144 | 5.6186 | 7.2228 | 8.1853 | 8.8269 | 0 | 1 | 1 | 0 | 0 |
| 2017 | hayır | `lead_from_episode_hours` | `follow_up` | 1 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 2.3769 | 0 | 1 | 0 | 0 | 0 |
| 2017 | hayır | `delay_hours` | `all` | 3 | 0.0000 | 0.4000 | 1.0000 | 2.0000 | 11.5000 | 17.2000 | 21.0000 | 0 | 2 | 0 | 1 | 0 |
| 2017 | hayır | `delay_hours` | `M1.0_M1.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `delay_hours` | `M2.0_M4.9` | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `delay_hours` | `M5.0_plus` | 3 | 0.0000 | 0.4000 | 1.0000 | 2.0000 | 11.5000 | 17.2000 | 21.0000 | 0 | 2 | 0 | 1 | 0 |
| 2017 | hayır | `delay_hours` | `first_event` | 2 | 2.0000 | 3.9000 | 6.7500 | 11.5000 | 16.2500 | 19.1000 | 21.0000 | 0 | 1 | 0 | 1 | 0 |
| 2017 | hayır | `delay_hours` | `follow_up` | 1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 | 1 | 0 | 0 | 0 |
| 2022 | evet | `lead_hours` | `all` | 38 | -11.7564 | 2.6819 | 12.9019 | 22.6353 | 23.5811 | 23.8253 | 23.9436 | 3 | 5 | 1 | 29 | 0 |
| 2022 | evet | `lead_hours` | `M1.0_M1.9` | 16 | 5.1103 | 10.1519 | 19.6603 | 23.0686 | 23.4811 | 23.7103 | 23.8603 | 0 | 1 | 1 | 14 | 0 |
| 2022 | evet | `lead_hours` | `M2.0_M4.9` | 10 | -11.7564 | 2.5686 | 14.7019 | 22.9186 | 23.8353 | 23.9136 | 23.9436 | 1 | 1 | 0 | 8 | 0 |
| 2022 | evet | `lead_hours` | `M5.0_plus` | 12 | -7.8231 | -0.2114 | 2.8061 | 18.4186 | 23.3394 | 23.5869 | 23.8103 | 2 | 3 | 0 | 7 | 0 |
| 2022 | evet | `lead_hours` | `first_event` | 20 | -11.7564 | -1.0881 | 4.6894 | 18.4936 | 23.0561 | 23.6636 | 23.9103 | 3 | 3 | 1 | 13 | 0 |
| 2022 | evet | `lead_hours` | `follow_up` | 17 | 4.1603 | 10.1669 | 22.2436 | 23.5269 | 23.7269 | 23.8736 | 23.9436 | 0 | 2 | 0 | 15 | 0 |
| 2022 | evet | `lead_from_episode_hours` | `all` | 38 | -11.7564 | 2.6819 | 13.4019 | 23.0769 | 37.0686 | 57.6536 | 98.6936 | 3 | 5 | 1 | 11 | 18 |
| 2022 | evet | `lead_from_episode_hours` | `M1.0_M1.9` | 16 | 5.1103 | 11.1519 | 19.6603 | 31.1603 | 41.5561 | 64.0186 | 98.6936 | 0 | 1 | 1 | 4 | 10 |
| 2022 | evet | `lead_from_episode_hours` | `M2.0_M4.9` | 10 | -11.7564 | 2.5686 | 14.7019 | 23.0769 | 29.3603 | 42.4986 | 56.9436 | 1 | 1 | 0 | 4 | 4 |
| 2022 | evet | `lead_from_episode_hours` | `M5.0_plus` | 12 | -7.8231 | -0.2114 | 2.8061 | 18.4186 | 28.8978 | 46.7303 | 67.5269 | 2 | 3 | 0 | 3 | 4 |
| 2022 | evet | `lead_from_episode_hours` | `first_event` | 20 | -11.7564 | -1.0881 | 4.6894 | 18.4936 | 25.0978 | 39.4486 | 98.6936 | 3 | 3 | 1 | 8 | 5 |
| 2022 | evet | `lead_from_episode_hours` | `follow_up` | 17 | 4.1603 | 11.3669 | 22.2436 | 29.8603 | 41.8103 | 61.1769 | 68.7269 | 0 | 2 | 0 | 3 | 12 |
| 2022 | evet | `delay_hours` | `all` | 40 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 4.7500 | 19.1000 | 35.0000 | 0 | 30 | 3 | 4 | 3 |
| 2022 | evet | `delay_hours` | `M1.0_M1.9` | 16 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 2.0000 | 5.5000 | 12.0000 | 0 | 14 | 1 | 1 | 0 |
| 2022 | evet | `delay_hours` | `M2.0_M4.9` | 10 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.5000 | 13.4000 | 35.0000 | 0 | 8 | 1 | 0 | 1 |
| 2022 | evet | `delay_hours` | `M5.0_plus` | 12 | 0.0000 | 0.0000 | 0.0000 | 4.5000 | 19.2500 | 25.4000 | 31.0000 | 0 | 6 | 1 | 3 | 2 |
| 2022 | evet | `delay_hours` | `first_event` | 20 | 0.0000 | 0.0000 | 0.0000 | 3.0000 | 12.5000 | 26.5000 | 35.0000 | 0 | 11 | 3 | 3 | 3 |
| 2022 | evet | `delay_hours` | `follow_up` | 19 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.4000 | 19.0000 | 0 | 18 | 0 | 1 | 0 |
| 2023 | hayır | `lead_hours` | `all` | 91 | -20.4897 | 0.0103 | 7.6019 | 15.4269 | 23.3769 | 23.8603 | 23.9769 | 9 | 11 | 18 | 53 | 0 |
| 2023 | hayır | `lead_hours` | `M1.0_M1.9` | 35 | -20.4897 | 3.5503 | 11.5353 | 21.4769 | 23.7519 | 23.8703 | 23.9769 | 2 | 3 | 5 | 25 | 0 |
| 2023 | hayır | `lead_hours` | `M2.0_M4.9` | 29 | -8.8397 | 1.8503 | 7.6769 | 12.8103 | 22.3436 | 23.8003 | 23.9769 | 2 | 4 | 7 | 16 | 0 |
| 2023 | hayır | `lead_hours` | `M5.0_plus` | 27 | -10.2731 | -2.0064 | 0.9186 | 11.6436 | 21.1853 | 23.4636 | 23.9103 | 5 | 4 | 6 | 12 | 0 |
| 2023 | hayır | `lead_hours` | `first_event` | 42 | -20.4897 | -0.7247 | 7.5644 | 16.3519 | 23.3853 | 23.8436 | 23.9769 | 5 | 4 | 7 | 26 | 0 |
| 2023 | hayır | `lead_hours` | `follow_up` | 49 | -8.8397 | 1.0836 | 8.6603 | 15.2436 | 23.2936 | 23.8636 | 23.9103 | 4 | 7 | 11 | 27 | 0 |
| 2023 | hayır | `lead_from_episode_hours` | `all` | 91 | -20.4897 | 0.0103 | 7.6019 | 15.4269 | 24.7269 | 45.3603 | 168.7936 | 9 | 11 | 18 | 28 | 25 |
| 2023 | hayır | `lead_from_episode_hours` | `M1.0_M1.9` | 35 | -20.4897 | 3.5503 | 11.5353 | 21.4769 | 28.9769 | 45.9503 | 168.7936 | 2 | 3 | 5 | 11 | 14 |
| 2023 | hayır | `lead_from_episode_hours` | `M2.0_M4.9` | 29 | -8.8397 | 1.8503 | 7.6769 | 12.8103 | 22.3436 | 43.4403 | 81.7769 | 2 | 4 | 7 | 9 | 7 |
| 2023 | hayır | `lead_from_episode_hours` | `M5.0_plus` | 27 | -10.2731 | -2.0064 | 0.9186 | 11.6436 | 21.1853 | 33.7836 | 110.9103 | 5 | 4 | 6 | 8 | 4 |
| 2023 | hayır | `lead_from_episode_hours` | `first_event` | 42 | -20.4897 | -0.7247 | 7.5644 | 16.3519 | 25.3061 | 42.9503 | 50.4603 | 5 | 4 | 7 | 14 | 12 |
| 2023 | hayır | `lead_from_episode_hours` | `follow_up` | 49 | -8.8397 | 1.0836 | 8.6603 | 15.2436 | 24.5603 | 60.2036 | 168.7936 | 4 | 7 | 11 | 14 | 13 |
| 2023 | hayır | `delay_hours` | `all` | 91 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 7.5000 | 13.0000 | 44.0000 | 0 | 63 | 14 | 10 | 4 |
| 2023 | hayır | `delay_hours` | `M1.0_M1.9` | 35 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 6.0000 | 14.6000 | 44.0000 | 0 | 25 | 6 | 3 | 1 |
| 2023 | hayır | `delay_hours` | `M2.0_M4.9` | 29 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 10.0000 | 13.6000 | 32.0000 | 0 | 18 | 5 | 4 | 2 |
| 2023 | hayır | `delay_hours` | `M5.0_plus` | 27 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 5.5000 | 12.0000 | 29.0000 | 0 | 20 | 3 | 3 | 1 |
| 2023 | hayır | `delay_hours` | `first_event` | 42 | 0.0000 | 0.0000 | 0.0000 | 2.5000 | 10.0000 | 16.9000 | 44.0000 | 0 | 25 | 10 | 5 | 2 |
| 2023 | hayır | `delay_hours` | `follow_up` | 49 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 3.0000 | 12.0000 | 32.0000 | 0 | 38 | 4 | 5 | 2 |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutuldu; [alarm soğuma süresi raporunun](alert-cooldown-20261125.tr.md) dondurulmuş etiket
tablosundan kopyalandı ve yeniden hesaplanmadı. Dondurulmuş etiketlerde koşu denetimi yapılmadı; etiketler farklı
olduğu için değerler yukarıdaki tablolarla karşılaştırılamaz.

| yıl | yedek kural | eşik | TP | FP | FN | recall | precision | kaçırılan / pozitif koşu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | 0.4743 | 644 | 248 | 1666 | 0.2788 | 0.7220 | 63/83 |
| 2015 | hayır | 0.2578 | 551 | 476 | 804 | 0.4066 | 0.5365 | 24/51 |
| 2016 | hayır | 0.2515 | 76 | 112 | 105 | 0.4199 | 0.4043 | 2/7 |
| 2017 | hayır | 0.3397 | 182 | 43 | 71 | 0.7194 | 0.8089 | 2/6 |
| 2022 | evet | 0.0931 | 221 | 1111 | 200 | 0.5249 | 0.1659 | 2/16 |
| 2023 | hayır | 0.3538 | 79 | 106 | 702 | 0.1012 | 0.4270 | 30/38 |

## Sınırlar

Betimsel denetim: yalnızca sonraki protokolün hangi yolu izleyeceğine karar verir; hiçbir modeli, etiketi, eşiği ya da
varsayılanı değiştirmez. Patlamalar değil pozitif koşular sayılır: bir koşu birkaç olay içerebilir (2023'te 77 koşu)
ve bir olay iki koşuya ya da iki HARP'a dokunabilir; sayımlar koşu ve penceredir, hiçbir zaman bağımsız olay değildir,
aralıklar HARP kümelidir. Bootstrap saklanan tahminleri ve eşikleri sabit tutar. Yeniden etiketlenmiş etiketler SWAN-SF
V2 GOES olaylarından ve `config/relabel-v1.json` içindeki SGAS ile `NOAA_ARS` kurtarmasından gelir; bu yüzden bir koşu,
SGAS'ın başka bir bölgeyle listelediği ya da hiç listelemediği bir olay yüzünden pozitif olabilir; bu koşular eşleşmemiş
kalır (altı yılda 21, yukarıdaki tabloya bakın). SGAS tepe zamanları tam dakikadır ve etiketin arkasındaki GOES
tepesinden farklı olabilir; kenar eşleşmesi oluşmadı. Sınıflar iki XRS ölçeğinde yayımlandığı haliyle okunur; M1.0
yakınında sınıf dilimleri ölçeğe duyarlıdır, bu yüzden yalnızca 2022 ve 2023 okunur. `first_event`, koşu başlangıcına
kadarki SGAS olaylarını yayın gecikmesi olmadan ve sonradan sabitlenen kesin bir eşleme olan `NOAA_ARS` ile kullanır:
geriye dönüktür ve tahmin anında elde edilemez; dolayısıyla başlangıç sonucu kaçırmaların nerede olduğunu söyler, bir
başlangıç girdisinin nedensel olacağını söylemez. SGAS yalnızca bildirdiği bir bölgeye ait olayları listeler; bu yüzden
koşudan önceki sakin saatler, HARP'ın bildirilmiş bir M/X olayı olmadığı anlamına gelir, hiç patlama olmadığı anlamına
gelmez. Disk konumu, patlama tepesindeki değil koşu başlangıcındaki nedensel SRS konumudur. On üç günün SGAS dosyası yok
ve bir ürünün yayın zamanı yok; bu günlere dokunan koşular eşleşmemiş ya da bilinmeyen olabilir. 2022 bir alarm yedek
kural yılıdır. 2016 ve 2017'de çok az pozitif koşu vardır ve değerlendirilemez. Daha önce incelenmiş yıllar: uyarlanabilir
geliştirme kanıtıdır, bağımsız bir test değildir. Bu denetim yeni bir protokol olmadan aynı yıllar üzerinde sonraki
hiçbir seçimi beslememelidir.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_missed_runs --config config/missed-run-audit-v1.json --output artifacts/<yeni dizin>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/missed-run-audit-v1.json", "artifact": "artifacts/<yeni dizin>"}'
```

Config sha256 `7a0e5eb0a0860051fa83764f8cc24f36cb5ae8384f0a683d06fc64dc10613536`; `selections.json` sha256
`f513c5e625aeafb3f0bb6df4b174250870244261b365fa4c15450da3655a5745`; `report.json` sha256
`7e06f2b06ba4bbd2ea0ab244de0fe208d95ec6e2590365e0b6d2d30d112fc77b`. Yeni bir çıktı dizini kullanın; çalıştırıcı var
olan bir dizinin üzerine yazmayı reddeder.
