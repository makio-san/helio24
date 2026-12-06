# Benimsenen hatta alarm yanlış pozitiflerinin tahmin aralığındaki SGAS etkinliği (2026-12-06)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Temel 2026-11-12 tarihinde değişti, çünkü
dondurulmuş etiketler eşlenen 2022 ile 2023 M/X patlamalarının %30'undan azını kapsıyordu. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `K3_timing_stands`, sonuç etiketi `result:no-gain`; kural, hiçbir sayım yapılmadan önce
[`config/alert-fp-activity-v1.json`](../config/alert-fp-activity-v1.json) içinde donduruldu. Protokol bir
`acceptance_rule` taşır (`decision.cycle25_years_meeting_class_condition >= 2`); Hale `interpret_result`,
`artifacts/alert_fp_activity_20261206_r1` üzerinde gözlenen değer 0 ile `reject` döndürür. Sonuç bu karardır ve
dondurulmuş okuma da onunla uyuşur: sınıf koşulu hiçbir yılda sağlanmaz (`years_meeting_class_condition` boştur),
dolayısıyla ne `K1_class_route` (hem 2022 hem 2023) ne de `K2_partial` (2022 ve 2023'ten tam biri ya da altı yılın en az
üçü) geçerlidir. Okumanın `K2_partial` olup Hale'in `reject` döndürdüğü durum bu çalıştırmada ortaya çıkmaz.

- Sınıflanan alarm yanlış pozitif pencereleri içinde `class_near_miss` payı (24 saatlik tahmin aralığında aynı HARP'ın
  bir bölgesine ait C5.0 ile C9.9 arası bir SGAS olayı) 0.0608 (2014), 0.1291 (2015), 0.0000 (2016), 0.0000 (2017),
  0.0350 (2022, alarm yedek kural yılı) ve 0.1223 (2023) olur. Her yılda dondurulmuş 0.25 sınırının altındadır.
- Bu pay, patlama yapan HARP'ların sınıflanan doğru negatif pencereleri (`tn_flaring_harp`) içindeki paydan 2015 ve
  2023'te yüksektir; farkın HARP kümeli bootstrap aralığı 0'ın üstündedir (2015: 0.1130, [0.0085, 0.2395];
  2023: 0.0773, [0.0260, 0.1330]). 2022'de fark 0.0161, aralık [-0.0090, 0.0541] olur. Ramak kala sınıflar alarm yanlış
  pozitifleri içinde iki yılda fazla temsil edilir, ama onların en çok yaklaşık sekizde birini oluşturur.
- `none` (aralıkta üç türden hiçbir SGAS olayı yok), sınıflanan alarm yanlış pozitiflerinin en büyük kategorisidir:
  2014 (0.5034), 2015 (0.4508), 2016 (0.6168) ve 2022 (0.6402). 2023'te en büyük kategori `other_region_mx` (0.3833,
  aralıkta numaralı başka bir bölgenin M/X olayı), 2017'de `weak_activity` (0.5556, 2 HARP'tan 27 pencerenin 15'i)
  olur. `weak_activity` (aynı bölgenin C5.0 altı ya da sınıfsız olayları), 2014, 2015 ve 2023'te temel orana göre 0'ın
  üstünde aralıkla fazla temsil edilir.
- Altı yılda kontrolün 4227 alarm yanlış pozitif penceresi vardır (320, 457, 109, 27, 1178, 2136); bu sayılar
  [alarm soğuma süresi raporu](alert-cooldown-20261125.tr.md) içindeki kontrol sayılarına eşittir. Bunların 36'sı
  eşlenmemiştir (2014'te 24, 2016'da 2, 2022'de 8, 2023'te 2).
- Kategori değil, işaret: 2023'ün 133 ve 2022'nin 7 alarm yanlış pozitif penceresi, aralığında aynı bölgeye ait bir M/X
  olayı taşır; yeniden etiketlenmiş etiketler GOES tepe zamanlarını kullandığı için bunlar etiket zamanı uç durumlarıdır.
- Arka plan: alarm FP oranı her yılda düşük X ışını arka plan diliminden yüksek dilime doğru artar
  (2022: 0.0043, 0.0094, 0.0442; 2023: 0.0105, 0.0230, 0.0381); alarm precision onunla tutarlı biçimde artmaz
  (2022: 0.4250, 0.6039, 0.4362).

Sonuç: SGAS'ın gösterebildiği kadarıyla, patlamaya yakın alarm yanlış alarmları esas olarak aynı bölgenin M altı sınıf
etkinliği değildir ve zamanlama çalışması yol olarak kalır. Bu inceleme sınıfa toleranslı bir protokolü (örneğin bir C5
yardımcı hedefi) haklı çıkarmaz. Hiçbir model, etiket, eşik, çalışma noktası veya pano ayarı değiştirilmedi. Çalıştırma 0
model eğitimi ve 0 indirme yaptı. Ayrılmış 2024 ile 2025 testine erişilmedi.

## Neden denendi

Fikir kaydı #23. Önceki zamanlama çalışmaları alarm yanlış pozitiflerini yalnızca aynı HARP'ın en yakın pozitif
penceresine olan zamana göre ayırdı: [yeniden etiketlenmiş döngü 25 tanısı](cycle25-diagnostic-relabelled-20261112.tr.md),
2022 ve 2023 alarm yanlış pozitif pencerelerinin 0.7139 ve 0.7561 oranının aynı HARP'ın bir pozitif penceresine 72 saat
içinde olduğunu buldu; [alarm soğuma süresi raporu](alert-cooldown-20261125.tr.md) kontrolün 4227 alarm yanlış pozitif
penceresini yöne göre ayırdı. Hiçbiri yanlış pozitif penceresinin içindeki etkinliğin sınıfına bakmadı. Williams ve
diğerleri 2025 (arXiv:2512.14840), SHARP tabanlı bir modelin yanlış pozitiflerinin sık C sınıfı patlama yapan
bölgelerde kümelendiğini bildirir; Goodwin, Sadykov ve Martens 2024 (arXiv:2402.05288) yanlış pozitif oranını yumuşak X
ışını arka planıyla ilişkilendirir. Burada SGAS yalnızca değerlendirme hatalarını betimler, hiçbir zaman öznitelik
değildir.

## Ne çalıştırıldı

Protokolün birleştirildiği hâliyle tek bir çalıştırması, `main` commit `8e0f952` üzerinden: sıfır eğitimli inceleme,
0 model eğitimi, 0 yeni eşik, 0 indirme. Duvar saati süresi 7 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_alert_fp_activity --config config/alert-fp-activity-v1.json --output artifacts/alert_fp_activity_20261206_r1
```

| öğe | sha256 |
| --- | --- |
| `config/alert-fp-activity-v1.json` | `7b4b10ed1e4ada321197dea3e941d50176b2f504f451a7965210824b5cc32b5a` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (kontrol) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (etiketler) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `data/activity_summaries_20261109_r1/manifest.json` (SGAS) | `bc41aee04ac893da9278ed1b4fd3f97b90e90e28a956f93b0e1125a5dd1eb91d` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` (HARP ile NOAA eşlemesi) | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `config/walk-forward-v2.json` (hat protokolü) | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` (çalışma noktası) | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/alert-cooldown-v1.json` (yön sınıfları) | `ebae981393830c7b53ed1ff4cce68f8e9a4ebfcdb4b25c8e701fe76224053690` |
| `artifacts/alert_fp_activity_20261206_r1/selections.json` | `b0e56229b30315e4957323d8924b28e7aa00a974d0ac73f02815348c07035396` |
| `artifacts/alert_fp_activity_20261206_r1/categories.csv` | `2857cf477d4ec01dad6d6b75141d91457827b620c3fd5b6a7c2134b7adead66b` |
| `artifacts/alert_fp_activity_20261206_r1/differences.csv` | `f4f626bb9063056d9478dc41af1b94d607b77713bea7105cae032b8b1234b88a` |
| `artifacts/alert_fp_activity_20261206_r1/directions.csv` | `d7702f49681c04f0fda502200069e248b8b328eafe0df57f8e6661be09711de9` |
| `artifacts/alert_fp_activity_20261206_r1/background_terciles.csv` | `b2cc107fd91026ec53bb77249d4427b8c90f4f8e60d37edc977e294383428ee7` |
| `artifacts/alert_fp_activity_20261206_r1/report.json` | `cd130ead794d6e441c4a7b119e1910a920698c6f1d133a5561654a0c3415e947` |

Çalıştırmadan önce çalıştırıcı kontrol raporunu, SGAS ve eşleme manifestlerini, kontrolün yıl başına
`predictions.parquet` ve `thresholds.json` dosyalarını sha256 değerlerine karşı, her SGAS dosyasını da manifestine
karşı denetledi. İki manifest de 2023-12-31 veya öncesinde biter; yalnızca tarihi ve yayım zamanı 2024-01-01'den önce
olan SGAS kayıtları açıldı (ayrılmış dönem diye atlanan kayıt 0). `models.joblib` hiç açılmadı. Saklanan alarm durumu her
pencere için `ensemble` değerinin saklanan alarm eşiğine eşit ya da üstünde olmasına eşittir, yıl başına pencere ve
pozitif sayıları protokole eşittir ve saklanan alarm yedek kural yılları tam olarak 2022'dir. Birinci aşama her
pencerenin kategorisini, işaretlerini, arka planını ve dilimini `categories_<year>.parquet` dosyalarına, özetlerini de
`selections.json` dosyasına hiçbir etiket okunmadan önce yazdı; ikinci aşama bu özetleri denetledi, etiketleri okudu ve
saklanan hedefin her pencerede yeniden etiketlenmiş tabloya eşit olduğunu buldu.

SGAS girdisi: 4979 ürün okundu, 12286 olay satırı; manifestte 13 kayıt `ok` değil ve 1 ürünün yayım zamanı yok
(`report.json` içinde `sgas_problems`).

## Yöntem

Popülasyon: benimsenen hattın değerlendirme pencereleri, HARP ve saat başına bir tane, 2014, 2015, 2016, 2017, 2022 ve
2023 için. `alert_fp`: saklanan `alert_alarm` açık ve hedef 0. `tn_flaring_harp` (temel oran): saklanan `alert_alarm`
kapalı, hedef 0 ve HARP'ın aynı değerlendirme yılında en az bir pozitif penceresi var. 2022 bir alarm yedek kural
yılıdır: saklanan alarm eşiği `config/walk-forward-v2.json` içindeki yedek kuraldan gelir.

t tahmin zamanındaki bir pencerenin kategorisi, [t, t + 24 h) aralığı üzerinde, ilk eşleşme: `unmapped` (HARP'ın t
tarihinde ya da aralığın son anının UT tarihinde NOAA numarası yok, neden `no_region`; ya da aralığın değdiği bir UT
gününün SGAS ürünü yok, neden `no_sgas`); `class_near_miss` (HARP'ın bir bölgesine ait C5.0 ile C9.9 sınıfında bir SGAS
olayı); `other_region_mx` (numaralı başka bir bölgenin M1.0 veya üstü bir olayı); `weak_activity` (HARP'ın bir
bölgesine ait C5.0 altı ya da sınıfsız bir olay); `none`. Pencere başına işaretler, kategori için hiç kullanılmaz: aynı
bölge M/X olayları, NOAA numarası olmayan M/X olayları ve `edge_only` (niteleyen her olay aralık kenarına bir saatten
yakın).

Bir yılın sınıf koşulu: sınıflanan `alert_fp` pencereleri içinde `class_near_miss` payı en az 0.25'tir ve
`tn_flaring_harp` payına olan farkının HARP kümeli bootstrap alt sınırı (1000 çekiliş, tohum 24, yüzde 2.5 ve 97.5
nicelikleri) 0'ın üstündedir.

Okuma kuralı, bu sırayla uygulanır: sınıf koşulu hem 2022 hem 2023'te sağlanırsa `K1_class_route` (`result:goal-met`);
yoksa 2022 ve 2023'ten tam birinde ya da altı yılın en az üçünde sağlanırsa `K2_partial` (`result:partial`); yoksa
`K3_timing_stands` (`result:no-gain`). Hale'in `acceptance_rule` kuralı yalnızca `K1_class_route` durumunu kabul eder.

## Geliştirme temeli: alarm katmanında kontrol

Protokolün dediği gibi, [alarm soğuma süresi raporu](alert-cooldown-20261125.tr.md) içindeki kontrol satırlarından
kopyalandı, yeniden hesaplanmadı: yıl başına precision, sağlanan recall ve kaçırılan pozitif koşular. Bu inceleme hiçbir
aday eklemez.

| yıl | yedek kural | alarm eşiği | TP | FP | recall | precision | kaçırılan / pozitif koşu |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | 0.4627 | 688 | 320 | 0.2824 | 0.6825 | 66/88 |
| 2015 | hayır | 0.2631 | 545 | 457 | 0.3730 | 0.5439 | 27/57 |
| 2016 | hayır | 0.2564 | 94 | 109 | 0.4393 | 0.4631 | 3/8 |
| 2017 | hayır | 0.4145 | 177 | 27 | 0.6679 | 0.8676 | 3/6 |
| 2022 | evet | 0.1570 | 1056 | 1178 | 0.4822 | 0.4727 | 32/72 |
| 2023 | hayır | 0.2689 | 1587 | 2136 | 0.3879 | 0.4263 | 68/159 |

## Sınıf koşulu ve temel orana göre farklar

`sınıf koşulu` yalnızca `class_near_miss` satırlarında verilir. Pay sütunları sınıflanan pencerelerin paylarıdır.

| yıl | yedek kural | kategori | sınıflanan alert_fp | sınıflanan tn_flaring_harp | alert_fp payı | tn_flaring_harp payı | fark | %95 aralığı | kullanılan çekiliş | sınıf koşulu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `class_near_miss` | 296 | 7940 | 0.0608 | 0.0217 | 0.0391 | [-0.0201, 0.1140] | 1000 | hayır |
| 2014 | hayır | `other_region_mx` | 296 | 7940 | 0.1520 | 0.2314 | -0.0793 | [-0.2108, 0.1108] | 1000 |  |
| 2014 | hayır | `weak_activity` | 296 | 7940 | 0.2838 | 0.0698 | 0.2140 | [0.0349, 0.3630] | 1000 |  |
| 2014 | hayır | `none` | 296 | 7940 | 0.5034 | 0.6772 | -0.1738 | [-0.3104, -0.0105] | 1000 |  |
| 2015 | hayır | `class_near_miss` | 457 | 5477 | 0.1291 | 0.0161 | 0.1130 | [0.0085, 0.2395] | 1000 | hayır |
| 2015 | hayır | `other_region_mx` | 457 | 5477 | 0.0306 | 0.1050 | -0.0743 | [-0.1274, -0.0163] | 1000 |  |
| 2015 | hayır | `weak_activity` | 457 | 5477 | 0.3895 | 0.1211 | 0.2684 | [0.0349, 0.4880] | 1000 |  |
| 2015 | hayır | `none` | 457 | 5477 | 0.4508 | 0.7579 | -0.3071 | [-0.5838, 0.0021] | 1000 |  |
| 2016 | hayır | `class_near_miss` | 107 | 889 | 0.0000 | 0.0472 | -0.0472 | [-0.0932, 0.0000] | 998 | hayır |
| 2016 | hayır | `other_region_mx` | 107 | 889 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 998 |  |
| 2016 | hayır | `weak_activity` | 107 | 889 | 0.3832 | 0.3802 | 0.0030 | [-0.3527, 0.3266] | 998 |  |
| 2016 | hayır | `none` | 107 | 889 | 0.6168 | 0.5726 | 0.0443 | [-0.2812, 0.3868] | 998 |  |
| 2017 | hayır | `class_near_miss` | 27 | 459 | 0.0000 | 0.0523 | -0.0523 | [-0.1171, 0.0000] | 993 | hayır |
| 2017 | hayır | `other_region_mx` | 27 | 459 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] | 993 |  |
| 2017 | hayır | `weak_activity` | 27 | 459 | 0.5556 | 0.3115 | 0.2440 | [-0.4353, 0.9114] | 993 |  |
| 2017 | hayır | `none` | 27 | 459 | 0.4444 | 0.6362 | -0.1917 | [-0.9114, 0.5523] | 993 |  |
| 2022 | evet | `class_near_miss` | 1170 | 7121 | 0.0350 | 0.0190 | 0.0161 | [-0.0090, 0.0541] | 1000 | hayır |
| 2022 | evet | `other_region_mx` | 1170 | 7121 | 0.1701 | 0.1958 | -0.0257 | [-0.0908, 0.0452] | 1000 |  |
| 2022 | evet | `weak_activity` | 1170 | 7121 | 0.1547 | 0.1126 | 0.0421 | [-0.0364, 0.1538] | 1000 |  |
| 2022 | evet | `none` | 1170 | 7121 | 0.6402 | 0.6727 | -0.0325 | [-0.1562, 0.0590] | 1000 |  |
| 2023 | hayır | `class_near_miss` | 2134 | 13914 | 0.1223 | 0.0450 | 0.0773 | [0.0260, 0.1330] | 1000 | hayır |
| 2023 | hayır | `other_region_mx` | 2134 | 13914 | 0.3833 | 0.4375 | -0.0542 | [-0.1580, 0.0353] | 1000 |  |
| 2023 | hayır | `weak_activity` | 2134 | 13914 | 0.1687 | 0.0603 | 0.1084 | [0.0527, 0.1614] | 1000 |  |
| 2023 | hayır | `none` | 2134 | 13914 | 0.3257 | 0.4572 | -0.1316 | [-0.2260, -0.0332] | 1000 |  |

| yıl | sınıf koşulu sağlandı |
| --- | --- |
| 2014 | hayır |
| 2015 | hayır |
| 2016 | hayır |
| 2017 | hayır |
| 2022 | hayır |
| 2023 | hayır |

`decision`: `years_meeting_class_condition` boş, `n_years_meeting_class_condition` 0,
`cycle25_years_meeting_class_condition` 0; `reading` `K3_timing_stands`; `outcome_label` `result:no-gain`.

## Alarm yanlış pozitiflerinin kategorileri

| yıl | yedek kural | kategori | pencereler | HARP | popülasyon payı | sınıflanan payı | edge_only pencereleri | edge_only payı | aynı bölge M/X pencereleri | numarasız M/X pencereleri | eşlenmemiş no_region | eşlenmemiş no_sgas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `class_near_miss` | 18 | 3 | 0.0563 | 0.0608 | 1 | 0.0556 | 0 | 0 | 0 | 0 |
| 2014 | hayır | `other_region_mx` | 45 | 7 | 0.1406 | 0.1520 | 5 | 0.1111 | 2 | 0 | 0 | 0 |
| 2014 | hayır | `weak_activity` | 84 | 7 | 0.2625 | 0.2838 | 4 | 0.0476 | 1 | 0 | 0 | 0 |
| 2014 | hayır | `none` | 149 | 14 | 0.4656 | 0.5034 | 0 | yok | 1 | 0 | 0 | 0 |
| 2014 | hayır | `unmapped` | 24 | 2 | 0.0750 | yok | 0 | yok | 0 | 0 | 24 | 0 |
| 2015 | hayır | `class_near_miss` | 59 | 6 | 0.1291 | 0.1291 | 3 | 0.0508 | 0 | 0 | 0 | 0 |
| 2015 | hayır | `other_region_mx` | 14 | 3 | 0.0306 | 0.0306 | 1 | 0.0714 | 0 | 0 | 0 | 0 |
| 2015 | hayır | `weak_activity` | 178 | 9 | 0.3895 | 0.3895 | 8 | 0.0449 | 1 | 0 | 0 | 0 |
| 2015 | hayır | `none` | 206 | 15 | 0.4508 | 0.4508 | 0 | yok | 3 | 0 | 0 | 0 |
| 2015 | hayır | `unmapped` | 0 | 0 | 0.0000 | yok | 0 | yok | 0 | 0 | 0 | 0 |
| 2016 | hayır | `class_near_miss` | 0 | 0 | 0.0000 | 0.0000 | 0 | yok | 0 | 0 | 0 | 0 |
| 2016 | hayır | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | yok | 0 | 0 | 0 | 0 |
| 2016 | hayır | `weak_activity` | 41 | 5 | 0.3761 | 0.3832 | 4 | 0.0976 | 0 | 0 | 0 | 0 |
| 2016 | hayır | `none` | 66 | 6 | 0.6055 | 0.6168 | 0 | yok | 0 | 0 | 0 | 0 |
| 2016 | hayır | `unmapped` | 2 | 2 | 0.0183 | yok | 0 | yok | 0 | 0 | 2 | 0 |
| 2017 | hayır | `class_near_miss` | 0 | 0 | 0.0000 | 0.0000 | 0 | yok | 0 | 0 | 0 | 0 |
| 2017 | hayır | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | yok | 0 | 0 | 0 | 0 |
| 2017 | hayır | `weak_activity` | 15 | 2 | 0.5556 | 0.5556 | 0 | 0.0000 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `none` | 12 | 1 | 0.4444 | 0.4444 | 0 | yok | 0 | 0 | 0 | 0 |
| 2017 | hayır | `unmapped` | 0 | 0 | 0.0000 | yok | 0 | yok | 0 | 0 | 0 | 0 |
| 2022 | evet | `class_near_miss` | 41 | 7 | 0.0348 | 0.0350 | 2 | 0.0488 | 0 | 0 | 0 | 0 |
| 2022 | evet | `other_region_mx` | 199 | 18 | 0.1689 | 0.1701 | 15 | 0.0754 | 0 | 0 | 0 | 0 |
| 2022 | evet | `weak_activity` | 181 | 16 | 0.1537 | 0.1547 | 12 | 0.0663 | 1 | 1 | 0 | 0 |
| 2022 | evet | `none` | 749 | 26 | 0.6358 | 0.6402 | 0 | yok | 6 | 6 | 0 | 0 |
| 2022 | evet | `unmapped` | 8 | 1 | 0.0068 | yok | 0 | yok | 0 | 0 | 0 | 8 |
| 2023 | hayır | `class_near_miss` | 261 | 23 | 0.1222 | 0.1223 | 22 | 0.0843 | 37 | 2 | 0 | 0 |
| 2023 | hayır | `other_region_mx` | 818 | 47 | 0.3830 | 0.3833 | 35 | 0.0428 | 38 | 30 | 0 | 0 |
| 2023 | hayır | `weak_activity` | 360 | 24 | 0.1685 | 0.1687 | 20 | 0.0556 | 36 | 0 | 0 | 0 |
| 2023 | hayır | `none` | 695 | 36 | 0.3254 | 0.3257 | 0 | yok | 22 | 0 | 0 | 0 |
| 2023 | hayır | `unmapped` | 2 | 1 | 0.0009 | yok | 0 | yok | 0 | 0 | 2 | 0 |

## Patlama yapan HARP'ların doğru negatiflerinin kategorileri (temel oran)

| yıl | yedek kural | kategori | pencereler | HARP | popülasyon payı | sınıflanan payı | edge_only pencereleri | edge_only payı | aynı bölge M/X pencereleri | numarasız M/X pencereleri | eşlenmemiş no_region | eşlenmemiş no_sgas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `class_near_miss` | 172 | 13 | 0.0194 | 0.0217 | 13 | 0.0756 | 1 | 0 | 0 | 0 |
| 2014 | hayır | `other_region_mx` | 1837 | 34 | 0.2074 | 0.2314 | 111 | 0.0604 | 3 | 0 | 0 | 0 |
| 2014 | hayır | `weak_activity` | 554 | 24 | 0.0625 | 0.0698 | 38 | 0.0686 | 2 | 0 | 0 | 0 |
| 2014 | hayır | `none` | 5377 | 39 | 0.6070 | 0.6772 | 0 | yok | 4 | 3 | 0 | 0 |
| 2014 | hayır | `unmapped` | 919 | 8 | 0.1037 | yok | 0 | yok | 0 | 0 | 919 | 0 |
| 2015 | hayır | `class_near_miss` | 88 | 8 | 0.0157 | 0.0161 | 9 | 0.1023 | 0 | 0 | 0 | 0 |
| 2015 | hayır | `other_region_mx` | 575 | 19 | 0.1027 | 0.1050 | 48 | 0.0835 | 14 | 0 | 0 | 0 |
| 2015 | hayır | `weak_activity` | 663 | 19 | 0.1185 | 0.1211 | 42 | 0.0633 | 2 | 0 | 0 | 0 |
| 2015 | hayır | `none` | 4151 | 28 | 0.7416 | 0.7579 | 0 | yok | 3 | 0 | 0 | 0 |
| 2015 | hayır | `unmapped` | 120 | 5 | 0.0214 | yok | 0 | yok | 0 | 0 | 1 | 119 |
| 2016 | hayır | `class_near_miss` | 42 | 3 | 0.0472 | 0.0472 | 4 | 0.0952 | 0 | 0 | 0 | 0 |
| 2016 | hayır | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | yok | 0 | 0 | 0 | 0 |
| 2016 | hayır | `weak_activity` | 338 | 3 | 0.3802 | 0.3802 | 17 | 0.0503 | 1 | 0 | 0 | 0 |
| 2016 | hayır | `none` | 509 | 4 | 0.5726 | 0.5726 | 0 | yok | 0 | 0 | 0 | 0 |
| 2016 | hayır | `unmapped` | 0 | 0 | 0.0000 | yok | 0 | yok | 0 | 0 | 0 | 0 |
| 2017 | hayır | `class_near_miss` | 24 | 1 | 0.0501 | 0.0523 | 2 | 0.0833 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `other_region_mx` | 0 | 0 | 0.0000 | 0.0000 | 0 | yok | 0 | 0 | 0 | 0 |
| 2017 | hayır | `weak_activity` | 143 | 3 | 0.2985 | 0.3115 | 9 | 0.0629 | 1 | 0 | 0 | 0 |
| 2017 | hayır | `none` | 292 | 3 | 0.6096 | 0.6362 | 0 | yok | 0 | 0 | 0 | 0 |
| 2017 | hayır | `unmapped` | 20 | 2 | 0.0418 | yok | 0 | yok | 0 | 0 | 1 | 19 |
| 2022 | evet | `class_near_miss` | 135 | 9 | 0.0189 | 0.0190 | 13 | 0.0963 | 0 | 0 | 0 | 0 |
| 2022 | evet | `other_region_mx` | 1394 | 30 | 0.1949 | 0.1958 | 81 | 0.0581 | 0 | 32 | 0 | 0 |
| 2022 | evet | `weak_activity` | 802 | 30 | 0.1122 | 0.1126 | 52 | 0.0648 | 0 | 0 | 0 | 0 |
| 2022 | evet | `none` | 4790 | 39 | 0.6698 | 0.6727 | 0 | yok | 29 | 52 | 0 | 0 |
| 2022 | evet | `unmapped` | 30 | 3 | 0.0042 | yok | 0 | yok | 0 | 0 | 0 | 30 |
| 2023 | hayır | `class_near_miss` | 626 | 35 | 0.0450 | 0.0450 | 50 | 0.0799 | 16 | 4 | 0 | 0 |
| 2023 | hayır | `other_region_mx` | 6087 | 72 | 0.4373 | 0.4375 | 238 | 0.0391 | 35 | 44 | 0 | 0 |
| 2023 | hayır | `weak_activity` | 839 | 39 | 0.0603 | 0.0603 | 69 | 0.0822 | 36 | 0 | 0 | 0 |
| 2023 | hayır | `none` | 6362 | 70 | 0.4570 | 0.4572 | 0 | yok | 127 | 72 | 0 | 0 |
| 2023 | hayır | `unmapped` | 6 | 1 | 0.0004 | yok | 0 | yok | 0 | 0 | 0 | 6 |

## Kategoriye göre alarm yanlış pozitiflerinin yönü (betimleyici)

72 saatle `scripts.audit_alert_cooldown.direction_classes` yön sınıfları, kategoriyle çaprazlandı. Pay, satırın
sınıflanan pencereleri içindeki `class_near_miss` payıdır. `never_flaring_harp` pencereleri `alert_fp` içindedir ama
temel oranda karşılıkları yoktur.

| yıl | yedek kural | yön | class_near_miss | other_region_mx | weak_activity | none | unmapped | toplam | sınıflananlar içinde class_near_miss payı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `early` | 0 | 0 | 10 | 40 | 13 | 63 | 0.0000 |
| 2014 | hayır | `lingering` | 2 | 7 | 3 | 47 | 1 | 60 | 0.0339 |
| 2014 | hayır | `between` | 6 | 34 | 12 | 41 | 10 | 103 | 0.0645 |
| 2014 | hayır | `flaring_harp_other` | 0 | 0 | 40 | 8 | 0 | 48 | 0.0000 |
| 2014 | hayır | `never_flaring_harp` | 10 | 4 | 19 | 13 | 0 | 46 | 0.2174 |
| 2015 | hayır | `early` | 0 | 7 | 43 | 35 | 0 | 85 | 0.0000 |
| 2015 | hayır | `lingering` | 36 | 2 | 41 | 98 | 0 | 177 | 0.2034 |
| 2015 | hayır | `between` | 11 | 5 | 76 | 23 | 0 | 115 | 0.0957 |
| 2015 | hayır | `flaring_harp_other` | 0 | 0 | 14 | 27 | 0 | 41 | 0.0000 |
| 2015 | hayır | `never_flaring_harp` | 12 | 0 | 4 | 23 | 0 | 39 | 0.3077 |
| 2016 | hayır | `early` | 0 | 0 | 0 | 0 | 0 | 0 | yok |
| 2016 | hayır | `lingering` | 0 | 0 | 20 | 33 | 0 | 53 | 0.0000 |
| 2016 | hayır | `between` | 0 | 0 | 4 | 5 | 0 | 9 | 0.0000 |
| 2016 | hayır | `flaring_harp_other` | 0 | 0 | 11 | 8 | 0 | 19 | 0.0000 |
| 2016 | hayır | `never_flaring_harp` | 0 | 0 | 6 | 20 | 2 | 28 | 0.0000 |
| 2017 | hayır | `early` | 0 | 0 | 0 | 0 | 0 | 0 | yok |
| 2017 | hayır | `lingering` | 0 | 0 | 12 | 12 | 0 | 24 | 0.0000 |
| 2017 | hayır | `between` | 0 | 0 | 0 | 0 | 0 | 0 | yok |
| 2017 | hayır | `flaring_harp_other` | 0 | 0 | 0 | 0 | 0 | 0 | yok |
| 2017 | hayır | `never_flaring_harp` | 0 | 0 | 3 | 0 | 0 | 3 | 0.0000 |
| 2022 | evet | `early` | 4 | 18 | 11 | 147 | 0 | 180 | 0.0222 |
| 2022 | evet | `lingering` | 13 | 53 | 114 | 181 | 8 | 369 | 0.0360 |
| 2022 | evet | `between` | 17 | 36 | 36 | 203 | 0 | 292 | 0.0582 |
| 2022 | evet | `flaring_harp_other` | 7 | 75 | 12 | 146 | 0 | 240 | 0.0292 |
| 2022 | evet | `never_flaring_harp` | 0 | 17 | 8 | 72 | 0 | 97 | 0.0000 |
| 2023 | hayır | `early` | 52 | 171 | 61 | 205 | 0 | 489 | 0.1063 |
| 2023 | hayır | `lingering` | 73 | 276 | 92 | 265 | 0 | 706 | 0.1034 |
| 2023 | hayır | `between` | 82 | 154 | 108 | 76 | 0 | 420 | 0.1952 |
| 2023 | hayır | `flaring_harp_other` | 12 | 140 | 45 | 42 | 0 | 239 | 0.0502 |
| 2023 | hayır | `never_flaring_harp` | 42 | 77 | 54 | 107 | 2 | 282 | 0.1500 |

## X ışını arka plan dilimleri (betimleyici)

Yıl başına `xray_background_log` dilim sınırları; etiketsiz hesaplandı ve hiçbir etiket okunmadan önce
`selections.json` dosyasına yazıldı:

| yıl | yedek kural | alarm eşiği | birinci dilim sınırı | ikinci dilim sınırı |
| --- | --- | --- | --- | --- |
| 2014 | hayır | 0.4627 | -6.2518 | -6.0655 |
| 2015 | hayır | 0.2631 | -6.4559 | -6.2840 |
| 2016 | hayır | 0.2564 | -6.9586 | -6.6778 |
| 2017 | hayır | 0.4145 | -7.2366 | -7.0605 |
| 2022 | evet | 0.1570 | -6.3665 | -6.1192 |
| 2023 | hayır | 0.2689 | -6.0506 | -5.9208 |

| yıl | yedek kural | üçte birlik dilim | pencereler | negatif pencereler | alarm pencereleri | alarm FP | alarm TP | alarm FP oranı | alarm precision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `low` | 26894 | 26620 | 10 | 10 | 0 | 0.0004 | 0.0000 |
| 2014 | hayır | `middle` | 25365 | 24823 | 215 | 108 | 107 | 0.0044 | 0.4977 |
| 2014 | hayır | `high` | 26082 | 24462 | 783 | 202 | 581 | 0.0083 | 0.7420 |
| 2014 | hayır | `missing` | 10 | 10 | 0 | 0 | 0 | 0.0000 | yok |
| 2015 | hayır | `low` | 24608 | 24464 | 31 | 31 | 0 | 0.0013 | 0.0000 |
| 2015 | hayır | `middle` | 22222 | 21830 | 269 | 92 | 177 | 0.0042 | 0.6580 |
| 2015 | hayır | `high` | 23391 | 22481 | 693 | 325 | 368 | 0.0145 | 0.5310 |
| 2015 | hayır | `missing` | 333 | 318 | 9 | 9 | 0 | 0.0283 | 0.0000 |
| 2016 | hayır | `low` | 14467 | 14466 | 0 | 0 | 0 | 0.0000 | yok |
| 2016 | hayır | `middle` | 15020 | 14999 | 20 | 20 | 0 | 0.0013 | 0.0000 |
| 2016 | hayır | `high` | 13655 | 13463 | 183 | 89 | 94 | 0.0066 | 0.5137 |
| 2016 | hayır | `missing` | 0 | 0 | 0 | 0 | 0 | yok | yok |
| 2017 | hayır | `low` | 6943 | 6943 | 0 | 0 | 0 | 0.0000 | yok |
| 2017 | hayır | `middle` | 5907 | 5907 | 0 | 0 | 0 | 0.0000 | yok |
| 2017 | hayır | `high` | 6390 | 6125 | 204 | 27 | 177 | 0.0044 | 0.8676 |
| 2017 | hayır | `missing` | 603 | 603 | 0 | 0 | 0 | 0.0000 | yok |
| 2022 | evet | `low` | 21734 | 21491 | 160 | 92 | 68 | 0.0043 | 0.4250 |
| 2022 | evet | `middle` | 22203 | 21508 | 510 | 202 | 308 | 0.0094 | 0.6039 |
| 2022 | evet | `high` | 21136 | 19898 | 1559 | 879 | 680 | 0.0442 | 0.4362 |
| 2022 | evet | `missing` | 520 | 506 | 5 | 5 | 0 | 0.0099 | 0.0000 |
| 2023 | hayır | `low` | 31890 | 31391 | 489 | 329 | 160 | 0.0105 | 0.3272 |
| 2023 | hayır | `middle` | 34354 | 32981 | 1282 | 759 | 523 | 0.0230 | 0.4080 |
| 2023 | hayır | `high` | 29328 | 27109 | 1936 | 1032 | 904 | 0.0381 | 0.4669 |
| 2023 | hayır | `missing` | 1419 | 1419 | 16 | 16 | 0 | 0.0113 | 0.0000 |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutuldu; [alarm soğuma süresi raporu](alert-cooldown-20261125.tr.md) içindeki dondurulmuş
etiket tablosundan ([dondurulmuş etiketli iki katmanlı rapor](two-tier-20261110.tr.md) içindeki `alert_0.5` satırları)
kopyalandı, yeniden hesaplanmadı. Dondurulmuş etiketlerde hiçbir etkinlik incelemesi çalıştırılmadı ve etiketler farklı
olduğu için değerler yukarıdaki tablolarla karşılaştırılabilir değildir.

| yıl | yedek kural | eşik | TP | FP | FN | recall | precision | kaçırılan / pozitif koşu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | 0.4743 | 644 | 248 | 1666 | 0.2788 | 0.7220 | 63/83 |
| 2015 | hayır | 0.2578 | 551 | 476 | 804 | 0.4066 | 0.5365 | 24/51 |
| 2016 | hayır | 0.2515 | 76 | 112 | 105 | 0.4199 | 0.4043 | 2/7 |
| 2017 | hayır | 0.3397 | 182 | 43 | 71 | 0.7194 | 0.8089 | 2/6 |
| 2022 | evet | 0.0931 | 221 | 1111 | 200 | 0.5249 | 0.1659 | 2/16 |
| 2023 | hayır | 0.3538 | 79 | 106 | 702 | 0.1012 | 0.4270 | 30/38 |

## Sınırlar

Betimleyici inceleme: yalnızca bir sonraki protokolün hangi yolu izleyeceğine karar verir, hiçbir model, etiket, eşik
veya varsayılanı değiştirmez. SGAS her C sınıfı patlamayı değil, enerjik olayları listeler; bu nedenle `class_near_miss`
ve `weak_activity` alt sınırdır, `none` üst sınırdır. SGAS olay zamanı, yayımdan önceki UT gününde End (yoksa Max,
yoksa Begin) değeridir; aralık kenarına yakın olaylar yanlış tarafa düşebilir, `edge_only` sayıları raporlanır. NOAA
numaraları `NOAA_ARS` üzerinden gelir; bu, sonradan sabitlenmiş kesin bir eşlemedir. Yeniden etiketlenmiş M/X
etiketleri aynı SGAS satırlarından ve `NOAA_ARS` üzerinden elde edildi; bu yüzden hedefi 0 olan pencerelerdeki aynı
bölge M/X olayları yalnızca zamanlama uç durumları olabilir, sınıflanmaz, işaretlenir; 2023'te bu türden 133 alarm yanlış
pozitif penceresi vardır. On üç günün SGAS dosyası yoktur ve bir ürünün yayım zamanı yoktur; bu günlere değen pencereler,
aralığı 2023-12-31'e uzanan pencerelerle birlikte eşlenmemiştir. Temel oran yalnızca patlama yapan HARP'ları kullanır,
`alert_fp` ise yıl içinde hiç patlama yapmayan HARP'ları da içerir; yön tablosu bu ayrımı gösterir. 2016 ve 2017'de alarm
yanlış pozitifi azdır (az sayıda HARP'tan 109 ve 27 pencere) ve aralıklar geniştir. Ardışık saatlik pencereler 24 aralık
saatinin 23'ünde örtüşür ve HARP'lar tekrarlanır; dolayısıyla sayılar penceredir, hiçbir zaman bağımsız olay değildir,
aralıklar da HARP kümelidir. Bootstrap saklanan tahminleri ve eşikleri sabit tutar. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir. Bu inceleme yeni bir protokol olmadan aynı yıllar
üzerindeki sonraki hiçbir seçimi beslememelidir.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_alert_fp_activity --config config/alert-fp-activity-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/alert-fp-activity-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `7b4b10ed1e4ada321197dea3e941d50176b2f504f451a7965210824b5cc32b5a`; `selections.json` sha256
`b0e56229b30315e4957323d8924b28e7aa00a974d0ac73f02815348c07035396`; `report.json` sha256
`cd130ead794d6e441c4a7b119e1910a920698c6f1d133a5561654a0c3415e947`. Yeni bir çıktı dizini kullanın; çalıştırıcı var olan
bir dizinin üzerine yazmayı reddeder.
