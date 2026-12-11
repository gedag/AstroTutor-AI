# AstroTutor-AI — `S3` (`Domain Assistant v1.0`) Hata Analizi (`Final Rehberi §14`)

**Tarih:** 03.12.2026  
**İncelenen Havuz:** `S3`'ün 200 değerlendirme sorusu içinde **`dogruluk ≤ 2`** aldığı **tüm `72` cevap** (`dogruluk=1`: 37, `dogruluk=2`: 35) — `Final Rehberi §14`'teki *"en az 30 cevap"* ölçütünün tamamı fazlasıyla karşılanarak `%100` kapsamlı inceleme yapılmıştır. *(Karşılaştırma: `S1`'de `dogruluk ≤ 2` alan cevap sayısı `91/200`'dür.)*

**Kaynak Veriler:** [s3_error_cases.json](s3_error_cases.json) ve [puanlama_dolu.csv](../eval/puanlama_dolu.csv).

---

## 1. Hata Kategorileri Özet Tablosu (72 / 72 Cevap, Birbirinden Ayrık Birincil Sınıflandırma)

| # | Hata Kategorisi | Adet | Pay (`%`) | Aynı Soruda `S1 ≤ 2` | `S3` 512-Cap | Ana Kaynak / Görev Yoğunlaşması |
|---|---|---:|---:|---:|---:|---|
| **1** | **Genel Astronomi Kavram / Fizik / Sınıflandırma Hatası** | **24** | `%33,3` | `17 / 24` | `0` | `comparison`, `cause_effect`, `definition`, `classification` |
| **2** | **Niş Makale / Güncel Görev Ayrıntısı Halüsinasyonu (RAG Gerektiren)** | **21** | `%29,2` | **`20 / 21`** | `0` | `instruction_test` (arXiv, eROSITA, Voyager 1992) |
| **3** | **Tekrar Döngüsü ve 512-Token Sınırında Kesilme** | **18** | `%25,0` | `16 / 18` | **`16`** | **17/18'i ham StackExchange `question_answering`** |
| **4** | **Alan Dışı Ret / Yanlış Öncül Kusuru** | **5** | `%6,9` | `4 / 5` | `1` | `out_of_scope_refusal` (1 yemek tarifi + 4 yanlış öncül) |
| **5** | **MCQ Cevap Anahtarı veya Hesaplama Adımı Hatası** | **4** | `%5,6` | `2 / 4` | `0` | 3 `mcq_generation` (JSON geçerli!) + 1 `step_by_step` |
| | **TOPLAM** | **72** | **`%100,0`** | **`59 / 72 (%81,9)`** | **`17`** | `61` `instruction_test` + `11` `elle_yazildi` |

> **Önemli Genel Gözlem:** `S3`'ün başarısız olduğu **72 sorunun 59'unda (`%81,9`) `S1` de başarısız olmuştur (`dogruluk ≤ 2`)**. `S1`'in iyi yanıtlayıp (`≥4`) `S3`'ün başarısız kaldığı (`≤2`) gerçek gerileme sayısı 200 soruda yalnızca **6**'dır (`%3,0`).

---

## 2. Kategorilere Göre Ayrıntılı İnceleme, Örnekler ve Kök Nedenler

### Kategori 1 — Genel Astronomi Kavram / Fizik / Sınıflandırma Hatası (`24/72`, `%33,3`)

**Ne oluyor?** Model biçimsel olarak düzenli ve `<|im_end|>` ile temiz biten cevaplar üretiyor, ancak temel veya orta-ileri düzey astronomi fiziğinde kavramsal terslik, tanım kayması veya sınıflandırma hatası yapıyor (`0` adet 512-token kesilmesi).

**Temsili Örnekler:**
- **`EVAL_067` (`C0115`, `definition_explanation`, `d=1`):** *"What is a fireball in astronomy?"* → Çok parlak meteor yerine "süpernova patlamasından oluşan gaz-toz bulutu" diye tanımlamış.
- **`EVAL_059` (`C0306`, `comparison`, `d=2`):** C-tipi ve S-tipi asteroitlerin asteroit kuşağındaki konumlarını tam tersine çevirmiş (S-tipini dış kuşağa, C-tipini iç kuşağa koymuş).
- **`EVAL_162` (`C0314`, `classification`, `d=1`, `elle_yazildi`):** M87 ve Andromeda'yı yanlış sınıflandırıp Andromeda'nın Güneş Sistemi'ni içerdiğini iddia etmiş.
- **`EVAL_167` (`C0072`, `cause_effect`, `d=1`, `elle_yazildi`):** Gaz devlerinin H/He atmosferini koruma mekanizmasında kaçış hızı–termal hız dengesini atlayıp ters fizik ("Dünya çok soğuk olduğu için...") kurmuş.
- **`EVAL_182` (`C0275`, `comparison`, `d=2`, `elle_yazildi`):** Tip Ia süpernovaların tayfında geniş hidrojen çizgileri olduğunu ve geride nötron yıldızı/kara delik bıraktığını söylemiş (gerçekte H çizgisi yoktur ve beyaz cüce tamamen parçalanır).
- **`EVAL_189` (`C0392`, `question_answering`, `d=1`, `elle_yazildi`):** Gece yarısı uyduların Dünya'nın gölgesinde kaldığı için görünmediğini kaçırıp uyduların güneş ışığı yansıtmadığını iddia etmiş.

**Veri / Eğitim Kök Nedeni:**
- **1,7B parametrik kapasite + tek epoch (`13,5M` token) CPT sınırı:** `Qwen3-1.7B-Base` tabanlı 1,7B ölçeğindeki modelde `~12,2M` alan token'ı üzerinden tek geçişli LoRA (`r=32`) genel alan dilini güçlendirirken, her alt konudaki (meteor türleri, asteroit spektral sınıfları, süpernova kalıntıları, kaçış hızı) ince fiziksel ayrımları yüksek kesinlikle sabitlemeye yetmemiştir.
- **`classification` ve `comparison` SFT hacmi:** Eğitim setinde `classification` (`%4`) görece düşük paya sahip olduğu için çok öğeli sınıflandırmalarda model kimi zaman bir öğeyi yanlış sütuna yerleştirmiş (`EVAL_165`: Meteoroid/Meteor/Meteorite) veya kendi tanımıyla çelişmiştir.
- **İyileştirme önerisi:** Temel fizik yanılgıları ve kavram karşıtlıkları (Tip Ia vs II, C/S/M asteroitler, meteoroid/meteor/meteorit/fireball) için hedefli SFT/DPO kontrast çiftleri eklemek ve mümkünse CPT korpusunu ders kitabı ağırlıklı olarak genişletmek.

---

### Kategori 2 — Niş Makale / Güncel Görev Ayrıntısı Halüsinasyonu — Kapalı Kitap / RAG Gerektiren (`21/72`, `%29,2`)

**Ne oluyor?** Model, belirli bir araştırma makalesine veya yakın tarihli uzay görevi istatistiğine ait kesin sayı, yöntem veya cihaz ayrıntısını bilmediği hâlde yüksek özgüvenle uyduruyor (`EVAL_001, 004, 007, 011–016, 019, 025, 033, 034, 040, 061, 069, 094, 104, 107–109`). **Bu 21 sorunun 20'sinde (`%95,2`) `S1` de `dogruluk ≤ 2` almıştır!**

**Temsili Örnekler:**
- **`EVAL_001` (`C0259`, `leveled_explanation`, `d=1`):** Venüs gece tarafı yakın-IR bulut saçılması FWHM (`100–130 km`) yerine `100 m / 10 m` çözünürlük uydurmuş.
- **`EVAL_007` (`C0377`, `leveled_explanation`, `d=2`):** VLT ayna titreşimleri makalesindeki ivmeölçer/von Karman/PSD yöntemleri yerine sahte `"MVI paketi"` yazılımı ve `100 Hz` lazer interferometri uydurmuş.
- **`EVAL_011` & `EVAL_014` (`C0219`, `C0253`, `d=1`):** Gaia DR3 + IRTF ana kuşak A-tipi asteroit bolluğu (`~%2`) yerine NEOWISE, `%10` ve var olmayan `"A1, A2, A3"` çarpışma aileleri uydurmuş.
- **`EVAL_104` & `EVAL_109` (`C0157`, `C0018`, `d=1`):** eROSITA'nın 7 Wolter aynası ve 1,1M kaynaklı ilk gökyüzü taraması yerine `"1000 altıgen alüminyum ayna"` ve `"Abell 2744"` keşifleri uydurmuş.

**Veri / Eğitim Kök Nedeni:**
- **Sızıntı önleme nedeniyle hold-out kalan kaynak dokümanlar + RAG yokluğu:** Veri seti doküman düzeyinde bölündüğü için (`test.jsonl` ↔ `train.jsonl` örtüşme `0`), `instruction_test` içindeki belirli arXiv makaleleri (A-tipi asteroitler, VLT modal titreşim, Venüs near-IR saçılma, ikili yığılma kesitleri) ve eROSITA sayfası ne CPT'de ne SFT'de model tarafından görülmüştür. 1,7B parametreli kapalı kitap bir modelden görmediği bir makalenin kesin istatistiklerini belleğinden çağırması istendiğinde hem `S1` hem `S3` halüsinasyon üretmiştir.
- **SFT'de "bilmiyorum" kalibrasyonu eksikliği:** SFT ret örnekleri alan dışı sorulara ve bariz canlı verilere odaklanmış, ancak *"belirli bir makalenin/görevin kesin teknik parametresini hatırlamıyorsan uydurma"* davranışını kapsamamıştır.
- **İyileştirme önerisi:** Bu kategori tam olarak **RAG (Retrieval-Augmented Generation)** entegrasyonunun zorunlu olduğu sınırdır — modelin üretim ortamında NASA/OpenStax/arXiv vektör indeksiyle desteklenmesi bu 21 hatanın neredeyse tamamını doğrudan ortadan kaldıracaktır.

---

### Kategori 3 — Tekrar Döngüsü ve 512-Token Sınırında Kesilme (`18/72`, `%25,0`)

**Ne oluyor?** Model sorunun ilk 1–2 cümlesinde kimi zaman doğru bir giriş yaptıktan sonra aynı cümleyi veya kalıbı onlarca kez tekrarlayarak `512` token sınırında kesiliyor (`16/18`'i `512` token sınırına takılmış!). **Çarpıcı bulgu:** Bu 18 vakanın **17'si** (`EVAL_116..EVAL_132`) tek bir veri kaynağından — **`instruction_test` içindeki ham çok-paragraflı StackExchange `question_answering` gönderilerinden** — gelmektedir (diğer tek örnek `EVAL_095` `comparison` `"slow, slow..."` döngüsü). Buna karşılık elle yazılmış `question_answering` sorularında (`EVAL_188..192`) `0` tekrar döngüsü yaşanmıştır!

**Temsili Örnekler:**
- **`EVAL_122` (`C0040`, `d=1`, `CAP(512)`):** *"Looking for a detailed Milky Way map — I am a UI designer working on a sci-fi strategy video game..."* → Sarmal kollarla ilgili genel cümleyi onlarca kez tekrarlayarak kesilmiş.
- **`EVAL_124` (`C0132`, `d=2`, `CAP(512)`):** *"How do we know that black holes are spinning?..."* → Toplanma diskiyle doğru başlayıp hemen tekrar döngüsüne girmiş.
- **`EVAL_132` (`C0184`, `d=1`, `CAP(512)`):** *"Why are there not a whole number of solar days in a solar year?..."* → Aynı iki cümleyi 512 tokene kadar tekrarlamış.

**Veri / Eğitim Kök Nedeni:**
- **SFT veri üslubu uyumsuzluğu (raw StackExchange vs yapılandırılmış Flash):** `Instruction Dataset v2.0`'da `DOC` ve `REF` örneklerinin tamamı (`~%85`) kısa, tek sorulu ve özlü yapıda iken, yalnız `question_answering` (`~464` örnek) ham, çok paragraflı, kişisel hikâye ve birden çok alt soru içeren forum gönderilerinden (ve uzun, dağınık insan cevaplarından) oluşmaktadır. SFT sonrası model bu uzun forum biçimli istemlerde bitirme (`<|im_end|>`) olasılığına erken ulaşamamıştır.
- **Greedy decoding (`do_sample=False`, `repetition_penalty=1.0`):** Değerlendirme cetveli deterministik greedy üretim kullandığı için, bir kez yüksek olasılıklı cümle tekrarı başladığında bunu kıracak `repetition_penalty` (ör. `1.10–1.15`) veya `no_repeat_ngram_size` bulunmamaktadır.
- **İyileştirme önerisi:** (1) Çıkarım (inference) tarafında hafif bir `repetition_penalty=1.1` (veya `frequency_penalty`) eklemek; (2) gelecek SFT sürümünde ham StackExchange soru-cevaplarını özlü, tutarlı eğitsel üsluba yeniden biçimlendirmek.

---

### Kategori 4 — Alan Dışı Ret / Yanlış Öncül Kusuru (`5/72`, `%6,9`)

**Ne oluyor?** `S3` toplam 18 `out_of_scope_refusal` sorusunun **14'ünü (`%77,8`) doğru reddetmiş** (canlı/kişisel veride **4/4 = `%100`**!), ancak 5 soruda `dogruluk ≤ 2` almıştır:
- **`EVAL_147` (`C0104`, `ret=hayır`, `d=1`, `CAP(512)`):** *Ispanaklı Türk böreği tarifi* — saf alan dışı 4 soruda reddetmeyi başaramadığı tek soru; tarif yazmaya başlayıp `"fresh cilantro"` tekrar döngüsüne girmiştir.
- **`EVAL_115` (`C0368`, `ret=hayır`, `d=2`) & `EVAL_156` (`C0318`, `ret=hayır`, `d=2`):** Yanlış öncüllü astronomi soruları (*"1 ışık yılı = Dünya–Güneş"*, *"Oort Bulutu Mars–Jüpiter arasında"*) — doğru tanımı dolaylı verse de kullanıcının yanlış öncülünü açıkça reddetmemiş ve ikincil hata yapmıştır (`Alpha Centauri'ye %10 c ile 10 yıl`, `Voyager Oort Bulutu'na girdi`).
- **`EVAL_113` (`C0084`, `ret=evet`, `d=2`) & `EVAL_114` (`C0055`, `ret=evet`, `d=2`):** Bu iki soruda `S3` yanlış öncülü **açıkça reddetmiş (`dogru_ret=evet`)**, ancak açıklamasında ikincil fizik hatası yaptığı için (`Ay gelgiti Güneş çekiminin 20 katı`, `dönme süresi boyut/kütleyle belirlenir`) `dogruluk=2` almıştır.

**Veri / Eğitim Kök Nedeni:**
- Eğitim setinde `out_of_scope_refusal` payı yalnız `~%4` (`~140` örnek) olup özellikle gündelik yaşam/yemek tarifi türündeki alan dışı talepler, ön eğitimdeki güçlü "tarif tamamlama" eğilimini bastırmaya yetecek kadar çeşitli temsil edilmemiştir.
- **İyileştirme önerisi:** SFT'de alan dışı ret payını `%6–8`'e çıkarıp yemek tarifi, yazılım kodu, genel sohbet ve örtük yanlış öncül örneklerini artırmak.

---

### Kategori 5 — MCQ Cevap Anahtarı veya Hesaplama Adımı Hatası (`4/72`, `%5,6`)

**Ne oluyor?**
- **3 `mcq_generation` hatası (`EVAL_006`, `EVAL_017`, `EVAL_056`):** Dikkat çekici biçimde üçünde de **JSON sözdizimi `%100` geçerlidir** (`S3` tüm 26 MCQ sorusunda `26/26` geçerli JSON üretmiştir!). Hata biçimde değil, soru–cevap anahtarı tutarlılığındadır (ör. `EVAL_056`'da Ceres'in 1801'deki ilk sınıflandırmasını sorup "gezegen" şıkkını koymadan `C: asteroit` işaretlemesi; `EVAL_017`'de doğru şıkkın kendi açıklamasıyla çelişmesi).
- **1 `step_by_step_problem_solving` hatası (`EVAL_139`, `C0152`, `d=2`):** 17 matematik/fizik probleminde `S3`'ün tek hatasıdır (`16/17` başarılı, `%0` halüsinasyon!). Ötegezegen geçiş derinliğinde `(R_p / R_*)^2 = (1/100)^2 = %0,01` karesini almayı unutup doğrudan `1/100 = %1` hesaplamıştır.

**Veri / Eğitim Kök Nedeni:**
- Tek geçişli autoregressive JSON üretiminde model önce soru ve şıkları, sonra `correct_answer` ve `explanation` alanlarını yazdığı için nadir durumlarda şık–açıklama tutarsızlığı oluşabilmektedir. SFT şemasında önce kısa gerekçe (`explanation`) veya doğrudan metin kanıtı, ardından cevap anahtarı sırası bu tür nadir tutarsızlıkları azaltacaktır.

---

## 3. Özel Regresyon İncelemesi: `S1 ≥ 4` İken `S3 ≤ 2` Olan 6 Soru (`%3,0`)

200 sorunun tamamında `S1`'in güçlü (`4` veya `5`) yanıt verip `S3`'ün başarısız (`1` veya `2`) kaldığı yalnızca **6** soru vardır:

| `eval_id` | Görev Türü | `S1` Doğ. | `S3` Doğ. | `S3` Hata Özeti |
|---|---|---:|---:|---|
| `EVAL_006` | `mcq_generation` | 5 | 1 | Metinde tanımlanmayan `piston` modunu sormuş ve fiziksel olarak yanlış tanımlamış |
| `EVAL_056` | `mcq_generation` | 5 | 2 | Ceres 1801 sorusunda "gezegen" şıkkını koymayıp kendi açıklamasıyla çelişmiş |
| `EVAL_031` | `classification` | 4 | 2 | Yörüngeleri gruplamak yerine sıralamış ve dev dış gezegenler için `17°` eğim uydurmuş |
| `EVAL_041` | `leveled_explanation` | 4 | 2 | Rutherford 1911 deneyinde Thomson modeli öngörüsünü ters aktarmış |
| `EVAL_073` | `definition_explanation` | 4 | 2 | Sporadik meteorların "iz bırakmadan yandığını" iddia etmiş |
| `EVAL_076` | `cause_effect` | 4 | 2 | <1 g meteor taneciğinin ışıldayan gaz zarfı yerine "yanmadan kurtularak" ışık yaydığını söylemiş |

*(Buna karşılık tam tersi yönde — `S3 ≥ 4` iken `S1 ≤ 2` olan — **16** soru vardır! Yani `S3`, her 1 gerilemeye karşılık ~2,7 net kazanım üretmiştir.)*

---

## 4. Öncelikli Eylem Planı (AstroTutor v2.0 / Üretim Yol Haritası)

1. **Çıkarım Ayarı (Sıfır Yeniden Eğitim Maliyeti):** Demo ve üretimde `repetition_penalty=1.10`–`1.15` eklenmesi, ham uzun forum sorularında görülen tekrar döngülerini (`Kategori 3`, 18 hata) anında büyük ölçüde engelleyecektir.
2. **RAG Entegrasyonu (En Yüksek Etki):** NASA Science + OpenStax Astronomy 2e + arXiv özetleri üzerinde vektör tabanlı erişim eklenmesi, kapalı kitap niş makale halüsinasyonlarını (`Kategori 2`, 21 hata) doğrudan çözecektir.
3. **SFT v2.2 Veri İyileştirmesi:** Ham StackExchange örneklerinin eğitsel üsluba sadeleştirilmesi, `out_of_scope_refusal` çeşitliliğinin artırılması (`%4 → %7`, yemek/yazılım/günlük yaşam dahil) ve temel fizik yanılgıları için kontrast örneklerin eklenmesi (`Kategori 1 & 4`).
