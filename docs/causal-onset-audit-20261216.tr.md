# Benimsenen hatta alarm katmanının kaçırdığı pozitif koşuların nedensel SGAS başlangıç durumu ve saklı skor düzeyi (2026-12-16)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Daha önce incelenmiş yıllar: uyarlanabilir
geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `Q1_threshold_route`, sonuç etiketi `result:goal-met`; kural, hiçbir sayım yapılmadan önce
[`config/causal-onset-audit-v1.json`](../config/causal-onset-audit-v1.json) içinde donduruldu. Protokol bir
`acceptance_rule` taşır (`decision.causal_onset_with_agreed_route >= 1`); Hale `interpret_result`,
`artifacts/causal_onset_audit_20261216_r1` üzerinde gözlenen değer 1 ile `accept` döndürür. Sonuç bu karardır ve
dondurulmuş okuma da onunla uyuşur: nedensel başlangıç koşulu hem 2022 hem 2023'te sağlanır ve yol iki yılda da
`threshold` olur; dolayısıyla sağlanan ilk kural `Q1_threshold_route` olur.

- Nedensel başlangıç: sınıflanan kaçırılan koşular içinde `causal_quiet` payı (koşu başlangıcı eksi 30 dakikaya kadar
  son 75 saatte yayımlanan ürünlerde HARP'ın `NOAA_ARS` bölgesine ait hiçbir SGAS M/X olayı yok) 2022'de (alarm yedek
  kural yılı) 0.8125, 2023'te 0.7500 olur; sınıflanan alarmlı koşularda bu pay 0.5000 ve 0.5495'tir. Farklar 0.3125
  (HARP kümeli %95 aralık [0.0368, 0.5502]) ve 0.2005 ([0.0317, 0.3370]); sınıflanan kaçırılan koşu sayısı 32 ve 68,
  sınıflanan alarmlı koşu sayısı 40 ve 91'dir. 2022 ve 2023'te hiçbir koşu `no_history` değildir.
- Yol: kaçırılan `causal_quiet` koşulardan 2022'de 26 koşunun 24'ünde (`watch_share` 0.9231), 2023'te 51 koşunun
  42'sinde (0.8235), koşu başlangıcı eksi 24 saat ile koşunun son penceresi arasında saklı izleme eşiğine ulaşan ya da
  onu aşan en az bir saklı pencere vardır. İkisi de dondurulmuş 0.5 sınırına eşit ya da üstündedir; bu yüzden yol iki
  yılda da `threshold` olur. Yalnız koşunun kendi pencerelerinde (`watch_reached_in_run`) sayılar 26'da 22 ve 51'de
  41'dir.
- Skor düzeyi (betimsel): kaçırılan bir `causal_quiet` koşunun en yüksek saklı `ensemble` değerinin saklı alarm
  eşiğine oranının medyanı 2022'de 0.6039, 2023'te 0.4115'tir; bu koşulardan 26'da 9'u ve 51'de 11'i `0.75_to_1.00`
  aralığında, 26'da 6'sı ve 51'de 14'ü 0.25'in altındadır.
- [Kaçırılan koşu denetiminin](missed-run-audit-20261213.tr.md) geriye dönük başlangıç işaretiyle uyum: iki tarafta da
  sınıflanan koşular içinde `first_event` ile `causal_quiet` ya da `follow_up` ile `causal_active` eşleşmesi 2022'de
  kaçırılan koşuların 0.9355'inde, alarmlı koşuların 0.9487'sinde; 2023'te 0.9412 ve 0.8462'sinde görülür.
- 2014 ve 2015 değerlendirilebilir ama koşul sağlanmaz (aralıklar [-0.1445, 0.5778] ve [-0.2667, 0.3215]); 2016 ve 2017
  değerlendirilemez. Bu yılların izleme payları 0.8864, 0.9412, 1.0000 ve 0.6667'dir. Protokol bu yılları raporlar ve
  hiçbir zaman okumaz.

Sonuç: kaçırılan koşuların 2026-12-13'te geriye dönük olarak bulunan başlangıç yoğunlaşması, tahmin anında elde
edilebilen bir SGAS durumuyla da bulunur (sonradan sabitlenen `NOAA_ARS` ilişkilendirmesi dışında, bkz. Sınırlar) ve
kaçırılan tahmin anı sakin koşularının çoğu zaten saklı izleme katmanına ulaşır. `Q1_threshold_route` için dondurulmuş
devam adımı, izleme eşiğinin üstündeki sakin durum koşularının nasıl yükseltileceğine dair yeni girdi içermeyen bir
protokoldür (örneğin duruma duyarlı bir alarm kuralı); onu yazmak sonraki bir karardır. O protokol için uyarı: saklı
izleme katmanı her durumdaki pozitif koşuların çoğuna ulaşır (2022'de 72'de 67, 2023'te 159'da 149) ve pencere
precision değeri 0.1452 ile 0.1874'tür; kaçırılan `causal_active` koşular da ona ulaşır (6'da 5, 17'de 17). Yani izleme
katmanına ulaşmak yaygındır ve tek başına yükseltmenin precision değerini koruyacağını göstermez. Hiçbir model, etiket,
eşik, çalışma noktası ya da pano ayarı değiştirilmedi. Çalıştırma 0 model eğitimi ve 0 indirme yaptı. Ayrılmış 2024 ile
2025 testine erişilmedi.

## Neden denendi

Fikir kaydı #69. [Kaçırılan koşu denetiminin](missed-run-audit-20261213.tr.md) `E2_onset` okuması (`result:goal-met`)
geriye dönük bir başlangıç işaretine dayanır: koşu başlangıcına kadar hiçbir yayım gecikmesi olmadan alınan ve
`NOAA_ARS` üzerinden sonradan ilişkilendirilen SGAS olayları; o raporun Sınırlar bölümü bu işaretin tahmin anında
elde edilemediğini söyler. [`config/activity-history-v1.json`](../config/activity-history-v1.json) zaten nedensel bir
SGAS durumu tanımlar (t - 30 dk anında ya da öncesinde yayımlanan ürünler, 75 saatlik süre, `history_available`,
`reg_mx_3d`). [Alarm soğuma süresi raporu](alert-cooldown-20261125.tr.md), saklı izleme katmanının alarm katmanından çok
daha az pozitif koşu kaçırdığını gösterir; dolayısıyla kaçırılan bir koşu yine de izleme eşiğinin üstünde olabilir.
Park, Leka, Kusano ve diğerleri 2020 (arXiv:2001.02808) etkin bir dönemin ilk olayını ayrı değerlendirir; Camporeale ve
Berger 2025 (arXiv:2508.01114) sakin dönemlerden sonraki ilk patlamanın zayıf tespit edildiğini bildirir. SGAS burada
yalnız saklı kontrolün değerlendirme pozitiflerini betimler; hiçbir zaman model girdisi, eşik girdisi ya da etiket
değildir.

## Ne çalıştırıldı

Protokolün birleştirildiği haliyle tek bir çalıştırması; protokol commit'i `487ce99`'u içeren `main` commit'i
`b8411b7` (`b8411b7656f159ecda86e72eb6098e28bdbfe299`) üzerinden: model eğitmeyen denetim, 0 model eğitimi, 0 yeni
eşik, 0 indirme. Duvar saati süresi 16 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_causal_onset --config config/causal-onset-audit-v1.json --output artifacts/causal_onset_audit_20261216_r1
```

| öğe | sha256 |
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

Çalıştırmadan önce protokol Hale `get_experiment` ile okundu ve protokolün adlandırdığı her girdi yolu ile sha256
değeri denetlendi; test takımı geçti (776 geçti, 6 atlandı). Çalıştırıcı kontrol, tablo ve koşu denetimi raporlarını,
SGAS ve eşleme manifestlerini, yıl başına `predictions.parquet`, `thresholds.json` ve `runs_<year>.parquet` dosyalarını
sha256 değerlerine karşı, her SGAS dosyasını da manifestine karşı denetledi; `models.joblib` hiç açılmadı. Yalnız tarihi
ve yayım zamanı 2024-01-01'den önce olan SGAS kayıtları açıldı (ayrılmış dönem nedeniyle 0 kayıt atlandı). Yıl başına
pencere ve pozitif pencere sayıları, pozitif koşular ve alarmlı pozitif koşular protokole eşittir; saklı alarm durumu
saklı alarm eşiğine eşit ya da üstündeki `ensemble` ile aynıdır ve saklı alarm yedek kural yılları tam olarak 2022'dir.
Birinci aşama, herhangi bir etiket okunmadan önce her pencerenin nedensel durumunu, alarm durumunu, izleme durumunu ve alarm
oranını özetleriyle birlikte `selections.json` dosyasına yazdı; ikinci aşama bu özetleri denetledi, saklı hedefin yeniden
etiketlenmiş tabloya eşit olduğunu buldu ve pozitif koşuları saklı koşu listesine (harp, run_start, run_last, status)
eşit olarak yeniden hesapladı.

SGAS girdisi: 4979 ürün okundu, 12286 olay satırı; 13 manifest kaydı ok değil, 1 ürünün yayım zamanı yok, 0
ayrıştırılamayan olay satırı.

## Yöntem

Pozitif koşu, koşu denetiminde saklandığı gibi, bir HARP'ın ardışık saatlerde hedefi 1 olan değerlendirme
pencerelerinin en uzun dizisidir; en az bir penceresinde saklı `alert_alarm` açıksa `alarmed`, değilse `missed`
sayılır. Nedensel durum, koşunun ilk penceresinde (harp, run_start)
`scripts.audit_activity_history.attach_history` ile alınır: yalnız run_start - 30 dk anında ya da öncesinde ve yayım
zamanına göre son 75 saat içinde yayımlanan SGAS ürünleri, bölgesel olaylar ise run_start'ın UT tarihindeki HARP
`NOAA_ARS` bölgesi üzerinden. `causal_quiet`: `history_available` 1 ve `reg_mx_3d` 0. `causal_active`:
`history_available` 1 ve `reg_mx_3d` 0'ın üstünde. `no_history`: `history_available` 0; her paydan dışlanır ve hiçbir
zaman sakin sayılmaz. Geriye dönük başlangıç bölmesi yalnız uyum tablosu için okunur.

`watch_reached`: koşunun HARP'ına ait, tahmin zamanı [run_start - 24 saat, run_last] aralığında olan en az bir saklı
pencerenin `ensemble` değeri yılın saklı izleme eşiğine eşit ya da üstündedir; yılın 1 Ocak tarihinden önceki
pencereler okunmaz (`lookback_truncated`). `alert_ratio`: koşunun kendi pencerelerindeki en yüksek saklı `ensemble`
değerinin saklı alarm eşiğine oranı; bölmeler yarı açıktır.

Bir yılda nedensel başlangıç koşulu: en az 10 sınıflanan kaçırılan ve 10 sınıflanan alarmlı koşu, sınıflanan kaçırılan
koşular içindeki `causal_quiet` payının sınıflanan alarmlı koşulardaki paydan büyük olması ve farkın HARP kümeli
bootstrap aralığının (1000 çekiliş, tohum 24, yüzde 2.5 ve 97.5 nicelikleri) alt sınırının 0'ın üstünde olması. Bir
yılın yolu: `watch_share` (`watch_reached` olan kaçırılan `causal_quiet` koşuların kaçırılan `causal_quiet` koşulara
oranı) en az 0.5 ise `threshold`, değilse `input`. Okuma kuralı, bu sırayla: `Q1_threshold_route` (koşul hem 2022 hem
2023'te, yol ikisinde de `threshold`, `result:goal-met`), `Q2_input_route` (koşul ikisinde de, yol ikisinde de `input`,
`result:goal-met`), `Q3_mixed_route` (koşul ikisinde de, yollar farklı, `result:partial`), `Q4_partial` (koşul tam
olarak birinde, `result:partial`), `Q5_no_causal_onset` (`result:no-gain`). Yalnız 2022 ve 2023 okunur.

## Geliştirme temeli: izleme ve alarm katmanlarında kontrol

`control.csv` içindeki saklı durumlardan yeniden hesaplandı: yıl ve katman başına precision, sağlanan recall ve
kaçırılan pozitif koşular, HARP kümeli %95 aralıklarla. 2022 alarm yedek kural yılıdır. Bu denetim aday eklemez.

| yıl | yedek kural | katman | eşik | TP | FP | recall | recall %95 aralığı | precision | precision %95 aralığı | pozitif koşu | alarmlı koşu | kaçırılan koşu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `watch` | 0.0311 | 2146 | 9020 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 88 | 82 | 6 |
| 2014 | hayır | `alert` | 0.4627 | 688 | 320 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 88 | 22 | 66 |
| 2015 | hayır | `watch` | 0.0364 | 1396 | 8079 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 57 | 56 | 1 |
| 2015 | hayır | `alert` | 0.2631 | 545 | 457 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 57 | 30 | 27 |
| 2016 | hayır | `watch` | 0.0471 | 201 | 1722 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 8 | 8 | 0 |
| 2016 | hayır | `alert` | 0.2564 | 94 | 109 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 8 | 5 | 3 |
| 2017 | hayır | `watch` | 0.0270 | 243 | 1058 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 6 | 5 | 1 |
| 2017 | hayır | `alert` | 0.4145 | 177 | 27 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 6 | 3 | 3 |
| 2022 | hayır | `watch` | 0.0183 | 2024 | 11917 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 72 | 67 | 5 |
| 2022 | evet | `alert` | 0.1570 | 1056 | 1178 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 72 | 40 | 32 |
| 2023 | hayır | `watch` | 0.0405 | 3695 | 16022 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 159 | 149 | 10 |
| 2023 | hayır | `alert` | 0.2689 | 1587 | 2136 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 159 | 91 | 68 |

## Nedensel duruma göre pozitif koşular

| yıl | pozitif koşu | alarmlı | kaçırılan | `causal_quiet` | `causal_active` | `no_history` | `lookback_truncated` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 88 | 22 | 66 | 53 | 24 | 11 | 1 |
| 2015 | 57 | 30 | 27 | 34 | 21 | 2 | 0 |
| 2016 | 8 | 5 | 3 | 6 | 2 | 0 | 0 |
| 2017 | 6 | 3 | 3 | 6 | 0 | 0 | 0 |
| 2022 | 72 | 40 | 32 | 46 | 26 | 0 | 0 |
| 2023 | 159 | 91 | 68 | 101 | 58 | 0 | 0 |

`sınıflananlar içindeki pay`, `no_history` için yoktur.

| yıl | yedek kural | durum | nedensel durum | koşu | pozitif pencere | alarmlı pozitif pencere | HARP | durum içindeki pay | sınıflananlar içindeki pay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `missed` | `causal_quiet` | 44 | 925 | 0 | 33 | 0.6667 | 0.7586 |
| 2014 | hayır | `missed` | `causal_active` | 14 | 325 | 0 | 11 | 0.2121 | 0.2414 |
| 2014 | hayır | `missed` | `no_history` | 8 | 95 | 0 | 5 | 0.1212 | yok |
| 2014 | hayır | `alarmed` | `causal_quiet` | 9 | 470 | 252 | 8 | 0.4091 | 0.4737 |
| 2014 | hayır | `alarmed` | `causal_active` | 10 | 558 | 415 | 4 | 0.4545 | 0.5263 |
| 2014 | hayır | `alarmed` | `no_history` | 3 | 63 | 21 | 2 | 0.1364 | yok |
| 2015 | hayır | `missed` | `causal_quiet` | 17 | 332 | 0 | 13 | 0.6296 | 0.6538 |
| 2015 | hayır | `missed` | `causal_active` | 9 | 161 | 0 | 7 | 0.3333 | 0.3462 |
| 2015 | hayır | `missed` | `no_history` | 1 | 20 | 0 | 1 | 0.0370 | yok |
| 2015 | hayır | `alarmed` | `causal_quiet` | 17 | 658 | 311 | 16 | 0.5667 | 0.5862 |
| 2015 | hayır | `alarmed` | `causal_active` | 12 | 266 | 232 | 3 | 0.4000 | 0.4138 |
| 2015 | hayır | `alarmed` | `no_history` | 1 | 24 | 2 | 1 | 0.0333 | yok |
| 2016 | hayır | `missed` | `causal_quiet` | 3 | 73 | 0 | 3 | 1.0000 | 1.0000 |
| 2016 | hayır | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2016 | hayır | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |
| 2016 | hayır | `alarmed` | `causal_quiet` | 3 | 67 | 45 | 2 | 0.6000 | 0.6000 |
| 2016 | hayır | `alarmed` | `causal_active` | 2 | 74 | 49 | 2 | 0.4000 | 0.4000 |
| 2016 | hayır | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |
| 2017 | hayır | `missed` | `causal_quiet` | 3 | 46 | 0 | 2 | 1.0000 | 1.0000 |
| 2017 | hayır | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |
| 2017 | hayır | `alarmed` | `causal_quiet` | 3 | 219 | 177 | 2 | 1.0000 | 1.0000 |
| 2017 | hayır | `alarmed` | `causal_active` | 0 | 0 | 0 | 0 | 0.0000 | 0.0000 |
| 2017 | hayır | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |
| 2022 | evet | `missed` | `causal_quiet` | 26 | 607 | 0 | 22 | 0.8125 | 0.8125 |
| 2022 | evet | `missed` | `causal_active` | 6 | 126 | 0 | 5 | 0.1875 | 0.1875 |
| 2022 | evet | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |
| 2022 | evet | `alarmed` | `causal_quiet` | 20 | 692 | 445 | 17 | 0.5000 | 0.5000 |
| 2022 | evet | `alarmed` | `causal_active` | 20 | 765 | 611 | 11 | 0.5000 | 0.5000 |
| 2022 | evet | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |
| 2023 | hayır | `missed` | `causal_quiet` | 51 | 1098 | 0 | 43 | 0.7500 | 0.7500 |
| 2023 | hayır | `missed` | `causal_active` | 17 | 272 | 0 | 11 | 0.2500 | 0.2500 |
| 2023 | hayır | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |
| 2023 | hayır | `alarmed` | `causal_quiet` | 50 | 1644 | 930 | 42 | 0.5495 | 0.5495 |
| 2023 | hayır | `alarmed` | `causal_active` | 41 | 1077 | 657 | 22 | 0.4505 | 0.4505 |
| 2023 | hayır | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0.0000 | yok |

## Koşullar, farklar ve yollar

| yıl | yedek kural | sınıflanan kaçırılan | sınıflanan alarmlı | kaçırılan payı | alarmlı payı | fark | %95 aralık | kullanılan çekiliş | değerlendirilebilir | koşul sağlandı | kaçırılan causal_quiet | watch_reached olan | watch_share | yol |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | 58 | 19 | 0.7586 | 0.4737 | 0.2849 | [-0.1445, 0.5778] | 1000 | evet | hayır | 44 | 39 | 0.8864 | `threshold` |
| 2015 | hayır | 26 | 29 | 0.6538 | 0.5862 | 0.0676 | [-0.2667, 0.3215] | 1000 | evet | hayır | 17 | 16 | 0.9412 | `threshold` |
| 2016 | hayır | 3 | 5 | 1.0000 | 0.6000 | 0.4000 | [0.3333, 0.5000] | 942 | hayır | hayır | 3 | 3 | 1.0000 | `threshold` |
| 2017 | hayır | 3 | 3 | 1.0000 | 1.0000 | 0.0000 | [0.0000, 0.0000] | 920 | hayır | hayır | 3 | 2 | 0.6667 | `threshold` |
| 2022 | evet | 32 | 40 | 0.8125 | 0.5000 | 0.3125 | [0.0368, 0.5502] | 1000 | evet | evet | 26 | 24 | 0.9231 | `threshold` |
| 2023 | hayır | 68 | 91 | 0.7500 | 0.5495 | 0.2005 | [0.0317, 0.3370] | 1000 | evet | evet | 51 | 42 | 0.8235 | `threshold` |

| yıl | 2014 | 2015 | 2016 | 2017 | 2022 | 2023 |
| --- | --- | --- | --- | --- | --- | --- |
| koşul sağlandı | hayır | hayır | hayır | hayır | evet | evet |
| yol | `threshold` | `threshold` | `threshold` | `threshold` | `threshold` | `threshold` |

`decision`: `causal_onset_years_in_cycle25` 2, `causal_onset_with_agreed_route` 1; `reading` `Q1_threshold_route`;
`outcome_label` `result:goal-met`.

## Saklı skor ölçeği (kaçırılan `causal_quiet` koşuların `watch_reached` değeri dışında betimsel)

Durum ve nedensel duruma göre `watch_reached`, `watch_reached_in_run` ve `lookback_truncated` olan koşular ile
`alert_ratio` bölmesi başına koşular.

| yıl | yedek kural | durum | nedensel durum | koşu | `watch_reached` | `watch_reached_in_run` | `lookback_truncated` | `below_0.25` | `0.25_to_0.50` | `0.50_to_0.75` | `0.75_to_1.00` | `1.00_and_above` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `missed` | `causal_quiet` | 44 | 39 | 38 | 0 | 21 | 12 | 5 | 6 | 0 |
| 2014 | hayır | `missed` | `causal_active` | 14 | 14 | 14 | 0 | 2 | 7 | 1 | 4 | 0 |
| 2014 | hayır | `missed` | `no_history` | 8 | 8 | 8 | 0 | 4 | 1 | 2 | 1 | 0 |
| 2014 | hayır | `alarmed` | `causal_quiet` | 9 | 9 | 9 | 1 | 0 | 0 | 0 | 0 | 9 |
| 2014 | hayır | `alarmed` | `causal_active` | 10 | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 10 |
| 2014 | hayır | `alarmed` | `no_history` | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| 2015 | hayır | `missed` | `causal_quiet` | 17 | 16 | 16 | 0 | 3 | 6 | 4 | 4 | 0 |
| 2015 | hayır | `missed` | `causal_active` | 9 | 9 | 9 | 0 | 0 | 2 | 2 | 5 | 0 |
| 2015 | hayır | `missed` | `no_history` | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| 2015 | hayır | `alarmed` | `causal_quiet` | 17 | 17 | 17 | 0 | 0 | 0 | 0 | 0 | 17 |
| 2015 | hayır | `alarmed` | `causal_active` | 12 | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 12 |
| 2015 | hayır | `alarmed` | `no_history` | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| 2016 | hayır | `missed` | `causal_quiet` | 3 | 3 | 3 | 0 | 0 | 1 | 1 | 1 | 0 |
| 2016 | hayır | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016 | hayır | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2016 | hayır | `alarmed` | `causal_quiet` | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| 2016 | hayır | `alarmed` | `causal_active` | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| 2016 | hayır | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `missed` | `causal_quiet` | 3 | 2 | 2 | 0 | 1 | 1 | 0 | 1 | 0 |
| 2017 | hayır | `missed` | `causal_active` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `alarmed` | `causal_quiet` | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| 2017 | hayır | `alarmed` | `causal_active` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | hayır | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2022 | evet | `missed` | `causal_quiet` | 26 | 24 | 22 | 0 | 6 | 3 | 8 | 9 | 0 |
| 2022 | evet | `missed` | `causal_active` | 6 | 5 | 5 | 0 | 3 | 0 | 0 | 3 | 0 |
| 2022 | evet | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2022 | evet | `alarmed` | `causal_quiet` | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 20 |
| 2022 | evet | `alarmed` | `causal_active` | 20 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 20 |
| 2022 | evet | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2023 | hayır | `missed` | `causal_quiet` | 51 | 42 | 41 | 0 | 14 | 14 | 12 | 11 | 0 |
| 2023 | hayır | `missed` | `causal_active` | 17 | 17 | 17 | 0 | 1 | 7 | 5 | 4 | 0 |
| 2023 | hayır | `missed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2023 | hayır | `alarmed` | `causal_quiet` | 50 | 50 | 50 | 0 | 0 | 0 | 0 | 0 | 50 |
| 2023 | hayır | `alarmed` | `causal_active` | 41 | 41 | 41 | 0 | 0 | 0 | 0 | 0 | 41 |
| 2023 | hayır | `alarmed` | `no_history` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

`alert_ratio` nicelikleri (en az bir koşusu olan gruplar):

| yıl | yedek kural | durum | nedensel durum | koşu | q0 | q0.10 | q0.25 | q0.50 | q0.75 | q0.90 | q1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `missed` | `causal_quiet` | 44 | 0.0019 | 0.0600 | 0.1423 | 0.2736 | 0.5088 | 0.8123 | 0.9899 |
| 2014 | hayır | `missed` | `causal_active` | 14 | 0.0725 | 0.1405 | 0.3289 | 0.3677 | 0.7329 | 0.8486 | 0.9863 |
| 2014 | hayır | `missed` | `no_history` | 8 | 0.1357 | 0.1389 | 0.1523 | 0.3275 | 0.5473 | 0.7314 | 0.8903 |
| 2014 | hayır | `alarmed` | `causal_quiet` | 9 | 1.0154 | 1.0621 | 1.1351 | 1.3754 | 1.6675 | 1.7285 | 1.8376 |
| 2014 | hayır | `alarmed` | `causal_active` | 10 | 1.0627 | 1.1390 | 1.3645 | 1.6547 | 1.7743 | 1.8400 | 1.8405 |
| 2014 | hayır | `alarmed` | `no_history` | 3 | 1.1042 | 1.1112 | 1.1216 | 1.1391 | 1.2155 | 1.2614 | 1.2920 |
| 2015 | hayır | `missed` | `causal_quiet` | 17 | 0.0240 | 0.1828 | 0.3055 | 0.4633 | 0.7016 | 0.8615 | 0.9204 |
| 2015 | hayır | `missed` | `causal_active` | 9 | 0.4242 | 0.4530 | 0.5395 | 0.7511 | 0.8587 | 0.9488 | 0.9696 |
| 2015 | hayır | `missed` | `no_history` | 1 | 0.7636 | 0.7636 | 0.7636 | 0.7636 | 0.7636 | 0.7636 | 0.7636 |
| 2015 | hayır | `alarmed` | `causal_quiet` | 17 | 1.0281 | 1.0902 | 1.2796 | 1.3322 | 1.7396 | 2.0849 | 2.5190 |
| 2015 | hayır | `alarmed` | `causal_active` | 12 | 1.3364 | 1.4687 | 1.5505 | 1.9731 | 2.4165 | 2.5501 | 2.9749 |
| 2015 | hayır | `alarmed` | `no_history` | 1 | 1.0352 | 1.0352 | 1.0352 | 1.0352 | 1.0352 | 1.0352 | 1.0352 |
| 2016 | hayır | `missed` | `causal_quiet` | 3 | 0.3875 | 0.4340 | 0.5037 | 0.6200 | 0.7724 | 0.8639 | 0.9249 |
| 2016 | hayır | `alarmed` | `causal_quiet` | 3 | 1.4422 | 1.4886 | 1.5583 | 1.6745 | 2.0048 | 2.2030 | 2.3351 |
| 2016 | hayır | `alarmed` | `causal_active` | 2 | 1.6759 | 1.7960 | 1.9763 | 2.2767 | 2.5771 | 2.7574 | 2.8775 |
| 2017 | hayır | `missed` | `causal_quiet` | 3 | 0.0126 | 0.1059 | 0.2460 | 0.4794 | 0.6809 | 0.8018 | 0.8825 |
| 2017 | hayır | `alarmed` | `causal_quiet` | 3 | 2.2780 | 2.2867 | 2.2997 | 2.3213 | 2.3609 | 2.3847 | 2.4006 |
| 2022 | evet | `missed` | `causal_quiet` | 26 | 0.0144 | 0.0792 | 0.3201 | 0.6039 | 0.8365 | 0.9152 | 0.9996 |
| 2022 | evet | `missed` | `causal_active` | 6 | 0.0380 | 0.0821 | 0.1393 | 0.5041 | 0.8581 | 0.9091 | 0.9505 |
| 2022 | evet | `alarmed` | `causal_quiet` | 20 | 1.1366 | 1.3253 | 1.7002 | 2.3244 | 3.3132 | 3.6694 | 5.3480 |
| 2022 | evet | `alarmed` | `causal_active` | 20 | 1.0313 | 1.2461 | 1.6265 | 2.1807 | 2.7038 | 4.5308 | 4.9067 |
| 2023 | hayır | `missed` | `causal_quiet` | 51 | 0.0220 | 0.1058 | 0.2242 | 0.4115 | 0.7093 | 0.8711 | 0.9397 |
| 2023 | hayır | `missed` | `causal_active` | 17 | 0.2452 | 0.3674 | 0.4139 | 0.5737 | 0.7437 | 0.9575 | 0.9896 |
| 2023 | hayır | `alarmed` | `causal_quiet` | 50 | 1.0139 | 1.1854 | 1.3213 | 1.5246 | 1.9801 | 2.3507 | 3.2753 |
| 2023 | hayır | `alarmed` | `causal_active` | 41 | 1.0057 | 1.1686 | 1.2923 | 1.7784 | 2.0909 | 2.6119 | 3.1611 |

## Geriye dönük başlangıç işaretiyle uyum (betimsel)

Satırlar: saklı koşu listesindeki geriye dönük başlangıç bölmesi; sütunlar: nedensel durum. Uyum payı, iki tarafta da
sınıflanan (`first_event` ya da `follow_up`, ve `causal_quiet` ya da `causal_active`) koşular içinde `first_event` ile
`causal_quiet` ya da `follow_up` ile `causal_active` eşleşmesinin payıdır.

| yıl | yedek kural | durum | geriye dönük başlangıç | `causal_quiet` | `causal_active` | `no_history` | iki tarafta sınıflanan | uyum payı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | `missed` | `first_event` | 41 | 1 | 0 | 58 | 0.9310 |
| 2014 | hayır | `missed` | `follow_up` | 3 | 13 | 0 | 58 | 0.9310 |
| 2014 | hayır | `missed` | `unknown` | 0 | 0 | 8 | 58 | 0.9310 |
| 2014 | hayır | `alarmed` | `first_event` | 7 | 0 | 0 | 19 | 0.8947 |
| 2014 | hayır | `alarmed` | `follow_up` | 2 | 10 | 0 | 19 | 0.8947 |
| 2014 | hayır | `alarmed` | `unknown` | 0 | 0 | 3 | 19 | 0.8947 |
| 2015 | hayır | `missed` | `first_event` | 14 | 2 | 0 | 25 | 0.8400 |
| 2015 | hayır | `missed` | `follow_up` | 2 | 7 | 1 | 25 | 0.8400 |
| 2015 | hayır | `missed` | `unknown` | 1 | 0 | 0 | 25 | 0.8400 |
| 2015 | hayır | `alarmed` | `first_event` | 15 | 0 | 0 | 29 | 0.9310 |
| 2015 | hayır | `alarmed` | `follow_up` | 2 | 12 | 1 | 29 | 0.9310 |
| 2015 | hayır | `alarmed` | `unknown` | 0 | 0 | 0 | 29 | 0.9310 |
| 2016 | hayır | `missed` | `first_event` | 2 | 0 | 0 | 3 | 0.6667 |
| 2016 | hayır | `missed` | `follow_up` | 1 | 0 | 0 | 3 | 0.6667 |
| 2016 | hayır | `missed` | `unknown` | 0 | 0 | 0 | 3 | 0.6667 |
| 2016 | hayır | `alarmed` | `first_event` | 2 | 0 | 0 | 5 | 0.8000 |
| 2016 | hayır | `alarmed` | `follow_up` | 1 | 2 | 0 | 5 | 0.8000 |
| 2016 | hayır | `alarmed` | `unknown` | 0 | 0 | 0 | 5 | 0.8000 |
| 2017 | hayır | `missed` | `first_event` | 2 | 0 | 0 | 2 | 1.0000 |
| 2017 | hayır | `missed` | `follow_up` | 0 | 0 | 0 | 2 | 1.0000 |
| 2017 | hayır | `missed` | `unknown` | 1 | 0 | 0 | 2 | 1.0000 |
| 2017 | hayır | `alarmed` | `first_event` | 2 | 0 | 0 | 3 | 0.6667 |
| 2017 | hayır | `alarmed` | `follow_up` | 1 | 0 | 0 | 3 | 0.6667 |
| 2017 | hayır | `alarmed` | `unknown` | 0 | 0 | 0 | 3 | 0.6667 |
| 2022 | evet | `missed` | `first_event` | 23 | 0 | 0 | 31 | 0.9355 |
| 2022 | evet | `missed` | `follow_up` | 2 | 6 | 0 | 31 | 0.9355 |
| 2022 | evet | `missed` | `unknown` | 1 | 0 | 0 | 31 | 0.9355 |
| 2022 | evet | `alarmed` | `first_event` | 19 | 1 | 0 | 39 | 0.9487 |
| 2022 | evet | `alarmed` | `follow_up` | 1 | 18 | 0 | 39 | 0.9487 |
| 2022 | evet | `alarmed` | `unknown` | 0 | 1 | 0 | 39 | 0.9487 |
| 2023 | hayır | `missed` | `first_event` | 47 | 0 | 0 | 68 | 0.9412 |
| 2023 | hayır | `missed` | `follow_up` | 4 | 17 | 0 | 68 | 0.9412 |
| 2023 | hayır | `missed` | `unknown` | 0 | 0 | 0 | 68 | 0.9412 |
| 2023 | hayır | `alarmed` | `first_event` | 39 | 3 | 0 | 91 | 0.8462 |
| 2023 | hayır | `alarmed` | `follow_up` | 11 | 38 | 0 | 91 | 0.8462 |
| 2023 | hayır | `alarmed` | `unknown` | 0 | 0 | 0 | 91 | 0.8462 |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutuldu; [kaçırılan koşu denetiminin](missed-run-audit-20261213.tr.md) dondurulmuş etiket
tablosundan (o da [alarm soğuma süresi raporundan](alert-cooldown-20261125.tr.md) kopyalanmıştır) kopyalandı ve yeniden
hesaplanmadı. Dondurulmuş etiketlerde nedensel başlangıç denetimi yapılmadı; etiketler farklı olduğu için değerler
yukarıdaki tablolarla karşılaştırılamaz.

| yıl | yedek kural | eşik | TP | FP | FN | recall | precision | kaçırılan / pozitif koşu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | 0.4743 | 644 | 248 | 1666 | 0.2788 | 0.7220 | 63/83 |
| 2015 | hayır | 0.2578 | 551 | 476 | 804 | 0.4066 | 0.5365 | 24/51 |
| 2016 | hayır | 0.2515 | 76 | 112 | 105 | 0.4199 | 0.4043 | 2/7 |
| 2017 | hayır | 0.3397 | 182 | 43 | 71 | 0.7194 | 0.8089 | 2/6 |
| 2022 | evet | 0.0931 | 221 | 1111 | 200 | 0.5249 | 0.1659 | 2/16 |
| 2023 | hayır | 0.3538 | 79 | 106 | 702 | 0.1012 | 0.4270 | 30/38 |

## Sınırlar

Betimsel denetim: yalnızca sonraki başlangıç protokolünün hangi yolu izleyeceğine karar verir; hiçbir modeli, etiketi,
eşiği ya da varsayılanı değiştirmez. Nedensel durum SGAS yayım zamanlarına göre tahmin anına aittir, ancak tahmin
tarihindeki `NOAA_ARS`, sonradan sabitlenen kesin JSOC ilişkilendirmesidir ve `config/activity-history-v1.json`
içindeki gibi kabul edilir. `reg_mx_3d`, son 75 saatte yayımlanan ürünlerde listelenen M/X olaylarını sayar; bu ürünler
kabaca önceki üç UT gününü kapsar, bu yüzden `causal_quiet` ile geriye dönük `first_event` (72 saat, yayım gecikmesi
yok) yapı gereği farklıdır; uyum tablosu farkın ne kadar olduğunu gösterir. SGAS her patlamayı değil, bölgesi bildirilen
enerjik olayları listeler ve arşivlenen metin ilk yayımlanan baytlardan farklı olabilir; on üç günün SGAS dosyası yoktur
ve bir ürünün yayım zamanı yoktur. Yol kuralı yalnız kaçırılan `causal_quiet` koşulara bakar ve karşılaştırma grubu
yoktur: saklı izleme katmanı her durumdaki pozitif koşuların çoğuna düşük pencere precision değeriyle ulaşır (2022'de
0.1452, 2023'te 0.1874) ve `watch_reached` koşu başlangıcından önceki 24 saate kadar uzanır; bu yüzden `threshold`, bu
koşuların saklı izleme ve alarm eşikleri arasında durduğunu söyler, bir yükseltme kuralının precision değerini
koruyacağını söylemez. Koşu listesi değerlendirme etiketlerine dayanır; bu yalnız betimsel bir denetim için kabul
edilebilir ve bu sonuç yeni bir protokol olmadan daha sonra 2022 ya da 2023 üzerinde hiçbir seçim yapmamalıdır.
Patlamalar değil pozitif koşular sayılır: koşular ve pencereler sayılır, hiçbir zaman bağımsız olaylar değil; aralıklar
saklı tahminler ve eşikler sabit tutularak HARP kümelidir. İzleme geriye bakışı değerlendirme yılının 1 Ocak tarihini
aşmaz (2014'te 1 kesilmiş koşu). 2022 alarm yedek kural yılıdır. 2016 ve 2017'de çok az pozitif koşu vardır ve bu yıllar
değerlendirilemez. Daha önce incelenmiş yıllar: uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_causal_onset --config config/causal-onset-audit-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/causal-onset-audit-v1.json", "artifact": "artifacts/<new directory>"}'
```

Yapılandırma sha256 `7e12bec62cbdf6f0aaaf9697162998b11ee6912511f841251df3d8eade2b50a0`; `selections.json` sha256
`db96c57fb4bb36833c35acf183171886507309e6901ad50ee4b5c4fd4974b662`; `report.json` sha256
`ea467c9138e098da5135e44c31e0642a65b55c4c15a83bb1f19a951d0b565eba`. Yeni bir çıktı dizini kullanın; çalıştırıcı var olan
bir dizinin üzerine yazmayı reddeder.
