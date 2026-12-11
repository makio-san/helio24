# Benimsenen hatta alarm katmanında bileşen logitlerinin ve nedensel skor eğiliminin önceki kat lojistik yığını (2026-12-11)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Temel 2026-11-12 tarihinde değişti, çünkü dondurulmuş
etiketler eşlenmiş 2022 ile 2023 arası M/X patlamalarının %30'undan azını kapsıyordu. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `T3_no_gain`, sonuç etiketi `result:no-gain`; kural herhangi bir yığın eğitilmeden önce
[`config/prior-fold-trend-stack-v1.json`](../config/prior-fold-trend-stack-v1.json) içinde donduruldu. Protokol bir
`acceptance_rule` taşır (`decision.specific_candidates_meeting_goal >= 1`); Hale `interpret_result`,
`artifacts/prior_fold_trend_stack_20261211_r1` üzerinde gözlenen değer 0 ile `reject` döndürür. Bu karar sonuçtur ve
dondurulmuş okuma onunla uyuşur: ne `restack_constituents` ne de `trend_stack` `specific_goal` koşulunu sağlar
(`T1_stack_helps` uygulanmaz) ve `restack_control` dahil hiçbir aday kontrole karşı hedefi sağlamaz
(`T2_restack_or_unattributed` uygulanmaz). Saklı bileşen logitlerinin önceki kat lojistik yığını, kontrol logitinin
nedensel 6 ve 24 saatlik değişimiyle veya onsuz, 24 saatlik alarm kesinliğini dondurulmuş kurala göre yükseltmez.

- Değerlendirilebilir yıllar 2015, 2016, 2017 ve 2023'tür. 2014 ve 2022 burada değerlendirilemez: 2014 yığını saklı
  2013 tahminlerine, 2022 yığını saklı 2021 tahminlerine ihtiyaç duyardı ve ikisi de yoktur (2013 benimsenen hattın
  değerlendirme yılı değildir ve 2021 katı atlanmıştır). 2018 ile 2021 arası benimsenen hat tarafından atlanır.
- Kontrole karşı yıllık birincil kabul koşulunu `restack_control` yalnızca 2015'te (aynı 57 pozitif diziden 27'si
  kaçırılarak 0.5439'a karşı 0.5444 kesinlik, eşleştirilmiş aralık [-0.0118, 0.0143]) ve `trend_stack` yalnızca 2016'da
  (0.4631'e karşı 0.4658, 8 diziden 3'e karşı 2 kaçırılan, aralık [-0.0283, 0.0697]) sağlar. `restack_constituents` hiçbir
  yılda sağlamaz. Hiçbir aday `all_year_primary` koşulunu sağlamaz.
- 2015: iki yeni yığın da duyarlılığı yükseltir (0.3730'a karşı 0.4134 ve 0.3977) ve daha az dizi kaçırır (27'ye karşı
  24 ve 25), ancak kesinlikleri 0.4931 ve 0.4846'ya düşer; iki eşleştirilmiş aralık da 0'ın altındadır.
- 2017: her yığın daha düşük eşiklerde kontrolden daha fazla pencerede alarm verir; kesinlik 0.8676'dan 0.7805
  (`restack_control`), 0.6273 ve 0.6139'a düşerken 6 pozitif diziden bir tanesi daha alarm alır.
- Döngü 25, 2023 üzerindeki tek yıllık yol. 2023 değerlendirilebilir tek döngü 25 yılıdır, bu nedenle bu yol HARP
  kümeli bootstrap ile tek bir yıla dayanır ve önceki protokollerin iki yıllık (2022 ve 2023) yollarından daha zayıf
  bir kanıttır. 2023'te her yığın, kontrolünkine yakın eşiklerde kontrolün 3723 alarm penceresini kabaca ikiye
  katlar (7308, 7254 ve 7247): duyarlılık 0.3879'dan yaklaşık 0.62'ye çıkar ve 159 diziden kaçırılanlar 68'den 43 ile
  47 arasına iner, ancak kesinlik 0.4263'ten 0.3474, 0.3502 ve 0.3499'a düşer ve üç eşleştirilmiş aralığın tümü 0'ın
  altındadır. `cycle25_primary` her aday için sağlanmaz.
- `restack_control`'e karşı iki yeni yığın da yalnızca 2016'da kazanır. 2023'te kesinlikleri 0.0027 ve 0.0025 daha
  yüksektir, ancak 43'e karşı 47 dizi kaçırırlar. Skor eğilimi öğrenilmiş karışım ağırlıklarına ölçülebilir bir şey
  eklemez: `trend_stack`, `restack_constituents`'i yalnızca 2016'da geçer ve farklarının her eşleştirilmiş aralığı 0'ı
  içerir.
- İkincil, raporlanır ve yargılanmaz: alarm kesinliği kontrol ve `restack_control` için 2015 ve 2017'de, iki yeni yığın
  için yalnızca 2017'de en az 0.50'dir. Hiçbir saklı veya yığın alarm eşiği yedek değildir.

Sonuç: bu kanıta göre saklı bileşen logitlerinin önceki kat yığını ve onun üzerine nedensel skor eğilimi, benimsenen
hattın önceki yıl eşiklerinde daha yüksek alarm kesinliğine giden yollar değildir. Yığınlar, eğitim yılının modeli ile
değerlendirilen model arasındaki değişimi devralır; 2023'te bu değişim alarm katmanını çok daha düşük kesinlikli ve
daha yüksek duyarlılıklı bir noktaya taşır ve dondurulmuş kural bunu bir kazanç saymaz. Hiçbir model terfi ettirilmez
ve hiçbir alarm, eşik, topluluk ağırlığı, çalışma noktası veya pano ayarı değiştirilmez. Çalıştırma protokolün bütçesi
olan 12 yığın eğitimi, 0 tarif eğitimi ve 0 kontrol yeniden eğitimi kullandı ve hiçbir şey indirmedi. Ayrılmış 2024 ile
2025 testine erişilmedi.

## Neden denendi

Fikir kaydı #45. Alarm, iki kalibre bileşenin sabit 0.45/0.55 karışımını
([`config/walk-forward-v1.json`](../config/walk-forward-v1.json), hiç yeniden tahmin edilmedi) ve yalnızca o saatin
skorunu kullanır. [Alarm bekleme süresi](alert-cooldown-20261125.tr.md) raporu, 2015, 2016, 2017, 2022 ve 2023'te
kontrol alarm yanlış pozitiflerinin en büyük sınıfının oyalanan pencereler olduğunu buldu; uzun alarm olay dizilerini
kesmek ise yardımcı olmadı (`C3_no_gain`). Bu protokol bu nedenle skorun yönünü (6 ve 24 saatteki değişimini) ve
öğrenilmiş karışım ağırlıklarını, önceki katın saklı örneklem dışı tahminleri üzerinde eğiterek, yeni bir tarif
eğitimi olmadan ve hiçbir `models.joblib` açmadan test etti.

## Ne çalıştırıldı

Protokolün birleştirildiği haliyle (`config/prior-fold-trend-stack-v1.json`, kayıt #45, `179afdf` içinde birleştirildi)
tek bir yürütmesi, `main` commit'i `31b3c18` üzerinden: 3 aday ve kontrol, 4 yıl, 12 yığın eğitimi, 0 tarif eğitimi, 0
kontrol yeniden eğitimi, 0 indirme. Duvar saati süresi 35 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_trend_stack --config config/prior-fold-trend-stack-v1.json --output artifacts/prior_fold_trend_stack_20261211_r1
```

| öğe | sha256 |
| --- | --- |
| `config/prior-fold-trend-stack-v1.json` | `a47845e8657431605552c7005880ecc02a5b13373adee7ceeb219d97b08a2545` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (kontrol) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (etiketler) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/walk-forward-v1.json` | `7c48fd7381456bee22f928b44da537880f06b4d70fd2b38b822279474c616303` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `config/activity-history-v2.json` | `4c3da3f030a6154585c016e03277654e8ca1a86dd8275170deadd0b8d149064a` |
| `config/alert-cooldown-v1.json` | `ebae981393830c7b53ed1ff4cce68f8e9a4ebfcdb4b25c8e701fe76224053690` |
| `artifacts/prior_fold_trend_stack_20261211_r1/phase1.json` | `60661aaf581eba52dc8c140c7481cc222ad1f147b1bb964bc774767b06ca98f7` |
| `artifacts/prior_fold_trend_stack_20261211_r1/thresholds.json` | `ae77c03696483391fb931da1a85c155e8d82a53c6f51337ee47897dd6a2d9a5a` |
| `artifacts/prior_fold_trend_stack_20261211_r1/stacks.json` | `f554439a81ad9e866b9ed45adada257ba2976612f5540318b5d1a64dc58f68f2` |
| `artifacts/prior_fold_trend_stack_20261211_r1/population.csv` | `5c9612b37f78e17c7400800855f9b6bf35f9b236af252ff3125568fab75fc747` |
| `artifacts/prior_fold_trend_stack_20261211_r1/results.csv` | `4d29f9c65c0ee510fb7a6621ccf67c237e13d1fe6bffc35caf34d34b846f8387` |
| `artifacts/prior_fold_trend_stack_20261211_r1/intervals.csv` | `de8687180b53332cd5034ed46b102ee5d6269a25f0fa742b1b300ff56b9bcd39` |
| `artifacts/prior_fold_trend_stack_20261211_r1/report.json` | `9cd152e4af64de0133af65a61c75b4769a48bfa70c02800f693fddd13fde7761` |

Çalıştırmadan önce protokolün adını verdiği her girdi sha256 değerine göre denetlendi: tablo raporu, kontrol raporu,
hat ve temel protokoller, çalışma noktası, kabul kaynağı ve yön kaynağı. Çalıştırıcı yıllık kontrol dosyalarını
kontrolün `artifact_hashes` değerlerine göre, saklı topluluk özdeşliğini (1e-12 içinde 0.45 logistic artı 0.55
xgboost), kat özdeşliğini (saklı Y-1 pencereleri kontrol katı Y'nin kalibrasyon pencerelerine eşittir, saklı hedefler
yeniden etiketlenmiş etiketlere eşittir ve ortak HARP yoktur) ve protokolün her popülasyon sayımını denetledi. Hiçbir
`models.joblib` açılmadı. Yığın girdileri, 12 yığın eğitimi, eşikleri ve değerlendirme olasılıkları herhangi bir
değerlendirme etiketi okunmadan önce yazıldı ve özetlendi (`phase1.json`) ve değerlendirmeden sonra da kayıtlı
özetlerini korudu.

## Yöntem

Popülasyon: her değerlendirilebilir Y yılı için Y-1 yılının (yığın eğitimi) ve Y yılının (değerlendirme) saklı
örneklem dışı tahminleri, HARP ve saat başına bir pencere. `d6` ve `d24`, aynı HARP'ın tam 6 veya 24 saat önceki bir
penceresi aynı saklı yılda bulunduğunda vardır.

| yıl | yığın eğitim yılı | eğitim satırları | eğitim pozitifleri | eğitim HARP'ları | eğitim d6 mevcut | eğitim d24 mevcut | değerlendirme satırları | değerlendirme HARP'ları | değerlendirme d6 mevcut | değerlendirme d24 mevcut | ortak HARP'lar |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | 2014 | 78351 | 2436 | 637 | 70772 | 61685 | 70554 | 600 | 64088 | 55582 | 0 |
| 2016 | 2015 | 70554 | 1461 | 600 | 64088 | 55582 | 43142 | 357 | 39338 | 34331 | 0 |
| 2017 | 2016 | 43142 | 214 | 357 | 39338 | 34331 | 19843 | 163 | 18153 | 15928 | 0 |
| 2023 | 2022 | 65593 | 2190 | 544 | 59501 | 50430 | 96991 | 751 | 88786 | 76472 | 0 |

Adaylar, herhangi bir sonuçtan önce sabitlendi. `control`: `artifacts/walk_forward_v2_20261112_r1` içindeki saklı
topluluk olasılıkları ve saklı izleme ve alarm eşikleri. `restack_control`: yalnızca kontrol logitinin önceki kat
lojistik yığını, yığınlama ve eşik adımı için eşleştirilmiş kontrol. `restack_constituents`: `logit_logistic` ve
`logit_xgboost` yığını, karışım ağırlıklarını öğrenir. `trend_stack`: `logit_logistic`, `logit_xgboost`, `d6`, `d24`,
`missing_d6` ve `missing_d24` yığını; burada `d6` ve `d24`, t anındaki kontrol logitinden aynı HARP'ın t - 6 ve t - 24
saatteki kontrol logitinin çıkarılmasıdır (yoksa 0 ve eksiklik göstergesi 1). Her yığın StandardScaler ve ardından
LogisticRegression'dır (C 1.0, lbfgs, max_iter 2000, random_state 24) ve Y-1 yılının her penceresi üzerinde saklı
hedefiyle eğitilir. İzleme (pencere duyarlılığı 0.90) ve alarm (kesinlik 0.50, duyarlılık tabanı 0.10, bayraklı en iyi
kesinlik yedeği) eşikleri, Y-1 yılındaki kendi yığın olasılıkları üzerinde seçilir ve Y yılına değiştirilmeden
uygulanır.

Kabul, [`config/activity-history-v2.json`](../config/activity-history-v2.json) ile aynı: bir aday, alarm kesinliği
kontrolden yüksek, kaçırılan pozitif dizileri kontrolden fazla değil ve pencere duyarlılığı en çok 0.02 düşmüşse yıllık
birincil kabul koşulunu sağlar. `all_year_primary`: bu dört değerlendirilebilir yılın tümünde geçerli.
`cycle25_primary`: 2023'te geçerli. Bir aday kontrole karşı hedefi `all_year_primary` ile veya kesinlik farkının
eşleştirilmiş HARP kümeli bootstrap aralığının alt sınırı (1000 çekiliş, tohum 24, yüzde 2.5 ve 97.5 nicelikleri)
2023'te 0'ın üstündeyken `cycle25_primary` ile sağlar. `specific_goal`: `restack_constituents` veya `trend_stack`
kontrole karşı hedefi bir yolla sağlar ve o yolun her yılında `restack_control`'ü geçer (referans olarak
`restack_control` ile aynı yıllık kural).

Okuma kuralı, bu sırayla uygulanır: `restack_constituents` veya `trend_stack` `specific_goal` koşulunu sağlıyorsa
`T1_stack_helps`; aksi halde herhangi bir aday kontrole karşı hedefi sağlıyorsa `T2_restack_or_unattributed`; aksi
halde `T3_no_gain`.

Sayımlar örtüşen saatlik pencerelerdir. Pozitif dizi, bir HARP'ın ardışık pozitif pencerelerinden oluşan gruptur. Olay
dizisi, bir HARP'ın ardışık alarm pencerelerinden oluşan gruptur. Hiçbiri bağımsız bir olay değildir.

## Alarm katmanı

Kesinlik, sağlanan pencere duyarlılığı ve kaçırılan pozitif dizilerle birlikte verilir. Aralıklar HARP kümeli
bootstrap aralıklarıdır. `eşik` adayın alarm eşiğidir: kontrol için saklı, yığınlar için yığın eğitim yılında seçilmiş.
`eğitim yılı duyarlılığı` ve `eğitim yılı kesinliği`, o eşikte eşiğin seçildiği yıldaki değerlerdir (kontrol için
saklı kalibrasyon değerleri). Hiçbir yıl hiçbir aday için alarm yedek yılı değildir.

| yıl | aday | eşik | eğitim yılı duyarlılığı | eğitim yılı kesinliği | yedek | TP | FP | FN | TN | duyarlılık | duyarlılık %95 aralığı | kesinlik | kesinlik %95 aralığı | doğruluk | hep-negatif doğruluğu | alarm pencereleri | olay dizileri | isabetli olay dizileri | olay dizisi kesinliği | medyan gecikme saati | kaçırılan / pozitif diziler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 0.2631 | 0.4906 | 0.5000 | hayır | 545 | 457 | 916 | 68636 | 0.3730 | [0.1693, 0.5283] | 0.5439 | [0.3286, 0.7166] | 0.9805 | 0.9793 | 1002 | 99 | 47 | 0.4747 | 0.0 | 27/57 |
| 2015 | `restack_control` | 0.2929 | 0.4598 | 0.5000 | hayır | 576 | 482 | 885 | 68611 | 0.3943 | [0.1858, 0.5517] | 0.5444 | [0.3303, 0.7128] | 0.9806 | 0.9793 | 1058 | 101 | 48 | 0.4752 | 0.0 | 27/57 |
| 2015 | `restack_constituents` | 0.3111 | 0.4651 | 0.5000 | hayır | 604 | 621 | 857 | 68472 | 0.4134 | [0.1973, 0.5701] | 0.4931 | [0.2812, 0.6580] | 0.9791 | 0.9793 | 1225 | 129 | 58 | 0.4496 | 0.0 | 24/57 |
| 2015 | `trend_stack` | 0.3145 | 0.4635 | 0.5000 | hayır | 581 | 618 | 880 | 68475 | 0.3977 | [0.1717, 0.5676] | 0.4846 | [0.2542, 0.6546] | 0.9788 | 0.9793 | 1199 | 122 | 46 | 0.3770 | 0.0 | 25/57 |
| 2016 | `control` | 0.2564 | 0.4969 | 0.5000 | hayır | 94 | 109 | 120 | 42819 | 0.4393 | [0.0000, 0.8506] | 0.4631 | [0.0000, 0.6230] | 0.9947 | 0.9950 | 203 | 21 | 6 | 0.2857 | 1.0 | 3/8 |
| 2016 | `restack_control` | 0.3055 | 0.4661 | 0.5000 | hayır | 104 | 142 | 110 | 42786 | 0.4860 | [0.0000, 0.8966] | 0.4228 | [0.0000, 0.5757] | 0.9942 | 0.9950 | 246 | 37 | 9 | 0.2432 | 2.5 | 2/8 |
| 2016 | `restack_constituents` | 0.2984 | 0.4764 | 0.5000 | hayır | 106 | 125 | 108 | 42803 | 0.4953 | [0.0000, 0.9080] | 0.4589 | [0.0000, 0.6155] | 0.9946 | 0.9950 | 231 | 29 | 8 | 0.2759 | 2.5 | 2/8 |
| 2016 | `trend_stack` | 0.2893 | 0.4894 | 0.5000 | hayır | 102 | 117 | 112 | 42811 | 0.4766 | [0.0000, 0.8966] | 0.4658 | [0.0000, 0.6667] | 0.9947 | 0.9950 | 219 | 25 | 8 | 0.3200 | 4.0 | 2/8 |
| 2017 | `control` | 0.4145 | 0.2196 | 0.5000 | hayır | 177 | 27 | 88 | 19551 | 0.6679 | [0.0000, 0.8535] | 0.8676 | [0.0000, 1.0000] | 0.9942 | 0.9866 | 204 | 11 | 7 | 0.6364 | 2.0 | 3/6 |
| 2017 | `restack_control` | 0.3467 | 0.3224 | 0.5000 | hayır | 192 | 54 | 73 | 19524 | 0.7245 | [0.0698, 0.9172] | 0.7805 | [0.0000, 0.9536] | 0.9936 | 0.9866 | 246 | 21 | 8 | 0.3810 | 2.0 | 2/6 |
| 2017 | `restack_constituents` | 0.2834 | 0.4159 | 0.5000 | hayır | 202 | 120 | 63 | 19458 | 0.7623 | [0.1860, 0.9363] | 0.6273 | [0.0000, 0.8941] | 0.9908 | 0.9866 | 322 | 28 | 6 | 0.2143 | 1.5 | 2/6 |
| 2017 | `trend_stack` | 0.2700 | 0.4065 | 0.5000 | hayır | 194 | 122 | 71 | 19456 | 0.7321 | [0.2326, 0.9236] | 0.6139 | [0.0000, 0.9183] | 0.9903 | 0.9866 | 316 | 27 | 7 | 0.2593 | 1.5 | 2/6 |
| 2023 | `control` | 0.2689 | 0.4461 | 0.5000 | hayır | 1587 | 2136 | 2504 | 90764 | 0.3879 | [0.2918, 0.4663] | 0.4263 | [0.3483, 0.5053] | 0.9522 | 0.9578 | 3723 | 358 | 137 | 0.3827 | 0.0 | 68/159 |
| 2023 | `restack_control` | 0.2684 | 0.4662 | 0.5000 | hayır | 2539 | 4769 | 1552 | 88131 | 0.6206 | [0.5173, 0.7058] | 0.3474 | [0.2904, 0.4077] | 0.9348 | 0.9578 | 7308 | 470 | 161 | 0.3426 | 0.0 | 43/159 |
| 2023 | `restack_constituents` | 0.2750 | 0.4667 | 0.5000 | hayır | 2540 | 4714 | 1551 | 88186 | 0.6209 | [0.5196, 0.7038] | 0.3502 | [0.2940, 0.4104] | 0.9354 | 0.9578 | 7254 | 472 | 157 | 0.3326 | 0.0 | 47/159 |
| 2023 | `trend_stack` | 0.2775 | 0.4685 | 0.5000 | hayır | 2536 | 4711 | 1555 | 88189 | 0.6199 | [0.5212, 0.7030] | 0.3499 | [0.2937, 0.4087] | 0.9354 | 0.9578 | 7247 | 437 | 157 | 0.3593 | 0.0 | 47/159 |

## Kontrole karşı kabul

`kesinlik farkı` aday eksi referanstır. `duyarlılık düşüşü` referans duyarlılığı eksi aday duyarlılığıdır; negatif
değer bir kazançtır. Aralık, kesinlik farkının eşleştirilmiş HARP kümeli bootstrap aralığıdır. 2017'de kontrole karşı
1000 çekilişin 982'si kullanılabildi (taraflardan birinin hiç alarm penceresi olmayan çekiliş atlanır).

| yıl | aday | referans | referans kesinliği | aday kesinliği | kesinlik farkı | fark %95 aralığı | kullanılan bootstrap çekilişleri | duyarlılık düşüşü | kaçırılan diziler referans | kaçırılan diziler aday | kesinlik daha yüksek | kaçırılan diziler fazla değil | duyarlılık düşüşü en çok 0.02 | yıllık birincil koşul sağlandı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `restack_control` | `control` | 0.5439 | 0.5444 | 0.0005 | [-0.0118, 0.0143] | 1000 | -0.0212 | 27 | 27 | evet | evet | evet | evet |
| 2015 | `restack_constituents` | `control` | 0.5439 | 0.4931 | -0.0509 | [-0.1071, -0.0157] | 1000 | -0.0404 | 27 | 24 | hayır | evet | evet | hayır |
| 2015 | `trend_stack` | `control` | 0.5439 | 0.4846 | -0.0593 | [-0.1205, -0.0252] | 1000 | -0.0246 | 27 | 25 | hayır | evet | evet | hayır |
| 2016 | `restack_control` | `control` | 0.4631 | 0.4228 | -0.0403 | [-0.1382, 0.0110] | 1000 | -0.0467 | 3 | 2 | hayır | evet | evet | hayır |
| 2016 | `restack_constituents` | `control` | 0.4631 | 0.4589 | -0.0042 | [-0.0547, 0.0377] | 1000 | -0.0561 | 3 | 2 | hayır | evet | evet | hayır |
| 2016 | `trend_stack` | `control` | 0.4631 | 0.4658 | 0.0027 | [-0.0283, 0.0697] | 1000 | -0.0374 | 3 | 2 | evet | evet | evet | evet |
| 2017 | `restack_control` | `control` | 0.8676 | 0.7805 | -0.0872 | [-0.1953, 0.0968] | 982 | -0.0566 | 3 | 2 | hayır | evet | evet | hayır |
| 2017 | `restack_constituents` | `control` | 0.8676 | 0.6273 | -0.2403 | [-0.4141, 0.1155] | 982 | -0.0943 | 3 | 2 | hayır | evet | evet | hayır |
| 2017 | `trend_stack` | `control` | 0.8676 | 0.6139 | -0.2537 | [-0.4475, 0.1568] | 982 | -0.0642 | 3 | 2 | hayır | evet | evet | hayır |
| 2023 | `restack_control` | `control` | 0.4263 | 0.3474 | -0.0788 | [-0.1229, -0.0408] | 1000 | -0.2327 | 68 | 43 | hayır | evet | evet | hayır |
| 2023 | `restack_constituents` | `control` | 0.4263 | 0.3502 | -0.0761 | [-0.1203, -0.0378] | 1000 | -0.2330 | 68 | 47 | hayır | evet | evet | hayır |
| 2023 | `trend_stack` | `control` | 0.4263 | 0.3499 | -0.0763 | [-0.1210, -0.0379] | 1000 | -0.2320 | 68 | 47 | hayır | evet | evet | hayır |

## restack_control'e karşı

Referans olarak `restack_control` ile aynı yıllık kural (`beats_restack`). Her aday kendi önceki kat eşiklerini
kullanır.

| yıl | aday | referans | referans kesinliği | aday kesinliği | kesinlik farkı | fark %95 aralığı | kullanılan bootstrap çekilişleri | duyarlılık düşüşü | kaçırılan diziler referans | kaçırılan diziler aday | kesinlik daha yüksek | kaçırılan diziler fazla değil | duyarlılık düşüşü en çok 0.02 | yıllık birincil koşul sağlandı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `restack_constituents` | `restack_control` | 0.5444 | 0.4931 | -0.0514 | [-0.1022, -0.0221] | 1000 | -0.0192 | 27 | 24 | hayır | evet | evet | hayır |
| 2015 | `trend_stack` | `restack_control` | 0.5444 | 0.4846 | -0.0599 | [-0.1189, -0.0279] | 1000 | -0.0034 | 27 | 25 | hayır | evet | evet | hayır |
| 2016 | `restack_constituents` | `restack_control` | 0.4228 | 0.4589 | 0.0361 | [0.0000, 0.1246] | 1000 | -0.0093 | 2 | 2 | evet | evet | evet | evet |
| 2016 | `trend_stack` | `restack_control` | 0.4228 | 0.4658 | 0.0430 | [0.0000, 0.1803] | 1000 | 0.0093 | 2 | 2 | evet | evet | evet | evet |
| 2017 | `restack_constituents` | `restack_control` | 0.7805 | 0.6273 | -0.1532 | [-0.2280, 0.0183] | 1000 | -0.0377 | 2 | 2 | hayır | evet | evet | hayır |
| 2017 | `trend_stack` | `restack_control` | 0.7805 | 0.6139 | -0.1666 | [-0.2736, 0.0583] | 1000 | -0.0075 | 2 | 2 | hayır | evet | evet | hayır |
| 2023 | `restack_constituents` | `restack_control` | 0.3474 | 0.3502 | 0.0027 | [-0.0017, 0.0078] | 1000 | -0.0002 | 43 | 47 | evet | hayır | evet | hayır |
| 2023 | `trend_stack` | `restack_control` | 0.3474 | 0.3499 | 0.0025 | [-0.0048, 0.0102] | 1000 | 0.0007 | 43 | 47 | evet | hayır | evet | hayır |

## Öğrenilmiş karışım ağırlıklarına karşı skor eğilimi (betimleyici)

Önceden betimleyici olarak adlandırıldı (`trend_beats_constituents`); okumayı asla değiştirmez.

| yıl | aday | referans | referans kesinliği | aday kesinliği | kesinlik farkı | fark %95 aralığı | kullanılan bootstrap çekilişleri | duyarlılık düşüşü | kaçırılan diziler referans | kaçırılan diziler aday | kesinlik daha yüksek | kaçırılan diziler fazla değil | duyarlılık düşüşü en çok 0.02 | yıllık birincil koşul sağlandı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `trend_stack` | `restack_constituents` | 0.4931 | 0.4846 | -0.0085 | [-0.0412, 0.0149] | 1000 | 0.0157 | 24 | 25 | hayır | hayır | evet | hayır |
| 2016 | `trend_stack` | `restack_constituents` | 0.4589 | 0.4658 | 0.0069 | [-0.0148, 0.0760] | 1000 | 0.0187 | 2 | 2 | evet | evet | evet | evet |
| 2017 | `trend_stack` | `restack_constituents` | 0.6273 | 0.6139 | -0.0134 | [-0.0662, 0.0714] | 1000 | 0.0302 | 2 | 2 | hayır | evet | hayır | hayır |
| 2023 | `trend_stack` | `restack_constituents` | 0.3502 | 0.3499 | -0.0002 | [-0.0060, 0.0055] | 1000 | 0.0010 | 47 | 47 | hayır | evet | evet | hayır |

## Aday başına özet

| aday | kontrole karşı yıllık birincil koşulu sağlayan yıllar | all_year_primary | cycle25_primary | 2023'te bootstrap alt sınırı 0'ın üstünde | kontrole karşı hedef sağlandı | restack_control'ü geçtiği yıllar | specific_goal | alarm yedek yılları | alarm kesinliği en az 0.50 olan yıllar (ikincil) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `control` |  |  |  |  |  |  |  |  | 2015, 2017 |
| `restack_control` | 2015 | hayır | hayır | hayır | hayır |  |  |  | 2015, 2017 |
| `restack_constituents` |  | hayır | hayır | hayır | hayır | 2016 | hayır |  | 2017 |
| `trend_stack` | 2016 | hayır | hayır | hayır | hayır | 2016 | hayır |  | 2017 |

## Yığınların değiştirdiği alarm pencereleri

| yıl | aday | kontrol alarm pencereleri | aday alarm pencereleri | kontrolden farklı alarm pencereleri |
| --- | --- | --- | --- | --- |
| 2015 | `restack_control` | 1002 | 1058 | 56 |
| 2015 | `restack_constituents` | 1002 | 1225 | 295 |
| 2015 | `trend_stack` | 1002 | 1199 | 311 |
| 2016 | `restack_control` | 203 | 246 | 43 |
| 2016 | `restack_constituents` | 203 | 231 | 38 |
| 2016 | `trend_stack` | 203 | 219 | 34 |
| 2017 | `restack_control` | 204 | 246 | 42 |
| 2017 | `restack_constituents` | 204 | 322 | 118 |
| 2017 | `trend_stack` | 204 | 316 | 122 |
| 2023 | `restack_control` | 3723 | 7308 | 3585 |
| 2023 | `restack_constituents` | 3723 | 7254 | 3535 |
| 2023 | `trend_stack` | 3723 | 7247 | 3540 |

`restack_control` kontrol logitinde monotondur, bu nedenle alarmları kontrolünkilerden yalnızca eşiği yoluyla ayrılır.
2023'te 2022 yığını 2023 kontrol skorlarını yukarı taşır: eşiği (0.2684) kontrolünkine (0.2689) yakındır, ancak
3723'e karşı 7308 pencerede alarm verir.

## İzleme katmanı

Her aday kendi izleme eşiğiyle. Hiçbir izleme eşiği yedek değildir.

| yıl | aday | eşik | eğitim yılı duyarlılığı | eğitim yılı kesinliği | yedek | TP | FP | FN | TN | duyarlılık | duyarlılık %95 aralığı | kesinlik | kesinlik %95 aralığı | doğruluk | hep-negatif doğruluğu | alarm pencereleri | olay dizileri | isabetli olay dizileri | olay dizisi kesinliği | medyan gecikme saati | kaçırılan / pozitif diziler |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 0.0364 |  |  | hayır | 1396 | 8079 | 65 | 61014 | 0.9555 | [0.8917, 0.9971] | 0.1473 | [0.0905, 0.2045] | 0.8846 | 0.9793 | 9475 | 460 | 44 | 0.0957 | 0.0 | 1/57 |
| 2015 | `restack_control` | 0.0389 |  |  | hayır | 1402 | 9903 | 59 | 59190 | 0.9596 | [0.8985, 0.9973] | 0.1240 | [0.0754, 0.1756] | 0.8588 | 0.9793 | 11305 | 473 | 42 | 0.0888 | 0.0 | 1/57 |
| 2015 | `restack_constituents` | 0.0357 |  |  | hayır | 1400 | 9034 | 61 | 60059 | 0.9582 | [0.8960, 0.9974] | 0.1342 | [0.0812, 0.1890] | 0.8711 | 0.9793 | 10434 | 427 | 43 | 0.1007 | 0.0 | 1/57 |
| 2015 | `trend_stack` | 0.0361 |  |  | hayır | 1397 | 8858 | 64 | 60235 | 0.9562 | [0.8918, 0.9955] | 0.1362 | [0.0830, 0.1915] | 0.8735 | 0.9793 | 10255 | 453 | 44 | 0.0971 | 0.0 | 1/57 |
| 2016 | `control` | 0.0471 |  |  | hayır | 201 | 1722 | 13 | 41206 | 0.9393 | [0.4545, 1.0000] | 0.1045 | [0.0000, 0.1920] | 0.9598 | 0.9950 | 1923 | 150 | 6 | 0.0400 | 0.0 | 0/8 |
| 2016 | `restack_control` | 0.0513 |  |  | hayır | 192 | 1249 | 22 | 41679 | 0.8972 | [0.2273, 1.0000] | 0.1332 | [0.0000, 0.2448] | 0.9705 | 0.9950 | 1441 | 123 | 7 | 0.0569 | 0.0 | 0/8 |
| 2016 | `restack_constituents` | 0.0517 |  |  | hayır | 192 | 1128 | 22 | 41800 | 0.8972 | [0.2727, 1.0000] | 0.1455 | [0.0000, 0.2569] | 0.9733 | 0.9950 | 1320 | 122 | 8 | 0.0656 | 0.0 | 0/8 |
| 2016 | `trend_stack` | 0.0517 |  |  | hayır | 192 | 1074 | 22 | 41854 | 0.8972 | [0.2273, 1.0000] | 0.1517 | [0.0000, 0.2668] | 0.9746 | 0.9950 | 1266 | 108 | 7 | 0.0648 | 0.0 | 0/8 |
| 2017 | `control` | 0.0270 |  |  | hayır | 243 | 1058 | 22 | 18520 | 0.9170 | [0.7692, 1.0000] | 0.1868 | [0.0000, 0.4619] | 0.9456 | 0.9866 | 1301 | 81 | 6 | 0.0741 | 0.0 | 1/6 |
| 2017 | `restack_control` | 0.0222 |  |  | hayır | 240 | 669 | 25 | 18909 | 0.9057 | [0.7538, 0.9767] | 0.2640 | [0.0000, 0.6174] | 0.9650 | 0.9866 | 909 | 49 | 6 | 0.1224 | 0.0 | 1/6 |
| 2017 | `restack_constituents` | 0.0226 |  |  | hayır | 239 | 617 | 26 | 18961 | 0.9019 | [0.7538, 0.9767] | 0.2792 | [0.0000, 0.6425] | 0.9676 | 0.9866 | 856 | 52 | 6 | 0.1154 | 0.0 | 1/6 |
| 2017 | `trend_stack` | 0.0325 |  |  | hayır | 235 | 559 | 30 | 19019 | 0.8868 | [0.7231, 0.9554] | 0.2960 | [0.0000, 0.6861] | 0.9703 | 0.9866 | 794 | 45 | 8 | 0.1778 | 0.0 | 1/6 |
| 2023 | `control` | 0.0405 |  |  | hayır | 3695 | 16022 | 396 | 76878 | 0.9032 | [0.8486, 0.9425] | 0.1874 | [0.1518, 0.2232] | 0.8307 | 0.9578 | 19717 | 753 | 122 | 0.1620 | 0.0 | 10/159 |
| 2023 | `restack_control` | 0.0384 |  |  | hayır | 3774 | 19408 | 317 | 73492 | 0.9225 | [0.8719, 0.9599] | 0.1628 | [0.1308, 0.1951] | 0.7966 | 0.9578 | 23182 | 792 | 122 | 0.1540 | 0.0 | 6/159 |
| 2023 | `restack_constituents` | 0.0365 |  |  | hayır | 3778 | 19449 | 313 | 73451 | 0.9235 | [0.8736, 0.9609] | 0.1627 | [0.1308, 0.1949] | 0.7962 | 0.9578 | 23227 | 795 | 125 | 0.1572 | 0.0 | 4/159 |
| 2023 | `trend_stack` | 0.0360 |  |  | hayır | 3760 | 19384 | 331 | 73516 | 0.9191 | [0.8663, 0.9583] | 0.1625 | [0.1305, 0.1941] | 0.7967 | 0.9578 | 23144 | 741 | 117 | 0.1579 | 0.0 | 8/159 |

İzleme katmanı doğruluğu her yıl her aday için hep-negatif doğruluğunun altındadır.

## Sıralama ölçüleri (betimleyici)

Ortalama kesinlik, patlama yapan HARP içi AP ve bölge AP (`scripts.audit_cycle25.decomposition`). `restack_control`
kontrol skorunda monotondur ve bu nedenle kontrolün sıralamasına sahiptir. `kontrol duyarlılığında kesinlik`,
kontrolün alarm duyarlılığını sağlayan değerlendirme yılı eşiğini kullanır: kâhin eşleştirmelidir, değerlendirme
etiketlerini kullanır ve asla uygulanamaz.

| yıl | aday | ortalama kesinlik | patlama yapan HARP içi AP | bölge AP | kontrol duyarlılığında kesinlik (kâhin) |
| --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 0.4823 | 0.5331 | 0.8264 | 0.5439 |
| 2015 | `restack_control` | 0.4823 | 0.5331 | 0.8264 | 0.5439 |
| 2015 | `restack_constituents` | 0.4636 | 0.5169 | 0.7865 | 0.5181 |
| 2015 | `trend_stack` | 0.4676 | 0.5178 | 0.7993 | 0.5137 |
| 2016 | `control` | 0.4060 | 0.4853 | 0.6333 | 0.4631 |
| 2016 | `restack_control` | 0.4060 | 0.4853 | 0.6333 | 0.4631 |
| 2016 | `restack_constituents` | 0.4181 | 0.4932 | 0.8269 | 0.4585 |
| 2016 | `trend_stack` | 0.4229 | 0.4940 | 0.7644 | 0.4563 |
| 2017 | `control` | 0.7975 | 0.8727 | 1.0000 | 0.8676 |
| 2017 | `restack_control` | 0.7975 | 0.8727 | 1.0000 | 0.8762 |
| 2017 | `restack_constituents` | 0.7904 | 0.8668 | 1.0000 | 0.8349 |
| 2017 | `trend_stack` | 0.7742 | 0.8530 | 1.0000 | 0.7564 |
| 2023 | `control` | 0.3626 | 0.4057 | 0.8655 | 0.4263 |
| 2023 | `restack_control` | 0.3626 | 0.4057 | 0.8655 | 0.4263 |
| 2023 | `restack_constituents` | 0.3589 | 0.4009 | 0.8706 | 0.4247 |
| 2023 | `trend_stack` | 0.3624 | 0.4052 | 0.8788 | 0.4186 |

## Alarm yanlış pozitiflerinin kaynağı (betimleyici)

Alarm yanlış pozitif pencerelerinin yön sınıfına göre (`scripts.audit_alert_cooldown.direction_classes`), aynı HARP'ın
bir pozitif penceresinden 72 saat içinde olan ve hiç patlama yapmayan HARP'lardan gelen payları
(`scripts.audit_cycle25_relabelled.alert_false_positive_origin`). Paylar her adayın kendi alarm FP sayısına göredir ve
bu sayı adaylar arasında farklıdır.

| yıl | aday | alarm FP | early | lingering | between | flaring_harp_other | never_flaring_harp | pozitif pencereden 72 saat içinde | hiç patlama yapmayan HARP'lardan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | `control` | 457 | 0.1860 | 0.3873 | 0.2516 | 0.0897 | 0.0853 | 0.8249 | 0.0853 |
| 2015 | `restack_control` | 482 | 0.1909 | 0.3797 | 0.2427 | 0.0892 | 0.0975 | 0.8133 | 0.0975 |
| 2015 | `restack_constituents` | 621 | 0.1433 | 0.3543 | 0.2367 | 0.1143 | 0.1514 | 0.7343 | 0.1514 |
| 2015 | `trend_stack` | 618 | 0.1424 | 0.3673 | 0.2492 | 0.1278 | 0.1133 | 0.7589 | 0.1133 |
| 2016 | `control` | 109 | 0.0000 | 0.4862 | 0.0826 | 0.1743 | 0.2569 | 0.5688 | 0.2569 |
| 2016 | `restack_control` | 142 | 0.0070 | 0.3803 | 0.0704 | 0.2042 | 0.3380 | 0.4577 | 0.3380 |
| 2016 | `restack_constituents` | 125 | 0.0000 | 0.4320 | 0.0720 | 0.2320 | 0.2640 | 0.5040 | 0.2640 |
| 2016 | `trend_stack` | 117 | 0.0000 | 0.4615 | 0.0769 | 0.2308 | 0.2308 | 0.5385 | 0.2308 |
| 2017 | `control` | 27 | 0.0000 | 0.8889 | 0.0000 | 0.0000 | 0.1111 | 0.8889 | 0.1111 |
| 2017 | `restack_control` | 54 | 0.0000 | 0.5926 | 0.0000 | 0.0000 | 0.4074 | 0.5926 | 0.4074 |
| 2017 | `restack_constituents` | 120 | 0.0417 | 0.3333 | 0.0000 | 0.0167 | 0.6083 | 0.3750 | 0.6083 |
| 2017 | `trend_stack` | 122 | 0.0410 | 0.3852 | 0.0000 | 0.0000 | 0.5738 | 0.4262 | 0.5738 |
| 2023 | `control` | 2136 | 0.2289 | 0.3305 | 0.1966 | 0.1119 | 0.1320 | 0.7561 | 0.1320 |
| 2023 | `restack_control` | 4769 | 0.1952 | 0.2940 | 0.1673 | 0.1573 | 0.1862 | 0.6565 | 0.1862 |
| 2023 | `restack_constituents` | 4714 | 0.1966 | 0.2953 | 0.1691 | 0.1591 | 0.1799 | 0.6610 | 0.1799 |
| 2023 | `trend_stack` | 4711 | 0.2025 | 0.2880 | 0.1685 | 0.1603 | 0.1806 | 0.6591 | 0.1806 |

## Yığın katsayıları

Katsayılar standartlaştırılmış girdiler üzerindedir (StandardScaler yığın eğitim yılında eğitildi).

| yıl | aday | girdi | katsayı (standartlaştırılmış) | girdi ortalaması | girdi ölçeği | sabit terim |
| --- | --- | --- | --- | --- | --- | --- |
| 2015 | `restack_control` | `control_logit` | 2.3550 | -6.5472 | 2.4969 | -6.0535 |
| 2015 | `restack_constituents` | `logit_logistic` | 0.3674 | -8.1229 | 3.8184 | -5.9339 |
| 2015 | `restack_constituents` | `logit_xgboost` | 1.9001 | -6.3281 | 2.2765 |  |
| 2015 | `trend_stack` | `logit_logistic` | 0.3775 | -8.1229 | 3.8184 | -5.9798 |
| 2015 | `trend_stack` | `logit_xgboost` | 1.9363 | -6.3281 | 2.2765 |  |
| 2015 | `trend_stack` | `d6` | 0.0430 | -0.0033 | 0.4866 |  |
| 2015 | `trend_stack` | `d24` | -0.1266 | -0.0385 | 0.8531 |  |
| 2015 | `trend_stack` | `missing_d6` | 0.0865 | 0.0967 | 0.2956 |  |
| 2015 | `trend_stack` | `missing_d24` | 0.0048 | 0.2127 | 0.4092 |  |
| 2016 | `restack_control` | `control_logit` | 3.1263 | -6.1242 | 2.0825 | -8.1321 |
| 2016 | `restack_constituents` | `logit_logistic` | 1.4303 | -6.0831 | 2.2487 | -8.0720 |
| 2016 | `restack_constituents` | `logit_xgboost` | 1.6514 | -6.3648 | 1.9997 |  |
| 2016 | `trend_stack` | `logit_logistic` | 1.5178 | -6.0831 | 2.2487 | -8.1575 |
| 2016 | `trend_stack` | `logit_xgboost` | 1.6342 | -6.3648 | 1.9997 |  |
| 2016 | `trend_stack` | `d6` | -0.0393 | 0.0017 | 0.5242 |  |
| 2016 | `trend_stack` | `d24` | -0.0851 | -0.0706 | 0.7935 |  |
| 2016 | `trend_stack` | `missing_d6` | 0.0539 | 0.0916 | 0.2885 |  |
| 2016 | `trend_stack` | `missing_d24` | -0.0272 | 0.2122 | 0.4089 |  |
| 2017 | `restack_control` | `control_logit` | 3.4364 | -7.1324 | 2.1570 | -10.8914 |
| 2017 | `restack_constituents` | `logit_logistic` | 0.9694 | -7.2481 | 2.3811 | -11.5142 |
| 2017 | `restack_constituents` | `logit_xgboost` | 2.6755 | -7.3068 | 2.1218 |  |
| 2017 | `trend_stack` | `logit_logistic` | 0.9559 | -7.2481 | 2.3811 | -12.0199 |
| 2017 | `trend_stack` | `logit_xgboost` | 2.9153 | -7.3068 | 2.1218 |  |
| 2017 | `trend_stack` | `d6` | -0.2026 | 0.0123 | 0.6289 |  |
| 2017 | `trend_stack` | `d24` | -0.2223 | -0.0321 | 0.8847 |  |
| 2017 | `trend_stack` | `missing_d6` | -0.2790 | 0.0882 | 0.2835 |  |
| 2017 | `trend_stack` | `missing_d24` | 0.1655 | 0.2042 | 0.4031 |  |
| 2023 | `restack_control` | `control_logit` | 2.3304 | -5.7608 | 2.0194 | -5.8130 |
| 2023 | `restack_constituents` | `logit_logistic` | 0.6593 | -5.6976 | 2.0250 | -5.8535 |
| 2023 | `restack_constituents` | `logit_xgboost` | 1.6901 | -5.9621 | 2.0932 |  |
| 2023 | `trend_stack` | `logit_logistic` | 0.6419 | -5.6976 | 2.0250 | -5.8798 |
| 2023 | `trend_stack` | `logit_xgboost` | 1.7143 | -5.9621 | 2.0932 |  |
| 2023 | `trend_stack` | `d6` | -0.2167 | 0.0006 | 0.4478 |  |
| 2023 | `trend_stack` | `d24` | 0.1106 | -0.0322 | 0.6702 |  |
| 2023 | `trend_stack` | `missing_d6` | -0.0593 | 0.0929 | 0.2903 |  |
| 2023 | `trend_stack` | `missing_d24` | 0.0976 | 0.2312 | 0.4216 |  |

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutuldu, [yeniden etiketlenmiş tabloda etkinlik geçmişi](activity-history-relabelled-20261112.tr.md)
raporundan kopyalandı (o rapor bunları `artifacts/activity_history_20261109_r1` içinden kopyalar) ve yeniden
hesaplanmadı: dondurulmuş etiketlerde ilk etkinlik geçmişi testinin kontrolü, önceki yıl pencere duyarlılığı 0.90
eşiğinde. Farklı bir temel, etiket kümesi ve katmandır; değerler yukarıdaki tablolarla asla birleştirilmez ve onlarla
karşılaştırılamaz. 2014 ve 2022 eksiksizlik için listelenmiştir ve bu protokolde değerlendirilmez.

| yıl | aday | TP | FP | duyarlılık | kesinlik | AP | burada değerlendirildi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 2007 | 7634 | 0.8688 | 0.2082 | 0.5079 | hayır |
| 2015 | `control` | 1308 | 6294 | 0.9653 | 0.1721 | 0.4924 | evet |
| 2016 | `control` | 162 | 1303 | 0.8950 | 0.1106 | 0.3664 | evet |
| 2017 | `control` | 235 | 1035 | 0.9289 | 0.1850 | 0.8117 | evet |
| 2022 | `control` | 414 | 8949 | 0.9834 | 0.0442 | 0.2800 | hayır |
| 2023 | `control` | 653 | 4852 | 0.8361 | 0.1186 | 0.2206 | evet |

## Sınırlar

Daha önce incelenmiş yıllar: uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir. Değerlendirilebilir her
yıl bu protokolden önce aynı hat üzerindeki önceki protokoller tarafından okundu ve raporlandı. Her yığın, önceki katın
örneklem dışı tahminleri üzerinde eğitilir; bu tahminler değerlendirilen modelden bir yıl daha eski bir model
tarafından yapılmıştır, bu nedenle yığın bir model değişimi boyunca uygulanır; `restack_control` aynı kaymayı taşır ve
onu ayırır ve 2023 sonucu bu kaymanın alarm katmanını taşıdığını gösterir. Her yığının eşikleri, en çok 6 katsayılı bir
model için kendi eğitim yılında örneklem içinde seçilir; kontrolün eşikleri aynı takvim yılında daha yeni modelin
kalibre skorlarıyla seçildi, bu nedenle adaylar ve kontrol bu adımda da ayrılır. 2017 yığını, 214 pozitif pencere
içeren 2016 üzerinde eğitilir. Yalnızca dört yıl değerlendirilebilir ve döngü 25'te yalnızca 2023; kontrolün yedek
yılı 2022 değerlendirilmez, bu nedenle döngü 25 yolu HARP kümeli bootstrap ile tek bir yıla dayanır ve önceki
protokollerin iki yıllık yollarından daha zayıf bir kanıttır. `d6` ve `d24`, yapı gereği her HARP'ın başında, veri
boşluklarından sonra ve her yılın ilk saatlerinde eksiktir. Her aday için tek bir yığın ayarı önceden sabitlendi; bu
boş sonuç başka eğilim pencereleri, başka yığınlayıcılar veya başka girdiler hakkında bir şey söylemez ve bu
sonuçlardan hiçbiri seçilemez. Ardışık saatlik pencereler 24 saatlerinin 23'ünde örtüşür ve HARP'lar tekrar eder, bu
nedenle sayımlar pencereler ve pozitif dizilerdir, asla bağımsız olaylar değildir ve aralıklar HARP kümelidir. 2016 ve
2017'de az sayıda pozitif dizi (8 ve 6) ve geniş aralıklar vardır. Bootstrap aralıkları yığınları ve eşikleri sabit
tutar ve eğitim belirsizliğini dışarıda bırakır. Yeniden etiketlenmiş etiketler NOAA SGAS ve JSOC `NOAA_ARS`
eşleştirmesidir, kesin doğru değildir.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_trend_stack --config config/prior-fold-trend-stack-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/prior-fold-trend-stack-v1.json", "artifact": "artifacts/<new directory>"}'
```

Config sha256 `a47845e8657431605552c7005880ecc02a5b13373adee7ceeb219d97b08a2545`; `phase1.json` sha256 `60661aaf581eba52dc8c140c7481cc222ad1f147b1bb964bc774767b06ca98f7`; `report.json` sha256 `9cd152e4af64de0133af65a61c75b4769a48bfa70c02800f693fddd13fde7761`. Yeni bir çıktı
dizini kullanın; çalıştırıcı var olan bir dizinin üzerine yazmayı reddeder.
