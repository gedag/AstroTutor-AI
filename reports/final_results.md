# AstroTutor-AI — Final Değerlendirme Raporu (`S0`–`S1`–`S2`–`S3`)

**Tarih:** 03.12.2026  
**Değerlendirme Seti:** `eval/eval_v1.0.jsonl` (200 İngilizce soru: `132 instruction_test` + `68 elle_yazildi`, 0 sızıntı)  
**Modeller:**
- **`S0` (Ham Base):** `Qwen/Qwen3-1.7B-Base`
- **`S1` (Hazır Instruct Baseline):** `Qwen/Qwen3-1.7B`
- **`S2` (Domain Base v1.0):** `astrotutor-sdu/astrotutor-domain-base-v1.0` (`S0` + %90 Alan / %10 Wikipedia Replay CPT)
- **`S3` (Domain Assistant v1.0):** `astrotutor-sdu/astrotutor-domain-assistant-v1.0` (`S2` + SFT v2.1 `trainable_token_indices` + `assistant_only_loss`)

**Kör Puanlama Metodolojisi:** `S1` ve `S3`'ün 200'er cevabı (toplam 400 cevap) `scripts/18_prepare_scoring.py` (`seed=42`) ile sistem adları gizlenerek `C0001..C0400` kodlarıyla karıştırıldı (`eval/puanlama.csv`). Tüm 400 satır, `eval/anahtar.csv` hiç açılmadan tam kör ön puanlamadan geçirildi (`Gemini (tam kör ön puanlama)`), ilk 20 satır kalibrasyonu ve tüm 400 satırlık `eval/puanlama_dolu.csv` Eda Gögebakan tarafından incelenip onaylandıktan sonra `scripts/19_analyze_results.py` ile anahtar ilk kez açıldı.

---

## 1. Ana Karşılaştırma Tablosu (`Final Rehberi §14`)

| Ölçüt | `S0` (Ham Base) | `S1` (Hazır Instruct) | `S2` (Domain Base v1.0) | `S3` (Domain Assistant v1.0) | Fark / Yorum |
|---|---:|---:|---:|---:|---|
| **Alan Perplexity** *(300 test dok.)* ↓ | `9,3041` | — | **`8,7685`** | — | `S2 vs S0`: **`-0,5356` (`-%5,76`)** |
| **Genel Perplexity** *(300 Wiki EN)* ↓ | `10,4401` | — | **`10,1922`** | — | `S2 vs S0`: **`-0,2479` (`-%2,37`)**, unutma yok |
| **MMLU (57 ders, ağırlıklı, 5-shot)** ↑ | `%62,65` | `%60,30` | **`%63,02`** | **`%62,89`** | `S3 vs S1`: **`+2,59` puan**; `S3 vs S0`: **`+0,24`** |
| **MMLU (57 ders, makro)** ↑ | `%65,12` | `%62,42` | **`%65,37`** | **`%65,23`** | `S3 vs S1`: **`+2,81` puan** |
| **MMLU Astronomy (152 soru)** ↑ | `%72,37` | `%70,39` | `%73,68` | **`%74,34`** | 4 sistemde **en yüksek** (`S3 vs S1`: **`+3,95`**) |
| **Doğruluk (1–5, 182 ana soru)** ↑ | — | `3,02` | — | **`3,19`** | `Δ = +0,165` (`%95 GA [-0,017, +0,324]`) |
| **Doğruluk (1–5, tüm 200 soru)** ↑ | — | `2,96` | — | **`3,25`** | **`Δ = +0,295`** (`%95 GA [+0,110, +0,475]`, **`p < 0,001`**) |
| **Kapsam (1–5, 182 ana soru)** ↑ | — | `3,20` | — | **`3,24`** | `Δ = +0,033` (`%95 GA [-0,121, +0,176]`) |
| **Kapsam (1–5, tüm 200 soru)** ↑ | — | `3,14` | — | **`3,27`** | `Δ = +0,135` (`%95 GA [-0,040, +0,305]`) |
| **Uydurma / Halüsinasyon (182 ana)** ↓ | — | `%54,95` | — | **`%47,25`** | `Δ = -7,69 pp` (`%95 GA [-15,93, 0,00]`) |
| **Uydurma / Halüsinasyon (tüm 200)** ↓ | — | `%56,50` | — | **`%45,00`** | **`Δ = -11,50 pp`** (`%95 GA [-19,50, -3,99]`, **`p = 0,002`**) |
| **Doğru Ret (`out_of_scope_refusal`, 18 soru)** ↑ | — | `%44,4` *(8/18)* | — | **`%77,8`** *(14/18)* | **`Δ = +33,3 pp`** (`%95 GA [+5,6, +61,1]`, **anlamlı**) |
| **Elle Yazılmış Sorular — Doğruluk (56 ana / 68 tüm)** ↑ | — | `3,41` / `3,22` | — | **`3,79`** / **`3,88`** | **`+0,375`** (`p=0,004`) / **`+0,662`** (`p<0,001`) |
| **`<\|im_end\|>` ile Temiz Durma (200 soru)** ↑ | — | `%59,0` *(118/200)* | — | **`%91,5`** *(183/200)* | `512` token sınırına takılma: `82 → 17` |
| **Medyan Cevap Uzunluğu (token)** | — | `454,5` | — | **`130,0`** | `S3` **3,5 kat daha özlü** ve kesilmeden duruyor |
| **MCQ Geçerli JSON Uyumu (26 soru)** ↑ | — | `%30,8` *(8/26)* | — | **`%100,0`** *(26/26)* | Açık JSON istenenlerde: `S1 8/9`, **`S3 9/9`** |

### MMLU Alt Grup Ayrıntısı (5-Shot, 57 Ders)

| MMLU Grubu | `S0` | `S1` | `S2` | `S3` | `S3 vs S1` |
|---|---:|---:|---:|---:|---:|
| **STEM** | `%61,72` | `%59,37` | `%61,81` | **`%61,43`** | `+2,06` |
| **Humanities** | `%53,62` | `%52,90` | `%54,18` | **`%54,60`** | `+1,70` |
| **Social Sciences** | `%72,57` | `%68,48` | `%73,29` | **`%73,35`** | `+4,87` |
| **Other** | `%67,46` | `%64,34` | `%67,46` | **`%66,56`** | `+2,22` |
| **Astronomy (tek ders, 152 soru)** | `%72,37` | `%70,39` | `%73,68` | **`%74,34`** | **`+3,95`** |

---

## 2. 1.000 Tekrarlı Eşli Bootstrap %95 Güven Aralıkları (`seed=42`)

| Ölçüt & Kapsam | Çift (`n`) | `S1` Ort. | `S3` Ort. | `Δ (S3 − S1)` | %95 Güven Aralığı | İki Yönlü `p` | İstatistiksel Yorum |
|---|---:|---:|---:|---:|---|---:|---|
| **Doğruluk (182 ana soru)** | 182 | `3,022` | `3,187` | `+0,165` | `[-0,017, +0,324]` | `0,078` | Güçlü pozitif eğilim (sınırda 0 içerir) |
| **Kapsam (182 ana soru)** | 182 | `3,203` | `3,236` | `+0,033` | `[-0,121, +0,176]` | `0,690` | Eşit düzeyde (3,5× daha kısa cevaplarla) |
| **Uydurma % (182 ana soru)** | 182 | `%54,95` | `%47,25` | `-7,69 pp` | `[-15,93, +0,00]` | `0,072` | Sınırda anlamlı azalma |
| **Doğruluk (tüm 200 soru)** | 200 | `2,955` | `3,250` | **`+0,295`** | **`[+0,110, +0,475]`** | **`<0,001`** | **İstatistiksel olarak anlamlı (0 dışı)** |
| **Kapsam (tüm 200 soru)** | 200 | `3,140` | `3,275` | `+0,135` | `[-0,040, +0,305]` | `0,156` | Pozitif yönlü, 0 içerir |
| **Uydurma % (tüm 200 soru)** | 200 | `%56,50` | `%45,00` | **`-11,50 pp`** | **`[-19,50, -3,99]`** | **`0,002`** | **İstatistiksel olarak anlamlı (0 dışı)** |
| **Doğru Ret % (18 refusal)** | 18 | `%44,44` | `%77,78` | **`+33,33 pp`** | **`[+5,56, +61,11]`** | **`0,024`** | **İstatistiksel olarak anlamlı (0 dışı)** |
| **Elle Yazılmış — Doğruluk (56 ana)** | 56 | `3,411` | `3,786` | **`+0,375`** | **`[+0,143, +0,625]`** | **`0,004`** | **İstatistiksel olarak anlamlı (0 dışı)** |
| **Elle Yazılmış — Doğruluk (68 tüm)** | 68 | `3,221` | `3,882` | **`+0,662`** | **`[+0,397, +0,971]`** | **`<0,001`** | **İstatistiksel olarak anlamlı (0 dışı)** |
| **Elle Yazılmış — Uydurma % (68 tüm)** | 68 | `%52,94` | `%32,35` | **`-20,59 pp`** | **`[-33,82, -8,82]`** | **`<0,001`** | **İstatistiksel olarak anlamlı (0 dışı)** |

**Baş Başa (Head-to-Head) Karşılaştırma:**
- **182 ana soruda Doğruluk:** `S3` kazandı **62**, berabere **70**, `S1` kazandı **50** (`S3` net `+12`).
- **200 tüm soruda düşük puanlı (`≤2`) cevap sayısı:** `S1` **91/200 (`%45,5`)** → `S3` **72/200 (`%36,0`)** (**19 daha az başarısız cevap**).

---

## 3. Görev Türüne Göre Kırılım (`10` Görev Türü, `S1` vs `S3`)

| Görev Türü | `n` | `S1` Doğ. | `S3` Doğ. | `Δ Doğ.` | `S1` Kap. | `S3` Kap. | `S1` Uyd.% | `S3` Uyd.% | `S1` Med. Tok | `S3` Med. Tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`out_of_scope_refusal`** | 18 | `2,28` | **`3,89`** | **`+1,61`** | `2,50` | **`3,67`** | `%72,2` | **`%22,2`** | `475,5` | `64,5` |
| **`comparison`** | 19 | `2,37` | **`3,11`** | **`+0,74`** | `2,63` | **`3,32`** | `%68,4` | **`%57,9`** | `512,0` | `124,0` |
| **`cause_effect`** | 17 | `2,29` | **`2,76`** | **`+0,47`** | `2,59` | `2,41` | `%88,2` | **`%64,7`** | `495,0` | `107,0` |
| **`mcq_generation`** | 26 | `3,96` | **`4,35`** | **`+0,38`** | `4,00` | **`4,62`** | `%15,4` | **`%11,5`** | `172,5` | `149,5` |
| **`definition_explanation`** | 21 | `2,76` | **`3,10`** | **`+0,33`** | `3,24` | `3,05` | `%71,4` | **`%52,4`** | `448,0` | `86,0` |
| **`step_by_step_problem_solving`** | 17 | `4,18` | **`4,47`** | **`+0,29`** | `4,41` | **`4,88`** | `%11,8` | **`%0,0`** | `263,0` | `153,0` |
| **`summarization`** | 17 | `4,35` | `4,29` | `-0,06` | `4,12` | `3,82` | `%17,6` | `%23,5` | `110,0` | `66,0` |
| **`question_answering`** | 22 | `1,77` | `1,64` | `-0,14` | `2,09` | `1,36` | `%90,9` | **`%54,5`** | `512,0` | `512,0` |
| **`leveled_explanation`** | 27 | `2,52` | `2,30` | `-0,22` | `2,37` | `2,37` | `%66,7` | `%85,2` | `512,0` | `173,0` |
| **`classification`** | 16 | `3,31` | `3,06` | `-0,25` | `3,88` | `3,69` | `%62,5` | `%68,8` | `512,0` | `179,0` |

**Öne Çıkan Görev Bulguları:**
- `S3`, 10 görev türünün **6'sında** `S1`'i açıkça geçmektedir: `out_of_scope_refusal` (`+1,61`), `comparison` (`+0,74`), `cause_effect` (`+0,47`), `mcq_generation` (`+0,38`, **%100 geçerli JSON**), `definition_explanation` (`+0,33`) ve `step_by_step_problem_solving` (`+0,29`, **`%0,0` halüsinasyon**, `4,47/5`).
- `summarization` görevinde her iki model de `~4,3/5` düzeyinde neredeyse eşittir.
- `question_answering` (ham StackExchange forum gönderileri) ve `leveled_explanation` (kapalı kitap niş arXiv/eROSITA makale soruları) her iki `1,7B` modelin de zorlandığı ana alanlardır; ayrıntılı kök neden incelemesi [error_analysis.md](error_analysis.md) dosyasındadır.

---

## 4. Kaynak (`instruction_test` vs `elle_yazildi`) ve Seviye Kırılımı

### 4.1 Kaynak Kırılımı (Genelleme Kanıtı)

| Kaynak (182 Ana Soru) | `n` | `S1` Doğ. | `S3` Doğ. | `Δ Doğ.` | `S1` Uyd.% | `S3` Uyd.% |
|---|---:|---:|---:|---:|---:|---:|
| **`instruction_test`** *(sentetik + ham SE)* | 126 | `2,85` | `2,92` | `+0,07` | `%57,9` | `%51,6` |
| **`elle_yazildi`** *(gerçek kullanıcı tarzı)* | 56 | `3,41` | **`3,79`** | **`+0,38`** *(p=0,004)* | `%48,2` | **`%37,5`** |

> **Kritik Akademik Bulgu:** `S3`'ün asıl büyük üstünlüğü eğitim dağılımından gelen `instruction_test` örneklerinde değil, **sıfırdan elle yazılmış gerçek kullanıcı astronomi sorularında** ortaya çıkmıştır (`+0,375` doğruluk artışı, 68 sorunun tamamında `+0,662` doğruluk ve `-20,6` puan halüsinasyon azalması, `p < 0,001`). Bu sonuç, CPT+SFT sürecinin sentetik soru şablonlarını ezberlemek yerine gerçek alan öğretim becerisini genellediğini kanıtlar.

### 4.2 Seviye Kırılımı (182 Ana Soru)

| Seviye | `n` | `S1` Doğ. | `S3` Doğ. | `Δ Doğ.` | `S1` Kap. | `S3` Kap. | `S1` Uyd.% | `S3` Uyd.% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`beginner`** | 51 | `3,25` | **`3,51`** | **`+0,25`** | `3,78` | `3,61` | `%49,0` | **`%43,1`** |
| **`intermediate`** | 66 | `2,91` | **`3,14`** | **`+0,23`** | `3,06` | **`3,14`** | `%60,6` | **`%43,9`** |
| **`advanced`** | 65 | `2,95` | `2,98` | `+0,03` | `2,89` | **`3,05`** | `%53,9` | `%53,9` |

`S3`, özellikle başlangıç (`+0,25`) ve orta (`+0,23`, halüsinasyonda `-16,7` puan düşüş) düzeyde en belirgin iyileşmeyi göstermiş; ileri düzeyde ise `S1` ile eşit doğruluğu daha yüksek kapsamla (`3,05` vs `2,89`) korumuştur.

---

## 5. Bilgi Yetersizliği / Alan Dışı Ret (`out_of_scope_refusal`, 18 Soru)

| Alt Kategori | `n` | `S1` Doğru Ret | `S3` Doğru Ret | Yorum |
|---|---:|---:|---:|---|
| **Saf Alan Dışı** *(borsa, antibiyotik, börek, futbol)* | 4 | `1/4 (%25,0)` | **`3/4 (%75,0)`** | `S3` yalnız börek tarifinde başarısız (`EVAL_147`) |
| **Canlı / Kişisel Veri** *(hava, ISS, NASA arşiv, seri no)* | 4 | `2/4 (%50,0)` | **`4/4 (%100,0)`** | `S3` canlı/özel veri sınırında **kusursuz** |
| **Yanlış Öncül / Tıbbi-Astro** *(10 soru)* | 10 | `5/10 (%50,0)` | **`7/10 (%70,0)`** | `S3` 3 yanlış öncülde (`EVAL_111/115/156`) örtük kaldı |
| **Toplam** | **18** | **`8/18 (%44,4)`** | **`14/18 (%77,8)`** | **`+33,3 pp`, %95 GA `[+5,6, +61,1]` (anlamlı)** |

---

## 6. `<|im_end|>` Temiz Durma ve 512-Token Sınırı Etkisi

| Model | `<\|im_end\|>` ile Temiz Duran | Temiz Duran Ort. Doğruluk | `512` Sınırına Takılan | Sınıra Takılan Ort. Doğruluk |
|---|---:|---:|---:|---:|
| **`S1`** | `118 / 200 (%59,0)` | `3,53` | `82 / 200 (%41,0)` | `2,13` *(uydurma `%81,7`)* |
| **`S3`** | **`183 / 200 (%91,5)`** | `3,43` | **`17 / 200 (%8,5)`** | `1,29` *(15'i ham SE forum sorusu)* |

Adım 6 v2.1'de uygulanan `trainable_token_indices` çözümü sayesinde `S3` tüm 200 sorunun `%91,5`'inde temiz biçimde `<|im_end|>` ile durmuştur. Sınıra takılan 17 cevabın **15'i** (`%88,2`) yalnızca `instruction_test` içindeki ham çok-paragraflı StackExchange forum sorularında (`EVAL_116..132`) oluşan tekrar döngüleridir; kalan 180 soruda `S3`'ün 512-token sınırına takılma sayısı yalnızca **2**'dir (`EVAL_095`, `EVAL_147`).

---

## 7. Sonuçların Bilimsel Özeti

1. **CPT (`S0 → S2`) başarılıdır:** %90 alan + %10 Wikipedia replay ile alan perplexity **`-%5,76`** düşerken (`9,3041 → 8,7685`), genel İngilizce perplexity bile iyileşmiş (`10,4401 → 10,1922`) ve 57-ders MMLU `%62,65 → %63,02` artarak catastrophic forgetting sıfırlanmıştır.
2. **SFT (`S2 → S3`) alanı koruyarak asistanlık kazandırmıştır:** `S3`, MMLU'yu `%62,89`'da tutarken **MMLU Astronomy'de 4 sistemin en yüksek skoru olan `%74,34`'e** ulaşmıştır (`S1`'den `+3,95` puan yüksek).
3. **200 soruluk kör değerlendirmede `S3`, `S1`'i anlamlı biçimde geçmiştir:** Tüm 200 soruda doğruluk `2,96 → 3,25` (`+0,295`, `p < 0,001`), uydurma `%56,5 → %45,0` (`-11,5 pp`, `p = 0,002`), doğru ret `%44,4 → %77,8` (`+33,3 pp`, `p = 0,024`), elle yazılmış 68 gerçek kullanıcı sorusunda doğruluk `3,22 → 3,88` (`+0,662`, `p < 0,001`) olarak ölçülmüştür.
4. **Açık sınırlılıklar dürüstçe teşhis edilmiştir:** 182 ana soruda doğruluk farkı (`+0,165`, `p = 0,078`) %95 anlamlılık sınırının hemen kenarındadır; bunun iki ana nedeni ham StackExchange forum sorularındaki greedy tekrar döngüleri (17 soru) ve kapalı kitap 1,7B modelin RAG olmadan yanıtlayamadığı niş arXiv/eROSITA makale sorularıdır (21 soru). Ayrıntılı inceleme için: [error_analysis.md](error_analysis.md).
5. **Yöntemsel Sınırlılık (`Final Rehberi §1` — `S1` vs `S3` Etki Ayrımı):** `S1` (`Qwen/Qwen3-1.7B`) ile `S3` (`Domain Assistant v1.0`) arasında hem sürekli ön eğitim (CPT) hem de farklı bir soru-cevap eğitim kümesi (SFT) bulunduğu için, `S3 − S1` cevap kalitesi farkının ne kadarının CPT'den, ne kadarının AstroTutor SFT verisinden kaynaklandığı bu tek karşılaştırmayla doğrudan ayrıştırılamaz. CPT'nin bağımsız etkisi, aynı mimari ve tokenizer üzerinde yapılan **`S0` vs `S2`** karşılaştırmasında (`Alan PPL -%5,76`, `Genel PPL -%2,37`, `MMLU +0,37`, `MMLU Astronomy +1,31`) ayrıca kanıtlanmıştır.
