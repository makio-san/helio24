# Benimsenen hatta saklı alarm olasılıklarının etiketsiz haftalık önsel kayma düzeltmesi (2026-12-14)

## Karar

Geliştirme temeli: yeniden etiketlenmiş tablo `artifacts/relabelled_development_20261111_r1` ve benimsenen hat
`artifacts/walk_forward_v2_20261112_r1` ([`config/walk-forward-v2.json`](../config/walk-forward-v2.json),
[`config/operating-point-v3.json`](../config/operating-point-v3.json)). Temel 2026-11-12 tarihinde değişti, çünkü dondurulmuş
etiketler eşlenmiş 2022 ile 2023 arası M/X patlamalarının %30'undan azını kapsıyordu. Daha önce incelenmiş yıllar:
uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir.

Okuma `P3_no_gain`, sonuç etiketi `result:no-gain`; kural herhangi bir önsel kayma sonucu oluşmadan önce
[`config/label-shift-prior-v1.json`](../config/label-shift-prior-v1.json) (issue #60) içinde donduruldu. Protokol bir
`acceptance_rule` (`decision.em_prior_meets_gain >= 1`) taşıyor; Hale `interpret_result`,
`artifacts/label_shift_prior_20261214_r3` üzerinde gözlenen değer 0 ile `reject` döndürüyor. Sonuç bu karardır ve
dondurulmuş okuma onunla uyumludur: `em_prior` kazanç kuralını sağlamıyor (`P1_em_prior_gain` geçerli değil) ve
`mean_prior` da sağlamıyor (`P2_mean_prior_gain` geçerli değil). Değerlendirme yılı sınıf önselinin nedensel ve etiketsiz
haftalık yeniden tahmini, değiştirilmemiş saklı alarm eşiğinden önce uygulandığında, 24 saatlik alarm kesinliğini
dondurulmuş kurala göre artırmıyor.

- İki aday da altı yılın hiçbirinde yardım etmiyor: her yılda alarm kesinliği kontrolünkinden yüksek değil ya da
  kaçırılan pozitif dizileri daha fazla. Bu nedenle hiçbiri 2022 veya 2023'te yardım etmiyor ve `em_step_attributed`
  false.
- Alarm kesinliği farkının eşleştirilmiş HARP kümeli aralığı `em_prior` için 2014, 2022 ve 2023'te tümüyle 0'ın altında;
  2016'da onun için kullanılabilir aralık yok (0 alarm penceresi) ve bu 0'ın altında sayılır. `mean_prior` için aralık
  2014 ve 2022'de tümüyle 0'ın altında.
- 2022'de (alarm yedek yılı) kontrolün alarm kesinliği 0.472695, 72 pozitif diziden 32'si kaçırılıyor; `em_prior`
  0.160713 ile 12, `mean_prior` 0.335694 ile 17 dizi kaçırıyor. 2023'te kontrol 159 diziden 68'ini kaçırarak 0.426269;
  `em_prior` 43 kaçırarak 0.315776, `mean_prior` 61 kaçırarak 0.412993. Döngü 25'in iki yılında da haftalık tahminler
  çoğunlukla kalibrasyon taban oranının üstünde kaldı (medyanlar aşağıda); bu yüzden saklı eşiği daha çok pencere geçti:
  daha az kaçırılan dizi, daha düşük kesinlik.
- Sakin 2015 ve 2016 yıllarında EM tahmini oran tabanına doğru çöküyor (haftalık medyan 0.0000) ve `em_prior` 6 ve 0
  alarm penceresi veriyor; 57 pozitif diziden 56'sını ve 8 diziden 8'ini kaçırıyor. `em_prior` hiçbir yılda
  `mean_prior` karşısında üstün değil.
- `mean_prior` kesinliği yalnızca 2015'te kontrolden yüksek (0.543912 karşısında 0.621005), ancak 27 yerine 37 pozitif
  dizi kaçırıyor; bu yüzden orada da yardım etmiyor.

Hiçbir düzeltme, eşik, çalışma noktası veya pano varsayılanı benimsenmiyor ve `agents:needs-human` benimseme issue'su
açılmıyor.

## Neden denendi

Alarm eşiği önceki takvim yılında bir kez seçiliyor ve patlayan pencerelerin payı güneş döngüsüyle değişirken on iki ay
boyunca sabit tutuluyor. [Eşik seçimi v2](threshold-selection-v2-results-20261108.tr.md), önceki yıl recall
kurallarının hiçbirinin altı pozitif yılın hepsinde geçmediğini buldu; [referans tahminler](reference-forecasts-20261211.tr.md)
(okuma `R4_mixed`), taban oranı kalibrasyon yılından farklı bir yılda saklı skorun alarma nasıl eşlendiği sorusunu açık
bıraktı; [önceki kat eğilim yığını](prior-fold-trend-stack-20261211.tr.md) (okuma `T3_no_gain`), kalibrasyon temeli ile
değerlendirilen yıl arasındaki bir kaymanın alarm katmanını güçlü biçimde oynattığını gösterdi. Saerens, Latinne ve
Decaestecker (2002), sabit ve kalibre edilmiş bir sınıflandırıcı için sınıf önselinin etiketsiz skorlardan EM ile yeniden
tahminini veriyor; Alexandari, Kundaje ve Shrikumar (2020) etiket kayması uyarlamasında bu yöntemin geçilmesinin zor
olduğunu buldu. Bu protokol, issue #31 ve protokol PR #37'den farklı olarak hiçbir tahminde değerlendirme etiketi
kullanmadan bu fikri sınıyor.

## Ne çalıştırıldı

Protokolün birleştirildiği haliyle tamamlanmış tek yürütmesi; `main` commit `8f8b88a` ile yürütme dalındaki iki
çalıştırıcı düzeltmesi (aşağıda) üzerinden: 2 aday, 6 yıl, 0 model eğitimi, 0 yeni eşik, 0 indirme, 0 hiperparametre
araması. Kontrol saklı çıktıdır. Duvar saati süresi 20 saniye.

```sh
OMP_NUM_THREADS=3 python -m scripts.audit_label_shift_prior --config config/label-shift-prior-v1.json --output artifacts/label_shift_prior_20261214_r3
```

| öğe | sha256 |
| --- | --- |
| `config/label-shift-prior-v1.json` | `3b0a75c654bb3d4a1c12078fab6f0cab2a082e35cd114448f2bfff4efba89adb` |
| `artifacts/walk_forward_v2_20261112_r1/report.json` (kontrol) | `c2b326d90253e824e9dd324158933e01c1216788653b1d284bf22850f67f76f1` |
| `artifacts/relabelled_development_20261111_r1/report.json` (etiketler) | `2847215ce5a5dedb9ebb93d7fa0ba1bcb7b4a7bf9fdcd80bab95e63726b9ac43` |
| `config/walk-forward-v2.json` | `d6e08a575193162afe59e068c568b51dee5e34c3950dcb5b6ed98b817e63d3bb` |
| `config/operating-point-v3.json` | `8e157fba3ef3aae61e3f0226b37f7d332c8cb0d8d71ee73f5b0adf0923a9e6e7` |
| `artifacts/label_shift_prior_20261214_r3/phase1.json` | `62f1a96a0af502afc72f13f7b5947fa4258b3e81a14f3da081e7e20999703fcc` |
| `artifacts/label_shift_prior_20261214_r3/thresholds.json` | `c9c53c9fb4c4f490893de221e275e47f2055125be467f6c542a20d9c43778e0e` |
| `artifacts/label_shift_prior_20261214_r3/priors.csv` | `f27f769d8d8bf572738dd58fe14f2d0188ef21214a5dd98bd3c22015584ac6c3` |
| `artifacts/label_shift_prior_20261214_r3/results.csv` | `639f9e4aeed79b80ef997761ce4be9a453cbc942998b498b2610a6d85e3a84c3` |
| `artifacts/label_shift_prior_20261214_r3/intervals.csv` | `1794fae9975393e8c82b8f0a307ef6495a1083f380397eb3698eb0d88c62d6fc` |
| `artifacts/label_shift_prior_20261214_r3/priors_realised.csv` | `2bef7ee69fa423a36a06ad8e3264ab977fd817e023f659f4a58c92ca66e71a13` |
| `artifacts/label_shift_prior_20261214_r3/report.json` | `293b6c0ce462dade83e5f323c36251439696108cbd7b2d1dbda767da061a0587` |

Çalıştırma geçmişi. Tamamlanan çalıştırma `_r3`'tür; önceki iki deneme, protokolün söylediği hiçbir şeye dokunmayan
çalıştırıcı hatalarında başarısız oldu ve her düzeltme testiyle birlikte kendi `fix(research): ...` commit'idir.

- `_r1` ilk yılda, faz 1'de, hiçbir dosya yazılmadan ve hiçbir değerlendirme etiketi okunmadan başarısız oldu:
  `helio24.label_shift.apply_estimates` içindeki haftalık tahmin birleştirmesi saklı `forecast_time` değerini
  (mikrosaniye birimi) güncelleme zamanlarına (nanosaniye birimi) karşı reddetti. Dizini boştur. Geçici bir dizine
  yapılan tanı amaçlı tekrar aynı noktada başarısız oldu ve silindi. `f2a5cc2` düzeltmesi iki anahtarı birleştirmeden
  önce nanosaniyeye hizalar.
- `_r2` faz 1'i tamamladı (yazıldı ve özetlendi) ve faz 2'de 2016'da başarısız oldu; bu noktada 2014 ile 2016 arası
  değerlendirme etiketleri okunmuştu, ancak hiçbir ölçü yazdırılmamış veya yazılmamıştı: ortak alarm epizodu
  değerlendirmesi (`scripts.audit_alarm_persistence.evaluate`) hiç alarm penceresi olmayan bir kolda çöktü. `a2372ec`
  düzeltmesi böyle bir kolu sayar (0 TP, 0 FP, kesinlik yok). Çökmenin kendisi 2016'da bir kolun hiç alarm penceresi
  olmadığını gösterdi; başka hiçbir şey görülmedi.
- `_r3` tamamlandı. `phase1.json` dosyası `_r2`'ninkiyle aynıdır (`62f1a96a0af5`); yani düzeltilmiş olasılıklar `_r2`
  herhangi bir etiketi okumadan önce sabitlenmişti ve değişmedi.

Kullanılan kod. Üç denemenin hepsi `main` commit `8f8b88a` üzerinden başladı; `_r2` `f2a5cc2` düzeltmesiyle, `_r3` ise
`f2a5cc2` ve `a2372ec` düzeltmeleriyle çalıştı; ikisi de yürütme dalındadır, `main` üzerinde değildir. `a2372ec`
düzeltmesi, başka çalıştırıcıların da içe aktardığı ortak yardımcı `scripts/audit_alarm_persistence.py` dosyasını
değiştiriyordu. İncelemede düzeltme protokolün kendi çalıştırıcısına taşındı: `02380ce` düzeltmesi ortak yardımcıyı
`main` haline geri getirir ve hiç alarm penceresi olmayan bir kuralı `scripts/audit_label_shift_prior.py` içinde sayar;
alarm penceresi olan kurallar yine değişmeden `scripts.audit_two_tier.point` üzerinden geçer. Çalıştırıcının `02380ce`
üzerinde geçici bir dizine yapılan ve ardından silinen tekrarı, 19 çıktı dosyasının hepsini `_r3` ile bayt bayt aynı
yazdı (`report.json` dahil her dosya için aynı sha256). Bu tekrar aynı değerlendirme etiketlerini yeniden okudu; yeni bir
yürütme değil, commit edilmiş kodun yeniden üretim denetimidir ve bu rapordaki hiçbir şey ondan gelmez.

Çalıştırmadan önce protokolün adlandırdığı her girdi sha256 değerine karşı denetlendi. Çalıştırıcı yıllık kontrol
`predictions.parquet` ve `thresholds.json` dosyalarını kontrolün `artifact_hashes` değerlerine karşı denetledi, saklı
alarm yedek yıllarının protokol listesine (2022) eşit olduğunu doğruladı ve yeniden etiketlenmiş tablonun katının saklı
kontrol katına ve değerlendirme anahtarlarına eşit olduğunu denetledi. Hiçbir `models.joblib` açılmadı. Faz 1 saklı
tahminlerin yalnızca `harp`, `forecast_time` ve `ensemble` sütunlarını okudu; eşikler, haftalık tahminler ve düzeltilmiş
olasılıklar herhangi bir değerlendirme etiketi okunmadan önce yazıldı ve özetlendi (`phase1.json`) ve değerlendirmeden
sonra da kayıtlı özetlerini korudu.

## Yöntem

Popülasyon: 2014, 2015, 2016, 2017, 2022 ve 2023 için tam olarak saklı kontrol değerlendirme pencereleri, HARP ve saat
başına bir pencere. 2022 kontrolün alarm yedek yılıdır; iki aday da kontrolün saklı eşiğini korur ve bu yüzden yedek
işaretini paylaşır.

Düzeltme. Taban oranı b: kontrol katının kalibrasyon pencerelerindeki pozitif pencere oranı (saklı olasılıkların
kalibre edildiği etiketler; değerlendirme yılı ve sonrasındaki her etiket gizlenmiş halde). Değerlendirme yılının her
Pazartesi 00:00 UTC anında bir u güncellemesi, o yılın değerlendirme pencerelerinden tahmin zamanı
[u - 90 gün, u) aralığında olanların saklı ensemble olasılıklarını alır. Yılın en erken saklı penceresi u - 30 gün
anında veya öncesinde ise ve aralıkta en az bir pencere varsa güncelleme etkindir. Tahmin edilen r oranı
([1e-6, 1 - 1e-6] aralığına kırpılır) sonraki pencerelerin her p olasılığını
p' = (r / b) p / ((r / b) p + ((1 - r) / (1 - b)) (1 - p)) olarak yeniden ölçekler ve p' değiştirilmemiş saklı alarm
eşiğiyle karşılaştırılır. İlk etkin güncellemeden önceki pencereler p değerini korur.

Kollar. `control`: saklı olasılıklar ve saklı alarm eşiği. `em_prior`: r, b'den başlayan Saerens EM yinelemesinden gelir
(tolerans 1e-10, en çok 1000 yineleme; yakınsamazsa son yineleme işaretlenir). `mean_prior`: r geriye dönük olasılıkların
düz ortalamasıdır; EM adımını yeniden ölçeklemeden ayıran eşleştirilmiş bir referanstır.

Kabul. Bir yılda bir aday, alarm kesinliği kontrolünkinden yüksekse ve kaçırılan pozitif dizileri kontrolünkinden fazla
değilse yardım eder (alarm penceresi yoksa kesinlik yoktur, yani yardım yoktur). Kesinlik farkının (aday eksi kontrol)
eşleştirilmiş HARP kümeli bootstrap'i 1000 çekiliş, tohum 24 ve yüzde 2.5 ile 97.5 kantillerini kullanır; kullanılabilir
aralığı olmayan bir yıl 0'ın altında sayılır. Bir aday, 2022 ve 2023'ün ikisinde de yardım ediyorsa ve değerlendirilen
hiçbir yılda aralığı tümüyle 0'ın altında değilse kazanç kuralını sağlar. Okuma kuralı bu sırayla uygulanır:
`em_prior` kazanç kuralını sağlıyorsa `P1_em_prior_gain`; değilse `mean_prior` sağlıyorsa `P2_mean_prior_gain`; değilse
`P3_no_gain`.

Sayımlar örtüşen saatlik pencerelerdir. Pozitif dizi, bir HARP'ın ardışık pozitif pencerelerinden oluşan gruptur.
Hiçbiri bağımsız bir olay değildir.

## Alarm katmanı

Precision ve recall aralıkları her kolun HARP kümeli bootstrap aralıklarıdır. 2022 alarm yedek yılıdır.

| yıl | kol | eşik | yedek | TP | FP | FN | TN | alarm pencereleri | precision | precision aralığı | recall | recall aralığı | pozitif diziler | kaçırılan pozitif diziler | doğruluk | hep negatif doğruluk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `control` | 0.462728 | hayır | 688 | 320 | 1748 | 75595 | 1008 | 0.682540 | 0.4308 ile 0.8477 | 0.282430 | 0.1030 ile 0.4369 | 88 | 66 | 0.973606 | 0.968909 |
| 2014 | `em_prior` | 0.462728 | hayır | 1020 | 1445 | 1416 | 74470 | 2465 | 0.413793 | 0.2623 ile 0.5629 | 0.418719 | 0.2634 ile 0.5227 | 88 | 47 | 0.963485 | 0.968909 |
| 2014 | `mean_prior` | 0.462728 | hayır | 866 | 635 | 1570 | 75280 | 1501 | 0.576949 | 0.3688 ile 0.7386 | 0.355501 | 0.1791 ile 0.4919 | 88 | 58 | 0.971857 | 0.968909 |
| 2015 | `control` | 0.263114 | hayır | 545 | 457 | 916 | 68636 | 1002 | 0.543912 | 0.3286 ile 0.7166 | 0.373032 | 0.1693 ile 0.5283 | 57 | 27 | 0.980540 | 0.979292 |
| 2015 | `em_prior` | 0.263114 | hayır | 2 | 4 | 1459 | 69089 | 6 | 0.333333 | 0.0000 ile 0.6667 | 0.001369 | 0.0000 ile 0.0050 | 57 | 56 | 0.979264 | 0.979292 |
| 2015 | `mean_prior` | 0.263114 | hayır | 272 | 166 | 1189 | 68927 | 438 | 0.621005 | 0.2733 ile 0.8306 | 0.186174 | 0.0521 ile 0.3070 | 57 | 37 | 0.980795 | 0.979292 |
| 2016 | `control` | 0.256367 | hayır | 94 | 109 | 120 | 42819 | 203 | 0.463054 | 0.0000 ile 0.6230 | 0.439252 | 0.0000 ile 0.8506 | 8 | 3 | 0.994692 | 0.995040 |
| 2016 | `em_prior` | 0.256367 | hayır | 0 | 0 | 214 | 42928 | 0 | n/a | n/a ile n/a | 0.000000 | 0.0000 ile 0.0000 | 8 | 8 | 0.995040 | 0.995040 |
| 2016 | `mean_prior` | 0.256367 | hayır | 42 | 52 | 172 | 42876 | 94 | 0.446809 | 0.0000 ile 0.4667 | 0.196262 | 0.0000 ile 0.4828 | 8 | 6 | 0.994808 | 0.995040 |
| 2017 | `control` | 0.414550 | hayır | 177 | 27 | 88 | 19551 | 204 | 0.867647 | 0.0000 ile 1.0000 | 0.667925 | 0.0000 ile 0.8535 | 6 | 3 | 0.994205 | 0.986645 |
| 2017 | `em_prior` | 0.414550 | hayır | 177 | 593 | 88 | 18985 | 770 | 0.229870 | 0.0000 ile 0.5853 | 0.667925 | 0.2308 ile 0.9554 | 6 | 1 | 0.965681 | 0.986645 |
| 2017 | `mean_prior` | 0.414550 | hayır | 177 | 123 | 88 | 19455 | 300 | 0.590000 | 0.0000 ile 0.8874 | 0.667925 | 0.0000 ile 0.9490 | 6 | 3 | 0.989367 | 0.986645 |
| 2022 | `control` | 0.156951 | evet | 1056 | 1178 | 1134 | 62225 | 2234 | 0.472695 | 0.3482 ile 0.6021 | 0.482192 | 0.3268 ile 0.6058 | 72 | 32 | 0.964752 | 0.966612 |
| 2022 | `em_prior` | 0.156951 | evet | 1831 | 9562 | 359 | 53841 | 11393 | 0.160713 | 0.1105 ile 0.2187 | 0.836073 | 0.7225 ile 0.9193 | 72 | 12 | 0.848749 | 0.966612 |
| 2022 | `mean_prior` | 0.156951 | evet | 1422 | 2814 | 768 | 60589 | 4236 | 0.335694 | 0.2408 ile 0.4425 | 0.649315 | 0.5151 ile 0.7534 | 72 | 17 | 0.945391 | 0.966612 |
| 2023 | `control` | 0.268941 | hayır | 1587 | 2136 | 2504 | 90764 | 3723 | 0.426269 | 0.3483 ile 0.5053 | 0.387925 | 0.2918 ile 0.4663 | 159 | 68 | 0.952161 | 0.957821 |
| 2023 | `em_prior` | 0.268941 | hayır | 2506 | 5430 | 1585 | 87470 | 7936 | 0.315776 | 0.2619 ile 0.3767 | 0.612564 | 0.5121 ile 0.6978 | 159 | 43 | 0.927674 | 0.957821 |
| 2023 | `mean_prior` | 0.268941 | hayır | 1958 | 2783 | 2133 | 90117 | 4741 | 0.412993 | 0.3503 ile 0.4807 | 0.478612 | 0.3777 ile 0.5570 | 159 | 61 | 0.949315 | 0.957821 |

## Kabul

`helps` ve aralık işareti kazanç kuralını belirler. İki aday da hiçbir yılda onu sağlamıyor; okuma `P3_no_gain`.

| yıl | aday | precision farkı alt | precision farkı üst | kullanılan çekiliş | yardım ediyor | aralık tümüyle 0 altında | `em_prior`, `mean_prior` karşısında üstün |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | `em_prior` | -0.385838 | -0.111750 | 1000 | hayır | evet | hayır |
| 2014 | `mean_prior` | -0.164430 | -0.024418 | 1000 | hayır | evet | - |
| 2015 | `em_prior` | -0.675864 | 0.145059 | 978 | hayır | hayır | hayır |
| 2015 | `mean_prior` | -0.059570 | 0.162421 | 1000 | hayır | hayır | - |
| 2016 | `em_prior` | n/a | n/a | 0 | hayır | evet | hayır |
| 2016 | `mean_prior` | -0.595168 | 0.075992 | 986 | hayır | hayır | - |
| 2017 | `em_prior` | -0.758792 | 0.036149 | 982 | hayır | hayır | hayır |
| 2017 | `mean_prior` | -0.525440 | 0.000000 | 982 | hayır | hayır | - |
| 2022 | `em_prior` | -0.420776 | -0.215749 | 1000 | hayır | evet | hayır |
| 2022 | `mean_prior` | -0.217748 | -0.080322 | 1000 | hayır | evet | - |
| 2023 | `em_prior` | -0.179938 | -0.044998 | 1000 | hayır | evet | hayır |
| 2023 | `mean_prior` | -0.049049 | 0.017824 | 1000 | hayır | hayır | - |

## Yıllara göre düzeltmeler

Kalibrasyon pencereleri kontrolün kalibrasyon katıdır. Değerlendirme yılında 52 Pazartesi güncellemesi var; bir
güncelleme yılın ilk haftalarında (ısınma) ve geriye dönük aralığında hiç pencere olmayan haftalarda etkin değildir.

| yıl | kalibrasyon taban oranı | kalibrasyon pencereleri | değerlendirme pencereleri | düzeltilen pencereler | güncellemeler | etkin güncellemeler | EM yakınsamadı |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 0.018968 | 76710 | 78351 | 71651 | 52 | 48 | 0 |
| 2015 | 0.031091 | 78351 | 70554 | 63433 | 52 | 48 | 1 |
| 2016 | 0.020708 | 70554 | 43142 | 38338 | 52 | 48 | 1 |
| 2017 | 0.004960 | 43142 | 19843 | 17655 | 52 | 47 | 0 |
| 2022 | 0.012614 | 29887 | 65593 | 60776 | 52 | 47 | 0 |
| 2023 | 0.033388 | 65593 | 96991 | 91136 | 52 | 47 | 1 |

EM'in 1000 yinelemede yakınsamadığı üç güncelleme 2015-10-26, 2016-04-25 ve 2023-10-30'dur; her birinde yineleme oran
tabanına doğru kayıyordu.

## Haftalık tahminler ve gerçekleşen oranlar (betimleyici)

Yalnızca faz 2'den sonra, etkin güncellemeler üzerinden hesaplandı. Gerçekleşen oranlar geriye dönük aralığın ve sonraki
haftanın değerlendirme etiketlerini kullanır; hiçbir tahminde veya okumada rol oynamaz.

| yıl | etkin güncellemeler | `em_prior` oranı medyan | `em_prior` oranı en az | `em_prior` oranı en çok | `mean_prior` oranı medyan | `mean_prior` oranı en az | `mean_prior` oranı en çok | gerçekleşen geriye dönük oran medyanı | gerçekleşen sonraki hafta oranı medyanı | medyan mutlak hata `em_prior` | medyan mutlak hata `mean_prior` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2014 | 48 | 0.0381 | 0.0029 | 0.1225 | 0.0234 | 0.0157 | 0.0466 | 0.0296 | 0.0201 | 0.0269 | 0.0187 |
| 2015 | 48 | 0.0000 | 0.0000 | 0.0226 | 0.0205 | 0.0147 | 0.0293 | 0.0207 | 0.0045 | 0.0096 | 0.0207 |
| 2016 | 48 | 0.0000 | 0.0000 | 0.0011 | 0.0104 | 0.0048 | 0.0144 | 0.0066 | 0.0000 | 0.0000 | 0.0105 |
| 2017 | 47 | 0.0479 | 0.0000 | 0.1727 | 0.0142 | 0.0012 | 0.0463 | 0.0111 | 0.0000 | 0.0481 | 0.0146 |
| 2022 | 47 | 0.1043 | 0.0000 | 0.1810 | 0.0237 | 0.0108 | 0.0333 | 0.0327 | 0.0284 | 0.0706 | 0.0245 |
| 2023 | 47 | 0.0652 | 0.0000 | 0.2523 | 0.0392 | 0.0250 | 0.0772 | 0.0461 | 0.0292 | 0.0328 | 0.0253 |

EM tahmini düz ortalamadan çok daha oynaktır: sakin dönemlerde tabanda kalır (2015 ve 2016'da medyan 0.0000) ve 2022'de
0.1810'a, 2023'te 0.2523'e, yani gerçekleşen oranların birkaç katına çıkar. Gerçekleşen sonraki hafta oranına karşı
medyan mutlak hatası 2014, 2017, 2022 ve 2023'te düz ortalamanınkinden büyüktür. Bu, saklı ensemble'ın değerlendirme
yıllarında taban oranında kalibre olmamasıyla tutarlıdır; dolayısıyla EM adımının dayandığı etiket kayması varsayımı
burada iyi tutmuyor.

## Dondurulmuş etiket sonuçları

Karşılaştırma için görünür tutulur; [zor negatif eğitimi](hard-negative-years-20261029.tr.md) raporundan kopyalandı,
yeniden hesaplanmadı: dondurulmuş etiketlerde öğretmen modelin seçtiği zor negatiflere 3 ağırlığı, önceki yıl recall
0.95 eşikleri, yalnızca XGBoost yeniden eğitildi. Bu farklı bir temel ve farklı bir katmandır; değerler yukarıdaki
tablolarla asla birleştirilmez ve onlarla karşılaştırılabilir değildir.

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

Daha önce incelenmiş yıllar: uyarlanabilir geliştirme kanıtıdır, bağımsız bir test değildir. Düzeltme etiket kayması
varsayar: sınıf koşullu skor dağılımları kalibrasyon yılındaki gibi kalır. 2023 model değişikliği ve GOES-16 XRS ölçek
değişikliği (issue #42 ve #50) bunu bozabilir ve EM tahmininin oynaklığı bozulduğunu düşündürüyor; bu boş sonuç bu
dondurulmuş düzeltme, aralık, ısınma ve takvim hakkındadır ve bunlardan herhangi birini ayarlamaya izin veren hiçbir şey
söylemez. Saklı olasılıklar ayrı kalibre edilmiş iki modelin ensemble'ıdır, bu yüzden taban oranında yalnızca yaklaşık
olarak kalibredir ve bu iki tahmini de yanlı kılar. Etiketsiz skor kümesi saklı kontrol popülasyonudur ve pencereleri
etiket durumuna göre dışlar (`excluded_unassigned_major_event`, `excluded_ambiguous_harp`); bu yüzden hiçbir etiket
okunmasa da etikete koşulludur. Geriye dönük aralık yalnızca değerlendirme yılı skorlarını kullanır, bu yüzden her yılın
ilk haftaları yapı gereği düzeltilmez. Bir HARP'ın pencereleri saatlik tekrarlanır ve 24 saatin 23'ünde örtüşür; bu yüzden
geriye dönük aralığa birkaç aktif bölge hakimdir; sayımlar pencereler ve pozitif dizilerdir, asla bağımsız olaylar
değildir, ve aralıklar HARP kümelidir ve saklı eşiklere koşulludur. 2016 ve 2017'de az sayıda pozitif dizi (8 ve 6) ve
geniş aralıklar var. Çalıştırma, girdileri, adayları, ölçüleri veya okumayı değiştirmeyen iki çalıştırıcı düzeltmesinden
sonra üçüncü denemede tamamlandı; `_r2` çökmeden önce 2014 ile 2016 arası değerlendirme etiketlerini okumuştu, ancak
hiçbir ölçü görülmedi. Yeniden etiketlenmiş etiketler NOAA SGAS ve JSOC `NOAA_ARS` ile yapılan bir eşleştirmedir,
kesin doğru değildir.

## Yeniden üretim

```sh
bash agents/bin/evidence.sh seed
OMP_NUM_THREADS=3 python -m scripts.audit_label_shift_prior --config config/label-shift-prior-v1.json --output artifacts/<new directory>
python agents/bin/hale_call.py interpret_result '{"protocol": "config/label-shift-prior-v1.json", "artifact": "artifacts/<new directory>"}'
```

Yapılandırma sha256 `3b0a75c654bb3d4a1c12078fab6f0cab2a082e35cd114448f2bfff4efba89adb`; `phase1.json` sha256
`62f1a96a0af502afc72f13f7b5947fa4258b3e81a14f3da081e7e20999703fcc`; `report.json` sha256
`293b6c0ce462dade83e5f323c36251439696108cbd7b2d1dbda767da061a0587`. Yeni bir çıktı dizini kullanın; çalıştırıcı mevcut
bir dizinin üzerine yazmayı reddeder.
