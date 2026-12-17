# Benimsenen hatta nedensel SGAS sakin durumundaki pencereler için ayrı önceki yıl alarm eşiği (2026-12-17)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Temel 2026-11-12 tarihinde değişti, çünkü dondurulmuş
etiketler eşlenmiş 2022 ile 2023 arası M/X patlamalarının %30'undan azını kapsıyordu. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `S3_no_gain`, sonuç etiketi `result:no-gain`; kural herhangi bir aday sonucu oluşmadan önce
[`config/quiet-state-threshold-v1.json`](../config/quiet-state-threshold-v1.json) içinde donduruldu. Protokol bir
`acceptance_rule` (`decision.split_goal_both_cycle25_years >= 1`) taşıyor; Hale `interpret_result`,
`artifacts/quiet_state_threshold_20261217_r1` üzerinde gözlenen değer 0 ile `reject` döndürüyor. Sonuç bu karardır ve
dondurulmuş okuma onunla uyumludur: `split_goal` ne 2022'de ne 2023'te sağlanıyor, bu yüzden ne `S1_split_helps` ne de
`S2_one_cycle25_year` geçerli. `causal_quiet` pencereleri için ayrı bir önceki yıl alarm eşiği kaçırılan pozitif dizileri
azaltıyor, ama bunu 0.02'lik dondurulmuş sınırın çok ötesinde bir kesinlik kaybıyla yapıyor.

- 2022 (alarm yedek yılı): `state_split` 72 pozitif dizinin 22 tanesini kaçırıyor, `refit_unchanged` ise 32 tanesini;
  ama alarm kesinliği 0.4727 değerinden 0.3914 değerine düşüyor ve farkın eşleştirilmiş HARP kümeli aralığı
  [-0.1381, -0.0445]; alt sınırı -0.02'nin altında. Alarm pencereleri 2234'ten 3030'a çıkıyor.
- 2023: `state_split` 159 pozitif dizinin 40 tanesini kaçırıyor (68 yerine), ama kesinlik 0.4263 değerinden 0.2930
  değerine düşüyor, aralık [-0.1907, -0.0860]. Alarm pencereleri 3723'ten 8316'ya çıkıyor.
- Sakin eşik 6 yılın 5'inde ortak alarm eşiğinin altında kaldı (2022'de 0.1570 yerine 0.1122, 2023'te 0.2689 yerine
  0.1013), 2014'te ise üstünde (0.4627 yerine 0.5744). Hiçbir yılda sakin kural yedeği kullanılmadı. 2014 ile 2017 arası
  aynı tabloyu verir ve asla okunmaz: 2015, 2016 ve 2017'de büyük kesinlik kaybıyla daha az kaçırılan dizi, 2014'te ise
  iki fazla kaçırılan dizi (66 yerine 68) ve daha yüksek kesinlik (0.6825 yerine 0.7469).
- `causal_quiet` durumunda başlayan kaçırılan diziler 2022'de 26'dan 17'ye, 2023'te 51'den 23'e iniyor; eklenen alarm
  pencerelerinin çoğu sakin bölgelerdeki yanlış pozitiflerdir (`causal_quiet` alarm FP 2022'de 576'dan 1242'ye, 2023'te
  1003'ten 4746'ya).
- `refit_unchanged` altı yılın tümünde saklı kontrolle aynı alarm ve izleme pencerelerini veriyor (TP, FP, FN ve TN
  aynı); bu nedenle `state_split` ile `refit_unchanged` arasındaki her karşılaştırma, kontrolle karşılaştırmasına eşittir.
  İki aday da hiçbir yılda kontrole karşı yıllık birincil kabul koşulunu sağlamıyor (betimleyici, asla okunmaz).

Sonuç hiçbir modeli, eşiği, çalışma noktasını, gösterge paneli varsayılanını veya benimsenen hattı değiştirmez. Hedef
sağlanmadığı için benimseme sorusu açılmaz.

## Neden denendi

Fikir kaydı #70. [Kaçırılan dizi denetimi](missed-run-audit-20261213.tr.md) (okuma `E2_onset`), 2022 ve 2023'te alarm
katmanının kaçırdığı pozitif dizilerin en az 72 sakin saatten sonra bir bölgenin ilk olaylarında yoğunlaştığını buldu;
[nedensel başlangıç denetimi](causal-onset-audit-20261216.tr.md) (okuma `Q1_threshold_route`) aynı sonucu tahmin anındaki
SGAS durumuyla buldu. Benimsenen alarm eşiği, ortak kalibrasyon pencerelerinde seçilen yılda bir sayıdır ve bu
pencerelerin pozitiflerinin çoğu zaten patlama yapan bölgelere aittir. [Yeniden etiketlenmiş verilerde etkinlik geçmişi](activity-history-relabelled-20261112.tr.md)
(`R3_no_gain`), model girdisi olarak SGAS geçmişinin alarm kesinliğini artırmadığını buldu; burada durum yalnızca eşiği
yönlendirir ve asla girdi değildir. Kayıtta adı geçen kaynaklar: Camporeale ve Berger 2025, arXiv:2508.01114; Park, Leka,
Kusano ve diğerleri 2020, ApJ 890, 124, arXiv:2001.02808. [HARP torbalaması](harp-bagging-20261212.tr.md), saklı kontrolü
yeniden üretmesi gerekmeyen bir `refit_unchanged` kolu için emsaldir (kayıt #33).

## Ne çalıştırıldı

Protokolün birleştirildiği haliyle tek bir yürütmesi (`config/quiet-state-threshold-v1.json`, kayıt #70), `main`
commit'i `2db5e56` üzerinden: 2 aday kural, 6 yıl, 12 bileşen eğitimi (dondurulmuş bütçe), 0 hiperparametre araması,
0 indirme. Kontrol saklı yapıttır ve yeniden eğitilmedi. Duvar saati süresi 200 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_quiet_state_threshold --config config/quiet-state-threshold-v1.json --output artifacts/quiet_state_threshold_20261217_r1
```

| öğe | sha256 |
| --- | --- |
| `config/quiet-state-threshold-v1.json` | `ecd16922f21a997ed5c43d5f45c218e9916260cb1da42ae4afb85ee6eb51fbc8` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (kontrol) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (etiketler) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `data/activity_summaries_20261109_r1/manifest.json` (SGAS) | `bc41aee04ac893da9278ed1b4fd3f97b90e90e28a956f93b0e1125a5dd1eb91d` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` (eşleme) | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/activity-history-v1.json` | `f8797376e56bf6be386181fd160f3fde21e8fa9797efe5274316b577cf195d40` |
| `config/activity-history-v2.json` | `4c3da3f030a6154585c016e03277654e8ca1a86dd8275170deadd0b8d149064a` |
| `artifacts/quiet_state_threshold_20261217_r1/phase1.json` | `e22bb28b60a6f0680e4f7ff5d565d95ef3576cdfd25ca745af69f90a10d5e560` |
| `artifacts/quiet_state_threshold_20261217_r1/thresholds.json` | `4d6c350e25c4df9e12ffee78bf59dcd7decee962dbc62599e06004294a3e4053` |
| `artifacts/quiet_state_threshold_20261217_r1/calibration_states.csv` | `9819888cf9b43c44f446262d3f52815d4af740be9ccd2066b8019f99c29e21ee` |
| `artifacts/quiet_state_threshold_20261217_r1/results.csv` | `182c0fa7f0e6b5415003d530df8aab1a85e5c6779801d3f8fb6a4d27a13f4cfe` |
| `artifacts/quiet_state_threshold_20261217_r1/intervals.csv` | `02f3def4c9b84b1778234e4578cf7f276c0db0b4d73273ad60ecbd9698289fb7` |
| `artifacts/quiet_state_threshold_20261217_r1/states.csv` | `b31cfc76157b1948b1482604c4d1babff20fa478967b449d22b3d698ad083675` |
| `artifacts/quiet_state_threshold_20261217_r1/runs_by_state.csv` | `894b1693bdf5dbb93fb84a8d2896146ed4951bc28661c1020801ed6419bc595e` |
| `artifacts/quiet_state_threshold_20261217_r1/report.json` | `e955c7e0135c633bfd24b97d4d9e6dfe513d6ffb28eab1c0016c7289555e05f6` |

Çalıştırmadan önce protokolün adını verdiği her girdi kendi sha256 değerine göre denetlendi (tablo, kontrol, SGAS ve
eşleme manifestoları ve beş protokol dosyası). Çalıştırıcı yıllık kontrol `predictions.parquet` ve `thresholds.json`
dosyalarını kontrolün `artifact_hashes` değerlerine göre denetledi, saklı alarm yedek yıllarının protokol listesine
(2022) eşit olduğunu doğruladı, hiçbir SGAS veya eşleme dosyasının 2024'e ulaşmadığını denetledi ve her katmanın sekiz
nüfus sayısını yeniden hesapladı; hepsi protokole eşitti. Hiçbir `models.joblib` açılmadı. 12286 bölgesel olay satırı
içeren 4979 SGAS ürünü okundu (13 ürün erişilemez, 1 ürün yayın zamanı olmadan, 0 ürün ayrılmış dönem nedeniyle
atlandı). Eşikler, kalibrasyon durum kayıtları ve nedensel durumlarıyla değerlendirme olasılıkları, herhangi bir
değerlendirme etiketi okunmadan önce yazıldı ve özetlendi (`phase1.json`); değerlendirmeden sonra da kaydedilen
özetlere sahiptiler. Çalıştırıcı tam olarak 12 bileşen eğitimi saydı.

## Yöntem

Nüfus: benimsenen hattın değerlendirme pencereleri, HARP ve saat başına bir tane; 2014, 2015, 2016, 2017, 2022 ve 2023
için (78351, 70554, 43142, 19843, 65593 ve 96991 pencere). 2018 ile 2021 arası benimsenen hatta değerlendirme yılı olarak
atlanır; pencereleri kontroldeki gibi eğitime ve kalibrasyona girer. 2022, kontrolün ve iki adayın ortak alarm
eşiklerinin alarm yedek yılıdır.

Kollar. `control`: `artifacts/walk_forward_v2_20261112_r1` yapıtının saklı topluluk olasılıkları ve saklı eşikleri.
`refit_unchanged`: değiştirilmemiş walk-forward-v1 tariflerinin 96 SHARP özeti ve tam eğitim rolü üzerinde tek yeniden
eğitimi, önceki yılda sigmoid kalibrasyon, topluluk 0.45 lojistik ve 0.55 XGBoost; ortak izleme eşiği (önceki yıl
pencere duyarlılığı 0.90) ve ortak alarm eşiği (önceki yıl kesinliği 0.50, duyarlılık tabanı 0.10, yedek bayrağı) ile.
`state_split`: `refit_unchanged` olasılıkları ve izleme eşiği; alarm katmanında `causal_active` ve `no_history`
pencereleri ortak alarm eşiği T'yi korur, `causal_quiet` pencereleri sakin eşiği kullanır.

Tahmin zamanı t olan bir pencerenin nedensel durumu (`config/activity-history-v1.json`): yalnızca t - 30 min veya daha
önce yayımlanmış SGAS ürünleri, t'nin UT tarihindeki HARP `NOAA_ARS` üzerinden bölgesel olaylar, yayın zamanında 75
saatlik aralık. `causal_quiet`: geçmiş mevcut ve `reg_mx_3d` 0'a eşit. `causal_active`: `reg_mx_3d` 0'ın üstünde.
`no_history`: NOAA numarası yok veya son 75 saatte yayımlanmış SGAS yok. Geçmişin yokluğu asla sakin olarak kodlanmaz.

Sakin eşik, her yıl yalnızca kalibrasyon yılı pencereleri ve etiketleri üzerinde: r, kalibrasyon `causal_active` pozitif
pencereleri arasında T'deki pencere duyarlılığıdır; sakin eşik, kalibrasyon `causal_quiet` pozitif pencereleri arasındaki
pencere duyarlılığının en az r - 1e-12 olduğu, bir `causal_quiet` pozitif penceresinin en yüksek kalibrasyon
olasılığıdır. Kalibrasyon yılında `causal_active` pozitif pencere yoksa, r 0 ise veya `causal_quiet` pozitif pencere
yoksa T'ye geri düşer.

Bir yılda `split_goal`: `state_split`, `refit_unchanged` kolundan kesinlikle daha az alarm katmanı pozitif dizisi
kaçırır ve `state_split` eksi `refit_unchanged` alarm kesinliği farkının eşleştirilmiş HARP kümeli bootstrap'ının
(1000 çekiliş, tohum 24) yüzde 2.5 dilimi -0.02'nin üstündedir. Okuma kuralı, bu sırayla uygulanır: `split_goal` hem
2022 hem 2023'te sağlanırsa `S1_split_helps`; aksi halde tam olarak birinde sağlanırsa `S2_one_cycle25_year`; aksi halde
`S3_no_gain`. 2014 ile 2017 arası bayraklar ve saklı kontrole karşı kabul raporlanır ve asla okunmaz.

Sayımlar örtüşen saatlik pencerelerdir. Pozitif dizi, bir HARP'ın ardışık pozitif pencerelerinden oluşan bir gruptur.
Olay dizisi, bir HARP'ın ardışık alarm pencerelerinden oluşan bir gruptur. Hiçbiri bağımsız bir olay değildir.

## Alarm katmanı

Kesinlik, sağlanan pencere duyarlılığı ve kaçırılan pozitif dizilerle birlikte verilir. Aralıklar HARP kümeli bootstrap
aralıklarıdır. `yedek`, önceki yıl kesinliği 0.50'ye ulaşılamadığı için en iyi kesinlik yedeğiyle seçilen ortak alarm
eşiğini işaretler; 2022 üç kolun da alarm yedek yılıdır. `sakin eşik`, `state_split` kolunun `causal_quiet`
pencerelerindeki eşiğidir; diğer pencereleri ortak eşiği kullanır.

| yıl | kol | yedek | eşik | sakin eşik | TP | FP | FN | TN | duyarlılık | duyarlılık %95 aralığı | kesinlik | kesinlik %95 aralığı | doğruluk | her zaman negatif doğruluğu | alarm pencereleri | olay dizileri | olay dizisi kesinliği | alarm verilen pozitif diziler | kaçırılan / pozitif diziler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.4627 | - | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `refit_unchanged` | hayır | 0.4627 | - | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `state_split` | hayır | 0.4627 | 0.5744 | 664 | 225 | 1772 | 75690 | 0.2726 | [0.0910, 0.4315] | 0.7469 | [0.5191, 0.8767] | 0.9745 | 0.9689 | 889 | 81 | 0.5802 | 20 | 68/88 |
| 2015 | `control` | hayır | 0.2631 | - | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `refit_unchanged` | hayır | 0.2631 | - | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `state_split` | hayır | 0.2631 | 0.0565 | 1103 | 3746 | 358 | 65347 | 0.7550 | [0.6585, 0.8390] | 0.2275 | [0.1421, 0.3232] | 0.9418 | 0.9793 | 4849 | 328 | 0.1646 | 47 | 10/57 |
| 2016 | `control` | hayır | 0.2564 | - | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `refit_unchanged` | hayır | 0.2564 | - | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `state_split` | hayır | 0.2564 | 0.0961 | 131 | 733 | 83 | 42195 | 0.6121 | [0.0455, 0.9080] | 0.1516 | [0.0000, 0.2909] | 0.9811 | 0.9950 | 864 | 94 | 0.0957 | 8 | 0/8 |
| 2017 | `control` | hayır | 0.4145 | - | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `refit_unchanged` | hayır | 0.4146 | - | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `state_split` | hayır | 0.4146 | 0.1376 | 211 | 312 | 54 | 19266 | 0.7962 | [0.6279, 0.8662] | 0.4034 | [0.0000, 0.7856] | 0.9816 | 0.9866 | 523 | 43 | 0.2791 | 5 | 1/6 |
| 2022 | `control` | evet | 0.1570 | - | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `refit_unchanged` | evet | 0.1570 | - | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `state_split` | evet | 0.1570 | 0.1122 | 1186 | 1844 | 1004 | 61559 | 0.5416 | [0.4043, 0.6504] | 0.3914 | [0.2823, 0.5024] | 0.9566 | 0.9666 | 3030 | 231 | 0.2900 | 50 | 22/72 |
| 2023 | `control` | hayır | 0.2689 | - | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `refit_unchanged` | hayır | 0.2689 | - | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `state_split` | hayır | 0.2689 | 0.1013 | 2437 | 5879 | 1654 | 87021 | 0.5957 | [0.5138, 0.6653] | 0.2930 | [0.2411, 0.3495] | 0.9223 | 0.9578 | 8316 | 595 | 0.2655 | 119 | 40/159 |

## Ayrık hedef (2022 ve 2023'te okunur)

`state_split` eksi `refit_unchanged` alarm kesinliği farkının eşleştirilmiş HARP kümeli bootstrap'ı, 1000 çekiliş, tohum
24 (2017'de iki kolda da alarm bulunan 982 çekiliş, diğer her yılda 1000). Yalnızca 2022 ve 2023 okunur.

| yıl | kaçırılan diziler `refit_unchanged` | kaçırılan diziler `state_split` | daha az kaçırılan dizi | kesinlik `refit_unchanged` | kesinlik `state_split` | fark %95 aralığı | alt sınır -0.02 üstünde | `split_goal` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 66/88 | 68/88 | hayır | 0.6825 | 0.7469 | [-0.0037, 0.1400] | evet | hayır |
| 2015 | 27/57 | 10/57 | evet | 0.5439 | 0.2275 | [-0.4615, -0.1559] | hayır | hayır |
| 2016 | 3/8 | 0/8 | evet | 0.4631 | 0.1516 | [-0.4914, 0.0545] | hayır | hayır |
| 2017 | 3/6 | 1/6 | evet | 0.8676 | 0.4034 | [-0.6391, 0.1329] | hayır | hayır |
| 2022 | 32/72 | 22/72 | evet | 0.4727 | 0.3914 | [-0.1381, -0.0445] | hayır | hayır |
| 2023 | 68/159 | 40/159 | evet | 0.4263 | 0.2930 | [-0.1907, -0.0860] | hayır | hayır |

`split_goal` hiçbir yılda sağlanmıyor. 2022 ve 2023'te kaçırılan dizi koşulu sağlanıyor, kesinlik sınırı sağlanmıyor.
2014'te sınır sağlanıyor, kaçırılan dizi koşulu sağlanmıyor.

## Sakin eşik seçimi (yalnızca kalibrasyon yılı)

Tüm nicelikler her katmanın kalibrasyon yılından ve etiketlerinden gelir. `sakin` `causal_quiet`, `aktif`
`causal_active`, `geçmişsiz` ise `no_history` demektir.

| katman (değerlendirme yılı) | kalibrasyon yılı | ortak alarm eşiği | sakin pencereler | sakin pozitifler | ortak eşikte sakin duyarlılık | aktif pencereler | aktif pozitifler | ortak eşikte aktif duyarlılık (hedef r) | geçmişsiz pencereler | geçmişsiz pozitifler | ortak eşikte geçmişsiz duyarlılık | sakin eşik | yön | sakin kural yedeği | sakin eşikte sakin duyarlılık | sakin eşikte sakin alarm pencereleri | sakin eşikte sakin kesinlik |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 2013 | 0.4627 | 45263 | 921 | 0.1672 | 3085 | 534 | 0.0730 | 28362 | 0 | - | 0.5744 | daha yüksek | hayır | 0.0738 | 111 | 0.6126 |
| 2015 | 2014 | 0.2631 | 37392 | 1123 | 0.2663 | 3558 | 1127 | 0.7107 | 37401 | 186 | 0.5108 | 0.0565 | daha düşük | hayır | 0.7115 | 5892 | 0.1356 |
| 2016 | 2015 | 0.2564 | 35710 | 844 | 0.3661 | 2813 | 590 | 0.6915 | 32031 | 27 | 0.3333 | 0.0961 | daha düşük | hayır | 0.6919 | 2319 | 0.2518 |
| 2017 | 2016 | 0.4146 | 23499 | 101 | 0.0198 | 295 | 113 | 0.3982 | 19348 | 0 | - | 0.1376 | daha düşük | hayır | 0.4059 | 208 | 0.1971 |
| 2022 | 2021 | 0.1570 | 18788 | 274 | 0.2007 | 1110 | 103 | 0.3301 | 9989 | 0 | - | 0.1122 | daha düşük | hayır | 0.3321 | 602 | 0.1512 |
| 2023 | 2022 | 0.2689 | 36590 | 1160 | 0.2457 | 3872 | 1030 | 0.6718 | 25131 | 0 | - | 0.1013 | daha düşük | hayır | 0.6724 | 3611 | 0.2160 |

Kalibrasyon yılında sakin eşik, sakin pencere duyarlılığını aktif pencere duyarlılığına eşit tutar; bunun kalibrasyon
sakin pencere kesinliği 2022 katmanında 0.1512, 2023 katmanında 0.2160'tır ve ortak kuralın 0.50 hedefinin çok
altındadır. 2014 katmanında T'deki aktif duyarlılık yalnızca 0.0730 idi, bu yüzden kural sakin eşiği yükseltti.

## Nedensel duruma göre alarm pencereleri

Her nedensel durum için değerlendirme pencereleri, alarm pencereleri, alarm TP ve FP ve kolun alarm pencereleri içindeki
pay.

| yıl | kol | nedensel durum | pencereler | pozitif pencereler | alarm pencereleri | alarm TP | alarm FP | kolun alarm pencereleri içindeki pay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `causal_quiet` | 37392 | 1123 | 264 | 136 | 128 | 0.2619 |
| 2014 | `control` | `causal_active` | 3558 | 1127 | 665 | 514 | 151 | 0.6597 |
| 2014 | `control` | `no_history` | 37401 | 186 | 79 | 38 | 41 | 0.0784 |
| 2014 | `refit_unchanged` | `causal_quiet` | 37392 | 1123 | 264 | 136 | 128 | 0.2619 |
| 2014 | `refit_unchanged` | `causal_active` | 3558 | 1127 | 665 | 514 | 151 | 0.6597 |
| 2014 | `refit_unchanged` | `no_history` | 37401 | 186 | 79 | 38 | 41 | 0.0784 |
| 2014 | `state_split` | `causal_quiet` | 37392 | 1123 | 145 | 112 | 33 | 0.1631 |
| 2014 | `state_split` | `causal_active` | 3558 | 1127 | 665 | 514 | 151 | 0.7480 |
| 2014 | `state_split` | `no_history` | 37401 | 186 | 79 | 38 | 41 | 0.0889 |
| 2015 | `control` | `causal_quiet` | 35710 | 844 | 347 | 168 | 179 | 0.3463 |
| 2015 | `control` | `causal_active` | 2813 | 590 | 640 | 376 | 264 | 0.6387 |
| 2015 | `control` | `no_history` | 32031 | 27 | 15 | 1 | 14 | 0.0150 |
| 2015 | `refit_unchanged` | `causal_quiet` | 35710 | 844 | 347 | 168 | 179 | 0.3463 |
| 2015 | `refit_unchanged` | `causal_active` | 2813 | 590 | 640 | 376 | 264 | 0.6387 |
| 2015 | `refit_unchanged` | `no_history` | 32031 | 27 | 15 | 1 | 14 | 0.0150 |
| 2015 | `state_split` | `causal_quiet` | 35710 | 844 | 4194 | 726 | 3468 | 0.8649 |
| 2015 | `state_split` | `causal_active` | 2813 | 590 | 640 | 376 | 264 | 0.1320 |
| 2015 | `state_split` | `no_history` | 32031 | 27 | 15 | 1 | 14 | 0.0031 |
| 2016 | `control` | `causal_quiet` | 23499 | 101 | 84 | 35 | 49 | 0.4138 |
| 2016 | `control` | `causal_active` | 295 | 113 | 116 | 59 | 57 | 0.5714 |
| 2016 | `control` | `no_history` | 19348 | 0 | 3 | 0 | 3 | 0.0148 |
| 2016 | `refit_unchanged` | `causal_quiet` | 23499 | 101 | 84 | 35 | 49 | 0.4138 |
| 2016 | `refit_unchanged` | `causal_active` | 295 | 113 | 116 | 59 | 57 | 0.5714 |
| 2016 | `refit_unchanged` | `no_history` | 19348 | 0 | 3 | 0 | 3 | 0.0148 |
| 2016 | `state_split` | `causal_quiet` | 23499 | 101 | 745 | 72 | 673 | 0.8623 |
| 2016 | `state_split` | `causal_active` | 295 | 113 | 116 | 59 | 57 | 0.1343 |
| 2016 | `state_split` | `no_history` | 19348 | 0 | 3 | 0 | 3 | 0.0035 |
| 2017 | `control` | `causal_quiet` | 11653 | 101 | 46 | 31 | 15 | 0.2255 |
| 2017 | `control` | `causal_active` | 398 | 164 | 158 | 146 | 12 | 0.7745 |
| 2017 | `control` | `no_history` | 7792 | 0 | 0 | 0 | 0 | 0.0000 |
| 2017 | `refit_unchanged` | `causal_quiet` | 11653 | 101 | 46 | 31 | 15 | 0.2255 |
| 2017 | `refit_unchanged` | `causal_active` | 398 | 164 | 158 | 146 | 12 | 0.7745 |
| 2017 | `refit_unchanged` | `no_history` | 7792 | 0 | 0 | 0 | 0 | 0.0000 |
| 2017 | `state_split` | `causal_quiet` | 11653 | 101 | 365 | 65 | 300 | 0.6979 |
| 2017 | `state_split` | `causal_active` | 398 | 164 | 158 | 146 | 12 | 0.3021 |
| 2017 | `state_split` | `no_history` | 7792 | 0 | 0 | 0 | 0 | 0.0000 |
| 2022 | `control` | `causal_quiet` | 36590 | 1160 | 917 | 341 | 576 | 0.4105 |
| 2022 | `control` | `causal_active` | 3872 | 1030 | 1317 | 715 | 602 | 0.5895 |
| 2022 | `control` | `no_history` | 25131 | 0 | 0 | 0 | 0 | 0.0000 |
| 2022 | `refit_unchanged` | `causal_quiet` | 36590 | 1160 | 917 | 341 | 576 | 0.4105 |
| 2022 | `refit_unchanged` | `causal_active` | 3872 | 1030 | 1317 | 715 | 602 | 0.5895 |
| 2022 | `refit_unchanged` | `no_history` | 25131 | 0 | 0 | 0 | 0 | 0.0000 |
| 2022 | `state_split` | `causal_quiet` | 36590 | 1160 | 1713 | 471 | 1242 | 0.5653 |
| 2022 | `state_split` | `causal_active` | 3872 | 1030 | 1317 | 715 | 602 | 0.4347 |
| 2022 | `state_split` | `no_history` | 25131 | 0 | 0 | 0 | 0 | 0.0000 |
| 2023 | `control` | `causal_quiet` | 46160 | 2200 | 1667 | 664 | 1003 | 0.4478 |
| 2023 | `control` | `causal_active` | 8775 | 1891 | 2054 | 923 | 1131 | 0.5517 |
| 2023 | `control` | `no_history` | 42056 | 0 | 2 | 0 | 2 | 0.0005 |
| 2023 | `refit_unchanged` | `causal_quiet` | 46160 | 2200 | 1667 | 664 | 1003 | 0.4478 |
| 2023 | `refit_unchanged` | `causal_active` | 8775 | 1891 | 2054 | 923 | 1131 | 0.5517 |
| 2023 | `refit_unchanged` | `no_history` | 42056 | 0 | 2 | 0 | 2 | 0.0005 |
| 2023 | `state_split` | `causal_quiet` | 46160 | 2200 | 6260 | 1514 | 4746 | 0.7528 |
| 2023 | `state_split` | `causal_active` | 8775 | 1891 | 2054 | 923 | 1131 | 0.2470 |
| 2023 | `state_split` | `no_history` | 42056 | 0 | 2 | 0 | 2 | 0.0002 |

## Nedensel duruma göre pozitif diziler

Alarm katmanında kaçırılan pozitif diziler, dizinin ilk penceresindeki nedensel duruma göre.

| yıl | dizinin ilk penceresindeki nedensel durum | pozitif diziler | kaçırılan `control` | kaçırılan `refit_unchanged` | kaçırılan `state_split` |
| --- | --- | --- | --- | --- | --- |
| 2014 | `causal_quiet` | 53 | 44 | 44 | 46 |
| 2014 | `causal_active` | 24 | 14 | 14 | 14 |
| 2014 | `no_history` | 11 | 8 | 8 | 8 |
| 2015 | `causal_quiet` | 34 | 17 | 17 | 3 |
| 2015 | `causal_active` | 21 | 9 | 9 | 6 |
| 2015 | `no_history` | 2 | 1 | 1 | 1 |
| 2016 | `causal_quiet` | 6 | 3 | 3 | 0 |
| 2016 | `causal_active` | 2 | 0 | 0 | 0 |
| 2016 | `no_history` | 0 | 0 | 0 | 0 |
| 2017 | `causal_quiet` | 6 | 3 | 3 | 1 |
| 2017 | `causal_active` | 0 | 0 | 0 | 0 |
| 2017 | `no_history` | 0 | 0 | 0 | 0 |
| 2022 | `causal_quiet` | 46 | 26 | 26 | 17 |
| 2022 | `causal_active` | 26 | 6 | 6 | 5 |
| 2022 | `no_history` | 0 | 0 | 0 | 0 |
| 2023 | `causal_quiet` | 101 | 51 | 51 | 23 |
| 2023 | `causal_active` | 58 | 17 | 17 | 17 |
| 2023 | `no_history` | 0 | 0 | 0 | 0 |

## Saklı kontrole karşı kabul (betimleyici, asla okunmaz)

`config/activity-history-v2.json` yıllık birincil kabul koşulu. Aralıklar, aday eksi kontrol alarm kesinliği farkının
eşleştirilmiş HARP kümeli bootstrap'ıdır. İki aday da `all_year_primary` veya `cycle25_primary` koşulunu sağlamıyor.

| yıl | aday | kesinlik kontrolden yüksek | kaçırılan diziler kontrolden fazla değil | pencere duyarlılığı düşüşü en fazla 0.02 | birincil koşul sağlandı | kontrole göre kesinlik farkı %95 aralığı |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `refit_unchanged` | hayır | evet | evet | hayır | [0.0000, 0.0000] |
| 2014 | `state_split` | evet | hayır | evet | hayır | [-0.0037, 0.1400] |
| 2015 | `refit_unchanged` | hayır | evet | evet | hayır | [0.0000, 0.0000] |
| 2015 | `state_split` | hayır | evet | evet | hayır | [-0.4615, -0.1559] |
| 2016 | `refit_unchanged` | hayır | evet | evet | hayır | [0.0000, 0.0000] |
| 2016 | `state_split` | hayır | evet | evet | hayır | [-0.4914, 0.0545] |
| 2017 | `refit_unchanged` | hayır | evet | evet | hayır | [0.0000, 0.0000] |
| 2017 | `state_split` | hayır | evet | evet | hayır | [-0.6391, 0.1329] |
| 2022 | `refit_unchanged` | hayır | evet | evet | hayır | [0.0000, 0.0000] |
| 2022 | `state_split` | hayır | evet | evet | hayır | [-0.1381, -0.0445] |
| 2023 | `refit_unchanged` | hayır | evet | evet | hayır | [0.0000, 0.0000] |
| 2023 | `state_split` | hayır | evet | evet | hayır | [-0.1907, -0.0860] |

## Sıralama ve alarm yanlış pozitiflerinin kaynağı (betimleyici)

`state_split`, `refit_unchanged` olasılıklarını ve dolayısıyla AP değerini paylaşır. Kontrol duyarlılığındaki kesinlik,
değerlendirme etiketlerini kullanan ve asla dağıtılamayan, kâhin eşleştirmeli bir betimlemedir; bir skor değil bir alarm
durumu olan `state_split` için tanımlı değildir. `refit_unchanged` bu ölçüde saklı kontrolden 2014'te (0.6825 yerine
0.6846), 2017'de (0.8676 yerine 0.8762) ve 2022'de (0.4727 yerine 0.4752) ayrılıyor; bu kayıt #33 ile uyumludur, alarm
pencereleri ise aynıdır.

| yıl | kol | ortalama kesinlik | patlama yapan HARP içi AP | bölge AP | hiç patlamayan HARP'lardan alarm FP payı | pozitif pencereden 72 saat içindeki alarm FP payı | kontrol duyarlılığında kesinlik (kâhin) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 0.5015 | 0.5528 | 0.7600 | 0.1437 | 0.7063 | 0.6825 |
| 2014 | `refit_unchanged` | 0.5015 | 0.5528 | 0.7600 | 0.1437 | 0.7063 | 0.6846 |
| 2014 | `state_split` | 0.5015 | 0.5528 | 0.7600 | 0.1244 | 0.8311 | tanımsız |
| 2015 | `control` | 0.4823 | 0.5331 | 0.8264 | 0.0853 | 0.8249 | 0.5439 |
| 2015 | `refit_unchanged` | 0.4823 | 0.5331 | 0.8264 | 0.0853 | 0.8249 | 0.5439 |
| 2015 | `state_split` | 0.4823 | 0.5331 | 0.8264 | 0.5456 | 0.2955 | tanımsız |
| 2016 | `control` | 0.4060 | 0.4853 | 0.6333 | 0.2569 | 0.5688 | 0.4631 |
| 2016 | `refit_unchanged` | 0.4060 | 0.4853 | 0.6333 | 0.2569 | 0.5688 | 0.4631 |
| 2016 | `state_split` | 0.4060 | 0.4853 | 0.6333 | 0.5116 | 0.2810 | tanımsız |
| 2017 | `control` | 0.7975 | 0.8727 | 1.0000 | 0.1111 | 0.8889 | 0.8676 |
| 2017 | `refit_unchanged` | 0.7975 | 0.8727 | 1.0000 | 0.1111 | 0.8889 | 0.8762 |
| 2017 | `state_split` | 0.7975 | 0.8727 | 1.0000 | 0.7212 | 0.2788 | tanımsız |
| 2022 | `control` | 0.4622 | 0.4968 | 0.8315 | 0.0823 | 0.7139 | 0.4727 |
| 2022 | `refit_unchanged` | 0.4622 | 0.4968 | 0.8315 | 0.0823 | 0.7139 | 0.4752 |
| 2022 | `state_split` | 0.4622 | 0.4968 | 0.8315 | 0.1659 | 0.5537 | tanımsız |
| 2023 | `control` | 0.3626 | 0.4057 | 0.8655 | 0.1320 | 0.7561 | 0.4263 |
| 2023 | `refit_unchanged` | 0.3626 | 0.4057 | 0.8655 | 0.1320 | 0.7561 | 0.4263 |
| 2023 | `state_split` | 0.3626 | 0.4057 | 0.8655 | 0.3319 | 0.4872 | tanımsız |

## İzleme katmanı

İzleme katmanı ortak kalır; üç kol her yılda aynı izleme pencerelerini verir.

| yıl | kol | yedek | eşik | sakin eşik | TP | FP | FN | TN | duyarlılık | duyarlılık %95 aralığı | kesinlik | kesinlik %95 aralığı | doğruluk | her zaman negatif doğruluğu | alarm pencereleri | olay dizileri | olay dizisi kesinliği | alarm verilen pozitif diziler | kaçırılan / pozitif diziler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.0311 | - | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `refit_unchanged` | hayır | 0.0311 | - | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `state_split` | hayır | 0.0311 | - | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2015 | `control` | hayır | 0.0364 | - | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `refit_unchanged` | hayır | 0.0364 | - | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `state_split` | hayır | 0.0364 | - | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2016 | `control` | hayır | 0.0471 | - | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `refit_unchanged` | hayır | 0.0471 | - | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `state_split` | hayır | 0.0471 | - | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2017 | `control` | hayır | 0.0270 | - | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `refit_unchanged` | hayır | 0.0270 | - | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `state_split` | hayır | 0.0270 | - | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2022 | `control` | hayır | 0.0183 | - | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `refit_unchanged` | hayır | 0.0183 | - | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `state_split` | hayır | 0.0183 | - | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2023 | `control` | hayır | 0.0405 | - | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `refit_unchanged` | hayır | 0.0405 | - | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `state_split` | hayır | 0.0405 | - | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutulur; [zor negatif eğitimi](hard-negative-years-20261029.tr.md) raporundan kopyalandı
([HARP torbalaması](harp-bagging-20261212.tr.md) raporunda da gösterildiği gibi), yeniden hesaplanmadı: dondurulmuş
etiketlerde öğretmen modelin seçtiği zor negatiflere 3 ağırlığı, önceki yıl recall 0.95 eşikleri, yalnızca XGBoost
yeniden eğitildi. Bu farklı bir temel ve farklı bir katmandır; değerler yukarıdaki tablolarla asla birleştirilmez ve
onlarla karşılaştırılabilir değildir.

| yıl | kol | pencereler | pozitifler | precision | recall | FP | FN | eşik |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `baseline_unweighted` | 75228 | 2310 | 0.135905 | 0.945455 | 13886 | 126 | 0.011475 |
| 2014 | `hard_negative_weighted` | 75228 | 2310 | 0.140464 | 0.940260 | 13291 | 138 | 0.011643 |
| 2014 | `uniform_negative_matched_weight` | 75228 | 2310 | 0.132063 | 0.948052 | 14393 | 120 | 0.010818 |
| 2015 | `baseline_unweighted` | 69138 | 1355 | 0.105164 | 0.993358 | 11453 | 9 | 0.018839 |
| 2015 | `hard_negative_weighted` | 69138 | 1355 | 0.106261 | 0.997048 | 11363 | 4 | 0.019888 |
| 2015 | `uniform_negative_matched_weight` | 69138 | 1355 | 0.104511 | 0.993358 | 11533 | 9 | 0.018748 |
| 2016 | `baseline_unweighted` | 42987 | 181 | 0.071400 | 0.972376 | 2289 | 5 | 0.030831 |
| 2016 | `hard_negative_weighted` | 42987 | 181 | 0.076453 | 0.966851 | 2114 | 6 | 0.035959 |
| 2016 | `uniform_negative_matched_weight` | 42987 | 181 | 0.070683 | 0.972376 | 2314 | 5 | 0.030137 |
| 2017 | `baseline_unweighted` | 19529 | 253 | 0.155512 | 0.936759 | 1287 | 16 | 0.012000 |
| 2017 | `hard_negative_weighted` | 19529 | 253 | 0.149527 | 0.936759 | 1348 | 16 | 0.012829 |
| 2017 | `uniform_negative_matched_weight` | 19529 | 253 | 0.156229 | 0.936759 | 1280 | 16 | 0.012192 |
| 2022 | `baseline_unweighted` | 50756 | 421 | 0.039573 | 0.985748 | 10072 | 6 | 0.008994 |
| 2022 | `hard_negative_weighted` | 50756 | 421 | 0.039281 | 0.985748 | 10150 | 6 | 0.009074 |
| 2022 | `uniform_negative_matched_weight` | 50756 | 421 | 0.038778 | 0.985748 | 10287 | 6 | 0.008743 |
| 2023 | `baseline_unweighted` | 60366 | 781 | 0.103397 | 0.884763 | 5992 | 90 | 0.018203 |
| 2023 | `hard_negative_weighted` | 60366 | 781 | 0.097381 | 0.895006 | 6479 | 82 | 0.016408 |
| 2023 | `uniform_negative_matched_weight` | 60366 | 781 | 0.101536 | 0.888604 | 6141 | 87 | 0.017537 |

## Sınırlar

Daha önce incelenmiş yıllar: uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir. Fikir 2022 ve 2023
denetimlerinden doğdu ve durum tanımı onlardan alındı. Kontrol saklı hattır ve yeniden eğitilmedi; `refit_unchanged` tek
bir yeniden eğitim ve yeniden eğitim gürültüsünün tek bir çekilişidir ve `state_split` etkisi yalnızca ona karşı
yorumlanır (burada alarm pencereleri kontrolünkilere eşit). Nedensel durum SGAS yayın zamanlarına göre tahmin anındadır,
ama tahmin tarihindeki `NOAA_ARS` sonradan sabitlenen kesin JSOC eşlemesidir; `config/activity-history-v1.json`
içindeki gibi kabul edildi. `reg_mx_3d` son 75 saatte yayımlanan ürünlerde listelenen M/X olaylarını sayar, bu yüzden
`causal_quiet` kaçırılan dizi denetimindeki geriye dönük `first_event` grubu değildir. SGAS her patlamayı değil enerjik
olayları listeler ve arşivlenmiş metin ilk yayımlanan baytlardan farklı olabilir. Sakin eşik, kalibrasyon yılının
`causal_quiet` pozitif pencerelerine (2017 katmanında 101) ve sakin duyarlılığı aktif duyarlılığa eşitleyen tek bir
sabit kurala dayanır; bu boş sonuç başka yönlendirme kuralları, izleme katmanı ayrımı veya sakin bölge girdileri
hakkında bir şey söylemez ve bu sonuçlardan hiçbiri seçilemez. Ardışık saatlik pencereler 24 saatlerinin 23'ünde
örtüşür ve HARP'lar tekrar eder; bu yüzden sayımlar pencereler ve pozitif dizilerdir, asla bağımsız olaylar değildir ve
aralıklar HARP kümelidir. 2016 ve 2017'de az pozitif dizi (8 ve 6) ve geniş aralıklar var. Bootstrap aralıkları
olasılıkları ve eşikleri sabit tutar ve eğitim ile kalibrasyon belirsizliğini içermez. Yeniden etiketlenmiş etiketler NOAA
SGAS ve JSOC `NOAA_ARS` ile yapılan bir eşlemedir, kesin doğru değildir.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_quiet_state_threshold --config config/quiet-state-threshold-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/quiet-state-threshold-v1.json", "artifact": "artifacts/<new directory>"}'
```

Yapılandırma sha256 `ecd16922f21a997ed5c43d5f45c218e9916260cb1da42ae4afb85ee6eb51fbc8`; `phase1.json` sha256
`e22bb28b60a6f0680e4f7ff5d565d95ef3576cdfd25ca745af69f90a10d5e560`; `report.json` sha256
`e955c7e0135c633bfd24b97d4d9e6dfe513d6ffb28eab1c0016c7289555e05f6`. Yeni bir çıktı dizini kullanın; çalıştırıcı mevcut
bir dizinin üzerine yazmayı reddeder.
