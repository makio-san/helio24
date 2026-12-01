# Benimsenen hatta alarm katmanında yörünge evresi ve disk konumu sistematikleri (2026-12-01)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Temel 2026-11-12 tarihinde değişti, çünkü dondurulmuş
etiketler eşlenmiş 2022 ile 2023 arası M/X patlamalarının %30'undan azını kapsıyordu. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `S3_no_gain`, sonuç etiketi `result:no-gain`; kural herhangi bir sonuçtan önce
[`config/orbital-disk-v1.json`](../config/orbital-disk-v1.json) içinde donduruldu. Protokol bir `acceptance_rule`
taşıyor (`decision.systematics_effects_met >= 1`); Hale `interpret_result`, `artifacts/orbital_disk_20261201_r1`
üzerinde gözlenen değer 0 ile `reject` döndürüyor. Sonuç bu karardır ve dondurulmuş okuma onunla uyumludur: hiçbir
sistematik etki geçerli değil (`effects_met` boş) ve hiçbir aday kontrole karşı hedefi karşılamıyor
(`candidates_meeting_goal_against_control` boş), dolayısıyla `S2_refit_or_flag_only` da geçerli değil. Değiştirilmemiş
tariflere günün UTC saatini (24 ve 12 saatlik harmonikler), döndürülmüş SRS disk konumunu veya ikisini birden vermek,
dondurulmuş kurala göre alarm precision değerini yükseltmiyor; erişilebilirlik bayrağı tek başına da yükseltmiyor.

- Kontrole karşı yıllık birincil ölçüt: `srs_flag` 2014, 2015, 2017 ve 2022 yıllarında; `orbital_phase` 2016 ve 2017
  yıllarında; `disk_position` ve `both` 2015 ve 2022 yıllarında karşılıyor (altı yılda). Hiçbir aday `all_year_primary`
  veya `cycle25_primary` (2022 ve 2023) koşulunu karşılamıyor.
- `disk_position` ve `both`, `srs_flag` adayını yalnızca 2015 ve 2022 yıllarında geçiyor; ikisi de onu altı yılın
  hepsinde veya 2022 ile 2023 yıllarının ikisinde birden geçmiyor.
- 25. döngü. 2022 yedek kural yılında alarm precision `disk_position` için 0.4855, `both` için 0.4883, kontrol için
  0.4727; 72 pozitif koşudan 31 kaçırılıyor, kontrolde 32. Farkın eşli HARP kümeli bootstrap aralığı 0'ın üstünde
  ([0.0040, 0.0220] ve [0.0067, 0.0258]). 2023'te aynı iki aday kontrolün altına düşüyor (0.4174 ve 0.4170, kontrol
  0.4263) ve aralıkları tamamen 0'ın altında ([-0.0164, -0.0020] ve [-0.0177, -0.0013]); dolayısıyla `cycle25_primary`
  sağlanmıyor. `orbital_phase` daha düşük bir eşikle (0.1439, kontrol 0.1570) 2022 alarm precision değerini 0.4485'e
  düşürüyor ve 2023'te kontrolden bir pozitif koşu fazla kaçırıyor (159 koşuda 69, kontrol 68).
- 2014: üç sistematik adayın hepsi alarm precision değerini yükseltiyor (0.6981, 0.7167 ve 0.7436, kontrol 0.6825),
  ancak daha fazla pozitif koşu kaçırıyor (88 koşuda 67, 68 ve 70, kontrol 66). `both` 2014 alarm eşiğine yedek kuralla
  ulaştı (recall tabanında önceki yıl precision 0.4983); bu, 2022 dışındaki tek aday yedek kural yılıdır.
- `srs_flag` alarm precision değerinde her yılda kontrolden en çok 0.0085 uzakta kalıyor; 2022 farkı 0.0039
  ([0.0007, 0.0089]).
- İkincil, raporlanır ve değerlendirilmez: alarm precision kontrol ve her aday için 2014, 2015 ve 2017 yıllarında en az
  0.50. 2022 beş kolun hepsi için alarm yedek kural yılıdır.
- Betimleyici: UTC saatinin 24 ve 12 saatlik harmonikleri, herhangi bir yılda herhangi bir kolun logit değerinin HARP
  içi varyansının en çok 0.0023'ünü açıklıyor; HARP içi payın toplam logit varyansındaki oranı 0.1332 ile 0.2186 arası.
  Kontrolün saatlik alarm precision değeri 2022'de 0.4348 ile 0.5000, 2023'te 0.3758 ile 0.4710 arasında değişiyor;
  bunlar örtüşen pencerelerden oluşan çok sayıda küçük hücredir ve değerlendirilmez. Patlamalı HARP içi AP 2022'de
  `disk_position` için 0.4915, `orbital_phase` için 0.4969, kontrol için 0.4968; aynı HARP'ın pozitif bir penceresine
  72 saat içinde olan alarm yanlış pozitif pencerelerinin payı kollar arasında 2022'de 0.6823 ile 0.7308, 2023'te
  0.7487 ile 0.7580 arasında kalıyor.

Sonuç: bu kanıta göre burada dondurulduğu biçimiyle ne yörünge evresi ne de SRS disk konumu daha yüksek alarm
precision için bir yoldur; bir SRS konumunun erişilebilir olması da değildir. Hiçbir model öne çıkarılmadı ve hiçbir
alarm, eşik, çalışma noktası veya pano ayarı değiştirilmedi. Çalıştırma, protokolün bütçesi olan 48 bileşen eğitimi
kullandı ve hiçbir şey indirmedi. Ayrılmış 2024 ile 2025 arası teste erişilmedi.

## Neden denendi

Fikir kaydı #12. SHARP parametre serileri, SDO'nun yörünge hızından gelen 12 ve 24 saatlik terimler ve bölgenin disk
konumundan gelen merkezden kenara bir terim taşır (kayıtta alıntılandığı gibi Lee, Park ve Moon 2018; Schuck vd. 2016;
Hoeksema vd. 2014). 96 özetin her biri 11 saat 48 dakikalık bir istatistiktir, bir 12 saatlik döneme yakındır, ve
benimsenen hattın hiçbir girdisi günün saatini veya disk konumunu belirtmez.
[Yeniden etiketlenmiş 25. döngü teşhisi](cycle25-diagnostic-relabelled-20261112.tr.md), 2022 ve 2023 alarm yanlış pozitif
pencerelerinin 0.7139 ve 0.7561'inin aynı HARP'ın pozitif bir penceresine 72 saat içinde olduğunu ve patlamalı HARP içi
AP değerinin 0.4968 ve 0.4057 olduğunu buldu: patlamalı bir HARP içindeki saat ve gün sıralamasının bir kısmı Güneş'ten
değil, aletten kaynaklanıyor olabilir. `config/region-context-v1.json` SRS bağlamı konum kullanmadı ve yalnızca
erişilebilirlikle yeniden eğitimi içerikle yeniden eğitimden daha fazla yılda geçti
([bölgesel bağlam sonuçları](region-context-results-20261109.tr.md)); bu yüzden burada `srs_flag` konum adaylarının
eşleşmiş referansıdır.

## Ne çalıştırıldı

Protokolün birleştirildiği haliyle tek bir çalıştırması, `main` commit `a7ac843` üzerinden: 4 aday, 6 yıl, 2 bileşen, 48
bileşen eğitimi (çalıştırıcının durdurma kuralı sayıyı denetler), hiperparametre araması yok, 0 indirme. Duvar saati
süresi 743 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_orbital_disk --config config/orbital-disk-v1.json --output artifacts/orbital_disk_20261201_r1
```

| öğe | sha256 |
| --- | --- |
| `config/orbital-disk-v1.json` | `63bbe77308aef43d43210c8e1f996c445c04a049c7e7fe3b38c2b76a76fca641` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (kontrol) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (etiketler) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` (hat protokolü) | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` (temel tarifler) | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `config/region-context-v1.json` (erişilebilirlik kuralı) | `8f09d2c28487e229d2cf490f93f546ead93d994aadcd7631c306363718242bdc` |
| `data/region_summaries_20261109_r1/manifest.json` (SRS) | `36c9ba1c475e32cf171b199a4905225d5525fdda21d9ccbaff25610e1eac3c49` |
| `data/harp_noaa_mapping_20261109_r1/manifest.json` (HARP ile NOAA eşlemesi) | `01b8f7cd0489233a49d06af33d5768ee7d256d8ca02dc05618e2b0dd86a27bf8` |
| `artifacts/orbital_disk_20261201_r1/phase1.json` | `5a6dddce819cbbf1ca013f9aa4d0c250ab72c0178d77d14b129943a0fa71e61f` |
| `artifacts/orbital_disk_20261201_r1/thresholds.json` | `b2b28769994413e12aa3bc5c0e279cad2ced41d86be083fca7956ab8f5945fea` |
| `artifacts/orbital_disk_20261201_r1/features.json` | `918670e710a6cd771a7c0c5c5c6bd3cfe99c61a9f3fec7f564637b24a7d91236` |
| `artifacts/orbital_disk_20261201_r1/disk_coverage.csv` | `568e1209e732494d531192901e0e9835ca3dd234ab51348cacccd452760f1131` |
| `artifacts/orbital_disk_20261201_r1/results.csv` | `0d51ead9aaa2e663fa7c970c2d5f9d16037f4c5e03a14884de88b40ca7e1f5fb` |
| `artifacts/orbital_disk_20261201_r1/intervals.csv` | `2ce7e9014e79e24e6c7d482b409b22740bc6d0d6d0f2fa802832b3d9babbc9c2` |
| `artifacts/orbital_disk_20261201_r1/by_hour.csv` | `02474d47a675c0046147aa0de501a94ad49fd07e2148b9422ae9c59eec6d4c23` |
| `artifacts/orbital_disk_20261201_r1/by_disk.csv` | `449d67f1524157971fac3d1490f861f83062e9125fa4c525e72a4af4e4e228c5` |
| `artifacts/orbital_disk_20261201_r1/logit_periodicity.csv` | `9a297ccd50900177c7eda90c257ad03f8cbcb5f11fbeaba66635ab864ced28a6` |
| `artifacts/orbital_disk_20261201_r1/report.json` | `e8955a32e6166329004b0283506614a1138681b28c6920a7b168a173dd5b66ff` |

Çalıştırmadan önce protokolün adlandırdığı her girdi sha256 değerine karşı denetlendi: tablo raporu, kontrol raporu, üç
protokol, SRS ve eşleme manifestoları, ve kontrolün yıllık `predictions.parquet` ile `thresholds.json` dosyaları
raporunun `artifact_hashes` alanına karşı. Her SRS ve eşleme dosyası kendi manifestosuna karşı denetlendi; herhangi bir
ürün dosyası açılmadan önce iki manifesto ayrılmış döneme ait kayıtlar için okundu ve hiçbiri bulunmadı.
`models.joblib` hiç açılmadı. Çalıştırıcı SRS ürünlerini, satırlarını ve sorunlarını yeniden saydı, her katlamanın dokuz
nüfus ve konum sayısını yeniden hesapladı ve protokolle eşit buldu, ve kontrolün saklanan alarm yedek kural yıllarının
tam olarak 2022 olduğunu doğruladı. Eşikler, öznitelik listeleri, kapsama ve aday olasılıkları herhangi bir
değerlendirme etiketi okunmadan önce yazıldı ve özetlendi (`phase1.json`), değerlendirmeden sonra da kayıtlı özetlerini
korudu. Kontrol olasılıklarının yanında saklanan hedef, her değerlendirme penceresi için tablo etiketine eşittir.

## Yöntem

Nüfus: benimsenen hattın değerlendirme pencereleri, HARP ve saat başına bir pencere; 2014, 2015, 2016, 2017, 2022 ve
2023. 2018 ile 2021 arası benimsenen hatta atlanır ve dışarıda kalır. 2022 kontrolün alarm yedek kural yılıdır: saklanan
alarm eşiği `config/walk-forward-v2.json` yedek kuralından gelir. Her adayın kendi alarm eşiğinin yedek kural bayrağı her
tabloda verilir.

Kollar. `control`: `artifacts/walk_forward_v2_20261112_r1` içindeki saklanan topluluk olasılıkları ve saklanan yıllık
izleme ve alarm eşikleri, yeniden eğitilmedi; kendisi aynı tariflerin 96 öznitelikli yeniden eğitimidir ve
`orbital_phase` adayının eşleşmiş referansıdır. `srs_flag`: değiştirilmemiş `walk-forward-v1` tariflerinin 96 SHARP
özeti ile `disk__srs_available` üzerinde yeniden eğitimi (97 öznitelik); konum adaylarının erişilebilirlik kontrolü ve
eşleşmiş referansıdır. `orbital_phase`: 96 özet ile `orbit__sin_24h`, `orbit__cos_24h`, `orbit__sin_12h` ve
`orbit__cos_12h` (100 öznitelik). `disk_position`: 96 özet ile `disk__srs_available`, `disk__abs_cmd_deg`,
`disk__abs_latitude_deg` ve `disk__cos_heliocentric_angle` (100 öznitelik). `both`: 96 özet ile sekizinin hepsi (104
öznitelik).

Yörünge öznitelikleri: h, tahmin zamanının kesirli UTC saatidir; P 24 ve 12 saat için `orbit__sin_<P>h` sin(2 pi h / P),
`orbit__cos_<P>h` cos(2 pi h / P) değeridir. Hiçbir zaman eksik değildir ve aralarında tam gün sayısı olan iki tahmin
zamanı için aynıdır; tarih, yılın günü, ay, yıl veya mevsim özniteliği yoktur. Disk öznitelikleri: tahmin zamanı t olan
bir pencere için, t eksi 30 dakikada veya daha önce yayımlanmış en son SRS ve onun I. bölümünde NOAA numarası HARP'ın t
UTC tarihindeki `NOAA_ARS` listesinde olan satırlar; birden fazla satır varsa alanı en büyük olan (eşitlikte en düşük
NOAA numarası). Satırın merkezi meridyen uzaklığı, SRS tarihinin 00:00 UTC anından t anına günde 13.2 derece
döndürülür ve -90 ile 90 derece arasına kırpılır. Model mutlak uzaklığı, mutlak enlemi ve cos(enlem) çarpı
cos(uzaklık) değerini görür; eşleşen satır yoksa üçü eksiktir ve değiştirilmemiş tariflerin eksik göstergeli medyan
doldurucusundan geçer. `disk_band` (`cmd_0_30`, `cmd_30_60`, `cmd_over_60`, `no_srs_location`) ve `disk_side` (`east`,
`west`, `no_srs_location`) yalnızca raporlama sütunlarıdır.

Eğitim: `helio24.walk_forward.annual_fold` ile genişleyen yıllık ileri yürüyüş; `config/walk-forward-v1.json` modelleri ve
hiperparametreleri değişmedi, önceki yıl üzerinde sigmoid kalibrasyon, topluluk 0.45 lojistik ve 0.55 XGBoost. Her aday
ve yıl için izleme eşiği (önceki yıl pencere recall 0.90) ve alarm eşiği (önceki yıl precision 0.50, recall tabanı 0.10,
yedek kural bayrağı) kalibrasyon yılı olasılıkları üzerinde seçilir; böylece her aday kendi önceki yıl eşikleriyle
değerlendirilir.

Kabul, [`config/activity-history-v2.json`](../config/activity-history-v2.json) ile aynıdır: bir aday, alarm precision
değeri kontrolden yüksek olduğunda, kaçırdığı pozitif koşular kontrolden fazla olmadığında ve pencere recall değeri en
çok 0.02 düştüğünde yıllık birincil ölçütü karşılar. `all_year_primary`: bu altı yılın hepsinde geçerlidir.
`cycle25_primary`: 2022 ve 2023 yıllarının ikisinde de geçerlidir. Bir aday, `all_year_primary` geçerli olduğunda veya
`cycle25_primary` geçerli olup precision farkının eşli HARP kümeli bootstrap aralığının (1000 çekiliş, tohum 24, yüzde
2.5 ve 97.5 dilimleri) alt sınırı 2022 ve 2023 yıllarının ikisinde de 0'ın üstünde olduğunda kontrole karşı hedefi
karşılar. Bir yılda `disk_position` (veya `both`), kontrolün yerine `srs_flag` konduğunda aynı üç koşul geçerliyse
`srs_flag` adayını geçer.

Okuma kuralı, bu sırayla uygulanır: `orbital_phase` kontrole karşı hedefi karşılarsa veya `disk_position` ya da `both`
hedefi bir yoldan karşılayıp aynı yolun her yılında `srs_flag` adayını geçerse `S1_systematics_help`; aksi halde
`srs_flag`, `disk_position` veya `both` kontrole karşı hedefi karşılarsa `S2_refit_or_flag_only`; aksi halde
`S3_no_gain`.

Sayılar örtüşen saatlik pencerelerdir. Pozitif koşu, bir HARP'ın ardışık pozitif pencerelerinden oluşan bir gruptur.
İkisi de bağımsız bir olay değildir.

## Disk kapsamı

`disk_coverage.csv` dosyasından yıl ve role göre etiketsiz sayılar. `SRS konumlu`: `disk__srs_available` değeri 1 olan
pencereler. Bant sütunları konumlu pencereleri döndürülmüş merkezi meridyen uzaklığına göre böler. `her konum
özniteliğinde eksik` `disk__abs_cmd_deg`, `disk__abs_latitude_deg` ve `disk__cos_heliocentric_angle` için aynıdır;
`disk__srs_available` ve dört yörünge özniteliği hiçbir zaman eksik değildir. Sayılar protokolde dondurulan nüfusa
eşittir.

| yıl | rol | pencere | SRS konumlu | konumlu payı | cmd_0_30 | cmd_30_60 | cmd_over_60 | no_srs_location | her konum özniteliğinde eksik | her yörünge özniteliğinde eksik |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `train` | 150935 | 69264 | 0.4589 | 29325 | 25910 | 14029 | 81671 | 81671 | 0 |
| 2014 | `calibration` | 76710 | 35999 | 0.4693 | 14928 | 13842 | 7229 | 40711 | 40711 | 0 |
| 2014 | `evaluation` | 78351 | 32082 | 0.4095 | 13745 | 11730 | 6607 | 46269 | 46269 | 0 |
| 2015 | `train` | 228635 | 106001 | 0.4636 | 44649 | 39974 | 21378 | 122634 | 122634 | 0 |
| 2015 | `calibration` | 78351 | 32082 | 0.4095 | 13745 | 11730 | 6607 | 46269 | 46269 | 0 |
| 2015 | `evaluation` | 70554 | 27965 | 0.3964 | 12681 | 10500 | 4784 | 42589 | 42589 | 0 |
| 2016 | `train` | 307980 | 138742 | 0.4505 | 58703 | 51868 | 28171 | 169238 | 169238 | 0 |
| 2016 | `calibration` | 70554 | 27965 | 0.3964 | 12681 | 10500 | 4784 | 42589 | 42589 | 0 |
| 2016 | `evaluation` | 43142 | 17181 | 0.3982 | 7036 | 6553 | 3592 | 25961 | 25961 | 0 |
| 2017 | `train` | 379962 | 167677 | 0.4413 | 71728 | 62707 | 33242 | 212285 | 212285 | 0 |
| 2017 | `calibration` | 43142 | 17181 | 0.3982 | 7036 | 6553 | 3592 | 25961 | 25961 | 0 |
| 2017 | `evaluation` | 19843 | 9255 | 0.4664 | 4046 | 3469 | 1740 | 10588 | 10588 | 0 |
| 2022 | `train` | 466206 | 203687 | 0.4369 | 87083 | 76461 | 40143 | 262519 | 262519 | 0 |
| 2022 | `calibration` | 29887 | 13879 | 0.4644 | 6324 | 5280 | 2275 | 16008 | 16008 | 0 |
| 2022 | `evaluation` | 65593 | 29343 | 0.4473 | 12232 | 11207 | 5904 | 36250 | 36250 | 0 |
| 2023 | `train` | 496391 | 217710 | 0.4386 | 93408 | 81799 | 42503 | 278681 | 278681 | 0 |
| 2023 | `calibration` | 65593 | 29343 | 0.4473 | 12232 | 11207 | 5904 | 36250 | 36250 | 0 |
| 2023 | `evaluation` | 96991 | 41627 | 0.4292 | 16924 | 15558 | 9145 | 55364 | 55364 | 0 |

Her yılda değerlendirme pencerelerinin yarısından azı konumludur (0.3964 ile 0.4664 arası).

## Alarm katmanı

Precision, sağlanan pencere recall değeri ve kaçırılan pozitif koşularla birlikte verilir. Aralıklar her kolun HARP
kümeli bootstrap aralıklarıdır. `yedek kural`, yedek kuralla seçilmiş bir alarm eşiğini işaretler.

| yıl | aday | yedek kural | alarm eşiği | TP | FP | FN | TN | recall | recall %95 aralığı | precision | precision %95 aralığı | accuracy | hep negatif accuracy | alarm pencereleri | alarm verilen pozitif koşular | kaçırılan / pozitif koşular |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.4627 | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 22 | 66/88 |
| 2014 | `srs_flag` | hayır | 0.4653 | 684 | 315 | 1752 | 75600 | 0.2808 | [0.0992, 0.4372] | 0.6847 | [0.4319, 0.8478] | 0.9736 | 0.9689 | 999 | 22 | 66/88 |
| 2014 | `orbital_phase` | hayır | 0.4780 | 666 | 288 | 1770 | 75627 | 0.2734 | [0.0900, 0.4296] | 0.6981 | [0.4383, 0.8580] | 0.9737 | 0.9689 | 954 | 21 | 67/88 |
| 2014 | `disk_position` | hayır | 0.4747 | 673 | 266 | 1763 | 75649 | 0.2763 | [0.0910, 0.4329] | 0.7167 | [0.4708, 0.8594] | 0.9741 | 0.9689 | 939 | 20 | 68/88 |
| 2014 | `both` | evet | 0.5049 | 612 | 211 | 1824 | 75704 | 0.2512 | [0.0713, 0.4098] | 0.7436 | [0.4746, 0.8796] | 0.9740 | 0.9689 | 823 | 18 | 70/88 |
| 2015 | `control` | hayır | 0.2631 | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 30 | 27/57 |
| 2015 | `srs_flag` | hayır | 0.2628 | 556 | 461 | 905 | 68632 | 0.3806 | [0.1745, 0.5357] | 0.5467 | [0.3317, 0.7175] | 0.9806 | 0.9793 | 1017 | 30 | 27/57 |
| 2015 | `orbital_phase` | hayır | 0.2635 | 543 | 457 | 918 | 68636 | 0.3717 | [0.1679, 0.5264] | 0.5430 | [0.3270, 0.7161] | 0.9805 | 0.9793 | 1000 | 30 | 27/57 |
| 2015 | `disk_position` | hayır | 0.2642 | 542 | 424 | 919 | 68669 | 0.3710 | [0.1726, 0.5209] | 0.5611 | [0.3386, 0.7289] | 0.9810 | 0.9793 | 966 | 31 | 26/57 |
| 2015 | `both` | hayır | 0.2642 | 544 | 426 | 917 | 68667 | 0.3723 | [0.1716, 0.5199] | 0.5608 | [0.3389, 0.7309] | 0.9810 | 0.9793 | 970 | 31 | 26/57 |
| 2016 | `control` | hayır | 0.2564 | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 5 | 3/8 |
| 2016 | `srs_flag` | hayır | 0.2533 | 95 | 114 | 119 | 42814 | 0.4439 | [0.0000, 0.8621] | 0.4545 | [0.0000, 0.6027] | 0.9946 | 0.9950 | 209 | 5 | 3/8 |
| 2016 | `orbital_phase` | hayır | 0.2579 | 95 | 108 | 119 | 42820 | 0.4439 | [0.0000, 0.8621] | 0.4680 | [0.0000, 0.6251] | 0.9947 | 0.9950 | 203 | 5 | 3/8 |
| 2016 | `disk_position` | hayır | 0.2660 | 92 | 115 | 122 | 42813 | 0.4299 | [0.0000, 0.8276] | 0.4444 | [0.0000, 0.6897] | 0.9945 | 0.9950 | 207 | 5 | 3/8 |
| 2016 | `both` | hayır | 0.2650 | 93 | 115 | 121 | 42813 | 0.4346 | [0.0000, 0.8276] | 0.4471 | [0.0000, 0.7000] | 0.9945 | 0.9950 | 208 | 5 | 3/8 |
| 2017 | `control` | hayır | 0.4145 | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 3 | 3/6 |
| 2017 | `srs_flag` | hayır | 0.4338 | 173 | 25 | 92 | 19553 | 0.6528 | [0.0000, 0.8471] | 0.8737 | [0.0000, 1.0000] | 0.9941 | 0.9866 | 198 | 3 | 3/6 |
| 2017 | `orbital_phase` | hayır | 0.4155 | 177 | 25 | 88 | 19553 | 0.6679 | [0.0000, 0.8535] | 0.8762 | [0.0000, 1.0000] | 0.9943 | 0.9866 | 202 | 3 | 3/6 |
| 2017 | `disk_position` | hayır | 0.3912 | 181 | 31 | 84 | 19547 | 0.6830 | [0.0000, 0.8662] | 0.8538 | [0.0000, 0.9855] | 0.9942 | 0.9866 | 212 | 3 | 3/6 |
| 2017 | `both` | hayır | 0.3958 | 181 | 29 | 84 | 19549 | 0.6830 | [0.0000, 0.8662] | 0.8619 | [0.0000, 0.9855] | 0.9943 | 0.9866 | 210 | 3 | 3/6 |
| 2022 | `control` | evet | 0.1570 | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 40 | 32/72 |
| 2022 | `srs_flag` | evet | 0.1574 | 1051 | 1154 | 1139 | 62249 | 0.4799 | [0.3251, 0.6037] | 0.4766 | [0.3511, 0.6070] | 0.9650 | 0.9666 | 2205 | 40 | 32/72 |
| 2022 | `orbital_phase` | evet | 0.1439 | 1111 | 1366 | 1079 | 62037 | 0.5073 | [0.3542, 0.6317] | 0.4485 | [0.3294, 0.5697] | 0.9627 | 0.9666 | 2477 | 43 | 29/72 |
| 2022 | `disk_position` | evet | 0.1573 | 1069 | 1133 | 1121 | 62270 | 0.4881 | [0.3367, 0.6098] | 0.4855 | [0.3596, 0.6133] | 0.9656 | 0.9666 | 2202 | 41 | 31/72 |
| 2022 | `both` | evet | 0.1584 | 1067 | 1118 | 1123 | 62285 | 0.4872 | [0.3367, 0.6090] | 0.4883 | [0.3621, 0.6176] | 0.9658 | 0.9666 | 2185 | 41 | 31/72 |
| 2023 | `control` | hayır | 0.2689 | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 91 | 68/159 |
| 2023 | `srs_flag` | hayır | 0.2689 | 1588 | 2140 | 2503 | 90760 | 0.3882 | [0.2937, 0.4663] | 0.4260 | [0.3483, 0.5058] | 0.9521 | 0.9578 | 3728 | 91 | 68/159 |
| 2023 | `orbital_phase` | hayır | 0.2697 | 1582 | 2099 | 2509 | 90801 | 0.3867 | [0.2909, 0.4649] | 0.4298 | [0.3516, 0.5096] | 0.9525 | 0.9578 | 3681 | 90 | 69/159 |
| 2023 | `disk_position` | hayır | 0.2626 | 1608 | 2244 | 2483 | 90656 | 0.3931 | [0.2967, 0.4717] | 0.4174 | [0.3425, 0.4964] | 0.9513 | 0.9578 | 3852 | 91 | 68/159 |
| 2023 | `both` | hayır | 0.2622 | 1620 | 2265 | 2471 | 90635 | 0.3960 | [0.3002, 0.4766] | 0.4170 | [0.3413, 0.4950] | 0.9512 | 0.9578 | 3885 | 91 | 68/159 |

## Kabul

`precision farkı` aday eksi kontroldür. `recall düşüşü` kontrol recall eksi aday recall değeridir; negatif değer bir
kazançtır. Aralık, precision farkının eşli HARP kümeli bootstrap aralığıdır. 2017'de 1000 çekilişin 982'si
kullanılabildi (iki koldan birinin hiç alarm penceresi olmayan bir çekiliş atlanır).

| yıl | aday | kontrol yedek kural | aday yedek kural | kontrol precision | aday precision | precision farkı | fark %95 aralığı | kullanılan bootstrap çekilişi | recall düşüşü | kaçırılan koşular kontrol | kaçırılan koşular aday | precision daha yüksek | kaçırılan koşular fazla değil | recall düşüşü en çok 0.02 | yıllık birincil karşılandı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `srs_flag` | hayır | hayır | 0.6825 | 0.6847 | 0.0021 | [-0.0046, 0.0084] | 1000 | 0.0016 | 66 | 66 | evet | evet | evet | evet |
| 2014 | `orbital_phase` | hayır | hayır | 0.6825 | 0.6981 | 0.0156 | [0.0029, 0.0242] | 1000 | 0.0090 | 66 | 67 | evet | hayır | evet | hayır |
| 2014 | `disk_position` | hayır | hayır | 0.6825 | 0.7167 | 0.0342 | [0.0047, 0.0624] | 1000 | 0.0062 | 66 | 68 | evet | hayır | evet | hayır |
| 2014 | `both` | hayır | evet | 0.6825 | 0.7436 | 0.0611 | [0.0122, 0.1013] | 1000 | 0.0312 | 66 | 70 | evet | hayır | hayır | hayır |
| 2015 | `srs_flag` | hayır | hayır | 0.5439 | 0.5467 | 0.0028 | [-0.0002, 0.0071] | 1000 | -0.0075 | 27 | 27 | evet | evet | evet | evet |
| 2015 | `orbital_phase` | hayır | hayır | 0.5439 | 0.5430 | -0.0009 | [-0.0043, 0.0020] | 1000 | 0.0014 | 27 | 27 | hayır | evet | evet | hayır |
| 2015 | `disk_position` | hayır | hayır | 0.5439 | 0.5611 | 0.0172 | [-0.0061, 0.0382] | 1000 | 0.0021 | 27 | 26 | evet | evet | evet | evet |
| 2015 | `both` | hayır | hayır | 0.5439 | 0.5608 | 0.0169 | [-0.0057, 0.0385] | 1000 | 0.0007 | 27 | 26 | evet | evet | evet | evet |
| 2016 | `srs_flag` | hayır | hayır | 0.4631 | 0.4545 | -0.0085 | [-0.0473, 0.0033] | 1000 | -0.0047 | 3 | 3 | hayır | evet | evet | hayır |
| 2016 | `orbital_phase` | hayır | hayır | 0.4631 | 0.4680 | 0.0049 | [0.0000, 0.0111] | 1000 | -0.0047 | 3 | 3 | evet | evet | evet | evet |
| 2016 | `disk_position` | hayır | hayır | 0.4631 | 0.4444 | -0.0186 | [-0.0632, 0.0777] | 1000 | 0.0093 | 3 | 3 | hayır | evet | evet | hayır |
| 2016 | `both` | hayır | hayır | 0.4631 | 0.4471 | -0.0159 | [-0.0550, 0.0853] | 1000 | 0.0047 | 3 | 3 | hayır | evet | evet | hayır |
| 2017 | `srs_flag` | hayır | hayır | 0.8676 | 0.8737 | 0.0061 | [-0.0141, 0.0203] | 982 | 0.0151 | 3 | 3 | evet | evet | evet | evet |
| 2017 | `orbital_phase` | hayır | hayır | 0.8676 | 0.8762 | 0.0086 | [0.0000, 0.0288] | 982 | 0.0000 | 3 | 3 | evet | evet | evet | evet |
| 2017 | `disk_position` | hayır | hayır | 0.8676 | 0.8538 | -0.0139 | [-0.0558, 0.0113] | 982 | -0.0151 | 3 | 3 | hayır | evet | evet | hayır |
| 2017 | `both` | hayır | hayır | 0.8676 | 0.8619 | -0.0057 | [-0.0441, 0.0251] | 982 | -0.0151 | 3 | 3 | hayır | evet | evet | hayır |
| 2022 | `srs_flag` | evet | evet | 0.4727 | 0.4766 | 0.0039 | [0.0007, 0.0089] | 1000 | 0.0023 | 32 | 32 | evet | evet | evet | evet |
| 2022 | `orbital_phase` | evet | evet | 0.4727 | 0.4485 | -0.0242 | [-0.0421, -0.0121] | 1000 | -0.0251 | 32 | 29 | hayır | evet | evet | hayır |
| 2022 | `disk_position` | evet | evet | 0.4727 | 0.4855 | 0.0128 | [0.0040, 0.0220] | 1000 | -0.0059 | 32 | 31 | evet | evet | evet | evet |
| 2022 | `both` | evet | evet | 0.4727 | 0.4883 | 0.0156 | [0.0067, 0.0258] | 1000 | -0.0050 | 32 | 31 | evet | evet | evet | evet |
| 2023 | `srs_flag` | hayır | hayır | 0.4263 | 0.4260 | -0.0003 | [-0.0031, 0.0024] | 1000 | -0.0002 | 68 | 68 | hayır | evet | evet | hayır |
| 2023 | `orbital_phase` | hayır | hayır | 0.4263 | 0.4298 | 0.0035 | [0.0013, 0.0065] | 1000 | 0.0012 | 68 | 69 | evet | hayır | evet | hayır |
| 2023 | `disk_position` | hayır | hayır | 0.4263 | 0.4174 | -0.0088 | [-0.0164, -0.0020] | 1000 | -0.0051 | 68 | 68 | hayır | evet | evet | hayır |
| 2023 | `both` | hayır | hayır | 0.4263 | 0.4170 | -0.0093 | [-0.0177, -0.0013] | 1000 | -0.0081 | 68 | 68 | hayır | evet | evet | hayır |

`disk_position` ve `both`, `srs_flag` adayına karşı; kontrolün yerine `srs_flag` konarak aynı üç koşul. Aralık
betimleyicidir.

| yıl | aday | `srs_flag` yedek kural | aday yedek kural | `srs_flag` precision | aday precision | precision farkı | fark %95 aralığı | kullanılan bootstrap çekilişi | recall düşüşü | kaçırılan koşular `srs_flag` | kaçırılan koşular aday | precision daha yüksek | kaçırılan koşular fazla değil | recall düşüşü en çok 0.02 | `srs_flag` adayını geçiyor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `disk_position` | hayır | hayır | 0.6847 | 0.7167 | 0.0320 | [0.0027, 0.0610] | 1000 | 0.0045 | 66 | 68 | evet | hayır | evet | hayır |
| 2014 | `both` | hayır | evet | 0.6847 | 0.7436 | 0.0589 | [0.0101, 0.0981] | 1000 | 0.0296 | 66 | 70 | evet | hayır | hayır | hayır |
| 2015 | `disk_position` | hayır | hayır | 0.5467 | 0.5611 | 0.0144 | [-0.0086, 0.0348] | 1000 | 0.0096 | 27 | 26 | evet | evet | evet | evet |
| 2015 | `both` | hayır | hayır | 0.5467 | 0.5608 | 0.0141 | [-0.0073, 0.0348] | 1000 | 0.0082 | 27 | 26 | evet | evet | evet | evet |
| 2016 | `disk_position` | hayır | hayır | 0.4545 | 0.4444 | -0.0101 | [-0.0419, 0.1174] | 1000 | 0.0140 | 3 | 3 | hayır | evet | evet | hayır |
| 2016 | `both` | hayır | hayır | 0.4545 | 0.4471 | -0.0074 | [-0.0372, 0.1296] | 1000 | 0.0093 | 3 | 3 | hayır | evet | evet | hayır |
| 2017 | `disk_position` | hayır | hayır | 0.8737 | 0.8538 | -0.0200 | [-0.0559, 0.0166] | 982 | -0.0302 | 3 | 3 | hayır | evet | evet | hayır |
| 2017 | `both` | hayır | hayır | 0.8737 | 0.8619 | -0.0118 | [-0.0400, 0.0202] | 982 | -0.0302 | 3 | 3 | hayır | evet | evet | hayır |
| 2022 | `disk_position` | evet | evet | 0.4766 | 0.4855 | 0.0088 | [-0.0010, 0.0174] | 1000 | -0.0082 | 32 | 31 | evet | evet | evet | evet |
| 2022 | `both` | evet | evet | 0.4766 | 0.4883 | 0.0117 | [0.0021, 0.0207] | 1000 | -0.0073 | 32 | 31 | evet | evet | evet | evet |
| 2023 | `disk_position` | hayır | hayır | 0.4260 | 0.4174 | -0.0085 | [-0.0164, -0.0014] | 1000 | -0.0049 | 68 | 68 | hayır | evet | evet | hayır |
| 2023 | `both` | hayır | hayır | 0.4260 | 0.4170 | -0.0090 | [-0.0177, -0.0011] | 1000 | -0.0078 | 68 | 68 | hayır | evet | evet | hayır |

| aday | yıllık birincil ölçütü karşılayan yıllar | all_year_primary | cycle25_primary | 2022 ve 2023 yıllarında bootstrap alt sınırı 0 üstünde | kontrole karşı hedef karşılandı | `srs_flag` adayını geçtiği yıllar | alarm yedek kural yılları | alarm precision en az 0.50 olan yıllar (ikincil) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  |  | 2022 | 2014, 2015, 2017 |
| `srs_flag` | 2014, 2015, 2017, 2022 | hayır | hayır | hayır | hayır |  | 2022 | 2014, 2015, 2017 |
| `orbital_phase` | 2016, 2017 | hayır | hayır | hayır | hayır |  | 2022 | 2014, 2015, 2017 |
| `disk_position` | 2015, 2022 | hayır | hayır | hayır | hayır | 2015, 2022 | 2022 | 2014, 2015, 2017 |
| `both` | 2015, 2022 | hayır | hayır | hayır | hayır | 2015, 2022 | 2014, 2022 | 2014, 2015, 2017 |

## Sıralama ve alarm yanlış pozitiflerinin kaynağı (betimleyici)

Raporlanır, değerlendirilmez. Average precision, bölge AP ve patlamalı HARP içi AP bir eşiğe bağlı değildir. Yanlış
pozitif payları her kolun kendi alarm eşiğinde alınır. `kontrol recall değerinde precision`, adayın kontrolün alarm
recall değerini sağlayan değerlendirme yılı eşiğindeki precision değeridir: değerlendirme etiketlerini kullanan, kâhin
eşleşmeli bir betimlemedir ve hiçbir zaman uygulanamaz.

| yıl | aday | yedek kural | average precision | bölge AP | patlamalı HARP içi AP | alarm FP pencereleri | hiç patlamamış HARP kaynaklı alarm FP payı | pozitif pencereye 72 saat içindeki alarm FP payı | kontrol alarm recall | kontrol recall değerinde precision (kâhin) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.5015 | 0.7600 | 0.5528 | 320 | 0.1437 | 0.7063 | 0.2824 | 0.6825 |
| 2014 | `srs_flag` | hayır | 0.5014 | 0.7603 | 0.5528 | 315 | 0.1365 | 0.7206 | 0.2824 | 0.6819 |
| 2014 | `orbital_phase` | hayır | 0.5015 | 0.7549 | 0.5528 | 288 | 0.1389 | 0.7188 | 0.2824 | 0.6859 |
| 2014 | `disk_position` | hayır | 0.5046 | 0.7667 | 0.5556 | 266 | 0.1654 | 0.6992 | 0.2824 | 0.6985 |
| 2014 | `both` | evet | 0.5036 | 0.7644 | 0.5551 | 211 | 0.1848 | 0.6919 | 0.2824 | 0.7035 |
| 2015 | `control` | hayır | 0.4823 | 0.8264 | 0.5331 | 457 | 0.0853 | 0.8249 | 0.3730 | 0.5439 |
| 2015 | `srs_flag` | hayır | 0.4834 | 0.8281 | 0.5341 | 461 | 0.0824 | 0.8286 | 0.3730 | 0.5461 |
| 2015 | `orbital_phase` | hayır | 0.4826 | 0.8265 | 0.5334 | 457 | 0.0832 | 0.8249 | 0.3730 | 0.5439 |
| 2015 | `disk_position` | hayır | 0.4802 | 0.8211 | 0.5311 | 424 | 0.0920 | 0.8184 | 0.3730 | 0.5595 |
| 2015 | `both` | hayır | 0.4806 | 0.8200 | 0.5314 | 426 | 0.0892 | 0.8146 | 0.3730 | 0.5601 |
| 2016 | `control` | hayır | 0.4060 | 0.6333 | 0.4853 | 109 | 0.2569 | 0.5688 | 0.4393 | 0.4631 |
| 2016 | `srs_flag` | hayır | 0.4045 | 0.5943 | 0.4837 | 114 | 0.2632 | 0.5439 | 0.4393 | 0.4653 |
| 2016 | `orbital_phase` | hayır | 0.4122 | 0.7125 | 0.4896 | 108 | 0.2500 | 0.5741 | 0.4393 | 0.4653 |
| 2016 | `disk_position` | hayır | 0.4110 | 0.7401 | 0.4811 | 115 | 0.2000 | 0.5565 | 0.4393 | 0.4476 |
| 2016 | `both` | hayır | 0.4095 | 0.7401 | 0.4799 | 115 | 0.2000 | 0.5565 | 0.4393 | 0.4498 |
| 2017 | `control` | hayır | 0.7975 | 1.0000 | 0.8727 | 27 | 0.1111 | 0.8889 | 0.6679 | 0.8676 |
| 2017 | `srs_flag` | hayır | 0.7975 | 1.0000 | 0.8728 | 25 | 0.1200 | 0.8800 | 0.6679 | 0.8762 |
| 2017 | `orbital_phase` | hayır | 0.7973 | 1.0000 | 0.8724 | 25 | 0.1200 | 0.8800 | 0.6679 | 0.8762 |
| 2017 | `disk_position` | hayır | 0.7972 | 0.9167 | 0.8701 | 31 | 0.2581 | 0.7419 | 0.6679 | 0.8762 |
| 2017 | `both` | hayır | 0.7971 | 0.9167 | 0.8701 | 29 | 0.2414 | 0.7586 | 0.6679 | 0.8762 |
| 2022 | `control` | evet | 0.4622 | 0.8315 | 0.4968 | 1178 | 0.0823 | 0.7139 | 0.4822 | 0.4727 |
| 2022 | `srs_flag` | evet | 0.4613 | 0.8352 | 0.4957 | 1154 | 0.0789 | 0.7175 | 0.4822 | 0.4744 |
| 2022 | `orbital_phase` | evet | 0.4623 | 0.8304 | 0.4969 | 1366 | 0.1010 | 0.6823 | 0.4822 | 0.4767 |
| 2022 | `disk_position` | evet | 0.4570 | 0.8304 | 0.4915 | 1133 | 0.0794 | 0.7282 | 0.4822 | 0.4907 |
| 2022 | `both` | evet | 0.4566 | 0.8292 | 0.4912 | 1118 | 0.0778 | 0.7308 | 0.4822 | 0.4918 |
| 2023 | `control` | hayır | 0.3626 | 0.8655 | 0.4057 | 2136 | 0.1320 | 0.7561 | 0.3879 | 0.4263 |
| 2023 | `srs_flag` | hayır | 0.3628 | 0.8661 | 0.4058 | 2140 | 0.1285 | 0.7570 | 0.3879 | 0.4260 |
| 2023 | `orbital_phase` | hayır | 0.3640 | 0.8643 | 0.4073 | 2099 | 0.1310 | 0.7580 | 0.3879 | 0.4283 |
| 2023 | `disk_position` | hayır | 0.3620 | 0.8623 | 0.4060 | 2244 | 0.1386 | 0.7487 | 0.3879 | 0.4201 |
| 2023 | `both` | hayır | 0.3608 | 0.8629 | 0.4044 | 2265 | 0.1369 | 0.7501 | 0.3879 | 0.4186 |

## Tahmin zamanının UTC saati (betimleyici)

`by_hour.csv` ve `logit_periodicity.csv` dosyalarından, 1. evre özetlendikten sonra hesaplandı; hiçbir kural bunları
okumaz. Saatler örtüşen pencerelerden oluşan çok sayıda küçük hücredir; aralık verilmez ve hücreler arasındaki hiçbir
fark değerlendirilmez.

Kontrolün UTC saatine (sütun) ve yıla (satır) göre alarm precision değeri:

| yıl | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 0.6500 | 0.6585 | 0.6522 | 0.6531 | 0.6327 | 0.6444 | 0.5814 | 0.5814 | 0.6500 | 0.6905 | 0.6667 | 0.6744 | 0.7143 | 0.7692 | 0.7949 | 0.7714 | 0.7714 | 0.6923 | 0.7436 | 0.6923 | 0.7111 | 0.6889 | 0.7045 | 0.6591 |
| 2015 | 0.5417 | 0.5208 | 0.5778 | 0.5417 | 0.5682 | 0.5455 | 0.5435 | 0.4595 | 0.5250 | 0.5000 | 0.5854 | 0.5405 | 0.5128 | 0.5833 | 0.5641 | 0.5385 | 0.5581 | 0.5676 | 0.5455 | 0.5854 | 0.5476 | 0.5455 | 0.5227 | 0.5319 |
| 2016 | 0.5556 | 0.6667 | 0.5556 | 0.6250 | 0.5556 | 0.6000 | 0.5000 | 0.3750 | 0.3636 | 0.4444 | 0.4545 | 0.3750 | 0.4286 | 0.3750 | 0.3750 | 0.2857 | 0.2857 | 0.2500 | 0.2857 | 0.2857 | 0.6250 | 0.6250 | 0.6250 | 0.4545 |
| 2017 | 0.8182 | 0.8000 | 0.8889 | 0.8889 | 0.8889 | 0.8750 | 0.8889 | 0.8750 | 0.8571 | 0.8571 | 0.8571 | 1.0000 | 0.8571 | 1.0000 | 1.0000 | 0.8750 | 0.8750 | 0.8750 | 0.7778 | 0.8000 | 0.8000 | 0.9000 | 0.9000 | 0.8182 |
| 2022 | 0.4615 | 0.4889 | 0.4943 | 0.4719 | 0.5000 | 0.4944 | 0.4783 | 0.4747 | 0.4536 | 0.4804 | 0.4660 | 0.4796 | 0.4747 | 0.4600 | 0.5000 | 0.4845 | 0.4894 | 0.4839 | 0.4713 | 0.4773 | 0.4348 | 0.4396 | 0.4483 | 0.4382 |
| 2023 | 0.4422 | 0.4218 | 0.4054 | 0.3758 | 0.4054 | 0.4125 | 0.4331 | 0.4074 | 0.4207 | 0.3922 | 0.4323 | 0.4367 | 0.4500 | 0.4375 | 0.4250 | 0.4241 | 0.4710 | 0.4467 | 0.4091 | 0.4375 | 0.4268 | 0.4392 | 0.4340 | 0.4416 |

Kontrolün UTC saatine göre alarm yanlış pozitif pencereleri:

| yıl | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 14 | 14 | 16 | 17 | 18 | 16 | 18 | 18 | 14 | 13 | 14 | 14 | 12 | 9 | 8 | 8 | 8 | 12 | 10 | 12 | 13 | 14 | 13 | 15 |
| 2015 | 22 | 23 | 19 | 22 | 19 | 20 | 21 | 20 | 19 | 20 | 17 | 17 | 19 | 15 | 17 | 18 | 19 | 16 | 15 | 17 | 19 | 20 | 21 | 22 |
| 2016 | 4 | 3 | 4 | 3 | 4 | 4 | 4 | 5 | 7 | 5 | 6 | 5 | 4 | 5 | 5 | 5 | 5 | 6 | 5 | 5 | 3 | 3 | 3 | 6 |
| 2017 | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 2 | 2 | 2 | 1 | 1 | 2 |
| 2022 | 49 | 46 | 44 | 47 | 43 | 45 | 48 | 52 | 53 | 53 | 55 | 51 | 52 | 54 | 47 | 50 | 48 | 48 | 46 | 46 | 52 | 51 | 48 | 50 |
| 2023 | 82 | 85 | 88 | 93 | 88 | 94 | 89 | 96 | 95 | 93 | 88 | 89 | 88 | 90 | 92 | 91 | 82 | 83 | 91 | 90 | 90 | 83 | 90 | 86 |

UTC saatine göre pozitif pencereler (her kol için aynı):

| yıl | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 101 | 104 | 105 | 105 | 105 | 105 | 106 | 105 | 107 | 98 | 98 | 97 | 99 | 98 | 99 | 99 | 96 | 95 | 98 | 105 | 105 | 105 | 100 | 101 |
| 2015 | 61 | 60 | 62 | 63 | 65 | 62 | 62 | 64 | 65 | 57 | 59 | 59 | 57 | 58 | 59 | 59 | 60 | 58 | 57 | 66 | 64 | 62 | 61 | 61 |
| 2016 | 8 | 8 | 10 | 10 | 10 | 9 | 10 | 10 | 10 | 10 | 10 | 9 | 9 | 9 | 9 | 9 | 9 | 8 | 8 | 7 | 8 | 8 | 8 | 8 |
| 2017 | 12 | 12 | 11 | 11 | 11 | 12 | 12 | 13 | 11 | 11 | 11 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 11 | 11 | 11 | 11 | 12 | 12 |
| 2022 | 86 | 88 | 90 | 93 | 92 | 92 | 93 | 98 | 95 | 95 | 95 | 93 | 96 | 92 | 93 | 94 | 91 | 91 | 89 | 88 | 88 | 88 | 85 | 85 |
| 2023 | 175 | 172 | 170 | 171 | 174 | 183 | 180 | 179 | 179 | 161 | 166 | 166 | 170 | 168 | 166 | 162 | 163 | 157 | 158 | 173 | 172 | 174 | 176 | 176 |

Kol ve yıla göre saatlik alarm hücrelerinin yayılımı:

| yıl | aday | alarm FP pencereleri | alarm penceresi olan saatler | en düşük saatlik alarm precision | en düşüğün saati | en yüksek saatlik alarm precision | en yükseğin saati | en az saatlik alarm FP | en çok saatlik alarm FP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 320 | 24 | 0.5814 | 6 | 0.7949 | 14 | 8 | 18 |
| 2014 | `srs_flag` | 315 | 24 | 0.5814 | 7 | 0.7949 | 14 | 8 | 18 |
| 2014 | `orbital_phase` | 288 | 24 | 0.5854 | 6 | 0.8286 | 18 | 6 | 17 |
| 2014 | `disk_position` | 266 | 24 | 0.6250 | 6 | 0.8108 | 13 | 7 | 15 |
| 2014 | `both` | 211 | 24 | 0.6667 | 7 | 0.8710 | 14 | 4 | 13 |
| 2015 | `control` | 457 | 24 | 0.4595 | 7 | 0.5854 | 10 | 15 | 23 |
| 2015 | `srs_flag` | 461 | 24 | 0.4595 | 7 | 0.5870 | 2 | 15 | 23 |
| 2015 | `orbital_phase` | 457 | 24 | 0.4571 | 7 | 0.5854 | 10 | 15 | 23 |
| 2015 | `disk_position` | 424 | 24 | 0.4722 | 8 | 0.6154 | 10 | 14 | 23 |
| 2015 | `both` | 426 | 24 | 0.4706 | 8 | 0.6154 | 10 | 14 | 23 |
| 2016 | `control` | 109 | 24 | 0.2500 | 17 | 0.6667 | 1 | 3 | 7 |
| 2016 | `srs_flag` | 114 | 24 | 0.2222 | 17 | 0.6667 | 1 | 3 | 7 |
| 2016 | `orbital_phase` | 108 | 24 | 0.2500 | 17 | 0.6667 | 1 | 3 | 7 |
| 2016 | `disk_position` | 115 | 24 | 0.2500 | 15 | 0.6250 | 21 | 3 | 6 |
| 2016 | `both` | 115 | 24 | 0.2500 | 15 | 0.6250 | 21 | 3 | 7 |
| 2017 | `control` | 27 | 24 | 0.7778 | 18 | 1.0000 | 11 | 0 | 2 |
| 2017 | `srs_flag` | 25 | 24 | 0.7778 | 18 | 1.0000 | 3 | 0 | 2 |
| 2017 | `orbital_phase` | 25 | 24 | 0.7778 | 18 | 1.0000 | 3 | 0 | 2 |
| 2017 | `disk_position` | 31 | 24 | 0.7273 | 4 | 1.0000 | 11 | 0 | 3 |
| 2017 | `both` | 29 | 24 | 0.8000 | 1 | 1.0000 | 10 | 0 | 2 |
| 2022 | `control` | 1178 | 24 | 0.4348 | 20 | 0.5000 | 4 | 43 | 55 |
| 2022 | `srs_flag` | 1154 | 24 | 0.4396 | 20 | 0.5059 | 4 | 42 | 54 |
| 2022 | `orbital_phase` | 1366 | 24 | 0.4078 | 22 | 0.4800 | 16 | 50 | 63 |
| 2022 | `disk_position` | 1133 | 24 | 0.4545 | 8 | 0.5165 | 2 | 41 | 56 |
| 2022 | `both` | 1118 | 24 | 0.4588 | 23 | 0.5165 | 17 | 40 | 54 |
| 2023 | `control` | 2136 | 24 | 0.3758 | 3 | 0.4710 | 16 | 82 | 96 |
| 2023 | `srs_flag` | 2140 | 24 | 0.3758 | 3 | 0.4713 | 16 | 78 | 98 |
| 2023 | `orbital_phase` | 2099 | 24 | 0.3800 | 3 | 0.4744 | 16 | 79 | 95 |
| 2023 | `disk_position` | 2244 | 24 | 0.3765 | 9 | 0.4437 | 16 | 85 | 102 |
| 2023 | `both` | 2265 | 24 | 0.3742 | 9 | 0.4479 | 16 | 87 | 103 |

Her kolun olasılığının logit değerinin etiketsiz periyodikliği. `logit toplam varyansında HARP içi pay`, her HARP'ın
ortalaması çıkarıldıktan sonra kalan paydır; son üç sütun bu HARP içi varyansın, UTC saatinin HARP ortalaması
çıkarılmış 24 saatlik, 12 saatlik ve ikisi birden sinüs ve kosinüsü üzerinde en küçük kareler ile açıklanan paylarıdır.

| yıl | aday | pencere | HARP | logit toplam varyansında HARP içi pay | açıklanan HARP içi pay, 24 saat | açıklanan HARP içi pay, 12 saat | açıklanan HARP içi pay, 24 ve 12 saat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 78351 | 637 | 0.1712 | 0.0002 | 0.0001 | 0.0003 |
| 2014 | `srs_flag` | 78351 | 637 | 0.1715 | 0.0002 | 0.0001 | 0.0003 |
| 2014 | `orbital_phase` | 78351 | 637 | 0.1728 | 0.0003 | 0.0001 | 0.0004 |
| 2014 | `disk_position` | 78351 | 637 | 0.1671 | 0.0002 | 0.0001 | 0.0003 |
| 2014 | `both` | 78351 | 637 | 0.1686 | 0.0003 | 0.0001 | 0.0004 |
| 2015 | `control` | 70554 | 600 | 0.2095 | 0.0001 | 0.0006 | 0.0007 |
| 2015 | `srs_flag` | 70554 | 600 | 0.2099 | 0.0001 | 0.0006 | 0.0007 |
| 2015 | `orbital_phase` | 70554 | 600 | 0.2117 | 0.0001 | 0.0003 | 0.0005 |
| 2015 | `disk_position` | 70554 | 600 | 0.2103 | 0.0001 | 0.0007 | 0.0007 |
| 2015 | `both` | 70554 | 600 | 0.2110 | 0.0002 | 0.0004 | 0.0006 |
| 2016 | `control` | 43142 | 357 | 0.2165 | 0.0002 | 0.0008 | 0.0010 |
| 2016 | `srs_flag` | 43142 | 357 | 0.2122 | 0.0002 | 0.0008 | 0.0010 |
| 2016 | `orbital_phase` | 43142 | 357 | 0.2136 | 0.0003 | 0.0006 | 0.0009 |
| 2016 | `disk_position` | 43142 | 357 | 0.2186 | 0.0002 | 0.0007 | 0.0010 |
| 2016 | `both` | 43142 | 357 | 0.2184 | 0.0002 | 0.0007 | 0.0009 |
| 2017 | `control` | 19843 | 163 | 0.2050 | 0.0010 | 0.0006 | 0.0017 |
| 2017 | `srs_flag` | 19843 | 163 | 0.2010 | 0.0010 | 0.0006 | 0.0016 |
| 2017 | `orbital_phase` | 19843 | 163 | 0.2056 | 0.0016 | 0.0007 | 0.0023 |
| 2017 | `disk_position` | 19843 | 163 | 0.2067 | 0.0008 | 0.0007 | 0.0015 |
| 2017 | `both` | 19843 | 163 | 0.2070 | 0.0012 | 0.0007 | 0.0018 |
| 2022 | `control` | 65593 | 544 | 0.1633 | 0.0004 | 0.0004 | 0.0008 |
| 2022 | `srs_flag` | 65593 | 544 | 0.1617 | 0.0005 | 0.0003 | 0.0008 |
| 2022 | `orbital_phase` | 65593 | 544 | 0.1625 | 0.0005 | 0.0002 | 0.0007 |
| 2022 | `disk_position` | 65593 | 544 | 0.1654 | 0.0005 | 0.0004 | 0.0009 |
| 2022 | `both` | 65593 | 544 | 0.1653 | 0.0004 | 0.0003 | 0.0007 |
| 2023 | `control` | 96991 | 751 | 0.1341 | 0.0001 | 0.0003 | 0.0004 |
| 2023 | `srs_flag` | 96991 | 751 | 0.1337 | 0.0002 | 0.0002 | 0.0004 |
| 2023 | `orbital_phase` | 96991 | 751 | 0.1349 | 0.0002 | 0.0001 | 0.0003 |
| 2023 | `disk_position` | 96991 | 751 | 0.1332 | 0.0004 | 0.0003 | 0.0006 |
| 2023 | `both` | 96991 | 751 | 0.1339 | 0.0001 | 0.0002 | 0.0003 |

24 ve 12 saatlik harmonikler, herhangi bir yılda herhangi bir kolun HARP içi logit varyansının en çok 0.0023'ünü
açıklıyor; saati hiç görmemiş kontrol için de durum aynı.

## Disk konumu (betimleyici)

`by_disk.csv` dosyasından. Disk bandı ve yönüne göre değerlendirme pencereleri ve pozitif pencereler (her kol için
aynı). Doğu ve batı satırları konumlu pencereleri döndürülmüş merkezi meridyen uzaklığının işaretine göre böler; modele
yön hiçbir zaman söylenmez.

| yıl | grup | pencere | pozitif | pencerelerde pozitif payı |
| --- | --- | --- | --- | --- |
| 2014 | `cmd_0_30` | 13745 | 802 | 0.0583 |
| 2014 | `cmd_30_60` | 11730 | 879 | 0.0749 |
| 2014 | `cmd_over_60` | 6607 | 441 | 0.0667 |
| 2014 | `no_srs_location` | 46269 | 314 | 0.0068 |
| 2014 | `east` | 13640 | 1067 | 0.0782 |
| 2014 | `west` | 18442 | 1055 | 0.0572 |
| 2015 | `cmd_0_30` | 12681 | 465 | 0.0367 |
| 2015 | `cmd_30_60` | 10500 | 521 | 0.0496 |
| 2015 | `cmd_over_60` | 4784 | 349 | 0.0730 |
| 2015 | `no_srs_location` | 42589 | 126 | 0.0030 |
| 2015 | `east` | 12161 | 570 | 0.0469 |
| 2015 | `west` | 15804 | 765 | 0.0484 |
| 2016 | `cmd_0_30` | 7036 | 58 | 0.0082 |
| 2016 | `cmd_30_60` | 6553 | 84 | 0.0128 |
| 2016 | `cmd_over_60` | 3592 | 50 | 0.0139 |
| 2016 | `no_srs_location` | 25961 | 22 | 0.0008 |
| 2016 | `east` | 6616 | 4 | 0.0006 |
| 2016 | `west` | 10565 | 188 | 0.0178 |
| 2017 | `cmd_0_30` | 4046 | 67 | 0.0166 |
| 2017 | `cmd_30_60` | 3469 | 118 | 0.0340 |
| 2017 | `cmd_over_60` | 1740 | 80 | 0.0460 |
| 2017 | `no_srs_location` | 10588 | 0 | 0.0000 |
| 2017 | `east` | 4068 | 27 | 0.0066 |
| 2017 | `west` | 5187 | 238 | 0.0459 |
| 2022 | `cmd_0_30` | 12232 | 746 | 0.0610 |
| 2022 | `cmd_30_60` | 11207 | 775 | 0.0692 |
| 2022 | `cmd_over_60` | 5904 | 448 | 0.0759 |
| 2022 | `no_srs_location` | 36250 | 221 | 0.0061 |
| 2022 | `east` | 12407 | 751 | 0.0605 |
| 2022 | `west` | 16936 | 1218 | 0.0719 |
| 2023 | `cmd_0_30` | 16924 | 1162 | 0.0687 |
| 2023 | `cmd_30_60` | 15558 | 1593 | 0.1024 |
| 2023 | `cmd_over_60` | 9145 | 896 | 0.0980 |
| 2023 | `no_srs_location` | 55364 | 440 | 0.0079 |
| 2023 | `east` | 17090 | 1543 | 0.0903 |
| 2023 | `west` | 24537 | 2108 | 0.0859 |

Her kolun kendi alarm eşiğinde bant ve yöne göre alarm precision değeri; parantez içinde alarm TP bölü alarm
pencereleri.

| yıl | aday | katman | cmd_0_30 | cmd_30_60 | cmd_over_60 | no_srs_location | east | west |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `alert` | 0.7500 (225/300) | 0.7071 (309/437) | 0.5866 (105/179) | 0.5326 (49/92) | 0.7867 (354/450) | 0.6116 (285/466) |
| 2014 | `srs_flag` | `alert` | 0.7475 (222/297) | 0.7153 (309/432) | 0.5866 (105/179) | 0.5275 (48/91) | 0.7862 (353/449) | 0.6166 (283/459) |
| 2014 | `orbital_phase` | `alert` | 0.7614 (217/285) | 0.7299 (300/411) | 0.5909 (104/176) | 0.5488 (45/82) | 0.7972 (346/434) | 0.6279 (275/438) |
| 2014 | `disk_position` | `alert` | 0.7963 (215/270) | 0.7258 (315/434) | 0.6500 (104/160) | 0.5200 (39/75) | 0.8068 (355/440) | 0.6580 (279/424) |
| 2014 | `both` | `alert` | 0.8263 (195/236) | 0.7546 (286/379) | 0.6711 (100/149) | 0.5254 (31/59) | 0.8258 (327/396) | 0.6902 (254/368) |
| 2015 | `control` | `alert` | 0.6042 (200/331) | 0.4626 (210/454) | 0.7197 (113/157) | 0.3667 (22/60) | 0.4587 (222/484) | 0.6572 (301/458) |
| 2015 | `srs_flag` | `alert` | 0.6024 (203/337) | 0.4662 (214/459) | 0.7267 (117/161) | 0.3667 (22/60) | 0.4644 (228/491) | 0.6567 (306/466) |
| 2015 | `orbital_phase` | `alert` | 0.6042 (200/331) | 0.4614 (209/453) | 0.7179 (112/156) | 0.3667 (22/60) | 0.4576 (221/483) | 0.6565 (300/457) |
| 2015 | `disk_position` | `alert` | 0.6289 (183/291) | 0.4750 (228/480) | 0.7333 (110/150) | 0.4667 (21/45) | 0.4738 (226/477) | 0.6644 (295/444) |
| 2015 | `both` | `alert` | 0.6246 (183/293) | 0.4760 (228/479) | 0.7368 (112/152) | 0.4565 (21/46) | 0.4751 (229/482) | 0.6652 (294/442) |
| 2016 | `control` | `alert` | 0.7193 (41/57) | 0.6056 (43/71) | 0.1493 (10/67) | 0.0000 (0/8) | 0.0000 (0/17) | 0.5281 (94/178) |
| 2016 | `srs_flag` | `alert` | 0.6885 (42/61) | 0.5972 (43/72) | 0.1471 (10/68) | 0.0000 (0/8) | 0.0000 (0/20) | 0.5249 (95/181) |
| 2016 | `orbital_phase` | `alert` | 0.7241 (42/58) | 0.6056 (43/71) | 0.1515 (10/66) | 0.0000 (0/8) | 0.0000 (0/17) | 0.5337 (95/178) |
| 2016 | `disk_position` | `alert` | 0.8000 (40/50) | 0.5733 (43/75) | 0.1216 (9/74) | 0.0000 (0/8) | 0.0000 (0/26) | 0.5318 (92/173) |
| 2016 | `both` | `alert` | 0.8039 (41/51) | 0.5811 (43/74) | 0.1200 (9/75) | 0.0000 (0/8) | 0.0000 (0/26) | 0.5345 (93/174) |
| 2017 | `control` | `alert` | 0.9388 (46/49) | 0.8846 (69/78) | 0.8267 (62/75) | 0.0000 (0/2) | 0.0000 (0/13) | 0.9365 (177/189) |
| 2017 | `srs_flag` | `alert` | 0.9388 (46/49) | 0.9041 (66/73) | 0.8243 (61/74) | 0.0000 (0/2) | 0.0000 (0/11) | 0.9351 (173/185) |
| 2017 | `orbital_phase` | `alert` | 0.9388 (46/49) | 0.9079 (69/76) | 0.8267 (62/75) | 0.0000 (0/2) | 0.0000 (0/11) | 0.9365 (177/189) |
| 2017 | `disk_position` | `alert` | 0.9388 (46/49) | 0.8765 (71/81) | 0.8000 (64/80) | 0.0000 (0/2) | 0.0000 (0/17) | 0.9378 (181/193) |
| 2017 | `both` | `alert` | 0.9388 (46/49) | 0.8875 (71/80) | 0.8101 (64/79) | 0.0000 (0/2) | 0.0000 (0/15) | 0.9378 (181/193) |
| 2022 | `control` | `alert` | 0.4637 (326/703) | 0.4988 (433/868) | 0.4762 (220/462) | 0.3831 (77/201) | 0.4727 (372/787) | 0.4872 (607/1246) |
| 2022 | `srs_flag` | `alert` | 0.4664 (326/699) | 0.5006 (433/865) | 0.4760 (218/458) | 0.4044 (74/183) | 0.4739 (372/785) | 0.4891 (605/1237) |
| 2022 | `orbital_phase` | `alert` | 0.4221 (336/796) | 0.4836 (457/945) | 0.4621 (238/515) | 0.3620 (80/221) | 0.4498 (394/876) | 0.4616 (637/1380) |
| 2022 | `disk_position` | `alert` | 0.4844 (325/671) | 0.5000 (444/888) | 0.4717 (225/477) | 0.4518 (75/166) | 0.4741 (375/791) | 0.4972 (619/1245) |
| 2022 | `both` | `alert` | 0.4880 (325/666) | 0.5011 (442/882) | 0.4747 (225/474) | 0.4601 (75/163) | 0.4752 (374/787) | 0.5004 (618/1235) |
| 2023 | `control` | `alert` | 0.3437 (388/1129) | 0.4383 (714/1629) | 0.4939 (364/737) | 0.5307 (121/228) | 0.3587 (613/1709) | 0.4776 (853/1786) |
| 2023 | `srs_flag` | `alert` | 0.3398 (387/1139) | 0.4381 (715/1632) | 0.4927 (369/749) | 0.5625 (117/208) | 0.3552 (613/1726) | 0.4783 (858/1794) |
| 2023 | `orbital_phase` | `alert` | 0.3474 (386/1111) | 0.4413 (711/1611) | 0.4993 (365/731) | 0.5263 (120/228) | 0.3607 (610/1691) | 0.4835 (852/1762) |
| 2023 | `disk_position` | `alert` | 0.3351 (379/1131) | 0.4240 (723/1705) | 0.4821 (390/809) | 0.5604 (116/207) | 0.3537 (624/1764) | 0.4615 (868/1881) |
| 2023 | `both` | `alert` | 0.3359 (386/1149) | 0.4233 (726/1715) | 0.4810 (392/815) | 0.5631 (116/206) | 0.3554 (634/1784) | 0.4591 (870/1895) |

## İzleme katmanı

Her kol kendi önceki yıl izleme eşiğinde (önceki yılda pencere recall 0.90). Hiçbir izleme eşiği yedek kural değildir.

| yıl | aday | yedek kural | izleme eşiği | TP | FP | FN | TN | recall | recall %95 aralığı | precision | precision %95 aralığı | accuracy | hep negatif accuracy | alarm pencereleri | alarm verilen pozitif koşular | kaçırılan / pozitif koşular |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0.0311 | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 82 | 6/88 |
| 2014 | `srs_flag` | hayır | 0.0307 | 2151 | 9100 | 285 | 66815 | 0.8830 | [0.8094, 0.9371] | 0.1912 | [0.1312, 0.2582] | 0.8802 | 0.9689 | 11251 | 82 | 6/88 |
| 2014 | `orbital_phase` | hayır | 0.0313 | 2142 | 8976 | 294 | 66939 | 0.8793 | [0.8020, 0.9354] | 0.1927 | [0.1317, 0.2598] | 0.8817 | 0.9689 | 11118 | 82 | 6/88 |
| 2014 | `disk_position` | hayır | 0.0289 | 2188 | 9660 | 248 | 66255 | 0.8982 | [0.8276, 0.9490] | 0.1847 | [0.1265, 0.2490] | 0.8735 | 0.9689 | 11848 | 83 | 5/88 |
| 2014 | `both` | hayır | 0.0298 | 2181 | 9497 | 255 | 66418 | 0.8953 | [0.8224, 0.9478] | 0.1868 | [0.1280, 0.2520] | 0.8755 | 0.9689 | 11678 | 82 | 6/88 |
| 2015 | `control` | hayır | 0.0364 | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 56 | 1/57 |
| 2015 | `srs_flag` | hayır | 0.0363 | 1396 | 8104 | 65 | 60989 | 0.9555 | [0.8917, 0.9971] | 0.1469 | [0.0902, 0.2040] | 0.8842 | 0.9793 | 9500 | 56 | 1/57 |
| 2015 | `orbital_phase` | hayır | 0.0362 | 1396 | 8083 | 65 | 61010 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0906, 0.2046] | 0.8845 | 0.9793 | 9479 | 56 | 1/57 |
| 2015 | `disk_position` | hayır | 0.0378 | 1393 | 7820 | 68 | 61273 | 0.9535 | [0.8883, 0.9943] | 0.1512 | [0.0936, 0.2090] | 0.8882 | 0.9793 | 9213 | 56 | 1/57 |
| 2015 | `both` | hayır | 0.0379 | 1392 | 7791 | 69 | 61302 | 0.9528 | [0.8864, 0.9943] | 0.1516 | [0.0938, 0.2096] | 0.8886 | 0.9793 | 9183 | 56 | 1/57 |
| 2016 | `control` | hayır | 0.0471 | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 8 | 0/8 |
| 2016 | `srs_flag` | hayır | 0.0477 | 199 | 1712 | 15 | 41216 | 0.9299 | [0.3636, 1.0000] | 0.1041 | [0.0000, 0.1924] | 0.9600 | 0.9950 | 1911 | 8 | 0/8 |
| 2016 | `orbital_phase` | hayır | 0.0474 | 202 | 1717 | 12 | 41211 | 0.9439 | [0.5000, 1.0000] | 0.1053 | [0.0000, 0.1924] | 0.9599 | 0.9950 | 1919 | 8 | 0/8 |
| 2016 | `disk_position` | hayır | 0.0486 | 195 | 1763 | 19 | 41165 | 0.9112 | [0.2273, 1.0000] | 0.0996 | [0.0000, 0.1849] | 0.9587 | 0.9950 | 1958 | 8 | 0/8 |
| 2016 | `both` | hayır | 0.0484 | 195 | 1772 | 19 | 41156 | 0.9112 | [0.2273, 1.0000] | 0.0991 | [0.0000, 0.1832] | 0.9585 | 0.9950 | 1967 | 8 | 0/8 |
| 2017 | `control` | hayır | 0.0270 | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 5 | 1/6 |
| 2017 | `srs_flag` | hayır | 0.0239 | 243 | 1111 | 22 | 18467 | 0.9170 | [0.7692, 1.0000] | 0.1795 | [0.0000, 0.4516] | 0.9429 | 0.9866 | 1354 | 5 | 1/6 |
| 2017 | `orbital_phase` | hayır | 0.0268 | 243 | 1061 | 22 | 18517 | 0.9170 | [0.7692, 1.0000] | 0.1863 | [0.0000, 0.4622] | 0.9454 | 0.9866 | 1304 | 5 | 1/6 |
| 2017 | `disk_position` | hayır | 0.0193 | 244 | 1226 | 21 | 18352 | 0.9208 | [0.7692, 1.0000] | 0.1660 | [0.0000, 0.4099] | 0.9372 | 0.9866 | 1470 | 5 | 1/6 |
| 2017 | `both` | hayır | 0.0195 | 244 | 1217 | 21 | 18361 | 0.9208 | [0.7692, 1.0000] | 0.1670 | [0.0000, 0.4119] | 0.9376 | 0.9866 | 1461 | 5 | 1/6 |
| 2022 | `control` | hayır | 0.0183 | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 67 | 5/72 |
| 2022 | `srs_flag` | hayır | 0.0186 | 2026 | 11806 | 164 | 51597 | 0.9251 | [0.8523, 0.9737] | 0.1465 | [0.1012, 0.1981] | 0.8175 | 0.9666 | 13832 | 67 | 5/72 |
| 2022 | `orbital_phase` | hayır | 0.0185 | 2023 | 11813 | 167 | 51590 | 0.9237 | [0.8494, 0.9728] | 0.1462 | [0.1011, 0.1980] | 0.8174 | 0.9666 | 13836 | 67 | 5/72 |
| 2022 | `disk_position` | hayır | 0.0184 | 2030 | 12190 | 160 | 51213 | 0.9269 | [0.8529, 0.9750] | 0.1428 | [0.0987, 0.1932] | 0.8117 | 0.9666 | 14220 | 67 | 5/72 |
| 2022 | `both` | hayır | 0.0184 | 2032 | 12200 | 158 | 51203 | 0.9279 | [0.8539, 0.9765] | 0.1428 | [0.0987, 0.1932] | 0.8116 | 0.9666 | 14232 | 67 | 5/72 |
| 2023 | `control` | hayır | 0.0405 | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 149 | 10/159 |
| 2023 | `srs_flag` | hayır | 0.0413 | 3694 | 15860 | 397 | 77040 | 0.9030 | [0.8483, 0.9427] | 0.1889 | [0.1534, 0.2248] | 0.8324 | 0.9578 | 19554 | 149 | 10/159 |
| 2023 | `orbital_phase` | hayır | 0.0400 | 3696 | 16163 | 395 | 76737 | 0.9034 | [0.8497, 0.9426] | 0.1861 | [0.1502, 0.2217] | 0.8293 | 0.9578 | 19859 | 150 | 9/159 |
| 2023 | `disk_position` | hayır | 0.0404 | 3698 | 16219 | 393 | 76681 | 0.9039 | [0.8497, 0.9439] | 0.1857 | [0.1500, 0.2211] | 0.8287 | 0.9578 | 19917 | 150 | 9/159 |
| 2023 | `both` | hayır | 0.0409 | 3697 | 16117 | 394 | 76783 | 0.9037 | [0.8485, 0.9438] | 0.1866 | [0.1510, 0.2220] | 0.8298 | 0.9578 | 19814 | 150 | 9/159 |

İzleme katmanı accuracy değeri her yılda her kol için hep negatif accuracy değerinin altındadır.

## Seçilen eşikler

Herhangi bir değerlendirme etiketi okunmadan önce kalibrasyon yılı olasılıkları üzerinde seçildi. `önceki yıl recall` ve
`önceki yıl precision`, seçilen eşikteki kalibrasyon yılı değerleridir.

| yıl | aday | katman | eşik | önceki yıl recall | önceki yıl precision | yedek kural |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `watch` | 0.0311 |  |  | hayır |
| 2014 | `control` | `alert` | 0.4627 | 0.1326 | 0.5000 | hayır |
| 2014 | `srs_flag` | `watch` | 0.0307 |  |  | hayır |
| 2014 | `srs_flag` | `alert` | 0.4653 | 0.1313 | 0.5000 | hayır |
| 2014 | `orbital_phase` | `watch` | 0.0313 |  |  | hayır |
| 2014 | `orbital_phase` | `alert` | 0.4780 | 0.1182 | 0.5000 | hayır |
| 2014 | `disk_position` | `watch` | 0.0289 |  |  | hayır |
| 2014 | `disk_position` | `alert` | 0.4747 | 0.1230 | 0.5000 | hayır |
| 2014 | `both` | `watch` | 0.0298 |  |  | hayır |
| 2014 | `both` | `alert` | 0.5049 | 0.1003 | 0.4983 | evet |
| 2015 | `control` | `watch` | 0.0364 |  |  | hayır |
| 2015 | `control` | `alert` | 0.2631 | 0.4906 | 0.5000 | hayır |
| 2015 | `srs_flag` | `watch` | 0.0363 |  |  | hayır |
| 2015 | `srs_flag` | `alert` | 0.2628 | 0.4918 | 0.5000 | hayır |
| 2015 | `orbital_phase` | `watch` | 0.0362 |  |  | hayır |
| 2015 | `orbital_phase` | `alert` | 0.2635 | 0.4889 | 0.5000 | hayır |
| 2015 | `disk_position` | `watch` | 0.0378 |  |  | hayır |
| 2015 | `disk_position` | `alert` | 0.2642 | 0.4869 | 0.5000 | hayır |
| 2015 | `both` | `watch` | 0.0379 |  |  | hayır |
| 2015 | `both` | `alert` | 0.2642 | 0.4877 | 0.5000 | hayır |
| 2016 | `control` | `watch` | 0.0471 |  |  | hayır |
| 2016 | `control` | `alert` | 0.2564 | 0.4969 | 0.5000 | hayır |
| 2016 | `srs_flag` | `watch` | 0.0477 |  |  | hayır |
| 2016 | `srs_flag` | `alert` | 0.2533 | 0.5003 | 0.5000 | hayır |
| 2016 | `orbital_phase` | `watch` | 0.0474 |  |  | hayır |
| 2016 | `orbital_phase` | `alert` | 0.2579 | 0.4928 | 0.5000 | hayır |
| 2016 | `disk_position` | `watch` | 0.0486 |  |  | hayır |
| 2016 | `disk_position` | `alert` | 0.2660 | 0.4778 | 0.5000 | hayır |
| 2016 | `both` | `watch` | 0.0484 |  |  | hayır |
| 2016 | `both` | `alert` | 0.2650 | 0.4798 | 0.5000 | hayır |
| 2017 | `control` | `watch` | 0.0270 |  |  | hayır |
| 2017 | `control` | `alert` | 0.4145 | 0.2196 | 0.5000 | hayır |
| 2017 | `srs_flag` | `watch` | 0.0239 |  |  | hayır |
| 2017 | `srs_flag` | `alert` | 0.4338 | 0.1916 | 0.5000 | hayır |
| 2017 | `orbital_phase` | `watch` | 0.0268 |  |  | hayır |
| 2017 | `orbital_phase` | `alert` | 0.4155 | 0.2150 | 0.5000 | hayır |
| 2017 | `disk_position` | `watch` | 0.0193 |  |  | hayır |
| 2017 | `disk_position` | `alert` | 0.3912 | 0.2336 | 0.5000 | hayır |
| 2017 | `both` | `watch` | 0.0195 |  |  | hayır |
| 2017 | `both` | `alert` | 0.3958 | 0.2336 | 0.5000 | hayır |
| 2022 | `control` | `watch` | 0.0183 |  |  | hayır |
| 2022 | `control` | `alert` | 0.1570 | 0.2361 | 0.1996 | evet |
| 2022 | `srs_flag` | `watch` | 0.0186 |  |  | hayır |
| 2022 | `srs_flag` | `alert` | 0.1574 | 0.2361 | 0.2014 | evet |
| 2022 | `orbital_phase` | `watch` | 0.0185 |  |  | hayır |
| 2022 | `orbital_phase` | `alert` | 0.1439 | 0.2891 | 0.2000 | evet |
| 2022 | `disk_position` | `watch` | 0.0184 |  |  | hayır |
| 2022 | `disk_position` | `alert` | 0.1573 | 0.2069 | 0.1907 | evet |
| 2022 | `both` | `watch` | 0.0184 |  |  | hayır |
| 2022 | `both` | `alert` | 0.1584 | 0.2016 | 0.1886 | evet |
| 2023 | `control` | `watch` | 0.0405 |  |  | hayır |
| 2023 | `control` | `alert` | 0.2689 | 0.4461 | 0.5000 | hayır |
| 2023 | `srs_flag` | `watch` | 0.0413 |  |  | hayır |
| 2023 | `srs_flag` | `alert` | 0.2689 | 0.4438 | 0.5000 | hayır |
| 2023 | `orbital_phase` | `watch` | 0.0400 |  |  | hayır |
| 2023 | `orbital_phase` | `alert` | 0.2697 | 0.4429 | 0.5000 | hayır |
| 2023 | `disk_position` | `watch` | 0.0404 |  |  | hayır |
| 2023 | `disk_position` | `alert` | 0.2626 | 0.4521 | 0.5000 | hayır |
| 2023 | `both` | `watch` | 0.0409 |  |  | hayır |
| 2023 | `both` | `alert` | 0.2622 | 0.4525 | 0.5000 | hayır |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutuldu; [bölgesel bağlam sonuçları](region-context-results-20261109.tr.md) raporundan
kopyalandı, yeniden hesaplanmadı: dondurulmuş etiketlerde statik SRS bağlamı, önceki yıl recall 0.95 eşikleri, adaylar
`flag` (yalnızca erişilebilirlik) ve `context` (13 statik öznitelik). Farklı bir temel, etiket kümesi ve kapıdır;
değerler yukarıdaki tablolarla hiçbir zaman birleştirilmez ve onlarla karşılaştırılamaz.

| candidate | years_met | required_years | all_year_primary | met_years |
| --- | --- | --- | --- | --- |
| flag | 4 | 6 | hayır | [2014, 2016, 2022, 2023] |
| context | 1 | 6 | hayır | [2015] |

| yıl | aday | eşik | TP | FP | recall | recall ≥ 0.95 | precision | alarm verilen pozitif koşular | AP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | control | 0.011475 | 2184 | 13886 | 0.9455 | hayır | 0.1359 | 80/83 | 0.5079 |
| 2014 | flag | 0.011701 | 2183 | 13761 | 0.9450 | hayır | 0.1369 | 80/83 | 0.5082 |
| 2014 | context | 0.009703 | 2202 | 14833 | 0.9532 | evet | 0.1293 | 80/83 | 0.4992 |
| 2015 | control | 0.018839 | 1346 | 11453 | 0.9934 | evet | 0.1052 | 51/51 | 0.4924 |
| 2015 | flag | 0.018485 | 1346 | 11551 | 0.9934 | evet | 0.1044 | 51/51 | 0.4930 |
| 2015 | context | 0.018868 | 1347 | 11297 | 0.9941 | evet | 0.1065 | 51/51 | 0.5118 |
| 2016 | control | 0.030831 | 176 | 2289 | 0.9724 | evet | 0.0714 | 7/7 | 0.3664 |
| 2016 | flag | 0.031593 | 173 | 2234 | 0.9558 | evet | 0.0719 | 7/7 | 0.3620 |
| 2016 | context | 0.026925 | 176 | 2380 | 0.9724 | evet | 0.0689 | 7/7 | 0.3645 |
| 2017 | control | 0.012000 | 237 | 1287 | 0.9368 | hayır | 0.1555 | 5/6 | 0.8117 |
| 2017 | flag | 0.010120 | 238 | 1370 | 0.9407 | hayır | 0.1480 | 5/6 | 0.8118 |
| 2017 | context | 0.012045 | 237 | 1303 | 0.9368 | hayır | 0.1539 | 5/6 | 0.7988 |
| 2022 | control | 0.008994 | 415 | 10072 | 0.9857 | evet | 0.0396 | 16/16 | 0.2800 |
| 2022 | flag | 0.009298 | 415 | 9868 | 0.9857 | evet | 0.0404 | 16/16 | 0.2791 |
| 2022 | context | 0.009014 | 415 | 10192 | 0.9857 | evet | 0.0391 | 16/16 | 0.2775 |
| 2023 | control | 0.018203 | 691 | 5992 | 0.8848 | hayır | 0.1034 | 36/38 | 0.2206 |
| 2023 | flag | 0.018357 | 689 | 5973 | 0.8822 | hayır | 0.1034 | 36/38 | 0.2205 |
| 2023 | context | 0.017289 | 686 | 6374 | 0.8784 | hayır | 0.0972 | 36/38 | 0.2258 |

## Sınırlar

Daha önce incelenmiş yıllar: uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir. Kontrol saklanan hattır ve
yeniden eğitilmedi; aynı tariflerin 96 öznitelikli yeniden eğitimidir, dolayısıyla `orbital_phase` ile kontrol
arasındaki farklar yeniden eğitim gürültüsü de içerir ve `srs_flag` bunun büyüklüğünü gösterir (her yılda alarm precision
kontrolden en çok 0.0085 uzakta). `srs_flag` yalnızca konum adaylarının erişilebilirlik kontrolüdür. Disk konumu
yalnızca HARP'ı erişilebilir SRS'te listelenen bir NOAA numarası taşıyan pencereler için vardır (katlama rolü başına
pencerelerin 0.3964 ile 0.4693 arası) ve bu pencereler eğitim pozitiflerinin 0.9'undan fazlasını taşır; konum, HARP'ın
kendi koordinatlarından değil, 00:00 UTC SRS'ten tek bir sabit hızla, diferansiyel dönme ve B0 açısı yok sayılarak
döndürülerek gelir, çünkü izin verilen girdiler HARP koordinatlarını içermez. `NOAA_ARS` sonradan yazılan kesin bir
eşlemedir ve etiketlerin dayandığı eşlemenin aynısıdır; `srs_flag` bu kanalı sınırlar ama `disk_position` içinden
çıkarmaz. Mutlak enlem güneş döngüsünün evresini izler ve günün saati veri kalitesi bilgisi taşıyabilir (SDO tutulma
mevsimleri); `missing_fraction` hiçbir kolda model girdisi değildir. Kayıttaki doğu ile batı asimetrisi yalnızca
`disk_side` üzerinden raporlanır. Yörünge öznitelikleri modele evreyi söyler; özetlerdeki 12 veya 24 saatlik bir
sistematik onlardan çıkarılmaz. Dönemler, dönme hızı, satır seçimi ve bantlar önceden sabitlendi; boş bir sonuç başka
kodlamalar, özetlerin kendisinin düzeltilmesi veya HARP koordinatları hakkında bir şey söylemez ve bu sonuçlardan hiçbiri
seçilemez. Ardışık saatlik pencereler 12 gözlem saatinin 11'inde örtüşür ve HARP'lar tekrarlanır; dolayısıyla sayılar
pencere ve pozitif koşudur, hiçbir zaman bağımsız olay değildir, aralıklar da HARP kümelidir. 2016 ve 2017 yıllarında
pozitif koşu azdır (8 ve 6) ve aralıklar geniştir. Bootstrap aralıkları eğitilmiş modelleri ve eşikleri sabit tutar,
eğitim ve kalibrasyon belirsizliğini dışarıda bırakır. Yeniden etiketlenmiş etiketler NOAA SGAS ve JSOC `NOAA_ARS`
üzerinden bir eşlemedir, kesin doğru değildir. 2022 beş kolun hepsi için alarm yedek kural yılıdır, 2014 de `both` için.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_orbital_disk --config config/orbital-disk-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/orbital-disk-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `63bbe77308aef43d43210c8e1f996c445c04a049c7e7fe3b38c2b76a76fca641`; `phase1.json` sha256
`5a6dddce819cbbf1ca013f9aa4d0c250ab72c0178d77d14b129943a0fa71e61f`; `report.json` sha256
`e8955a32e6166329004b0283506614a1138681b28c6920a7b168a173dd5b66ff`. Yeni bir çıktı dizini kullanın; çalıştırıcı var olan
bir dizinin üzerine yazmayı reddeder.
