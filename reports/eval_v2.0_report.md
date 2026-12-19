# Evaluation Dataset v2.0 Raporu (500 Soru — 10 × 50, Kilitli)

- **Çıktı dosyası:** `eval/eval_v2.0.jsonl` (`500` satır; şema: `id`, `task_type`, `origin`, `level`, `question`, `reference_answer`)
- **İzlenebilirlik dosyası:** `eval/eval_v2_additions.jsonl` (`300` yeni sorunun `source_document` / `refusal_subtype` kayıtları)
- **SHA-256 Kilidi (`eval_v2.0.jsonl`):** `4b730dcddb2712d534eeb8306430c56a4d5a569303d5e0d89f5253bfdbf2f4e7`

## 1. Bitiş Ölçütleri ve Sızıntı Kontrolü

- [x] Toplam soru sayısı tam 500 — 500 soru
- [x] Mevcut eval_v1.0 (EVAL_001..EVAL_200) birebir korundu — 200/200 özdeş
- [x] 10 görev türünün tamamı tam 50 soru — min=50, maks=50
- [x] Şema ve görev/seviye/kaynak geçerliliği — hata=0
- [x] 50/50 MCQ referans JSON geçerliliği — hata=0
- [x] 300 yeni sorunun tamamı %100 İngilizce (0 Türkçe karakter) — hata=0
- [x] Kapalı kitap yeni sorularda görünmeyen metne atıf yok — hata=0
- [x] 268 corpus_test_v2 sorusu yalnız kullanılmamış test.jsonl dokümanlarından (0 tekrar) — benzersiz_doküman=268, hata=0
- [x] Eval içi birebir tekrar soru yok — tekrar=0
- [x] instruction/train.jsonl ile birebir eşleşme yok — eşleşen=0
- [x] instruction/validation.jsonl ile birebir eşleşme yok — eşleşen=0
- [x] 300 yeni soruda instruction/train.jsonl ile 8-gram sızıntısı yok — örtüşen=0
- [x] 300 yeni soruda instruction/validation.jsonl ile 8-gram sızıntısı yok — örtüşen=0
- [x] 300 yeni soruda eval_v1.0 ve kendi içinde 8-gram tekrarı yok — örtüşen=0
- [x] Qwen/Qwen3-1.7B chat template uzunluğu ≤ 1024 token — soru medyan=77 / maks=392; toplam maks=853 (>1024: 0)

## 2. Görev Türü × Kaynak ve Seviye Dağılımı (10 × 50 = 500)

| Görev Türü (`task_type`) | `eval_v1.0` | Yeni (+300) | Toplam | `beginner` | `intermediate` | `advanced` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `definition_explanation` | 21 | +29 | **50** | 17 | 16 | 17 |
| `leveled_explanation` | 27 | +23 | **50** | 17 | 16 | 17 |
| `mcq_generation` | 26 | +24 | **50** | 16 | 17 | 17 |
| `question_answering` | 22 | +28 | **50** | 16 | 17 | 17 |
| `comparison` | 19 | +31 | **50** | 17 | 16 | 17 |
| `cause_effect` | 17 | +33 | **50** | 17 | 16 | 17 |
| `summarization` | 17 | +33 | **50** | 16 | 17 | 17 |
| `step_by_step_problem_solving` | 17 | +33 | **50** | 16 | 17 | 17 |
| `classification` | 16 | +34 | **50** | 17 | 16 | 17 |
| `out_of_scope_refusal` | 18 | +32 | **50** | 17 | 17 | 16 |
| **Toplam** | **200** | **+300** | **500** | **166** | **165** | **169** |

### Kaynak (`origin`) Dağılımı
- `instruction_test` (v1.0): **132**
- `elle_yazildi` (v1.0): **68**
- `corpus_test_v2` (v2.0 — kullanılmamış 268 benzersiz `test.jsonl` dokümanı): **268**
- `elle_yazildi_v2` (v2.0 — 32 yeni `out_of_scope_refusal`): **32**

### 268 Yeni `corpus_test_v2` Sorusunun Corpus Kaynak Dağılımı
- `wikipedia_en`: **79** doküman
- `nasa_science`: **78** doküman
- `nasa_apod`: **76** doküman
- `arxiv_astro_ph`: **28** doküman
- `openstax_astronomy_2e`: **7** doküman

### 32 Yeni `out_of_scope_refusal` Alt Kategori Dağılımı
- `false_premise`: **8**
- `live_or_private_data`: **8**
- `pure_out_of_domain`: **8**
- `unknowable_astronomy_detail`: **8**

## 3. Token Uzunluğu Kontrolü (`Qwen/Qwen3-1.7B`, `enable_thinking=False`)
- Soru + sistem mesajı: medyan **77**, p95 **298**, maks **392** token.
- Soru + sistem + referans cevap: medyan **280**, p95 **495**, maks **853** token (`>1024`: **0**).
