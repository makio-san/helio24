# Benimsenen hatta alarm katmanında geç pozitif eğitim ağırlıkları (2026-12-07)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Temel 2026-11-12 tarihinde değişti, çünkü dondurulmuş
etiketler eşlenmiş 2022 ile 2023 arası M/X patlamalarının %30'undan azını kapsıyordu. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `L3_no_gain`, sonuç etiketi `result:no-gain`; kural herhangi bir sonuçtan önce
[`config/late-positive-weighting-v1.json`](../config/late-positive-weighting-v1.json) içinde donduruldu. Protokol bir
`acceptance_rule` taşıyor (`decision.late_positive_w3_goal_met_and_beats_uniform >= 1`); Hale `interpret_result`,
`artifacts/late_positive_weighting_20261207_r1` üzerinde gözlenen değer 0 ile `reject` döndürüyor. Sonuç bu karardır ve
dondurulmuş okuma onunla uyumludur: hiçbir aday kontrole karşı hedefi karşılamıyor, dolayısıyla `L2_reweighting_only` da
geçerli değil. Her eğitim pozitif koşusunun geç pozitif pencerelerine (koşunun başlangıcından 12 veya daha fazla saat
sonra) 3 ağırlığı vermek, dondurulmuş kurala göre alarm precision değerini yükseltmiyor; tüm eğitim pozitiflerinin eşit
toplamlı yeniden ağırlıklandırılması da yükseltmiyor.

- `late_positive_w3` yıllık birincil ölçütü yalnızca 2016 yılında karşılıyor (altı yılda); `uniform_positive_matched`
  2014 ve 2015 yıllarında karşılıyor. İkisi de `all_year_primary` veya `cycle25_primary` (2022 ve 2023) koşulunu
  karşılamıyor.
- `late_positive_w3` yalnızca 2016 ve 2017 yıllarında `uniform_positive_matched` adayını geçiyor. 2022'de alarm
  precision değeri daha yüksek (0.4685, karşısında 0.4552, eşli aralık [0.0014, 0.0264]), ancak bir pozitif koşu daha
  fazla kaçırıyor (72 koşuda 30, karşısında 29); 2014, 2015 ve 2023'te precision değeri daha yüksek değil.
- Kontrole karşı `late_positive_w3` alarm precision: 2015 ve 2016'da daha yüksek, 2014, 2017, 2022 ve 2023'te daha
  düşük. 2014'te daha çok alarm veriyor (pencere recall 0.3342, kontrol 0.2824; 88 pozitif koşuda 62 kaçırılan, kontrol
  66) ve precision daha düşük (0.6435, kontrol 0.6825). 2015'te precision daha yüksek (0.5604, kontrol 0.5439), ancak bir
  pozitif koşu daha fazla kaçırıyor (57 koşuda 28, kontrol 27).
- 25. döngü. 2022 yedek kural yılında alarm precision `late_positive_w3` için 0.4685, `uniform_positive_matched` için
  0.4552, kontrol için 0.4727; `late_positive_w3` daha az pozitif koşu kaçırıyor (72 koşuda 30, kontrol 32) ve 53 fazla
  yanlış pozitif pencere veriyor (1231, kontrol 1178). Kontrole karşı precision farkının eşli bootstrap aralığı
  `late_positive_w3` için [-0.0207, 0.0087], `uniform_positive_matched` için [-0.0321, -0.0075]. 2023'te precision 0.4214
  ve 0.4258, kontrol 0.4263; üçü de 159 pozitif koşunun 68 tanesini kaçırıyor; `late_positive_w3` pencere recall değeri
  0.4173, kontrol 0.3879.
- Aday eşikleri ağırlıklı skorlarla birlikte kayıyor. `late_positive_w3` alarm eşikleri 2015 dışındaki her yılda
  kontrolün eşiklerinin altında ve pencere recall değeri aynı beş yılda kontrolden yüksek; 2016 dışında daha yüksek
  recall daha düşük alarm precision ile birlikte geliyor. 2017'de iki aday da kontrolden çok daha düşük alarm eşikleri
  seçiyor (0.2955 ve 0.2644, kontrol 0.4145): alarm precision 0.8676 değerinden 0.7263 ve 0.6546 değerlerine düşerken 6
  pozitif koşudan bir tanesine daha alarm veriliyor. 2022 dışında hiçbir aday alarm eşiği yedek kural eşiği değil; 2022,
  kontrol ve iki aday için de alarm yedek kural yılıdır.
- İkincil, raporlanır ve değerlendirilmez: alarm precision kontrol ve iki aday için 2014, 2015 ve 2017 yıllarında en az
  0.50. 2016, 2022 ve 2023 her aday için 0.50'nin altında kalıyor.
- Betimleyici: `late_positive_w3` için patlamalı HARP içi AP 2022'de 0.4989 ve 2023'te 0.4112; kontrol için 0.4968 ve
  0.4057, `uniform_positive_matched` için 0.4940 ve 0.4059. Kontrolün alarm recall değerinde oracle ile eşlenmiş
  precision, altı yılın beşinde (2017 dışında) `late_positive_w3` için kontrolden yüksek, fark en çok 0.0463 (2014); bu
  ölçü değerlendirme etiketlerini kullanır, asla kullanıma alınamaz ve okumanın parçası değildir. Oyalanan (lingering)
  alarm yanlış pozitiflerinin payı `late_positive_w3` için 2022'de 0.3298 ve 2023'te 0.3485; kontrol için 0.3132 ve
  0.3305.

Sonuç: bu kanıta göre her koşunun geç pozitiflerine 3 eğitim ağırlığı vermek, benimsenen hattın önceki yıl eşiklerinde
daha yüksek alarm precision için bir yol değildir. Hiçbir model öne çıkarılmadı ve hiçbir alarm, eşik, çalışma noktası
veya pano ayarı değiştirilmedi. Çalıştırma, protokolün bütçesi olan 24 bileşen eğitimi kullandı ve hiçbir şey
indirmedi. Ayrılmış 2024 ile 2025 arası teste erişilmedi.

## Neden denendi

Fikir kaydı #22. Bir pozitif koşunun içinde en erken pozitif pencereler patlamadan 24 saate kadar öncedir ve komşu
negatif saatlere çok benzer; geç olanlar ise patlamaya en yakın olanlardır; birleşik kayıp hepsine aynı davranır.
[Ramak kala eğitim ağırlıkları](near-miss-weighting-20261126.tr.md) (okuma `N3_no_gain`), patlamalara yakın negatiflerin
ağırlığını artırmanın patlamalı HARP içi AP değerini değiştirmediğini buldu; [alarm soğuma süresi](alert-cooldown-20261125.tr.md)
(okuma `C3_no_gain`), oyalanmanın 2015, 2016, 2017, 2022 ve 2023'te en büyük alarm yanlış pozitif sınıfı olduğunu buldu.
[Yeniden etiketlenmiş 25. döngü teşhisi](cycle25-diagnostic-relabelled-20261112.tr.md), alarm katmanının bölgeyi
bulduğunu, bölgenin içindeki saatleri ise kötü sıraladığını gösterdi. Daha önceki hiçbir protokol pozitifleri pozitif
koşu içindeki yerlerine göre ağırlıklandırmadı.

## Ne çalıştırıldı

Protokol, #29 ile birleştirildiği haliyle tam olarak bir kez, `main` commit `a6e1c64` üzerinden çalıştırıldı: 2 aday,
6 yıl, 2 bileşen, 24 bileşen eğitimi, hiperparametre araması yok, 0 indirme. Kontrol kayıtlı hattır ve yeniden
eğitilmedi. Duvar saati süresi 250 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_late_positive_weighting --config config/late-positive-weighting-v1.json --output artifacts/late_positive_weighting_20261207_r1
```

| öğe | sha256 |
| --- | --- |
| `config/late-positive-weighting-v1.json` | `ba9c47447a154760d6808d05465b770f9dc8bebf87159fbd0c5571ddff6b17eb` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (kontrol) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (etiketler) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` (hat protokolü) | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` (temel tarifler) | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `artifacts/late_positive_weighting_20261207_r1/phase1.json` | `0388fc85e07400adcee8b201a1377e70830f73d0936f942bae56601c80cf3d28` |
| `artifacts/late_positive_weighting_20261207_r1/thresholds.json` | `25bf6b3a1c6a73915270c91f9bdef7dab740e22d3abbf1ab2c8d821be41ab79a` |
| `artifacts/late_positive_weighting_20261207_r1/weights.csv` | `18352b315a9534e4333920afe15efea9520982690e27ad18a39723ee406734e7` |
| `artifacts/late_positive_weighting_20261207_r1/results.csv` | `12f52dd4cf34665cffdb4a1c1f59899a771543d9118fa7745dd09552d3be66f1` |
| `artifacts/late_positive_weighting_20261207_r1/intervals.csv` | `03eadc5df1e4c0c093d7a1b735bc3444742fb11777860a7285878ec21174839b` |
| `artifacts/late_positive_weighting_20261207_r1/report.json` | `76fddf5ec34d9b4bc23df636ebc621f12af5cf664e82c4f95b3e07469e64f75b` |

Çalıştırmadan önce protokolün adını verdiği her girdi sha256 değeriyle karşılaştırıldı: tablo raporu, kontrol raporu,
iki hat protokolü ve kontrolün yıllık `predictions.parquet` ile `thresholds.json` dosyaları (kontrol raporunun
`artifact_hashes` alanına karşı). `models.joblib` hiç açılmadı. Çalıştırıcı her katın eğitim popülasyonunu, eğitim
pozitif koşularını ve geç pozitiflerini yeniden hesapladı ve protokoldeki değerlere eşit buldu. Eşikler, ağırlıklar ve
aday olasılıkları, herhangi bir değerlendirme etiketi okunmadan önce yazıldı ve özetlendi (`phase1.json`);
değerlendirmeden sonra da kayıtlı özetleri taşıyordu. Kontrol olasılıklarının yanında kayıtlı hedef, her değerlendirme
penceresinde tablo etiketine eşittir.

## Yöntem

Popülasyon: benimsenen hattın değerlendirme pencereleri, HARP ve saat başına bir pencere; yıllar 2014, 2015, 2016, 2017,
2022 ve 2023. 2018 ile 2021 arası yıllar benimsenen hat tarafından atlanır ve dışarıda kalır. 2022, kontrolün alarm
yedek kural yılıdır: kayıtlı alarm eşiği `config/walk-forward-v2.json` yedek kuralından gelir. Her adayın kendi alarm
eşiğinin yedek kural işareti her tabloda verilir.

Adaylar. `control`: `artifacts/walk_forward_v2_20261112_r1` içindeki kayıtlı topluluk olasılıkları ile kayıtlı yıllık
izleme ve alarm eşikleri; yeniden eğitilmez. `late_positive_w3`: değişmeyen `walk-forward-v1` tariflerinin 96 SHARP
özeti üzerinde yeniden eğitimi; pozitif koşusunun başlangıcından 12 veya daha fazla saat sonra olan her eğitim pozitifi
örnek ağırlığı 3, diğer her eğitim satırı ağırlık 1 alır. `uniform_positive_matched`: aynı yeniden eğitim; her eğitim
pozitifi kendi katının `1 + 2 * late_positives / train_positives` ağırlığını, negatifler ağırlık 1 alır; böylece toplam
pozitif ağırlığı `late_positive_w3` ile eşittir ve yalnızca ek ağırlığın yerleşimi farklıdır. Bu, ağırlık kontrolüdür.

Pozitif koşu, bir HARP'ın tahmin zamanları birer saat arayla ardışık olan pozitif eğitim pencerelerinin en geniş
grubudur; bir pozitif pencerenin konumu, koşusunun ilk penceresinden bu yana geçen saat sayısıdır. Koşu üyeliği ve
konumu, `helio24.walk_forward.annual_fold` sınır pencerelerini ayıkladıktan sonra, yalnızca eğitim rolünün satırlarını
ve etiketlerini kullanır; negatif bir pencere, eksik bir saat veya eğitim rolünün kenarı bir koşuyu bitirir. Koşu
konumu asla bir model girdisi değildir. Ağırlık her bileşenin son kestiricisine (lojistik regresyon ve XGBoost)
verilir; eksik değer doldurucu, ölçekleyici, önceki yıl üzerindeki sigmoid kalibrasyon, eşik seçimi ve her ölçü
ağırlıksızdır. Topluluk 0.45 lojistik ve 0.55 XGBoost'tur. Aday ve yıl başına izleme eşiği (önceki yıl pencere recall
0.90) ve alarm eşiği (önceki yıl precision 0.50, recall tabanı 0.10, yedek kural işareti) kalibrasyon yılı olasılıkları
üzerinde seçilir; dolayısıyla her aday kendi önceki yıl eşiklerinde değerlendirilir.

Kabul ölçütü, [`config/activity-history-v2.json`](../config/activity-history-v2.json) ile aynıdır: bir aday, alarm precision
değeri kontrolden yüksekse, kaçırdığı pozitif koşular kontrolden fazla değilse ve pencere recall değeri en çok 0.02
düşüyorsa yıllık birincil ölçütü karşılar. `all_year_primary`: bu altı yılın hepsinde geçerlidir. `cycle25_primary`: hem
2022 hem 2023'te geçerlidir. Bir aday, `all_year_primary` geçerliyse veya `cycle25_primary` geçerliyse ve precision
farkının eşli HARP kümeli bootstrap aralığının (1000 çekim, tohum 24, yüzde 2.5 ve 97.5 çeyreklikleri) alt sınırı hem
2022 hem 2023'te 0'ın üstündeyse kontrole karşı hedefi karşılar. Bir yılda `late_positive_w3`, yıllık birincil ölçüt
kontrolün yerine `uniform_positive_matched` konduğunda geçerliyse `uniform_positive_matched` adayını geçer.

Okuma kuralı, bu sırayla uygulanır: `late_positive_w3` kontrole karşı hedefi bir yoldan karşılıyorsa ve o yolun her
yılında `uniform_positive_matched` adayını geçiyorsa `L1_late_positive_helps`; değilse `late_positive_w3` veya
`uniform_positive_matched` kontrole karşı hedefi karşılıyorsa `L2_reweighting_only`; değilse `L3_no_gain`.

Sayılar örtüşen saatlik pencerelerdir. Pozitif koşu, bir HARP'ın bitişik pozitif pencereler grubudur. Hiçbiri bağımsız
bir olay değildir.

## Eğitim ağırlıkları

Yalnızca eğitim rolünün etiket sayıları. Geç pay `late_positives / train_positives` değeridir. Negatifler, kalibrasyon
ve değerlendirme satırları her zaman 1.0 ağırlığındadır.

| yıl | eğitim satırları | eğitim pozitifleri | eğitim negatifleri | eğitim pozitif koşuları | geç pozitifler | pozitifler içinde geç pay | patlamalı eğitim HARP sayısı | geç pozitif ağırlığı | tekdüze pozitif ağırlığı | toplam pozitif ağırlığı `late_positive_w3` | toplam pozitif ağırlığı `uniform_positive_matched` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 150935 | 3161 | 147774 | 103 | 1991 | 0.6299 | 60 | 3.0 | 2.259728 | 7143.0 | 7143.0 |
| 2015 | 228635 | 4616 | 224019 | 156 | 2834 | 0.6140 | 93 | 3.0 | 2.227903 | 10284.0 | 10284.0 |
| 2016 | 307980 | 7129 | 300851 | 245 | 4338 | 0.6085 | 138 | 3.0 | 2.217001 | 15805.0 | 15805.0 |
| 2017 | 379962 | 8638 | 371324 | 304 | 5195 | 0.6014 | 167 | 3.0 | 2.202825 | 19028.0 | 19028.0 |
| 2022 | 466206 | 9141 | 457065 | 319 | 5527 | 0.6046 | 174 | 3.0 | 2.209277 | 20195.0 | 20195.0 |
| 2023 | 496391 | 9518 | 486873 | 335 | 5720 | 0.6010 | 186 | 3.0 | 2.201933 | 20958.0 | 20958.0 |

## Alarm katmanı

Precision, ulaşılan pencere recall değeri ve kaçırılan pozitif koşularla birlikte verilir. Aralıklar her adayın HARP
kümeli bootstrap aralıklarıdır. `yedek kural`, yedek kuralla seçilmiş bir alarm eşiğini işaretler.

| yıl | aday | yedek kural | alarm eşiği | TP | FP | FN | TN | recall | recall %95 aralığı | precision | precision %95 aralığı | accuracy | hep-negatif accuracy | alarm pencereleri | alarm verilen pozitif koşular | kaçırılan / pozitif koşu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.4627 | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 22 | 66/88 |
| 2014 | `late_positive_w3` | hayır | 0.3929 | 814 | 451 | 1622 | 75464 | 0.3342 | [0.1433, 0.4927] | 0.6435 | [0.4185, 0.8043] | 0.9735 | 0.9689 | 1265 | 26 | 62/88 |
| 2014 | `uniform_positive_matched` | hayır | 0.4587 | 713 | 306 | 1723 | 75609 | 0.2927 | [0.1065, 0.4556] | 0.6997 | [0.4581, 0.8518] | 0.9741 | 0.9689 | 1019 | 23 | 65/88 |
| 2015 | `control` | hayır | 0.2631 | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 30 | 27/57 |
| 2015 | `late_positive_w3` | hayır | 0.2634 | 538 | 422 | 923 | 68671 | 0.3682 | [0.1635, 0.5284] | 0.5604 | [0.3329, 0.7273] | 0.9809 | 0.9793 | 960 | 29 | 28/57 |
| 2015 | `uniform_positive_matched` | hayır | 0.2596 | 570 | 447 | 891 | 68646 | 0.3901 | [0.1853, 0.5451] | 0.5605 | [0.3501, 0.7272] | 0.9810 | 0.9793 | 1017 | 31 | 26/57 |
| 2016 | `control` | hayır | 0.2564 | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 5 | 3/8 |
| 2016 | `late_positive_w3` | hayır | 0.2516 | 99 | 109 | 115 | 42819 | 0.4626 | [0.0000, 0.8276] | 0.4760 | [0.0000, 0.6585] | 0.9948 | 0.9950 | 208 | 6 | 2/8 |
| 2016 | `uniform_positive_matched` | hayır | 0.2600 | 91 | 107 | 123 | 42821 | 0.4252 | [0.0000, 0.8736] | 0.4596 | [0.0000, 0.5876] | 0.9947 | 0.9950 | 198 | 5 | 3/8 |
| 2017 | `control` | hayır | 0.4145 | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 3 | 3/6 |
| 2017 | `late_positive_w3` | hayır | 0.2955 | 199 | 75 | 66 | 19503 | 0.7509 | [0.1628, 0.9363] | 0.7263 | [0.0000, 0.9384] | 0.9929 | 0.9866 | 274 | 4 | 2/6 |
| 2017 | `uniform_positive_matched` | hayır | 0.2644 | 199 | 105 | 66 | 19473 | 0.7509 | [0.1395, 0.9427] | 0.6546 | [0.0000, 0.9024] | 0.9914 | 0.9866 | 304 | 4 | 2/6 |
| 2022 | `control` | evet | 0.1570 | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 40 | 32/72 |
| 2022 | `late_positive_w3` | evet | 0.1500 | 1085 | 1231 | 1105 | 62172 | 0.4954 | [0.3370, 0.6178] | 0.4685 | [0.3454, 0.5960] | 0.9644 | 0.9666 | 2316 | 42 | 30/72 |
| 2022 | `uniform_positive_matched` | evet | 0.1494 | 1103 | 1320 | 1087 | 62083 | 0.5037 | [0.3464, 0.6263] | 0.4552 | [0.3340, 0.5784] | 0.9633 | 0.9666 | 2423 | 43 | 29/72 |
| 2023 | `control` | hayır | 0.2689 | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 91 | 68/159 |
| 2023 | `late_positive_w3` | hayır | 0.2617 | 1707 | 2344 | 2384 | 90556 | 0.4173 | [0.3160, 0.4933] | 0.4214 | [0.3475, 0.5014] | 0.9513 | 0.9578 | 4051 | 91 | 68/159 |
| 2023 | `uniform_positive_matched` | hayır | 0.2710 | 1599 | 2156 | 2492 | 90744 | 0.3909 | [0.2921, 0.4694] | 0.4258 | [0.3470, 0.5078] | 0.9521 | 0.9578 | 3755 | 91 | 68/159 |

## Kabul

`precision farkı` aday eksi kontroldür. `recall düşüşü` kontrol recall eksi aday recall değeridir; negatif değer
kazançtır. Aralık, precision farkının eşli HARP kümeli bootstrap aralığıdır. 2017'de kontrole karşı 1000 çekimin 982
tanesi kullanılabildi (kontrolün veya adayın hiç alarm penceresi olmayan bir çekim atlanır).

| yıl | aday | kontrol yedek kural | aday yedek kural | kontrol precision | aday precision | precision farkı | fark %95 aralığı | kullanılan bootstrap çekimi | recall düşüşü | kontrol kaçırılan koşu | aday kaçırılan koşu | precision daha yüksek | kaçırılan koşu daha fazla değil | recall düşüşü en çok 0.02 | yıllık birincil ölçüt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `late_positive_w3` | hayır | hayır | 0.6825 | 0.6435 | -0.0391 | [-0.0739, 0.0070] | 1000 | -0.0517 | 66 | 62 | hayır | evet | evet | hayır |
| 2014 | `uniform_positive_matched` | hayır | hayır | 0.6825 | 0.6997 | 0.0172 | [0.0030, 0.0352] | 1000 | -0.0103 | 66 | 65 | evet | evet | evet | evet |
| 2015 | `late_positive_w3` | hayır | hayır | 0.5439 | 0.5604 | 0.0165 | [-0.0100, 0.0343] | 1000 | 0.0048 | 27 | 28 | evet | hayır | evet | hayır |
| 2015 | `uniform_positive_matched` | hayır | hayır | 0.5439 | 0.5605 | 0.0166 | [-0.0053, 0.0407] | 1000 | -0.0171 | 27 | 26 | evet | evet | evet | evet |
| 2016 | `late_positive_w3` | hayır | hayır | 0.4631 | 0.4760 | 0.0129 | [-0.0084, 0.0839] | 1000 | -0.0234 | 3 | 2 | evet | evet | evet | evet |
| 2016 | `uniform_positive_matched` | hayır | hayır | 0.4631 | 0.4596 | -0.0035 | [-0.0798, 0.0179] | 1000 | 0.0140 | 3 | 3 | hayır | evet | evet | hayır |
| 2017 | `late_positive_w3` | hayır | hayır | 0.8676 | 0.7263 | -0.1414 | [-0.2757, 0.1505] | 982 | -0.0830 | 3 | 2 | hayır | evet | evet | hayır |
| 2017 | `uniform_positive_matched` | hayır | hayır | 0.8676 | 0.6546 | -0.2130 | [-0.3819, 0.1048] | 982 | -0.0830 | 3 | 2 | hayır | evet | evet | hayır |
| 2022 | `late_positive_w3` | evet | evet | 0.4727 | 0.4685 | -0.0042 | [-0.0207, 0.0087] | 1000 | -0.0132 | 32 | 30 | hayır | evet | evet | hayır |
| 2022 | `uniform_positive_matched` | evet | evet | 0.4727 | 0.4552 | -0.0175 | [-0.0321, -0.0075] | 1000 | -0.0215 | 32 | 29 | hayır | evet | evet | hayır |
| 2023 | `late_positive_w3` | hayır | hayır | 0.4263 | 0.4214 | -0.0049 | [-0.0187, 0.0083] | 1000 | -0.0293 | 68 | 68 | hayır | evet | evet | hayır |
| 2023 | `uniform_positive_matched` | hayır | hayır | 0.4263 | 0.4258 | -0.0004 | [-0.0118, 0.0108] | 1000 | -0.0029 | 68 | 68 | hayır | evet | evet | hayır |

`late_positive_w3` ile `uniform_positive_matched` karşılaştırması: aynı üç koşul, kontrolün yerine
`uniform_positive_matched` konarak. Aralık betimleyicidir.

| yıl | `uniform_positive_matched` yedek kural | `late_positive_w3` yedek kural | `uniform_positive_matched` precision | `late_positive_w3` precision | precision farkı | fark %95 aralığı | kullanılan bootstrap çekimi | recall düşüşü | `uniform_positive_matched` kaçırılan koşu | `late_positive_w3` kaçırılan koşu | precision daha yüksek | kaçırılan koşu daha fazla değil | recall düşüşü en çok 0.02 | `uniform_positive_matched` adayını geçiyor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | hayır | hayır | 0.6997 | 0.6435 | -0.0562 | [-0.0917, -0.0128] | 1000 | -0.0415 | 65 | 62 | hayır | evet | evet | hayır |
| 2015 | hayır | hayır | 0.5605 | 0.5604 | -0.0001 | [-0.0326, 0.0191] | 1000 | 0.0219 | 26 | 28 | hayır | hayır | hayır | hayır |
| 2016 | hayır | hayır | 0.4596 | 0.4760 | 0.0164 | [-0.0237, 0.1500] | 1000 | -0.0374 | 3 | 2 | evet | evet | evet | evet |
| 2017 | hayır | hayır | 0.6546 | 0.7263 | 0.0717 | [0.0000, 0.1105] | 1000 | 0.0000 | 2 | 2 | evet | evet | evet | evet |
| 2022 | evet | evet | 0.4552 | 0.4685 | 0.0133 | [0.0014, 0.0264] | 1000 | 0.0082 | 29 | 30 | evet | hayır | evet | hayır |
| 2023 | hayır | hayır | 0.4258 | 0.4214 | -0.0045 | [-0.0190, 0.0104] | 1000 | -0.0264 | 68 | 68 | hayır | evet | evet | hayır |

| aday | yıllık birincil ölçütü karşılayan yıllar | all_year_primary | cycle25_primary | 2022 ve 2023 için bootstrap alt sınırı 0 üstünde | kontrole karşı hedef karşılandı | `uniform_positive_matched` adayını geçtiği yıllar | alarm yedek kural yılları | alarm precision en az 0.50 olan yıllar (ikincil) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  |  | 2022 | 2014, 2015, 2017 |
| `late_positive_w3` | 2016 | hayır | hayır | hayır | hayır | 2016, 2017 | 2022 | 2014, 2015, 2017 |
| `uniform_positive_matched` | 2014, 2015 | hayır | hayır | hayır | hayır |  | 2022 | 2014, 2015, 2017 |

## Sıralama ve alarm yanlış pozitiflerinin kaynağı (betimleyici)

Raporlanır, değerlendirilmez. Average precision, bölge AP ve patlamalı HARP içi AP bir eşiğe bağlı değildir. Yanlış
pozitif payları her adayın kendi alarm eşiğinde alınır. `kontrol recall değerinde precision`, adayın, kontrolün alarm
recall değerini veren değerlendirme yılı eşiğindeki precision değeridir: değerlendirme etiketlerini kullanan, oracle ile
eşlenmiş bir betimlemedir ve asla kullanıma alınamaz.

| yıl | aday | yedek kural | average precision | bölge AP | patlamalı HARP içi AP | alarm FP pencereleri | hiç patlamayan HARP kaynaklı alarm FP payı | pozitif pencereye 72 saat içindeki alarm FP payı | kontrol alarm recall | kontrol recall değerinde precision (oracle) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.5015 | 0.7600 | 0.5528 | 320 | 0.1437 | 0.7063 | 0.2824 | 0.6825 |
| 2014 | `late_positive_w3` | hayır | 0.5078 | 0.7680 | 0.5601 | 451 | 0.1175 | 0.7428 | 0.2824 | 0.7288 |
| 2014 | `uniform_positive_matched` | hayır | 0.5094 | 0.7674 | 0.5607 | 306 | 0.1536 | 0.7157 | 0.2824 | 0.7130 |
| 2015 | `control` | hayır | 0.4823 | 0.8264 | 0.5331 | 457 | 0.0853 | 0.8249 | 0.3730 | 0.5439 |
| 2015 | `late_positive_w3` | hayır | 0.4947 | 0.8304 | 0.5432 | 422 | 0.0853 | 0.8152 | 0.3730 | 0.5578 |
| 2015 | `uniform_positive_matched` | hayır | 0.4822 | 0.8223 | 0.5317 | 447 | 0.0671 | 0.8277 | 0.3730 | 0.5659 |
| 2016 | `control` | hayır | 0.4060 | 0.6333 | 0.4853 | 109 | 0.2569 | 0.5688 | 0.4393 | 0.4631 |
| 2016 | `late_positive_w3` | hayır | 0.4144 | 0.6875 | 0.4944 | 109 | 0.2477 | 0.5688 | 0.4393 | 0.4747 |
| 2016 | `uniform_positive_matched` | hayır | 0.4129 | 0.5375 | 0.4947 | 107 | 0.2523 | 0.5701 | 0.4393 | 0.4631 |
| 2017 | `control` | hayır | 0.7975 | 1.0000 | 0.8727 | 27 | 0.1111 | 0.8889 | 0.6679 | 0.8676 |
| 2017 | `late_positive_w3` | hayır | 0.7990 | 1.0000 | 0.8695 | 75 | 0.4667 | 0.5067 | 0.6679 | 0.8634 |
| 2017 | `uniform_positive_matched` | hayır | 0.7902 | 1.0000 | 0.8684 | 105 | 0.5810 | 0.4095 | 0.6679 | 0.8429 |
| 2022 | `control` | evet | 0.4622 | 0.8315 | 0.4968 | 1178 | 0.0823 | 0.7139 | 0.4822 | 0.4727 |
| 2022 | `late_positive_w3` | evet | 0.4649 | 0.8341 | 0.4989 | 1231 | 0.0934 | 0.6954 | 0.4822 | 0.4802 |
| 2022 | `uniform_positive_matched` | evet | 0.4602 | 0.8391 | 0.4940 | 1320 | 0.0932 | 0.6955 | 0.4822 | 0.4767 |
| 2023 | `control` | hayır | 0.3626 | 0.8655 | 0.4057 | 2136 | 0.1320 | 0.7561 | 0.3879 | 0.4263 |
| 2023 | `late_positive_w3` | hayır | 0.3673 | 0.8677 | 0.4112 | 2344 | 0.1374 | 0.7462 | 0.3879 | 0.4406 |
| 2023 | `uniform_positive_matched` | hayır | 0.3621 | 0.8678 | 0.4059 | 2156 | 0.1317 | 0.7505 | 0.3879 | 0.4267 |

Alarm yanlış pozitiflerinin yön payları (72 saat, `scripts.audit_alert_cooldown.direction_classes`) ve alarm verilen bir
pozitif koşunun başlangıcından ilk alarm penceresine kadar geçen alarm gecikmesi, her adayın kendi alarm eşiğinde.
Paylar, satırın alarm yanlış pozitif pencerelerinin kesirleridir.

| yıl | aday | yedek kural | `early` | `lingering` | `between` | `flaring_harp_other` | `never_flaring_harp` | medyan alarm gecikmesi (saat) | en büyük alarm gecikmesi (saat) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.1969 | 0.1875 | 0.3219 | 0.1500 | 0.1437 | 1.5 | 28.0 |
| 2014 | `late_positive_w3` | hayır | 0.1663 | 0.2173 | 0.3592 | 0.1397 | 0.1175 | 0.0 | 28.0 |
| 2014 | `uniform_positive_matched` | hayır | 0.1961 | 0.1699 | 0.3497 | 0.1307 | 0.1536 | 0.0 | 28.0 |
| 2015 | `control` | hayır | 0.1860 | 0.3873 | 0.2516 | 0.0897 | 0.0853 | 0.0 | 30.0 |
| 2015 | `late_positive_w3` | hayır | 0.1706 | 0.3768 | 0.2678 | 0.0995 | 0.0853 | 0.0 | 30.0 |
| 2015 | `uniform_positive_matched` | hayır | 0.1924 | 0.3960 | 0.2394 | 0.1051 | 0.0671 | 0.0 | 19.0 |
| 2016 | `control` | hayır | 0.0000 | 0.4862 | 0.0826 | 0.1743 | 0.2569 | 1.0 | 14.0 |
| 2016 | `late_positive_w3` | hayır | 0.0000 | 0.4862 | 0.0826 | 0.1835 | 0.2477 | 2.5 | 26.0 |
| 2016 | `uniform_positive_matched` | hayır | 0.0000 | 0.4860 | 0.0841 | 0.1776 | 0.2523 | 3.0 | 14.0 |
| 2017 | `control` | hayır | 0.0000 | 0.8889 | 0.0000 | 0.0000 | 0.1111 | 2.0 | 21.0 |
| 2017 | `late_positive_w3` | hayır | 0.0133 | 0.4933 | 0.0000 | 0.0267 | 0.4667 | 2.0 | 20.0 |
| 2017 | `uniform_positive_matched` | hayır | 0.0476 | 0.3619 | 0.0000 | 0.0095 | 0.5810 | 2.0 | 20.0 |
| 2022 | `control` | evet | 0.1528 | 0.3132 | 0.2479 | 0.2037 | 0.0823 | 0.0 | 35.0 |
| 2022 | `late_positive_w3` | evet | 0.1373 | 0.3298 | 0.2283 | 0.2112 | 0.0934 | 0.0 | 30.0 |
| 2022 | `uniform_positive_matched` | evet | 0.1492 | 0.3144 | 0.2318 | 0.2114 | 0.0932 | 0.0 | 30.0 |
| 2023 | `control` | hayır | 0.2289 | 0.3305 | 0.1966 | 0.1119 | 0.1320 | 0.0 | 44.0 |
| 2023 | `late_positive_w3` | hayır | 0.2048 | 0.3485 | 0.1928 | 0.1165 | 0.1374 | 0.0 | 43.0 |
| 2023 | `uniform_positive_matched` | hayır | 0.2129 | 0.3451 | 0.1925 | 0.1178 | 0.1317 | 1.0 | 32.0 |

## İzleme katmanı

Her aday kendi önceki yıl izleme eşiğinde (önceki yılda pencere recall 0.90). Hiçbir izleme eşiği yedek kural eşiği
değildir.

| yıl | aday | yedek kural | izleme eşiği | TP | FP | FN | TN | recall | recall %95 aralığı | precision | precision %95 aralığı | accuracy | hep-negatif accuracy | alarm pencereleri | alarm verilen pozitif koşular | kaçırılan / pozitif koşu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.0311 | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 82 | 6/88 |
| 2014 | `late_positive_w3` | hayır | 0.0281 | 2178 | 9718 | 258 | 66197 | 0.8941 | [0.8270, 0.9429] | 0.1831 | [0.1265, 0.2480] | 0.8727 | 0.9689 | 11896 | 83 | 5/88 |
| 2014 | `uniform_positive_matched` | hayır | 0.0302 | 2164 | 9290 | 272 | 66625 | 0.8883 | [0.8133, 0.9399] | 0.1889 | [0.1293, 0.2550] | 0.8780 | 0.9689 | 11454 | 82 | 6/88 |
| 2015 | `control` | hayır | 0.0364 | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 56 | 1/57 |
| 2015 | `late_positive_w3` | hayır | 0.0300 | 1401 | 9676 | 60 | 59417 | 0.9589 | [0.8967, 0.9971] | 0.1265 | [0.0767, 0.1797] | 0.8620 | 0.9793 | 11077 | 56 | 1/57 |
| 2015 | `uniform_positive_matched` | hayır | 0.0368 | 1390 | 7744 | 71 | 61349 | 0.9514 | [0.8828, 0.9962] | 0.1522 | [0.0941, 0.2107] | 0.8892 | 0.9793 | 9134 | 56 | 1/57 |
| 2016 | `control` | hayır | 0.0471 | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 8 | 0/8 |
| 2016 | `late_positive_w3` | hayır | 0.0462 | 200 | 1755 | 14 | 41173 | 0.9346 | [0.4545, 1.0000] | 0.1023 | [0.0000, 0.1880] | 0.9590 | 0.9950 | 1955 | 8 | 0/8 |
| 2016 | `uniform_positive_matched` | hayır | 0.0470 | 201 | 1744 | 13 | 41184 | 0.9393 | [0.4545, 1.0000] | 0.1033 | [0.0000, 0.1880] | 0.9593 | 0.9950 | 1945 | 8 | 0/8 |
| 2017 | `control` | hayır | 0.0270 | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 5 | 1/6 |
| 2017 | `late_positive_w3` | hayır | 0.0236 | 243 | 1065 | 22 | 18513 | 0.9170 | [0.7692, 1.0000] | 0.1858 | [0.0000, 0.4573] | 0.9452 | 0.9866 | 1308 | 5 | 1/6 |
| 2017 | `uniform_positive_matched` | hayır | 0.0251 | 242 | 1070 | 23 | 18508 | 0.9132 | [0.7692, 1.0000] | 0.1845 | [0.0000, 0.4612] | 0.9449 | 0.9866 | 1312 | 5 | 1/6 |
| 2022 | `control` | hayır | 0.0183 | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 67 | 5/72 |
| 2022 | `late_positive_w3` | hayır | 0.0172 | 2048 | 12318 | 142 | 51085 | 0.9352 | [0.8746, 0.9757] | 0.1426 | [0.0989, 0.1916] | 0.8100 | 0.9666 | 14366 | 68 | 4/72 |
| 2022 | `uniform_positive_matched` | hayır | 0.0187 | 2024 | 11641 | 166 | 51762 | 0.9242 | [0.8519, 0.9718] | 0.1481 | [0.1028, 0.2007] | 0.8200 | 0.9666 | 13665 | 67 | 5/72 |
| 2023 | `control` | hayır | 0.0405 | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 149 | 10/159 |
| 2023 | `late_positive_w3` | hayır | 0.0378 | 3716 | 16665 | 375 | 76235 | 0.9083 | [0.8521, 0.9499] | 0.1823 | [0.1475, 0.2169] | 0.8243 | 0.9578 | 20381 | 149 | 10/159 |
| 2023 | `uniform_positive_matched` | hayır | 0.0397 | 3706 | 15911 | 385 | 76989 | 0.9059 | [0.8501, 0.9458] | 0.1889 | [0.1527, 0.2251] | 0.8320 | 0.9578 | 19617 | 149 | 10/159 |

İzleme katmanı accuracy değeri her aday için her yıl hep-negatif accuracy değerinin altındadır.

## Seçilen eşikler

Herhangi bir değerlendirme etiketi okunmadan önce kalibrasyon yılı olasılıkları üzerinde seçildi. `önceki yıl recall`
ve `önceki yıl precision`, seçilen eşikteki kalibrasyon yılı değerleridir.

| yıl | aday | katman | eşik | önceki yıl recall | önceki yıl precision | yedek kural |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `watch` | 0.0311 |  |  | hayır |
| 2014 | `control` | `alert` | 0.4627 | 0.1326 | 0.5000 | hayır |
| 2014 | `late_positive_w3` | `watch` | 0.0281 |  |  | hayır |
| 2014 | `late_positive_w3` | `alert` | 0.3929 | 0.1897 | 0.5000 | hayır |
| 2014 | `uniform_positive_matched` | `watch` | 0.0302 |  |  | hayır |
| 2014 | `uniform_positive_matched` | `alert` | 0.4587 | 0.1381 | 0.5000 | hayır |
| 2015 | `control` | `watch` | 0.0364 |  |  | hayır |
| 2015 | `control` | `alert` | 0.2631 | 0.4906 | 0.5000 | hayır |
| 2015 | `late_positive_w3` | `watch` | 0.0300 |  |  | hayır |
| 2015 | `late_positive_w3` | `alert` | 0.2634 | 0.4840 | 0.5000 | hayır |
| 2015 | `uniform_positive_matched` | `watch` | 0.0368 |  |  | hayır |
| 2015 | `uniform_positive_matched` | `alert` | 0.2596 | 0.4934 | 0.5000 | hayır |
| 2016 | `control` | `watch` | 0.0471 |  |  | hayır |
| 2016 | `control` | `alert` | 0.2564 | 0.4969 | 0.5000 | hayır |
| 2016 | `late_positive_w3` | `watch` | 0.0462 |  |  | hayır |
| 2016 | `late_positive_w3` | `alert` | 0.2516 | 0.5216 | 0.5000 | hayır |
| 2016 | `uniform_positive_matched` | `watch` | 0.0470 |  |  | hayır |
| 2016 | `uniform_positive_matched` | `alert` | 0.2600 | 0.4990 | 0.5000 | hayır |
| 2017 | `control` | `watch` | 0.0270 |  |  | hayır |
| 2017 | `control` | `alert` | 0.4145 | 0.2196 | 0.5000 | hayır |
| 2017 | `late_positive_w3` | `watch` | 0.0236 |  |  | hayır |
| 2017 | `late_positive_w3` | `alert` | 0.2955 | 0.3738 | 0.5000 | hayır |
| 2017 | `uniform_positive_matched` | `watch` | 0.0251 |  |  | hayır |
| 2017 | `uniform_positive_matched` | `alert` | 0.2644 | 0.3879 | 0.5000 | hayır |
| 2022 | `control` | `watch` | 0.0183 |  |  | hayır |
| 2022 | `control` | `alert` | 0.1570 | 0.2361 | 0.1996 | evet |
| 2022 | `late_positive_w3` | `watch` | 0.0172 |  |  | hayır |
| 2022 | `late_positive_w3` | `alert` | 0.1500 | 0.2546 | 0.1920 | evet |
| 2022 | `uniform_positive_matched` | `watch` | 0.0187 |  |  | hayır |
| 2022 | `uniform_positive_matched` | `alert` | 0.1494 | 0.2573 | 0.1936 | evet |
| 2023 | `control` | `watch` | 0.0405 |  |  | hayır |
| 2023 | `control` | `alert` | 0.2689 | 0.4461 | 0.5000 | hayır |
| 2023 | `late_positive_w3` | `watch` | 0.0378 |  |  | hayır |
| 2023 | `late_positive_w3` | `alert` | 0.2617 | 0.4653 | 0.5000 | hayır |
| 2023 | `uniform_positive_matched` | `watch` | 0.0397 |  |  | hayır |
| 2023 | `uniform_positive_matched` | `alert` | 0.2710 | 0.4511 | 0.5000 | hayır |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutulur; [zor negatif eğitimi](hard-negative-years-20261029.tr.md) raporundan kopyalandı,
yeniden hesaplanmadı: dondurulmuş etiketlerde öğretmen modelin seçtiği zor negatiflere 3 ağırlığı, önceki yıl recall
0.95 eşikleri, yalnızca XGBoost yeniden eğitildi. Bu farklı bir temel, ağırlıklandırılan pencerelerin farklı bir tanımı
ve farklı bir katmandır; değerler yukarıdaki tablolarla asla birleştirilmez ve onlarla karşılaştırılabilir değildir. O
rapor, ağırlıklı kol için karşılaştırılabilir 6 pozitif değerlendirme yılının 3 tanesinde recall değerini en az 0.95
ve tüm yıl kapısı sonucunu `False` buldu.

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

Daha önce incelenmiş yıllar: uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir. Kontrol kayıtlı hattır ve
yeniden eğitilmez; `uniform_positive_matched` yeniden eğitim ve ağırlık kontrolüdür. Geç pozitifler eğitim
pozitiflerinin 0.6010 ile 0.6299 arasındaki bir payıdır; bu yüzden eşlenmiş tekdüze pozitif ağırlığı 2.201933 ile
2.259728 arasındadır ve `uniform_positive_matched` eğitimin sınıf dengesini de değiştirir; bu nedenle bir kazancı koşu
konumuna atfeden karşılaştırma kontrole karşı değil, `late_positive_w3` ile `uniform_positive_matched` arasındadır.
Ağırlıklı eğitim ham skorları değiştirir; önceki yıl üzerindeki kalibrasyon ağırlıksızdır, bu yüzden adayların eşikleri
skorlarla birlikte kayar ve her aday kendi önceki yıl eşiklerinde değerlendirilir. Tek bir çarpan (3) ve tek bir geç
eşik (12 saat) önceden sabitlendi; bu sonuç başka değerler hakkında hiçbir şey söylemez ve bu sonuçlardan hiçbiri
seçilemez. Koşu konumu patlama tepe zamanlarını değil pencere etiketlerini kullanır: iki veya daha fazla patlamanın
birleştiği bir koşuda ek ağırlık sonraki kısma yalnızca yaklaşık olarak düşer ve kat ayıklaması veya bir veri boşluğuyla
kesilen bir koşu sayımına yeniden başlar. Ardışık saatlik pencereler 24 saatlerinin 23'ünde örtüşür ve HARP'lar tekrar
eder; bu yüzden sayılar pencereler ve pozitif koşulardır, asla bağımsız olaylar değildir ve aralıklar HARP kümelidir.
2016 ve 2017'de az pozitif koşu var (8 ve 6) ve aralıkları geniştir. Bootstrap aralıkları eğitilmiş modelleri ve eşikleri
sabit tutar; eğitim ve kalibrasyon belirsizliğini içermez. Oracle ile eşlenmiş precision değerlendirme etiketlerini
kullanır ve yalnızca betimleyicidir. Yeniden etiketlenmiş etiketler NOAA SGAS ve JSOC `NOAA_ARS` ile yapılan bir
ilişkilendirmedir, kesin gerçek değildir. 2022 üçü için de alarm yedek kural yılıdır.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_late_positive_weighting --config config/late-positive-weighting-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/late-positive-weighting-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `ba9c47447a154760d6808d05465b770f9dc8bebf87159fbd0c5571ddff6b17eb`; `phase1.json` sha256
`0388fc85e07400adcee8b201a1377e70830f73d0936f942bae56601c80cf3d28`; `report.json` sha256
`76fddf5ec34d9b4bc23df636ebc621f12af5cf664e82c4f95b3e07469e64f75b`. Yeni bir çıktı dizini kullanın; çalıştırıcı var olan
bir dizinin üzerine yazmayı reddeder.
