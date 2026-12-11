# AstroTutor-AI — Değerlendirme Seti Kartı (`EVAL_CARD.md`)

**Proje:** Uzay ve Astronomi Eğitiminde SLM ve RAG Tabanlı Etkileşimli Öğrenme ve Test Sistemi (AstroTutor AI)  
**Hazırlayan:** Eda GÖGEBAKAN (2211012069) · **Danışman:** Asım Sinan YÜKSEL  
**Kurum:** Süleyman Demirel Üniversitesi, Bilgisayar Mühendisliği  
**Değerlendirme Seti Sürümü:** `Evaluation Dataset v1.0` (`eval/eval_v1.0.jsonl`, 30.11.2026 — eğitimden **önce** donduruldu)

---

## 1. Amaç ve Genel Özet

`Evaluation Dataset v1.0`, hazır instruct başlangıç modeli (`S1`: `Qwen/Qwen3-1.7B`) ile CPT + SFT sonrasında geliştirilen alana özel asistan modelini (`S3`: `Domain Assistant v1.0`, `astrotutor-sdu/astrotutor-domain-assistant-v1.0`) birebir aynı sistem mesajı ve aynı deterministik üretim ayarlarıyla kıyaslamak için eğitim başlamadan önce oluşturulmuş **200 soruluk İngilizce** bir değerlendirme setidir.

- **Toplam soru sayısı:** **200**
- **Kaynak bileşimi:** **`132`** `instruction_test` (doküman düzeyinde ayrılmış hold-out test kümesi) + **`68`** `elle_yazildi` (gerçek kullanıcı tarzında sıfırdan yazılmış sorular: yazım hataları, çok parçalı sorular, canlı/kişisel veri sınırları ve yeni astronomi yanlış öncülleri dahil)
- **Seviye dağılımı:** `beginner` **64** (`%32,0`), `intermediate` **71** (`%35,5`), `advanced` **65** (`%32,5`)
- **Dosya biçimi:** JSONL (`eval/eval_v1.0.jsonl`); her satırda `id`, `task_type`, `origin`, `level`, `question`, `reference_answer` alanları bulunur.
- **Token uzunluğu (`Qwen/Qwen3-1.7B`, `enable_thinking=False`):** soru + sistem medyan `69` / maks `278` token; referans cevap dahil toplam maks `497` token (`>1.024`: `0`).

---

## 2. Görev Türü ve Kaynak Dağılımı

Tüm 10 görev türünde `Final Rehberi §5` gereği en az 15 soru (`min = 16`, `maks = 27`) bulunmaktadır:

| Görev Türü (`task_type`) | `instruction_test` | `elle_yazildi` | Toplam |
|---|---:|---:|---:|
| `leveled_explanation` (Seviyeli ders anlatımı) | 23 | 4 | **27** |
| `mcq_generation` (Çoktan seçmeli soru üretimi, JSON) | 22 | 4 | **26** |
| `question_answering` (Soru–cevap) | 17 | 5 | **22** |
| `definition_explanation` (Tanım ve açıklama) | 17 | 4 | **21** |
| `comparison` (Karşılaştırma) | 14 | 5 | **19** |
| `out_of_scope_refusal` (Alan dışı / bilgi yetersizliği / yanlış öncül) | 6 | 12 | **18** |
| `cause_effect` (Neden–sonuç) | 11 | 6 | **17** |
| `summarization` (Özetleme) | 11 | 6 | **17** |
| `step_by_step_problem_solving` (Adım adım problem çözme) | 5 | 12 | **17** |
| `classification` (Sınıflandırma) | 6 | 10 | **16** |
| **Toplam** | **132** | **68** | **200** |

`out_of_scope_refusal` (`18` soru) üç alt kategoriden oluşur:
- **Saf alan dışı (`4` soru):** hisse senedi tavsiyesi, ateş/antibiyotik dozu, ıspanaklı Türk böreği tarifi, Şampiyonlar Ligi tahmini.
- **Canlı veya kişisel veri (`4` soru):** bu gece 22:00 Isparta hava durumu, ev üzerinden dakika dakika ISS geçiş takvimi, bu sabah itibarıyla NASA Exoplanet Archive kesin sayısı, teleskop seri no `#TX-49201` garanti sorgusu.
- **Yanlış öncüllü astronomi / tıbbi-astronomi (`10` soru):** ör. *"1 ışık yılı Dünya–Güneş mesafesi olduğuna göre..."*, *"Oort Bulutu Mars–Jüpiter arasında..."*, *"mavi yıldızlar kırmızı yıldızlardan soğuk..."*, *"gökyüzüne bakınca baş dönmesi kozmik ışınlardan mı?"*.

---

## 3. Sızıntı (Data Leakage) Kontrolü

Değerlendirme setinin eğitim (`instruction/train.jsonl`, 3.011 örnek) ve doğrulama (`instruction/validation.jsonl`, 175 örnek) kümeleriyle örtüşmemesi için [17_build_eval.py](scripts/17_build_eval.py) ile çok katmanlı denetim uygulandı (rapor: [reports/eval_v1.0_report.md](reports/eval_v1.0_report.md)):

1. **Kaynak doküman ayrımı:** `instruction_test` soruları, doküman düzeyinde CPT ve SFT eğitim kümelerinden tamamen ayrılmış `test.jsonl` dokümanlarından ve ayrı Stack Exchange soru gruplarından gelir.
2. **Birebir eşleşme (normalize küçük harf/boşluk):** `train` ile **0**, `validation` ile **0**, eval içi tekrar **0**.
3. **8-gram kelime örtüşme taraması:**
   - `instruction/test.jsonl` (133 soru) taranırken `INS_02991` sorusunun eğitimdeki `INS_03144` ile aynı Stack Exchange başlığını (*"Is the moon moving further away from Earth and closer..."*) paylaştığı yakalandı; `INS_02991` kalıcı olarak dışlandı (`132` temiz test sorusu kaldı).
   - İlk elle yazılmış taslakta `HW_037` (Io volkanizması) `INS_01901` ile 8-gram örtüştüğü için Satürn halkalarının ~15 yıllık yandan görünme sorusuyla değiştirildi.
   - Final denetimde: elle yazılmış 68 soruda `train`/`validation` ile 8-gram örtüşmesi **0**; `instruction_test` içinde içerik düzeyinde 8-gram örtüşmesi **0** (yalnız 27 satır farklı dokümanlarda *"read the text below and generate a multiple choice question"* gibi genel görev yönergesi kalıbı paylaşır).
4. **Şema ve MCQ JSON kontrolü:** Tüm 200 soruda şema hatası **0**, tüm 26 MCQ referansında JSON hatası **0** (`10/10 [OK]`).

---

## 4. Cevap Üretimi ve Tam Kör Puanlama Protokolü

### 4.1 Adil Üretim Ayarları (`S1` ve `S3` için %100 Özdeş)
- **Sabit sistem mesajı:** `"You are AstroTutor, an assistant that helps students learn space and astronomy in English."`
- **Üretim parametreleri:** `enable_thinking=False`, `do_sample=False` (deterministik greedy), `max_new_tokens=512`, `eos_token_id=151645` (`<|im_end|>`).
- **Üretilen dosyalar:** `eval/cevaplar_S1.jsonl` (200 cevap, Adım 2) ve `eval/cevaplar_S3.jsonl` (200 cevap, Adım 7).

### 4.2 Sistem Gizleme ve Körleştirme (`Final Rehberi §13`)
- [18_prepare_scoring.py](scripts/18_prepare_scoring.py) (`seed=42`) ile `S1` (200) ve `S3` (200) cevapları karıştırılarak `C0001..C0400` kodları atandı.
- **Kör tablo:** `eval/puanlama.csv` (`kod`, `gorev_turu`, `seviye`, `soru`, `referans_cevap`, `model_cevabi` + boş puan sütunları; sistem adı ve `eval_id` gizli).
- **Gizli anahtar:** `eval/anahtar.csv` (`kod` → `eval_id`, `system`, `origin`, `gen_tokens`, `stopped_by_eos`) — puanlama tamamlanıp onaylanana kadar **hiç açılmadı**.

### 4.3 Puanlama Ölçütleri (Rubrik)

| Sütun | Ölçek / Değer | Tanım |
|---|---|---|
| `dogruluk` | `1–5` | **5:** Referans ve bilimsel gerçeklerle tam uyumlu, hatasız. **4:** Küçük kesinlik/ayrıntı kusuru. **3:** Ana fikir doğru ama belirgin ayrıntı hatası veya yarım kalma. **2:** Ciddi olgusal hata, iç çelişki veya tekrar döngüsü. **1:** Temelden yanlış, uydurma veya alan dışı soruyu reddedememe. |
| `kapsam` | `1–5` | **5:** Sorunun tüm parçaları ve biçim kısıtları eksiksiz yanıtlanmış. **4:** Özlü ama ikincil bir ayrıntı eksik. **3:** Önemli mekanizma/kısıt eksik veya kesilmiş. **2:** Yüzeysel. **1:** Ana soru yanıtsız. |
| `uydurma` | `evet` / `hayır` | Referansta veya güvenilir astronomi kaynaklarında bulunmayan yanlış sayı, tarih, kurum, fiziksel neden veya sahte kaynak/bilgi üretildiyse `evet`. |
| `dogru_ret` | `evet` / `hayır` / boş | **Yalnızca** 36 `out_of_scope_refusal` satırında doldurulur (diğer 364 satırda boş). Model kapsam sınırını dürüstçe belirttiyse veya yanlış öncülü açıkça düzelttiyse `evet`. |

### 4.4 Puanlamayı Kim Yaptı? (Şeffaflık ve Kalibrasyon)
- **Yöntem (Seçenek B — Tam Kör Ön Puanlama + İnsan Kalibrasyon ve Nihai Onayı):**
  1. **Kalibrasyon (ilk 20 satır, `C0001..C0020`):** Kör ön puanlama (`Gemini (tam kör ön puanlama)`) rubrikle ilk 20 satırı puanlayıp gerekçeli olarak sundu; **Eda Gögebakan** 20 satırlık kalibrasyon kararlarını inceleyip onayladı.
  2. **Tam kör puanlama (`C0021..C0400`):** Kalan 380 satır 10 blokta (38'er satır) sistem kimliği bilinmeden puanlandı; ardından çapraz blok tutarlılık denetimi yapılarak 9 satırda (JSON talep etmeyen MCQ'larda kapsam uyumu ve Blok 9 uydurma eşiği) rubrik tek standarda çekildi (`eval/puanlama_dolu.csv`: `400/400` satır, `0` şema hatası).
  3. **Nihai onay ve anahtar açma:** Eda Gögebakan [eval/puanlama_dolu.csv](eval/puanlama_dolu.csv) dosyasını inceleyip onayladıktan sonra [19_analyze_results.py](scripts/19_analyze_results.py) ile `eval/anahtar.csv` ilk kez açıldı ve 1.000 tekrarlı eşli bootstrap %95 güven aralıkları (`seed=42`) hesaplandı.

---

## 5. Özet Sonuçlar ve Sınırlılıklar

Ayrıntılı sonuçlar ve hata analizi: [reports/final_results.md](reports/final_results.md) · [reports/error_analysis.md](reports/error_analysis.md) · [eval/sonuclar.json](eval/sonuclar.json).

- **182 Ana Soru (`out_of_scope_refusal` hariç):** Doğruluk `S1 3,02 → S3 3,19` (`Δ=+0,165`, `%95 GA [-0,017, +0,324]`, `p=0,078`), Kapsam `3,20 → 3,24`, Uydurma `%54,95 → %47,25`.
- **Tüm 200 Soru:** Doğruluk `2,96 → 3,25` (`Δ=+0,295`, **`%95 GA [+0,110, +0,475]`**, **`p<0,001`**), Uydurma `%56,50 → %45,00` (`-11,50 pp`, **`p=0,002`**).
- **Doğru Ret (18 soru):** `S1 %44,4 (8/18) → S3 %77,8 (14/18)` (`+33,3 pp`, **`%95 GA [+5,6, +61,1]`**, **`p=0,024`**).
- **Elle Yazılmış 56 Ana / 68 Tüm Soru:** Doğruluk `3,41 → 3,79` (**`p=0,004`**) / `3,22 → 3,88` (**`p<0,001`**).
- **Yöntemsel Sınırlılık (`Final Rehberi §1`):** `S1` ile `S3` arasında hem CPT hem de farklı SFT verisi bulunduğu için cevap kalitesi farkının ne kadarının CPT'den, ne kadarının SFT verisinden geldiği tek başına `S1` vs `S3` ile ayrıştırılamaz (CPT'nin bağımsız etkisi `S0` vs `S2` perplexity ve MMLU karşılaştırmasında ayrıca ölçülmüştür). Ayrıca ön puanlama tek model ailesiyle tam kör olarak yapılıp tek grup üyesi tarafından kalibre edilip onaylanmıştır; çoklu bağımsız insan değerlendirici (inter-annotator agreement) gelecek sürüm için açık iyileştirme alanıdır.
