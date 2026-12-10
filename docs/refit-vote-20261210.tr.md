# Benimsenen hatta alarm katmanında saklı yeniden eğitim kollarının çoğunluk oylaması (2026-12-10)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Temel 2026-11-12 tarihinde değişti, çünkü dondurulmuş
etiketler eşlenmiş 2022 ile 2023 arası M/X patlamalarının %30'undan azını kapsıyordu. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `V3_no_gain`, sonuç etiketi `result:no-gain`; kural herhangi bir oylama hesaplanmadan önce
[`config/refit-vote-v1.json`](../config/refit-vote-v1.json) içinde donduruldu. Protokol bir `acceptance_rule`
(`decision.vote_summaries_goal_met >= 1`) taşıyor; Hale `interpret_result`, `artifacts/refit_vote_20261210_r1` üzerinde gözlenen değer 0 ile
`reject` döndürüyor. Sonuç bu karardır ve dondurulmuş okuma onunla uyumludur: `vote_summaries` kontrole karşı hedefi
sağlamıyor (`V1_summaries_vote_helps` geçerli değil), `vote_all` de sağlamıyor (`V2_all_vote_only` geçerli değil).
Her biri kendi saklı önceki yıl alarm eşiğinde olan saklı yeniden eğitim kollarının sabit katı çoğunluğu, 24 saatlik
alarm kesinliğini dondurulmuş kurala göre artırmıyor.

- `vote_summaries` (yalnızca özet kullanan 5 koldan 3'ü) yıllık birincil kabul koşulunu yalnızca 2014'te sağlıyor;
  `vote_all` (13 koldan 7'si) 2014 ve 2015'te sağlıyor. Hiçbiri `all_year_primary` veya `cycle25_primary` (2022 ve 2023)
  koşulunu sağlamıyor.
- 2014: iki oylama da kontrolün alarm pencerelerinden eklediğinden fazlasını düşürüyor ve alarm kesinliği
  0.6825 değerinden 0.6950 (`vote_summaries`) ve 0.6929 (`vote_all`) değerine çıkıyor; kaçırılan pozitif
  dizi sayısı aynı kalıyor (88 dizinin 66 tanesi). Kesinlik farkının eşleştirilmiş aralıkları,
  [-0.0001, 0.0270] ve [-0.0002, 0.0207], 0'ı içeriyor.
- 2015: `vote_all` kesinliği 0.5439 değerinden 0.5544 değerine çıkarıyor, kaçırılan diziler aynı
  (57 dizinin 27 tanesi); `vote_summaries` 0.5574 değerine ulaşıyor ama bir pozitif diziyi daha
  kaçırıyor (27 yerine 28).
- 2016: kesinlik iki oylamada 0.4573 ve 0.4612, kontrolde 0.4631; iki oylama için de daha düşük.
- 2017: yalnızca özet kullanan dört yeniden eğitim kolunun tümünün (`near_miss_w3`, `uniform_matched`,
  `late_positive_w3`, `uniform_positive_matched`) saklı alarm eşiği kontrolünkünün belirgin biçimde altında
  (0.4145 yerine 0.2637, 0.2961, 0.2955, 0.2644; `near_miss_w3` yedek eşikte), bu nedenle 5'te 3 çoğunluğu
  kontrolün alarm pencerelerine 70 pencere ekliyor ve hiçbirini düşürmüyor.
  Kesinlik 0.8676 değerinden 0.7263 değerine düşerken 6 pozitif diziden bir tanesine daha alarm
  veriliyor. `vote_all` 10 pencere ekliyor ve 0.8551 değerine düşüyor.
- Döngü 25. 2022 yedek yılında (13 üyenin tümü yedek alarm eşiğinde) kesinlik 0.4727 yerine 0.4650 ve
  0.4661; iki eşleştirilmiş aralık da, [-0.0170, -0.0011] ve [-0.0163, -0.0008], 0'ın altında. 2023'te `vote_summaries`
  kesinliği 0.4263 değerinden 0.4332 değerine çıkarıyor ve eşleştirilmiş aralığı [0.0014, 0.0129] 0'ın üstünde,
  ama 159 pozitif dizinin 71 tanesini kaçırıyor (kontrol 68); bu nedenle yıllık birincil
  kabul koşulu sağlanmıyor. `vote_all` 0.4284 değerine ulaşıyor (aralık [-0.0018, 0.0063]) ve 70 diziyi kaçırıyor.
- İkincil, raporlanan ve yargılanmayan: alarm kesinliği kontrol ve iki oylama için 2014, 2015 ve 2017'de en az 0.50.
  2016, 2022 ve 2023 0.50'nin altında kalıyor.
- Betimleyici: üyeler pencerelerin çoğunda hemfikir. Kontrolün alarm pencerelerinde yalnızca özet kullanan 5 üyenin
  tümünün alarm verdiği pay 0.7134 (2023) ile 1.0000 (2017) arasında ve oylamaların değiştirdiği pencere sayısı en çok
  3723 kontrol alarm penceresinden 225 tanesi
  (2023, `vote_summaries`). Kontrolün alarm vermediği pozitif pencerelerin çoğuna hiçbir üye alarm vermiyor.

Sonuç: bu kanıtla saklı yeniden eğitim kollarının sabit çoğunluk oylaması, benimsenen hattın önceki yıl eşiklerinde
daha yüksek alarm kesinliğine giden bir yol değil. Hiçbir model terfi ettirilmedi; hiçbir alarm, eşik, çalışma noktası
veya pano ayarı değiştirilmedi. Çalıştırma protokolün bütçesi olan 0 eğitim ve 0 yeni eşik kullandı ve hiçbir şey
indirmedi. Ayrılmış 2024 ile 2025 testine erişilmedi.

## Neden denendi

Fikir kaydı #43. Benimsenen temeldeki her yeniden eğitim kolu saklı kontrole karşı tek başına değerlendirildi ve hiçbiri
hedefi sağlamadı: [yakın kaçış ağırlıkları](near-miss-weighting-20261126.tr.md) (`N3_no_gain`),
[geç pozitif ağırlıkları](late-positive-weighting-20261207.tr.md) (`L3_no_gain`),
[yörünge evresi ve disk konumu](orbital-disk-20261201.tr.md) (`S3_no_gain`), [SRS değişimi](srs-evolution-20261127.tr.md)
(`S3_no_gain`) ve [yaşam evresi](life-phase-20261126.tr.md) (`L3_no_gain`). Her kol kendi değerlendirme yılı
olasılıklarını ve kendi önceki yıl izleme ve alarm eşiklerini sakladı. Yalnızca üyelerin sabit bir çoğunluğu aynı
pencerede alarm verdiğinde alarm veren bir kurul, varyantların hemfikir olduğu alarmları tutar ve tek bir yeniden
eğitimin veya tek bir girdi kümesinin taşıdığı alarmları düşürür. Daha önce hiçbir protokol saklı kolları birleştirmedi.

## Ne çalıştırıldı

Protokolün birleştirildiği haliyle (`config/refit-vote-v1.json`, kayıt #43) tek bir yürütmesi, `main` commit'i
`798368d` üzerinden: 2 oylama, 13 üye, 6 yıl, 0 eğitim, 0 yeni eşik, 0 indirme. Kontrol ve tüm üyeler saklı
artefaktlardır ve yeniden eğitilmedi. Duvar saati süresi 22 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_refit_vote --config config/refit-vote-v1.json --output artifacts/refit_vote_20261210_r1
```

| öğe | sha256 |
| --- | --- |
| `config/refit-vote-v1.json` | `f000fb12536a483209b31102b2b375f344e831929104bff8b499779c34607455` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (kontrol) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (etiketler) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/activity-history-v2.json` | `4c3da3f030a6154585c016e03277654e8ca1a86dd8275170deadd0b8d149064a` |
| `artifacts/near_miss_weighting_20261126_r1/report.json` | `03ffa9b2bc525fb3cf55855c71b0c9c60f6f41c5a50fd9667a4ea825f52dc5c4` |
| `artifacts/late_positive_weighting_20261207_r1/report.json` | `76fddf5ec34d9b4bc23df636ebc621f12af5cf664e82c4f95b3e07469e64f75b` |
| `artifacts/orbital_disk_20261201_r1/report.json` | `e8955a32e6166329004b0283506614a1138681b28c6920a7b168a173dd5b66ff` |
| `artifacts/srs_evolution_20261127_r1/report.json` | `2dbe1583c607646b7fa31c028d8dca1fce8d277099f5b8588812558bcb98b46d` |
| `artifacts/life_phase_20261126_r1/report.json` | `c305b5aa3f77024ef54b5e62518ec0d7fc96fbc80b7b6bcdead53fb167d4d129` |
| `artifacts/refit_vote_20261210_r1/phase1.json` | `c1dbd03bedd845d9ecc5a55064d3d84f56392ebe12dd7a8036275818fa0b6914` |
| `artifacts/refit_vote_20261210_r1/members.json` | `daf2c6888c3c5024df7af10e1d8384984eacdecb7aec3f9cbb0e37c45ee06960` |
| `artifacts/refit_vote_20261210_r1/member_alerts.csv` | `72b184dfcb9f6b1d5907f37f33788af95ac873c2dd871d3542f7529d915aece9` |
| `artifacts/refit_vote_20261210_r1/results.csv` | `b4f3c01da567c86ca8596bdda127649fe4bacc57617671cb851647f48db6af6b` |
| `artifacts/refit_vote_20261210_r1/intervals.csv` | `b5c4bcfebbf02f87e96d0c12ec9be1e4bfe093722568b41508d7158f7f0b03db` |
| `artifacts/refit_vote_20261210_r1/vote_distribution.csv` | `2c5dfc10556cfd81a18be1590fd2b0f1913dd4f6e5696e908ffa848a9b414774` |
| `artifacts/refit_vote_20261210_r1/report.json` | `81ea7e0912848c2aacc834cd8fd9920732b92f0d34003cdcb5e533e3b9cd9130` |

Çalıştırmadan önce protokolün adını verdiği her girdi sha256 değerine göre denetlendi: tablo raporu, kontrol raporu,
hat protokolü, çalışma noktası, kabul kaynağı ve her kaynağın `report.json`, `phase1.json` ve `thresholds.json`
dosyaları ile protokol dosyası. Çalıştırıcı yıllık kontrol dosyalarını kontrolün `artifact_hashes` değerlerine göre
denetledi, her saklı üye eşiğini protokolün `frozen_thresholds` alanıyla karşılaştırdı ve her yıl her üyenin
değerlendirme anahtarlarının kontrolünkilere eşit olduğunu buldu. Hiçbir `models.joblib` açılmadı. Oy sayıları
(`votes_<year>.parquet`), `members.json` ve `member_alerts.csv` herhangi bir değerlendirme etiketi okunmadan önce yazıldı
ve özetlendi (`phase1.json`) ve değerlendirmeden sonra da kayıtlı özetlerini korudu.

## Yöntem

Popülasyon: benimsenen hattın değerlendirme pencereleri, HARP ve saat başına bir tane, 2014, 2015, 2016, 2017, 2022 ve
2023 için (78351, 70554, 43142, 19843, 65593 ve 96991 pencere). 2018 ile 2021 arası benimsenen hat tarafından atlanır ve
dışarıda kalır. 2022 kontrolün ve her üyenin alarm yedek yılıdır.

Üyeler. `control`: `artifacts/walk_forward_v2_20261112_r1` içindeki saklı topluluk olasılıkları ve saklı eşikler.
Yalnızca özet kullanan dört yeniden eğitim kolu: `near_miss_w3`, `uniform_matched`, `late_positive_w3`,
`uniform_positive_matched`. Ek girdili sekiz kol: `srs_flag`, `orbital_phase`, `disk_position`, `both`, `srs_static`,
`srs_evolution`, `age_only`, `life_phase`. Bir üye, saklı olasılığı katmandaki kendi saklı eşiğine eşit veya üstünde
olduğunda o pencerede alarm verir.

Oylamalar, herhangi bir sonuçtan önce sabitlendi. `vote_summaries`: yalnızca özet kullanan 5 üyeden (kontrol ve yalnızca
özet kullanan dört kol) en az 3'ü alarm verdiğinde alarm; hiçbir üye `NOAA_ARS` eşleştirmesini kullanmaz. `vote_all`:
13 üyeden en az 7'si alarm verdiğinde alarm. İzleme katmanı saklı izleme eşikleriyle aynı biçimde oylanır. Her üyenin
ağırlığı 1'dir. Bir oylama yılı, en az bir üyenin saklı alarm eşiği yedek olduğunda alarm yedek yılı olarak işaretlenir;
`yedek üyeler` bunların sayısını verir.

Kabul, [`config/activity-history-v2.json`](../config/activity-history-v2.json) ile aynı: bir oylama, alarm kesinliği
kontrolden yüksek, kaçırılan pozitif dizileri kontrolden fazla değil ve pencere duyarlılığı en çok 0.02 düşmüşse yıllık
birincil kabul koşulunu sağlar. `all_year_primary`: bu altı yılın tümünde geçerli. `cycle25_primary`: 2022 ve 2023'ün
ikisinde de geçerli. Bir oylama, `all_year_primary` geçerliyse veya `cycle25_primary` geçerli ve kesinlik farkının
eşleştirilmiş HARP kümeli bootstrap aralığının alt sınırı (1000 çekiliş, tohum 24, yüzde 2.5 ve 97.5 nicelikleri) hem
2022 hem 2023'te 0'ın üstündeyse kontrole karşı hedefi sağlar.

Okuma kuralı, bu sırayla uygulanır: `vote_summaries` kontrole karşı hedefi sağlıyorsa `V1_summaries_vote_helps`;
aksi halde `vote_all` sağlıyorsa `V2_all_vote_only`; aksi halde `V3_no_gain`.

Sayımlar örtüşen saatlik pencerelerdir. Pozitif dizi, bir HARP'ın ardışık pozitif pencerelerinden oluşan gruptur. Olay
dizisi, bir HARP'ın ardışık alarm pencerelerinden oluşan gruptur. Hiçbiri bağımsız bir olay değildir.

## Alarm katmanı

Kesinlik, teslim edilen pencere duyarlılığı ve kaçırılan pozitif dizilerle birlikte verilir. Aralıklar HARP kümeli
bootstrap aralıklarıdır. `yedek`, bir kontrol alarm eşiğinin yedek olduğunu veya oylama yılında en az bir yedek üye
bulunduğunu gösterir; `çoğunluk` sabit oylama kuralıdır.

| yıl | aday | yedek | yedek üyeler | çoğunluk | kontrol eşiği | TP | FP | FN | TN | duyarlılık | duyarlılık %95 aralığı | kesinlik | kesinlik %95 aralığı | doğruluk | hep-negatif doğruluğu | alarm pencereleri | olay dizileri | olay dizisi kesinliği | alarm verilen pozitif diziler | kaçırılan / pozitif diziler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0/1 |  | 0.4627 | 688 | 320 | 1748 | 75595 | 0.2824 | [0.1030, 0.4369] | 0.6825 | [0.4308, 0.8477] | 0.9736 | 0.9689 | 1008 | 90 | 0.5667 | 22 | 66/88 |
| 2014 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 679 | 298 | 1757 | 75617 | 0.2787 | [0.0955, 0.4367] | 0.6950 | [0.4398, 0.8544] | 0.9738 | 0.9689 | 977 | 90 | 0.6000 | 22 | 66/88 |
| 2014 | `vote_all` | evet | 1/13 | 7/13 |  | 677 | 300 | 1759 | 75615 | 0.2779 | [0.0935, 0.4352] | 0.6929 | [0.4334, 0.8566] | 0.9737 | 0.9689 | 977 | 87 | 0.5977 | 22 | 66/88 |
| 2015 | `control` | hayır | 0/1 |  | 0.2631 | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 0.4747 | 30 | 27/57 |
| 2015 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 549 | 436 | 912 | 68657 | 0.3758 | [0.1729, 0.5324] | 0.5574 | [0.3406, 0.7308] | 0.9809 | 0.9793 | 985 | 91 | 0.4945 | 29 | 28/57 |
| 2015 | `vote_all` | hayır | 0/13 | 7/13 |  | 545 | 438 | 916 | 68655 | 0.3730 | [0.1679, 0.5295] | 0.5544 | [0.3351, 0.7269] | 0.9808 | 0.9793 | 983 | 92 | 0.4891 | 30 | 27/57 |
| 2016 | `control` | hayır | 0/1 |  | 0.2564 | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 91 | 108 | 123 | 42820 | 0.4252 | [0.0000, 0.8276] | 0.4573 | [0.0000, 0.6130] | 0.9946 | 0.9950 | 199 | 21 | 0.2857 | 5 | 3/8 |
| 2016 | `vote_all` | hayır | 0/13 | 7/13 |  | 95 | 111 | 119 | 42817 | 0.4439 | [0.0000, 0.8506] | 0.4612 | [0.0000, 0.6269] | 0.9947 | 0.9950 | 206 | 22 | 0.2273 | 5 | 3/8 |
| 2017 | `control` | hayır | 0/1 |  | 0.4145 | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 0.6364 | 3 | 3/6 |
| 2017 | `vote_summaries` | evet | 1/5 | 3/5 |  | 199 | 75 | 66 | 19503 | 0.7509 | [0.1628, 0.9363] | 0.7263 | [0.0000, 0.9315] | 0.9929 | 0.9866 | 274 | 25 | 0.2400 | 4 | 2/6 |
| 2017 | `vote_all` | evet | 1/13 | 7/13 |  | 183 | 31 | 82 | 19547 | 0.6906 | [0.0000, 0.8790] | 0.8551 | [0.0000, 0.9857] | 0.9943 | 0.9866 | 214 | 11 | 0.5455 | 3 | 3/6 |
| 2022 | `control` | evet | 1/1 |  | 0.1570 | 1056 | 1178 | 1134 | 62225 | 0.4822 | [0.3268, 0.6058] | 0.4727 | [0.3482, 0.6021] | 0.9648 | 0.9666 | 2234 | 139 | 0.3669 | 40 | 32/72 |
| 2022 | `vote_summaries` | evet | 5/5 | 3/5 |  | 1070 | 1231 | 1120 | 62172 | 0.4886 | [0.3348, 0.6117] | 0.4650 | [0.3432, 0.5922] | 0.9642 | 0.9666 | 2301 | 142 | 0.3451 | 41 | 31/72 |
| 2022 | `vote_all` | evet | 13/13 | 7/13 |  | 1078 | 1235 | 1112 | 62168 | 0.4922 | [0.3381, 0.6145] | 0.4661 | [0.3436, 0.5933] | 0.9642 | 0.9666 | 2313 | 145 | 0.3448 | 40 | 32/72 |
| 2023 | `control` | hayır | 0/1 |  | 0.2689 | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 0.3827 | 91 | 68/159 |
| 2023 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 1564 | 2046 | 2527 | 90854 | 0.3823 | [0.2848, 0.4631] | 0.4332 | [0.3568, 0.5159] | 0.9529 | 0.9578 | 3610 | 347 | 0.3746 | 88 | 71/159 |
| 2023 | `vote_all` | hayır | 0/13 | 7/13 |  | 1573 | 2099 | 2518 | 90801 | 0.3845 | [0.2886, 0.4622] | 0.4284 | [0.3507, 0.5094] | 0.9524 | 0.9578 | 3672 | 346 | 0.3728 | 89 | 70/159 |

## Kabul

`kesinlik farkı` oylama eksi kontroldür. `duyarlılık düşüşü` kontrol duyarlılığı eksi oylama duyarlılığıdır; negatif
değer bir kazançtır. Aralık, kesinlik farkının eşleştirilmiş HARP kümeli bootstrap aralığıdır. 2017'de 1000 çekilişin
982'si kullanılabildi (kontrolün veya oylamanın hiç alarm penceresi olmayan bir çekiliş atlanır).

| yıl | oylama | kontrol yedek | oylama yedek üyeleri | kontrol kesinliği | oylama kesinliği | kesinlik farkı | fark %95 aralığı | kullanılan bootstrap çekilişleri | duyarlılık düşüşü | kaçırılan diziler kontrol | kaçırılan diziler oylama | kesinlik daha yüksek | kaçırılan diziler fazla değil | duyarlılık düşüşü en çok 0.02 | yıllık birincil koşul sağlandı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `vote_summaries` | hayır | 0/5 | 0.6825 | 0.6950 | 0.0124 | [-0.0001, 0.0270] | 1000 | 0.0037 | 66 | 66 | evet | evet | evet | evet |
| 2014 | `vote_all` | hayır | 1/13 | 0.6825 | 0.6929 | 0.0104 | [-0.0002, 0.0207] | 1000 | 0.0045 | 66 | 66 | evet | evet | evet | evet |
| 2015 | `vote_summaries` | hayır | 0/5 | 0.5439 | 0.5574 | 0.0134 | [-0.0033, 0.0348] | 1000 | -0.0027 | 27 | 28 | evet | hayır | evet | hayır |
| 2015 | `vote_all` | hayır | 0/13 | 0.5439 | 0.5544 | 0.0105 | [-0.0023, 0.0266] | 1000 | 0.0000 | 27 | 27 | evet | evet | evet | evet |
| 2016 | `vote_summaries` | hayır | 0/5 | 0.4631 | 0.4573 | -0.0058 | [-0.0202, 0.0025] | 1000 | 0.0140 | 3 | 3 | hayır | evet | evet | hayır |
| 2016 | `vote_all` | hayır | 0/13 | 0.4631 | 0.4612 | -0.0019 | [-0.0078, 0.0121] | 1000 | -0.0047 | 3 | 3 | hayır | evet | evet | hayır |
| 2017 | `vote_summaries` | hayır | 1/5 | 0.8676 | 0.7263 | -0.1414 | [-0.2887, 0.1530] | 982 | -0.0830 | 3 | 2 | hayır | evet | evet | hayır |
| 2017 | `vote_all` | hayır | 1/13 | 0.8676 | 0.8551 | -0.0125 | [-0.0499, 0.0077] | 982 | -0.0226 | 3 | 3 | hayır | evet | evet | hayır |
| 2022 | `vote_summaries` | evet | 5/5 | 0.4727 | 0.4650 | -0.0077 | [-0.0170, -0.0011] | 1000 | -0.0064 | 32 | 31 | hayır | evet | evet | hayır |
| 2022 | `vote_all` | evet | 13/13 | 0.4727 | 0.4661 | -0.0066 | [-0.0163, -0.0008] | 1000 | -0.0100 | 32 | 32 | hayır | evet | evet | hayır |
| 2023 | `vote_summaries` | hayır | 0/5 | 0.4263 | 0.4332 | 0.0070 | [0.0014, 0.0129] | 1000 | 0.0056 | 68 | 71 | evet | hayır | evet | hayır |
| 2023 | `vote_all` | hayır | 0/13 | 0.4263 | 0.4284 | 0.0021 | [-0.0018, 0.0063] | 1000 | 0.0034 | 68 | 70 | evet | hayır | evet | hayır |

| aday | yıllık birincil koşulu sağlayan yıllar | all_year_primary | cycle25_primary | 2022 ve 2023 içinde bootstrap alt sınırı 0 üstünde | kontrole karşı hedef sağlandı | alarm yedek yılları | alarm kesinliği en az 0.50 olan yıllar (ikincil) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  | 2022 | 2014, 2015, 2017 |
| `vote_summaries` | 2014 | hayır | hayır | hayır | hayır | 2017, 2022 | 2014, 2015, 2017 |
| `vote_all` | 2014, 2015 | hayır | hayır | hayır | hayır | 2014, 2017, 2022 | 2014, 2015, 2017 |

## Oylamaların değiştirdiği alarm pencereleri

| yıl | oylama | kontrol alarm pencereleri | oylama alarm pencereleri | kontrolden farklı alarm pencereleri | kontrolün düşürülen alarm pencereleri | kontrole eklenen alarm pencereleri |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `vote_summaries` | 1008 | 977 | 47 | 39 | 8 |
| 2014 | `vote_all` | 1008 | 977 | 37 | 34 | 3 |
| 2015 | `vote_summaries` | 1002 | 985 | 79 | 48 | 31 |
| 2015 | `vote_all` | 1002 | 983 | 45 | 32 | 13 |
| 2016 | `vote_summaries` | 203 | 199 | 10 | 7 | 3 |
| 2016 | `vote_all` | 203 | 206 | 7 | 2 | 5 |
| 2017 | `vote_summaries` | 204 | 274 | 70 | 0 | 70 |
| 2017 | `vote_all` | 204 | 214 | 10 | 0 | 10 |
| 2022 | `vote_summaries` | 2234 | 2301 | 113 | 23 | 90 |
| 2022 | `vote_all` | 2234 | 2313 | 93 | 7 | 86 |
| 2023 | `vote_summaries` | 3723 | 3610 | 225 | 169 | 56 |
| 2023 | `vote_all` | 3723 | 3672 | 123 | 87 | 36 |

## Alarm veren üye sayısı (betimleyici)

Raporlanır, yargılanmaz. Her yıl için, kendi saklı alarm eşiğinde alarm veren üye sayısına göre değerlendirme pencereleri;
kontrolün alarm doğru pozitif pencerelerinde (`control_alert_tp`), kontrolün alarm yanlış pozitif pencerelerinde
(`control_alert_fp`) ve kontrolün alarm vermediği pozitif pencerelerde (`control_no_alert_positive`). Kontrol üyelerden
biridir.

`vote_summaries` (5 üye, çoğunluk 3):

| yıl | alt küme | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control_alert_tp` | 0 | 7 | 8 | 36 | 61 | 576 |
| 2014 | `control_alert_fp` | 0 | 5 | 19 | 48 | 58 | 190 |
| 2014 | `control_no_alert_positive` | 1605 | 98 | 39 | 6 | 0 | 0 |
| 2015 | `control_alert_tp` | 0 | 1 | 7 | 14 | 58 | 465 |
| 2015 | `control_alert_fp` | 0 | 17 | 23 | 39 | 56 | 322 |
| 2015 | `control_no_alert_positive` | 792 | 79 | 33 | 10 | 2 | 0 |
| 2016 | `control_alert_tp` | 0 | 1 | 4 | 4 | 7 | 78 |
| 2016 | `control_alert_fp` | 0 | 0 | 2 | 4 | 12 | 91 |
| 2016 | `control_no_alert_positive` | 106 | 6 | 6 | 2 | 0 | 0 |
| 2017 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 177 |
| 2017 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 27 |
| 2017 | `control_no_alert_positive` | 61 | 4 | 1 | 5 | 17 | 0 |
| 2022 | `control_alert_tp` | 0 | 0 | 5 | 13 | 47 | 991 |
| 2022 | `control_alert_fp` | 0 | 2 | 16 | 35 | 114 | 1011 |
| 2022 | `control_no_alert_positive` | 1027 | 58 | 30 | 10 | 9 | 0 |
| 2023 | `control_alert_tp` | 0 | 8 | 34 | 65 | 250 | 1230 |
| 2023 | `control_alert_fp` | 0 | 40 | 87 | 198 | 385 | 1426 |
| 2023 | `control_no_alert_positive` | 2282 | 146 | 57 | 15 | 4 | 0 |

`vote_all` (13 üye, çoğunluk 7):

| yıl | alt küme | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control_alert_tp` | 0 | 0 | 0 | 2 | 1 | 2 | 8 | 13 | 14 | 16 | 29 | 40 | 44 | 519 |
| 2014 | `control_alert_fp` | 0 | 0 | 0 | 1 | 2 | 8 | 10 | 15 | 19 | 16 | 24 | 36 | 36 | 153 |
| 2014 | `control_no_alert_positive` | 1538 | 93 | 53 | 40 | 16 | 5 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015 | `control_alert_tp` | 0 | 0 | 0 | 1 | 0 | 1 | 3 | 6 | 1 | 11 | 11 | 18 | 47 | 446 |
| 2015 | `control_alert_fp` | 0 | 0 | 1 | 2 | 4 | 7 | 13 | 13 | 14 | 17 | 27 | 33 | 32 | 294 |
| 2015 | `control_no_alert_positive` | 754 | 56 | 42 | 17 | 15 | 15 | 12 | 2 | 0 | 2 | 1 | 0 | 0 | 0 |
| 2016 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 1 | 1 | 3 | 6 | 5 | 75 |
| 2016 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 4 | 1 | 1 | 3 | 6 | 12 | 81 |
| 2016 | `control_no_alert_positive` | 100 | 6 | 4 | 4 | 1 | 0 | 3 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| 2017 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 6 | 167 |
| 2017 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 9 | 16 |
| 2017 | `control_no_alert_positive` | 60 | 5 | 0 | 2 | 7 | 3 | 5 | 3 | 1 | 2 | 0 | 0 | 0 | 0 |
| 2022 | `control_alert_tp` | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 6 | 12 | 26 | 145 | 864 |
| 2022 | `control_alert_fp` | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 6 | 22 | 42 | 50 | 69 | 105 | 879 |
| 2022 | `control_no_alert_positive` | 963 | 43 | 44 | 28 | 11 | 13 | 8 | 12 | 2 | 6 | 4 | 0 | 0 | 0 |
| 2023 | `control_alert_tp` | 0 | 0 | 1 | 2 | 4 | 3 | 13 | 21 | 25 | 54 | 101 | 146 | 174 | 1043 |
| 2023 | `control_alert_fp` | 0 | 0 | 0 | 0 | 6 | 15 | 43 | 49 | 90 | 112 | 164 | 185 | 290 | 1182 |
| 2023 | `control_no_alert_positive` | 2197 | 141 | 66 | 47 | 27 | 7 | 10 | 6 | 2 | 1 | 0 | 0 | 0 | 0 |

## İzleme katmanı

Her oylama, üyelerinin saklı izleme eşikleri ve aynı çoğunlukla. Hiçbir saklı izleme eşiği yedek değil.

| yıl | aday | yedek | yedek üyeler | çoğunluk | kontrol eşiği | TP | FP | FN | TN | duyarlılık | duyarlılık %95 aralığı | kesinlik | kesinlik %95 aralığı | doğruluk | hep-negatif doğruluğu | alarm pencereleri | olay dizileri | olay dizisi kesinliği | alarm verilen pozitif diziler | kaçırılan / pozitif diziler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | hayır | 0/1 |  | 0.0311 | 2146 | 9020 | 290 | 66895 | 0.8810 | [0.8065, 0.9357] | 0.1922 | [0.1318, 0.2594] | 0.8812 | 0.9689 | 11166 | 561 | 0.1551 | 82 | 6/88 |
| 2014 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 2163 | 9248 | 273 | 66667 | 0.8879 | [0.8170, 0.9402] | 0.1896 | [0.1304, 0.2560] | 0.8785 | 0.9689 | 11411 | 535 | 0.1514 | 82 | 6/88 |
| 2014 | `vote_all` | hayır | 0/13 | 7/13 |  | 2167 | 9251 | 269 | 66664 | 0.8896 | [0.8159, 0.9407] | 0.1898 | [0.1304, 0.2564] | 0.8785 | 0.9689 | 11418 | 537 | 0.1527 | 82 | 6/88 |
| 2015 | `control` | hayır | 0/1 |  | 0.0364 | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 0.0957 | 56 | 1/57 |
| 2015 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 1399 | 8398 | 62 | 60695 | 0.9576 | [0.8947, 0.9971] | 0.1428 | [0.0873, 0.1995] | 0.8801 | 0.9793 | 9797 | 464 | 0.0948 | 56 | 1/57 |
| 2015 | `vote_all` | hayır | 0/13 | 7/13 |  | 1395 | 8077 | 66 | 61016 | 0.9548 | [0.8898, 0.9962] | 0.1473 | [0.0905, 0.2048] | 0.8846 | 0.9793 | 9472 | 457 | 0.0963 | 56 | 1/57 |
| 2016 | `control` | hayır | 0/1 |  | 0.0471 | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 0.0400 | 8 | 0/8 |
| 2016 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 200 | 1725 | 14 | 41203 | 0.9346 | [0.4545, 1.0000] | 0.1039 | [0.0000, 0.1897] | 0.9597 | 0.9950 | 1925 | 148 | 0.0405 | 8 | 0/8 |
| 2016 | `vote_all` | hayır | 0/13 | 7/13 |  | 201 | 1711 | 13 | 41217 | 0.9393 | [0.4545, 1.0000] | 0.1051 | [0.0000, 0.1924] | 0.9600 | 0.9950 | 1912 | 146 | 0.0411 | 8 | 0/8 |
| 2017 | `control` | hayır | 0/1 |  | 0.0270 | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 0.0741 | 5 | 1/6 |
| 2017 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 242 | 1064 | 23 | 18514 | 0.9132 | [0.7692, 1.0000] | 0.1853 | [0.0000, 0.4589] | 0.9452 | 0.9866 | 1306 | 78 | 0.0641 | 5 | 1/6 |
| 2017 | `vote_all` | hayır | 0/13 | 7/13 |  | 243 | 1093 | 22 | 18485 | 0.9170 | [0.7692, 1.0000] | 0.1819 | [0.0000, 0.4556] | 0.9438 | 0.9866 | 1336 | 85 | 0.0706 | 5 | 1/6 |
| 2022 | `control` | hayır | 0/1 |  | 0.0183 | 2024 | 11917 | 166 | 51486 | 0.9242 | [0.8502, 0.9731] | 0.1452 | [0.1002, 0.1969] | 0.8158 | 0.9666 | 13941 | 587 | 0.0903 | 67 | 5/72 |
| 2022 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 2023 | 11772 | 167 | 51631 | 0.9237 | [0.8489, 0.9728] | 0.1466 | [0.1013, 0.1988] | 0.8180 | 0.9666 | 13795 | 579 | 0.0933 | 67 | 5/72 |
| 2022 | `vote_all` | hayır | 0/13 | 7/13 |  | 2028 | 11819 | 162 | 51584 | 0.9260 | [0.8523, 0.9750] | 0.1465 | [0.1013, 0.1984] | 0.8173 | 0.9666 | 13847 | 573 | 0.0890 | 67 | 5/72 |
| 2023 | `control` | hayır | 0/1 |  | 0.0405 | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 0.1620 | 149 | 10/159 |
| 2023 | `vote_summaries` | hayır | 0/5 | 3/5 |  | 3701 | 16036 | 390 | 76864 | 0.9047 | [0.8497, 0.9441] | 0.1875 | [0.1518, 0.2231] | 0.8306 | 0.9578 | 19737 | 744 | 0.1626 | 149 | 10/159 |
| 2023 | `vote_all` | hayır | 0/13 | 7/13 |  | 3699 | 16012 | 392 | 76888 | 0.9042 | [0.8503, 0.9438] | 0.1877 | [0.1520, 0.2233] | 0.8309 | 0.9578 | 19711 | 751 | 0.1651 | 150 | 9/159 |

İzleme katmanı doğruluğu, kontrol ve iki oylama için her yıl hep-negatif doğruluğunun altında.

## Üye eşikleri ve alarm pencereleri (betimleyici)

Her üyenin protokolün `frozen_thresholds` alanına kopyalanan saklı önceki yıl eşikleri ve her üyenin bu eşiklerdeki
izleme ve alarm pencere sayısı (etiket kullanılmadı).

| yıl | üye | kaynak | izleme eşiği | alarm eşiği | alarm yedek | izleme pencereleri | alarm pencereleri |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | `control` | 0.0311 | 0.4627 | hayır | 11166 | 1008 |
| 2014 | `near_miss_w3` | `near_miss` | 0.0306 | 0.4460 | hayır | 11901 | 834 |
| 2014 | `uniform_matched` | `near_miss` | 0.0302 | 0.4924 | hayır | 11346 | 868 |
| 2014 | `late_positive_w3` | `late_positive` | 0.0281 | 0.3929 | hayır | 11896 | 1265 |
| 2014 | `uniform_positive_matched` | `late_positive` | 0.0302 | 0.4587 | hayır | 11454 | 1019 |
| 2014 | `srs_flag` | `orbital_disk` | 0.0307 | 0.4653 | hayır | 11251 | 999 |
| 2014 | `orbital_phase` | `orbital_disk` | 0.0313 | 0.4780 | hayır | 11118 | 954 |
| 2014 | `disk_position` | `orbital_disk` | 0.0289 | 0.4747 | hayır | 11848 | 939 |
| 2014 | `both` | `orbital_disk` | 0.0298 | 0.5049 | evet | 11678 | 823 |
| 2014 | `srs_static` | `srs_evolution` | 0.0262 | 0.4404 | hayır | 12352 | 958 |
| 2014 | `srs_evolution` | `srs_evolution` | 0.0251 | 0.4184 | hayır | 12735 | 953 |
| 2014 | `age_only` | `life_phase` | 0.0309 | 0.4538 | hayır | 11184 | 1039 |
| 2014 | `life_phase` | `life_phase` | 0.0269 | 0.4318 | hayır | 12403 | 1154 |
| 2015 | `control` | `control` | 0.0364 | 0.2631 | hayır | 9475 | 1002 |
| 2015 | `near_miss_w3` | `near_miss` | 0.0375 | 0.2601 | hayır | 9840 | 1037 |
| 2015 | `uniform_matched` | `near_miss` | 0.0343 | 0.2611 | hayır | 9949 | 997 |
| 2015 | `late_positive_w3` | `late_positive` | 0.0300 | 0.2634 | hayır | 11077 | 960 |
| 2015 | `uniform_positive_matched` | `late_positive` | 0.0368 | 0.2596 | hayır | 9134 | 1017 |
| 2015 | `srs_flag` | `orbital_disk` | 0.0363 | 0.2628 | hayır | 9500 | 1017 |
| 2015 | `orbital_phase` | `orbital_disk` | 0.0362 | 0.2635 | hayır | 9479 | 1000 |
| 2015 | `disk_position` | `orbital_disk` | 0.0378 | 0.2642 | hayır | 9213 | 966 |
| 2015 | `both` | `orbital_disk` | 0.0379 | 0.2642 | hayır | 9183 | 970 |
| 2015 | `srs_static` | `srs_evolution` | 0.0350 | 0.2639 | hayır | 9393 | 1024 |
| 2015 | `srs_evolution` | `srs_evolution` | 0.0360 | 0.2664 | hayır | 9151 | 1013 |
| 2015 | `age_only` | `life_phase` | 0.0365 | 0.2633 | hayır | 9428 | 981 |
| 2015 | `life_phase` | `life_phase` | 0.0405 | 0.2492 | hayır | 8601 | 1127 |
| 2016 | `control` | `control` | 0.0471 | 0.2564 | hayır | 1923 | 203 |
| 2016 | `near_miss_w3` | `near_miss` | 0.0507 | 0.2419 | hayır | 2019 | 233 |
| 2016 | `uniform_matched` | `near_miss` | 0.0478 | 0.2574 | hayır | 1897 | 203 |
| 2016 | `late_positive_w3` | `late_positive` | 0.0462 | 0.2516 | hayır | 1955 | 208 |
| 2016 | `uniform_positive_matched` | `late_positive` | 0.0470 | 0.2600 | hayır | 1945 | 198 |
| 2016 | `srs_flag` | `orbital_disk` | 0.0477 | 0.2533 | hayır | 1911 | 209 |
| 2016 | `orbital_phase` | `orbital_disk` | 0.0474 | 0.2579 | hayır | 1919 | 203 |
| 2016 | `disk_position` | `orbital_disk` | 0.0486 | 0.2660 | hayır | 1958 | 207 |
| 2016 | `both` | `orbital_disk` | 0.0484 | 0.2650 | hayır | 1967 | 208 |
| 2016 | `srs_static` | `srs_evolution` | 0.0476 | 0.2467 | hayır | 1807 | 202 |
| 2016 | `srs_evolution` | `srs_evolution` | 0.0495 | 0.2384 | hayır | 1749 | 212 |
| 2016 | `age_only` | `life_phase` | 0.0488 | 0.2525 | hayır | 1850 | 206 |
| 2016 | `life_phase` | `life_phase` | 0.0407 | 0.2505 | hayır | 2526 | 257 |
| 2017 | `control` | `control` | 0.0270 | 0.4145 | hayır | 1301 | 204 |
| 2017 | `near_miss_w3` | `near_miss` | 0.0277 | 0.2637 | evet | 1312 | 295 |
| 2017 | `uniform_matched` | `near_miss` | 0.0255 | 0.2961 | hayır | 1309 | 287 |
| 2017 | `late_positive_w3` | `late_positive` | 0.0236 | 0.2955 | hayır | 1308 | 274 |
| 2017 | `uniform_positive_matched` | `late_positive` | 0.0251 | 0.2644 | hayır | 1312 | 304 |
| 2017 | `srs_flag` | `orbital_disk` | 0.0239 | 0.4338 | hayır | 1354 | 198 |
| 2017 | `orbital_phase` | `orbital_disk` | 0.0268 | 0.4155 | hayır | 1304 | 202 |
| 2017 | `disk_position` | `orbital_disk` | 0.0193 | 0.3912 | hayır | 1470 | 212 |
| 2017 | `both` | `orbital_disk` | 0.0195 | 0.3958 | hayır | 1461 | 210 |
| 2017 | `srs_static` | `srs_evolution` | 0.0271 | 0.4308 | hayır | 1263 | 195 |
| 2017 | `srs_evolution` | `srs_evolution` | 0.0216 | 0.2594 | hayır | 1347 | 318 |
| 2017 | `age_only` | `life_phase` | 0.0241 | 0.4356 | hayır | 1353 | 202 |
| 2017 | `life_phase` | `life_phase` | 0.0235 | 0.3661 | hayır | 1325 | 245 |
| 2022 | `control` | `control` | 0.0183 | 0.1570 | evet | 13941 | 2234 |
| 2022 | `near_miss_w3` | `near_miss` | 0.0197 | 0.1401 | evet | 13883 | 2369 |
| 2022 | `uniform_matched` | `near_miss` | 0.0189 | 0.1549 | evet | 13630 | 2238 |
| 2022 | `late_positive_w3` | `late_positive` | 0.0172 | 0.1500 | evet | 14366 | 2316 |
| 2022 | `uniform_positive_matched` | `late_positive` | 0.0187 | 0.1494 | evet | 13665 | 2423 |
| 2022 | `srs_flag` | `orbital_disk` | 0.0186 | 0.1574 | evet | 13832 | 2205 |
| 2022 | `orbital_phase` | `orbital_disk` | 0.0185 | 0.1439 | evet | 13836 | 2477 |
| 2022 | `disk_position` | `orbital_disk` | 0.0184 | 0.1573 | evet | 14220 | 2202 |
| 2022 | `both` | `orbital_disk` | 0.0184 | 0.1584 | evet | 14232 | 2185 |
| 2022 | `srs_static` | `srs_evolution` | 0.0176 | 0.1333 | evet | 14208 | 2587 |
| 2022 | `srs_evolution` | `srs_evolution` | 0.0168 | 0.1216 | evet | 14502 | 2887 |
| 2022 | `age_only` | `life_phase` | 0.0193 | 0.1515 | evet | 13588 | 2373 |
| 2022 | `life_phase` | `life_phase` | 0.0218 | 0.1641 | evet | 12504 | 1970 |
| 2023 | `control` | `control` | 0.0405 | 0.2689 | hayır | 19717 | 3723 |
| 2023 | `near_miss_w3` | `near_miss` | 0.0447 | 0.2935 | hayır | 19495 | 2931 |
| 2023 | `uniform_matched` | `near_miss` | 0.0410 | 0.2777 | hayır | 19816 | 3445 |
| 2023 | `late_positive_w3` | `late_positive` | 0.0378 | 0.2617 | hayır | 20381 | 4051 |
| 2023 | `uniform_positive_matched` | `late_positive` | 0.0397 | 0.2710 | hayır | 19617 | 3755 |
| 2023 | `srs_flag` | `orbital_disk` | 0.0413 | 0.2689 | hayır | 19554 | 3728 |
| 2023 | `orbital_phase` | `orbital_disk` | 0.0400 | 0.2697 | hayır | 19859 | 3681 |
| 2023 | `disk_position` | `orbital_disk` | 0.0404 | 0.2626 | hayır | 19917 | 3852 |
| 2023 | `both` | `orbital_disk` | 0.0409 | 0.2622 | hayır | 19814 | 3885 |
| 2023 | `srs_static` | `srs_evolution` | 0.0431 | 0.2857 | hayır | 18943 | 3404 |
| 2023 | `srs_evolution` | `srs_evolution` | 0.0427 | 0.3058 | hayır | 19111 | 2900 |
| 2023 | `age_only` | `life_phase` | 0.0407 | 0.2648 | hayır | 19797 | 3829 |
| 2023 | `life_phase` | `life_phase` | 0.0410 | 0.2749 | hayır | 19581 | 3322 |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutuldu, [yeniden etiketlenmiş tabloda etkinlik geçmişi](activity-history-relabelled-20261112.tr.md)
raporundan kopyalandı (o rapor bunları `artifacts/activity_history_20261109_r1` içinden kopyalar) ve yeniden
hesaplanmadı: dondurulmuş etiketlerde ilk etkinlik geçmişi testinin kontrolü, önceki yıl pencere duyarlılığı 0.90
eşiğinde. Farklı bir temel, etiket kümesi ve katmandır; değerler yukarıdaki tablolarla asla birleştirilmez ve onlarla
karşılaştırılamaz.

| yıl | aday | TP | FP | duyarlılık | kesinlik | AP |
| --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 2007 | 7634 | 0.8688 | 0.2082 | 0.5079 |
| 2015 | `control` | 1308 | 6294 | 0.9653 | 0.1721 | 0.4924 |
| 2016 | `control` | 162 | 1303 | 0.8950 | 0.1106 | 0.3664 |
| 2017 | `control` | 235 | 1035 | 0.9289 | 0.1850 | 0.8117 |
| 2022 | `control` | 414 | 8949 | 0.9834 | 0.0442 | 0.2800 |
| 2023 | `control` | 653 | 4852 | 0.8361 | 0.1186 | 0.2206 |

## Sınırlar

Daha önce incelenmiş yıllar: uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir. Her üye yılı bu protokolden
önce beş üye raporunda okundu ve raporlandı, fikir de bu sonuçlardan doğdu; sabit üye listesi, sabit katı çoğunluklar ve
saklı eşikler kazanan seçmeye karşı korur ama yılları bağımsız yapmaz. Üyeler 96 özeti, tarifleri, katları ve kalibrasyon
yıllarını paylaşır; bu nedenle hataları güçlü biçimde ilişkilidir ve bir oylama yalnızca üzerinde anlaşamadıkları
alarmları kaldırabilir; üyelerin çoğunun kaçırdığı bir patlamayı bulamaz. Kontrol iki oylamanın da üyesi ve aynı zamanda
referanstır. Her üye kendi önceki yıl eşiğini korur; bu nedenle yedek eşikli üyeler (2022'de tümü, 2017'de
`near_miss_w3`, 2014'te `both`) en iyi kesinlikli yedek eşikleriyle oy verir. İki çoğunluk önceden sabitlendi; bu boş
sonuç başka çoğunluklar, ağırlıklar veya üye kümeleri hakkında bir şey söylemez ve bunların hiçbiri bu sonuçlardan
seçilemez. `srs_flag`, `disk_position`, `both`, `srs_static` ve `srs_evolution`, yeniden etiketlenmiş etiketlerin de
dayandığı sonradan sabitlenmiş `NOAA_ARS` eşleştirmesini kullanır; bu nedenle `vote_all` bu kanalı devralır,
`vote_summaries` devralmaz; `age_only` ve `life_phase` saklı HARP kaydını kullanır. Ardışık saatlik pencereler 24
saatlerinin 23'ünde örtüşür ve HARP'lar tekrarlanır; bu nedenle sayımlar pencereler ve pozitif dizilerdir, asla bağımsız
olaylar değildir ve aralıklar HARP kümelidir. 2016 ve 2017'de az pozitif dizi (8 ve 6) ve geniş aralıklar vardır.
Bootstrap aralıkları saklı olasılıkları ve eşikleri sabit tutar; eğitim ve kalibrasyon belirsizliğini dışarıda bırakır.
Yeniden etiketlenmiş etiketler NOAA SGAS ve JSOC `NOAA_ARS` ile yapılmış bir eşleştirmedir, kesin doğru değildir.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_refit_vote --config config/refit-vote-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/refit-vote-v1.json", "artifact": "artifacts/<new directory>"}'
```

Yapılandırma sha256 `f000fb12536a483209b31102b2b375f344e831929104bff8b499779c34607455`; `phase1.json` sha256
`c1dbd03bedd845d9ecc5a55064d3d84f56392ebe12dd7a8036275818fa0b6914`; `report.json` sha256 `81ea7e0912848c2aacc834cd8fd9920732b92f0d34003cdcb5e533e3b9cd9130`. Yeni bir çıktı dizini kullanın; çalıştırıcı var olan
bir dizinin üzerine yazmayı reddeder.
