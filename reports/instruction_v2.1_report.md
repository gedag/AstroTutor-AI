# Instruction Dataset v2.1 Raporu (Abstention / 'Bilmiyorum' Güçlendirmesi)

- **Eğitim dosyası:** `data/final/instruction_v2.1/train.jsonl` (**3166** örnek | SHA-256: `198bd8b951e126a89e2941da109cfe99f642880b7b8d98c924cab17758851fd3`)
- **Doğrulama dosyası:** `data/final/instruction_v2.1/validation.jsonl` (**190** örnek | SHA-256: `7d106b1835abd02c91ebbd1e99e8cbe944ceee5daa1b98fe96db41369806a55c`)
- **Eklenen ham kaynak:** `data/final/instruction_v2.1/abstention_additions_v2.1.jsonl` (**170** yeni İngilizce örnek)
- **Eski v2.0 dosyaları:** `data/final/instruction/{train,validation,test}.jsonl` değiştirilmeden korundu.

## 1. Bitiş Ölçütleri ve Sızıntı Kontrolü

- [x] Yeni abstention örnek sayısı 150–200 aralığında (hedef 170) — 170 örnek (155 train + 15 val)
- [x] Mevcut train (3.011) ve val (175) eksiksiz korundu — train=3166, val=190
- [x] Train ret/abstention oranı ~%10 hedef bandında (%8–%12) — 312/3166 (%9.85)
- [x] Şema ve seviye/alt tür geçerliliği — hata=0
- [x] %100 İngilizce (0 Türkçe karakter) — hata=0
- [x] Grup A kaynak dokümanları yalnız corpus train.jsonl içinden (0 val/test sızıntısı) — benzersiz_doc=60, hata=0
- [x] eval_v2.0.jsonl (500 soru) ile birebir eşleşme yok — eşleşen=0
- [x] eval_v2.0.jsonl (500 soru) ile 8-gram sızıntısı yok — örtüşen=0
- [x] Mevcut instruction v2.0 (train+val) ile birebir tekrar yok — eşleşen=0
- [x] Mevcut instruction v2.0 (train+val) ile 8-gram tekrarı yok — örtüşen=0
- [x] Yeni 170 örnek içinde birebir ve 8-gram tekrarı yok — birebir=0, 8gram=0
- [x] Qwen/Qwen3-1.7B chat template uzunluğu ≤ 1024 token — yeni170 medyan=174/maks=475; tüm_v2.1 maks=934 (>1024: 0)

## 2. Eklenen 170 Yeni Örneğin Alt Tür ve Seviye Dağılımı

| Alt Tür (`abstention_subtype`) | Toplam | Train | Validation | Amaç |
| --- | ---: | ---: | ---: | --- |
| `passage_not_mentioned` | **60** | 55 | 5 | Verilen pasajda cevabı bulunmayan soru → metne dayalı dürüst ret (RAG hazırlığı) |
| `unmeasured_or_unknowable_astronomy` | **30** | 28 | 2 | Ölçülmemiş / henüz keşfedilmemiş astronomik sayı → 'bilmiyorum' kalibrasyonu |
| `unprovided_paper_or_catalog_detail` | **25** | 23 | 2 | Sağlanmamış makale / katalog / kalibrasyon parametresi → halüsinasyon önleme |
| `pure_out_of_domain` | **20** | 18 | 2 | Saf alan dışı (5 yemek tarifi, kod, hukuk, finans, tıp, spor vb.) |
| `live_or_private_data` | **18** | 16 | 2 | Canlı / gerçek zamanlı veya kişisel hesap/seri no sorgusu |
| `false_premise` | **17** | 15 | 2 | İlk cümlede açıkça düzeltilen yeni astronomi yanlış öncülleri |
| **Toplam Yeni** | **170** | **155** | **15** | Seviye: B=55, I=60, A=55 |

## 3. Instruction Dataset v2.1 Train Görev Dağılımı (3.166 Örnek)

| Görev Türü | v2.0 Train | v2.1 Train | v2.1 Pay (%) |
| --- | ---: | ---: | ---: |
| `cause_effect` | 310 | **310** | %9.79 |
| `classification` | 108 | **108** | %3.41 |
| `comparison` | 297 | **297** | %9.38 |
| `definition_explanation` | 486 | **486** | %15.35 |
| `leveled_explanation` | 439 | **439** | %13.87 |
| `mcq_generation` | 414 | **414** | %13.08 |
| `out_of_scope_refusal` | 157 | **312** | %9.85 |
| `question_answering` | 349 | **349** | %11.02 |
| `step_by_step_problem_solving` | 197 | **197** | %6.22 |
| `summarization` | 254 | **254** | %8.02 |
| **Toplam** | **3.011** | **3166** | **%100,00** |
