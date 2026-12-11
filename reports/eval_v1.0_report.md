# Final Dönemi Adım 1 — Evaluation Dataset v1.0 Raporu

Çıktı dosyası: `eval/eval_v1.0.jsonl` (Final Rehberi §5 şeması: `id`, `task_type`, `origin`, `level`, `question`, `reference_answer`).

## 1. Bitiş Ölçütleri ve Sızıntı Kontrolü

- [x] Toplam soru sayısı 150–250 aralığında — 200 soru
- [x] En az 50 elle yazılmış soru — 68 soru
- [x] Her görev türünden en az 15 soru (bilgi yetersizliği dahil) — min=16, maks=27
- [x] Şema ve görev/seviye geçerliliği — hata=0
- [x] Çoktan seçmeli (MCQ) referans JSON geçerliliği — hata=0
- [x] Eval içi tekrar soru yok — tekrar=0
- [x] Train ile birebir aynı soru yok — eşleşen=0
- [x] Validation ile birebir aynı soru yok — eşleşen=0
- [x] Elle yazılmış sorularda train ile 8-gram örtüşmesi yok — örtüşen=0
- [x] instruction_test sorularında train ile içerik 8-gram örtüşmesi yok — içerik_örtüşen=0 (yalnız kalıp ifade=27)

## 2. Görev Türü ve Kaynak Dağılımı

| Görev Türü (`task_type`) | `instruction_test` | `elle_yazildi` | Toplam |
| --- | ---: | ---: | ---: |
| `definition_explanation` | 17 | 4 | **21** |
| `leveled_explanation` | 23 | 4 | **27** |
| `mcq_generation` | 22 | 4 | **26** |
| `question_answering` | 17 | 5 | **22** |
| `comparison` | 14 | 5 | **19** |
| `cause_effect` | 11 | 6 | **17** |
| `summarization` | 11 | 6 | **17** |
| `step_by_step_problem_solving` | 5 | 12 | **17** |
| `classification` | 6 | 10 | **16** |
| `out_of_scope_refusal` | 6 | 12 | **18** |
| **Toplam** | **132** | **68** | **200** |

Seviye dağılımı: `beginner` 64, `intermediate` 71, `advanced` 65.

## 3. Sızıntı Denetimi Notları

- Eğitim kümesiyle (`instruction/train.jsonl`, 3011 soru) birebir eşleşen soru: **0**.
- İçerik düzeyinde 8-gram örtüşmesi nedeniyle `instruction/test.jsonl` kaynağından dışlanan soru: **1** (INS_02991). `INS_02991` sorusu eğitimdeki `INS_03144` ile aynı Stack Exchange başlığını ('Is the moon moving further away from Earth and closer...') paylaştığı için çıkarılmış, yerine özgün bir elle yazılmış `question_answering` sorusu eklenmiştir.
- Elle yazılmış 68 soruda eğitim kümesiyle 8-gram örtüşmesi: **0**.
- `instruction_test` örneklerinde yalnız genel görev yönergesi kalıbı (ör. 'read the text below and generate a multiple choice question') paylaşan, farklı kaynak dokümanlara dayalı satır sayısı: **27** (içerik sızıntısı: **0**).
