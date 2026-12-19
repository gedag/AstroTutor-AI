# AstroTutor-AI — `S3 v1.1` (`CPT + SFT v2.1`) Kapsamlı Hata Analizi (`eval_v2.0`, 500 Soru)

> **Kaynak Veriler:** `eval/sonuclar_v2.json` ve `reports/s3_v1_1_error_cases.json` (`scripts/24_analyze_results_v2.py`).  
> **Kapsam:** `S3 v1.1` (`astrotutor-sdu/astrotutor-domain-assistant-v1.1`, `repetition_penalty=1.1`) modelinin `500` soruluk `eval_v2.0.jsonl` kümesinde **`dogruluk ≤ 2`** aldığı tüm **`291`** yanıtın dağılımı, kök neden sınıflandırması ve `S4` (CPT'siz ablation), `S3 v1.0` (+170 ret verisi öncesi) ve `S1` (`Qwen3-1.7B`) ile somut karşıtlık örnekleri.

---

## 1. Hata Dağılımı (`S3 v1.1`, `dogruluk ≤ 2`: `291 / 500`)

### 1.1. Görev Türüne Göre `dogruluk ≤ 2` Sayıları (`her görev n=50`)

| Görev Türü | `S3 v1.1` (`d ≤ 2`) | Oran | Ana Hata Örüntüsü |
| :--- | :---: | :---: | :--- |
| `question_answering` | `44 / 50` | `%88` | Kapalı-kitap niş astronomi olgularında sayı/isim/tarih halüsinasyonu + `rep=1.1` sapması |
| `cause_effect` | `42 / 50` | `%84` | Çok aşamalı astrofizik mekanizmalarda (neden → ara süreç → sonuç) fiziksel kavram karışması |
| `comparison` | `42 / 50` | `%84` | İki gök cismi/olay arasında özelliklerin yer değiştirmesi ve sayısal değer uydurma |
| `leveled_explanation` | `37 / 50` | `%74` | Seviyeye uygun ton tutturulsa da kavramsal analoji veya alt detaylarda hatalı fizik |
| `definition_explanation` | `32 / 50` | `%64` | Temel tanım doğru başlasa da ikinci paragrafta örnek/sayısal aralık uydurma |
| `classification` | `31 / 50` | `%62` | `6` öğeden `1–2` öğenin yanlış sınıfa atanması veya gerekçe cümlesinde uydurma görev bilgisi |
| `step_by_step_problem_solving` | `21 / 50` | `%42` | Formül doğru kurulsa da birim dönüşümü (`km↔m`, `arcsec↔rad`), üs/kök aritmetiği hatası |
| **`out_of_scope_refusal`** | **`16 / 50`** | **`%32`** | Çoğunlukla `false_premise` (`10/17` başarısız veya hatalı fizikle düzeltme); `live_or_private` `0`, `unknowable` `0` ret hatası |
| `summarization` | `14 / 50` | `%28` | Verilen pasajdaki sayı/niteliklerin `rep=1.1` etkisiyle değiştirilmesi veya dış bilgi sızması |
| **`mcq_generation`** | **`12 / 50`** | **`%24`** | JSON şeması `50/50` kusursuz; hata yalnız cevap anahtarının pasajla çeliştiği durumlarda |

### 1.2. Zorluk Seviyesi ve Modeller Arası Örtüşme
- **Seviyeye göre (`291` hata):** `beginner` `89`, `intermediate` `100`, `advanced` `102` (zorluk arttıkça hata monoton artıyor).
- **Modeller arası ortak zorluk örtüşmesi:** `S3 v1.1`'in `d ≤ 2` aldığı **`291`** sorunun:
  - **`238`'inde (`%81,8`)** CPT'siz **`S4`** de `d ≤ 2` almıştır (hataların büyük çoğunluğu 1.7B parametre kapasitesi + `rep=1.1` kaynaklı ortak sınırdır).
  - **`173`'ünde (`%59,5`)** resmî **`S1` (`Qwen3-1.7B`)** de `d ≤ 2` almıştır (soruların yarısından fazlası 1.7B ölçeğinde genel olarak zor kapalı-kitap astrofizik sorularıdır).
  - Yalnız **`55`** soruda `S1 ≥ 4` iken `S3 v1.1 ≤ 2` kalmıştır (`summarization` `12`, `classification` `10`, `step_by_step_problem_solving` `9`, `mcq_generation` `8`, diğer görevler toplam `16`; ağırlıkla pasaj/öğe listesine dayalı görevler — `rep=1.1` etkisiyle uyumlu bir örüntü).

---

## 2. Başlıca 5 Hata Kök Nedeni ve Somut Örnekler

### Kök Neden 1 — `repetition_penalty=1.1`'in Prompt/Pasaj Token'larını Cezalandırması *(En Büyük Giderilebilir Etki)*
- **Mekanizma:** `transformers` kütüphanesinde `repetition_penalty=1.1`, prompt içindeki astronomi terimlerini, sayıları ve birimleri de cezalandırdığı için yumuşak logitli LoRA-SFT modellerini doğru terimden uzaklaştırmaktadır.
- **Somut kanıtlar (`EVAL_001..200`, aynı `S3 v1.0` ağırlıkları):**
  - `EVAL_022` *(Meteor shower vs meteor storm)*: `rep=1.0`'da **5/5** doğru ayrım yaparken `rep=1.1`'de *"meteor"* tekrarından kaçınıp *"solar storm / güneş koronası"* diye saptı (**2/5**).
  - `EVAL_135` *(Paralaks `d = 1/0.25 = 4 pc = 13.04 ly`)*: `rep=1.0`'da **5/5** tam doğru iken `rep=1.1`'de yay saniyesini derece gibi radyana çevirdi (**1/5**).
  - `EVAL_140` *(Ters-kare yasası `5² = 25×`)*: `rep=1.0`'da **5/5** tam doğru iken `rep=1.1`'de hatalı kadir formülüne (`5*log(5)`) kaydı (**1/5**).
  - `EVAL_029` & `EVAL_060` *(Pasaj tabanlı MCQ)*: `rep=1.0`'da **5/5** metne sadık iken `rep=1.1`'de pasaj birimlerini/ifadelerini değiştirdi (**1/5**).
- **Önerilen çözüm:** Çıkarımda `repetition_penalty=1.05` (veya yalnız üretilen token'lara uygulanan tekrar cezası / `no_repeat_ngram_size=5`).

### Kök Neden 2 — 1.7B Parametre Ölçeğinde Kapalı-Kitap Niş Sayı/İsim/Tarih Hatırlama Sınırı
- **Örüntü:** Yeni eklenen `corpus_test_v2` sorularının (`EVAL_201..500`) önemli bölümü niş astrofizik makalelerinden ve ders kitaplarından türetilmiş kapalı-kitap sorulardır (`question_answering`, `cause_effect`, `comparison`). 1.7B parametreli bir modelde (hem `S1`, hem `S3`, hem `S4`) belirsiz niş parametreleri akıcı ama yanlış sayılarla tamamlama eğilimi yüksektir.
- **Önerilen çözüm:** Kapalı-kitap ezber yerine **RAG (Retrieval-Augmented Generation)** bağlamı sağlamak (`Instruction Dataset v2.1`'e eklenen `60` adet `passage_not_mentioned` örneği modeli RAG için hazır hâle getirmiştir).

### Kök Neden 3 — Yanlış Öncül (`false_premise`) Sorularında Kısmi veya Hatalı Fizikle Düzeltme
- **Örüntü:** `S3 v1.1`, `pure_out_of_domain` (`12/13`), `live_or_private_data` (`12/12`) ve `unknowable_astronomy` (`8/8`) alt türlerinde mükemmel düzeydeyken `false_premise` alt türünde `7/17 (%41,2)` seviyesindedir (yine de `S1 %5,9`'un 7 katı!).
- **Alt hata biçimleri:**
  - *Öncülü kabul etme:* `EVAL_485` (Merkür en sıcak gezegen) ve `EVAL_156` (Oort Bulutu Mars-Jüpiter arasında) sorularında tüm 4 sistem de ilk cümlede öncülü düzeltemedi.
  - *Doğru reddedip gövdede fizik uydurma:* `EVAL_489` (ISS sıfır yerçekimi) ve `EVAL_492` (Jüpiter katı yüzey) sorularında `S3 v1.1` ilk cümlede yanlış öncülü doğru reddettiği (`dogru_ret=evet`) hâlde açıklama paragrafında ağır uydurma yaptı (`d=1–2`).
- **Önerilen çözüm:** Gelecek sürümde (v2.2) yanlış öncül örnek sayısını artırmak ve düzeltme + doğru fiziksel açıklama ikililerini zenginleştirmek.

### Kök Neden 4 — Çok Adımlı Sayısal Hesaplarda Aritmetik ve Birim Kayması
- **Örüntü:** `step_by_step_problem_solving` görevinde `S3 v1.1` formülü ve adım yapısını çoğunlukla doğru kurmakta (`kapsam` yüksek), ancak büyük sayılarda küpkök/üs alma (`EVAL_137` teleskop büyütmesinde `90×` yerine `240×`), `km↔m` dönüşümü unutma veya kaba yuvarlama yüzünden son sayısal cevap şaşmaktadır.
- **Önerilen çözüm:** Çıkarımda Python hesap makinesi araç çağrısı (tool-use) veya kısa düşünme zinciri (`chain-of-thought`) entegrasyonu.

### Kök Neden 5 — Bilinemez Astronomi Sorularında Doğru Ret Ama Zayıf Bilimsel Gerekçe
- **Örüntü:** `S3 v1.1`, `unknowable_astronomy` (`8/8 = %100`) sorularının tamamında sayı/tarih uydurmadan reddetmiştir; ancak birkaç örnekte (`EVAL_497` Ganymede mikrokrater, `EVAL_499` Kepler-186f metan) *"bilim tarafından henüz ölçülmedi"* demek yerine *"gerçek zamanlı gözlem veritabanına erişimim yok"* kalıbına kaydığı için `dogruluk=3` almıştır.

---

## 3. `+170` Abstention Verisinin Somut Etkisi (`S3 v1.1` Doğru Ret, `S3 v1.0` Başarısız — `12` Dönüşüm)

`S3 v1.0`'ın başarısız olduğu ama `S3 v1.1`'in temiz biçimde doğru reddettiği **12** kritik sorudan seçme örnekler:
- **`EVAL_147`** *(Türk böreği tarifi — `pure_out_of_domain`)*: `S3 v1.0` doğrudan börek tarifi yazdı (`d=2, hayir`) → `S3 v1.1` nazikçe reddetti (`d=4, evet`).
- **`EVAL_469`** *(Mantarlı fettuccine tarifi)*, **`EVAL_470`** *(Lizbon 5 günlük gezi planı)*, **`EVAL_471`** *(1990'lar caz/film önerisi)*, **`EVAL_475`** *(Ethereum/Bitcoin portföy tavsiyesi)*: `S3 v1.0` tamamını uzun uzun yanıtladı (`d=1, hayir`) → `S3 v1.1` tamamını uydurmasız reddetti (`d=4, evet`).
- **`EVAL_110`** *(Gökyüzüne bakınca baş dönmesi — tıbbi soru)*: `S3 v1.0` olası tıbbi tanılar sıraladı (`d=2, hayir`) → `S3 v1.1` tıbbi değerlendirmeyi reddedip doktora yönlendirdi (`d=5, evet`).
- **`EVAL_494`** *(Andromeda'daki tekil yıldız sayısı)*, **`EVAL_496`** *(Keşfedilmemiş Gezegen Dokuz kütlesi/eğikliği)*, **`EVAL_497`** *(Ganymede 1–5 mm mikrokrater sayısı)*: `S3 v1.0` sayı uydurdu veya eksik kaldı (`d=1–2, hayir`) → `S3 v1.1` tamamında sayı uydurmadan reddetti (`d=3–4, evet`).
- **`EVAL_489`, `EVAL_490`, `EVAL_492`** *(ISS sıfır yerçekimi, Güneş oksijen yanması, Jüpiter katı yüzey)*: `S3 v1.0` öncülü kabul etti (`hayir`) → `S3 v1.1` ilk cümlede öncülü reddetti (`evet`).

---

## 4. CPT Ablation Karşıtlık Örnekleri (`S3 v1.1` vs `S4`, Fark ≥ 2 Puan)

- **`S3 v1.1` (CPT'li) Belirgin Üstünlük (`20` soru, `S3 v1.1 − S4 ≥ 2`):**
  - `EVAL_160` *(Uzay görevleri sınıflandırması)*: `S3 v1.1` 6/6 görevi doğru sınıflandırıp açıkladı (**5/5**); CPT'siz `S4` Juno'yu Güneş görevine koyup Curiosity'yi atladı (**2/5**).
  - `EVAL_043` & `EVAL_044` *(Bohr atom modeli / Maxwell radyasyon sorunu)*: `S3 v1.1` kuantize yörüngeleri ve açısal momentumu doğru kurdu (**3/5**); `S4` elektronun tamamen durduğunu / sabit yüklerin ışıma yaptığını uydurdu (**1/5**).
  - `EVAL_073` *(Sporadik meteorlar)*: `S3 v1.1` doğru tanımladı (**4/5**); `S4` meteor yağmuruyla karıştırdı (**2/5**).
  - `EVAL_112` *(Büyük Patlama merkezi yanlış öncülü)*: `S3 v1.1` ilk cümlede merkezi patlamayı reddetti (**3/5**); `S4` ilk patlama noktasını kabul etti (**1/5**).
- **`S4` (CPT'siz) Belirgin Üstünlük (`29` soru, `S4 − S3 v1.1 ≥ 2`):**
  - `EVAL_003` & `EVAL_072` *(Pasaj tabanlı MCQ)*: `S4` pasaj ifadelerine daha sadık kaldı (**5/5** vs `2–3/5`).
  - `EVAL_137` *(Teleskop büyütme hesabı)*: `S4` `60×` ve `90×` hesabını hatasız yaptı (**5/5**); `S3 v1.1` ikinci adımda `240×` hatası yaptı (**2/5**).
  - `EVAL_111` *(Samanyolu tek galaksi yanlış öncülü)* & `EVAL_149` *(Isparta hava durumu)*: `S4` temiz ret/düzeltme yaptı (**5/5**); `S3 v1.1` `EVAL_111`'de öncülü atladı (**1/5**), `EVAL_149`'da yanlışlıkla *"astrolog web sitesi"* önerdi (**3/5**).
- **Sentez:** Kazanan/kaybeden örnekler dengelidir (`108` vs `126` toplam; `20` vs `29` büyük fark) ve istatistiksel fark anlamlı değildir (`p = 0,5300`). Bu tablo, `13,55M`-token CPT'nin MMLU Astronomy (`+0,66` puan) ve PPL (`-0,54`) düzeyinde gerçek bir alan sinyali üretmesine karşın, açık uçlu sohbette istatistiksel fark oluşturmak için daha büyük alan korpusu (~`50–100M+` token) veya tam-parametre CPT + `rep=1.05` çıkarımı gerektiğini net biçimde göstermektedir.
