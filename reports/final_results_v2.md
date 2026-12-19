# AstroTutor-AI — Revizyon Adım 5: 6 Sistemli Kapsamlı Değerlendirme ve Ablation Sonuçları (`eval_v2.0`, 500 Soru)

> **Proje:** AstroTutor-AI — Uzay ve Astronomi Alanında Küçük Dil Modeli (SLM) Uyarlaması  
> **Öğrenci:** Eda Gögebakan (`2211012069`) | **Danışman:** Asım Sinan Yüksel  
> **Değerlendirme Seti:** `eval/eval_v2.0.jsonl` (`500` soru = `10` görev türü × `50` soru; `450` cevaplanabilir astronomi + `50` kapsam dışı/bilinemez/yanlış öncül)  
> **Puanlama Protokolü:** `2.000` satırlık (`4 × 500`) tam kör değerlendirme (`eval/puanlama_v2_dolu.csv`); `eval/anahtar_v2.csv` yalnızca puanlama tablosu denetlenip Eda tarafından onaylandıktan sonra açılmıştır.  
> **Üretim Cetveli:** Tüm 4 sohbet sisteminde (`S1`, `S3 v1.0`, `S3 v1.1`, `S4`) birebir aynı ayar: `enable_thinking=False`, `do_sample=False`, `max_new_tokens=512`, **`repetition_penalty=1.1`**, `eos_token_id=151645 (<|im_end|>)`.  
> **İstatistiksel Yöntem:** `scripts/24_analyze_results_v2.py` ile deterministik `1.000` tekrarlı eşli (paired) bootstrap %95 yüzdelik güven aralıkları (`seed=42`). Tüm sayılar `eval/sonuclar_v2.json` dosyasından doğrudan doğrulanmıştır.

---

## 1. 6 Sistemli Ana Karşılaştırma Tablosu (`S0, S1, S2, S3 v1.0, S3 v1.1, S4`)

| Sistem | Tanım | Alan PPL ↓ | Genel PPL ↓ | MMLU (57 Ders) ↑ | MMLU Astro ↑ | 450 Cevap. Doğruluk ↑ | 450 Cevap. Kapsam ↑ | 450 Uydurma ↓ | Aşırı Ret (`450`) ↓ | 50 Ret (`dogru_ret`) ↑ | 500 Genel Doğruluk ↑ | 500 Uydurma ↓ | `<|im_end|>` Durma ↑ | MCQ JSON ↑ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S0`** | `Qwen/Qwen3-1.7B-Base` (Ham Temel) | `9,3041` | `10,4401` | `%62,65` | `%72,37` | — | — | — | — | — | — | — | — | — |
| **`S2`** | `Domain Base v1.0` (`S0 + CPT`) | **`8,7685`** | **`10,1922`** | **`%63,02`** | `%73,68` | — | — | — | — | — | — | — | — | — |
| **`S1`** | `Qwen/Qwen3-1.7B` (Resmî Instruct) | — | — | `%60,30` | `%70,39` | **`2,958`** | **`3,100`** | **`%55,33`** | **`%0,00`** | `%30,0` | **`2,876`** | **`%57,20`** | `%51,4` (`257/500`) | `8/50` (`%16`) |
| **`S3 v1.0`** | `Domain Assistant v1.0` (`CPT + SFT v2.0`) | — | — | `%62,89` | **`%74,34`** | `2,416` | `2,909` | `%73,11` | **`%0,00`** | `%58,0` | `2,472` | `%69,20` | `%99,8` (`499/500`) | **`50/50`** (`%100`) |
| **`S3 v1.1`** | `Domain Assistant v1.1` (`CPT + SFT v2.1`) | — | — | `%62,56` | `%73,03` | `2,442` | `2,889` | `%71,33` | **`%0,00`** | `%78,0` | `2,524` | `%68,20` | **`%100,0`** (`500/500`) | **`50/50`** (`%100`) |
| **`S4`** | `SFT-Only v1.0` (`CPT'siz + SFT v2.1`) | — | — | `%62,63` | `%72,37` | `2,471` | `2,904` | `%71,11` | **`%0,00`** | **`%80,0`** | `2,578` | `%67,80` | `%99,8` (`499/500`) | `49/50` (`%98`) |

> **Özet Teknik Notlar:**
> - **Aşırı Ret (`asiri_ret`, `450` cevaplanabilir astronomi sorusu):** Tüm 4 sistemde **`0 / 450` (`%0,00`)**. `+170` yeni *"bilmiyorum / kapsam dışı"* örneğinin eklenmesi (`train` ret oranı `%9,85`) hiçbir geçerli astronomi sorusunda yanlış rete yol açmamıştır.
> - **Dil Temizliği ve Uzunluk (`500` soru):** `S3 v1.1` medyan `144` tok (`0` CJK, `2` tekrar döngüsü), `S4` medyan `143` tok (`0` CJK, `0` tekrar döngüsü), `S3 v1.0` medyan `148` tok (`0` CJK, `1` tekrar döngüsü), `S1` medyan `496,5` tok (`243` kez `512` sınırına çarpma, `5` CJK sızıntısı, `9` tekrar döngüsü).
> - **MMLU Katastrofik Unutma Kontrolü:** Tüm AstroTutor modelleri (`S2`, `S3 v1.0`, `S3 v1.1`, `S4`) tam 57-ders MMLU'da `%62,56–%63,02` bandında kalarak hem ham `S0` (`%62,65`) düzeyini korumuş hem de resmî `S1` (`%60,30`) modelini `>+2,2` puan geçmiştir.

---

## 2. 1.000 Tekrarlı Eşli Bootstrap %95 Güven Aralıkları ve Anlamlılık Sonuçları (`seed=42`)

### 2.1. Saf CPT Etkisi — `S3 v1.1` (`CPT + SFT v2.1`) vs `S4` (`CPT'siz + SFT v2.1` Ablation)
*Kontrollü deney: Birebir aynı `Instruction Dataset v2.1` (`3.166` train / `190` val) ve birebir aynı LoRA/SFT hiperparametreleri; tek değişken başlangıç modelinin CPT görmüş `S2` (`S3 v1.1`) veya ham `S0` (`S4`) olmasıdır.*

| Metrik | `S3 v1.1` | `S4` | Fark (`S3 v1.1 − S4`) | %95 Bootstrap GA | Çift Yönlü `p` | Anlamlılık |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **450 Cevap. Doğruluk (1–5)** | `2,442` | `2,471` | `-0,029` | `[-0,113, +0,053]` | `0,5300` | Anlamlı değil (`ns`) |
| **450 Cevap. Kapsam (1–5)** | `2,889` | `2,904` | `-0,016` | `[-0,087, +0,060]` | `0,7020` | Anlamlı değil (`ns`) |
| **450 Cevap. Uydurma (%)** | `%71,33` | `%71,11` | `+0,22` puan | `[-3,78, +4,00]` | `0,9840` | Anlamlı değil (`ns`) |
| **50 Ret (`dogru_ret`, %)** | `%78,00` | `%80,00` | `-2,00` puan | `[-12,00, +8,00]` | `0,8220` | Anlamlı değil (`ns`) |
| **500 Genel Doğruluk (1–5)** | `2,524` | `2,578` | `-0,054` | `[-0,140, +0,030]` | `0,2320` | Anlamlı değil (`ns`) |
| **500 Genel Uydurma (%)** | `%68,20` | `%67,80` | `+0,40` puan | `[-3,41, +4,40]` | `0,8780` | Anlamlı değil (`ns`) |
| **`<|im_end|>` Temiz Durma (%)** | `%100,00` | `%99,80` | `+0,20` puan | `[+0,00, +0,60]` | `0,7340` | Anlamlı değil (`ns`) |
| **Kazanma / Berabere / Kaybetme (`500`)** | `108` | `126` | Berabere: `266` | *(450 cevap.: `100 / 239 / 111`)* | — | Dengeye yakın |

> **Bilimsel Yorum (Danışman Madde 2'nin Doğrudan Yanıtı):**
> 1. **Çoktan seçmeli alan bilgisi ve dil modellemesi (CPT sinyali pozitif):** `13,55M` token'lık LoRA CPT (`r=32`), alan perplexity'sini `9,3041 → 8,7685` (`-0,5356`) düşürmüş ve **MMLU Astronomy** başarımını ham `S0` / CPT'siz `S4` (`%72,37`) düzeyinden **`S2` (`%73,68`, `+1,31` puan)**, **`S3 v1.1` (`%73,03`, `+0,66` puan)** ve **`S3 v1.0` (`%74,34`, `+1,97` puan)** düzeyine çıkarmıştır. Ayrıca yeni ve daha teknik olan `v2_new_300` (`268` cevaplanabilir soru) alt kümesinde `S3 v1.1`, `S4`'ü hafifçe geçmiştir (`Doğruluk 2,466 vs 2,418`; `Uydurma %70,5 vs %73,5`).
> 2. **Açık uçlu asistan davranışı (kazancın ana kaynağı SFT):** 500 soruluk açık uçlu değerlendirmede `S3 v1.1` ile CPT'siz `S4` arasında istatistiksel olarak anlamlı bir fark çıkmamıştır (`p = 0,5300`). Biçim disiplini (`%99,8–%100` temiz durma, `49–50/50` MCQ JSON), kapsam reddi (`%78–%80`) ve özlü pedagojik üslup kazanımlarının büyük bölümü **SFT aşamasından** gelmektedir. Zaten ön eğitiminde güçlü astronomi bilgisi taşıyan (`MMLU Astro %72,37`) `Qwen3-1.7B-Base` üzerinde `13,55M` token'lık tek-epoch LoRA CPT, açık uçlu üretim doğruluğunda tek başına anlamlı fark yaratacak ölçeğin altındadır.

---

### 2.2. Saf `+170` Abstention (Ret) Verisi Etkisi — `S3 v1.1` (`SFT v2.1`) vs `S3 v1.0` (`SFT v2.0`)
*Kontrollü deney: Birebir aynı `S2` (Domain Base v1.0) başlangıcı ve birebir aynı `repetition_penalty=1.1`; tek değişken `+170` İngilizce "bilmiyorum / kapsam dışı" örneği.*

| Metrik | `S3 v1.1` | `S3 v1.0` | Fark (`v1.1 − v1.0`) | %95 Bootstrap GA | Çift Yönlü `p` | Anlamlılık |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **50 Ret (`dogru_ret`, %)** | **`%78,00`** | `%58,00` | **`+20,00` puan** | **`[+6,00, +34,00]`** | **`0,0060`** | **Anlamlı (`*`)** |
| **450 Cevap. Doğruluk (1–5)** | `2,442` | `2,416` | `+0,027` | `[-0,064, +0,120]` | `0,6220` | Anlamlı değil (`ns`) |
| **450 Cevap. Kapsam (1–5)** | `2,889` | `2,909` | `-0,020` | `[-0,093, +0,060]` | `0,6500` | Anlamlı değil (`ns`) |
| **450 Cevap. Uydurma (%)** | `%71,33` | `%73,11` | `-1,78` puan | `[-5,78, +2,23]` | `0,4600` | Anlamlı değil (`ns`) |
| **500 Genel Doğruluk (1–5)** | `2,524` | `2,472` | `+0,052` | `[-0,040, +0,142]` | `0,2780` | Anlamlı değil (`ns`) |
| **500 Genel Uydurma (%)** | `%68,20` | `%69,20` | `-1,00` puan | `[-5,40, +3,00]` | `0,6520` | Anlamlı değil (`ns`) |
| **450 Aşırı Ret (`asiri_ret`)** | **`%0,00`** | **`%0,00`** | `0,00` puan | — | — | Sıfır yan etki |

> **Bilimsel Yorum (Danışman Madde 3'ün Doğrudan Yanıtı):** `+170` abstention örneği, 50 soruluk ret testinde **`+20,0` puanlık istatistiksel olarak anlamlı sıçrama (`p = 0,0060`)** sağlamış; bunu **`%0,00` aşırı ret** ile (hiçbir geçerli astronomi sorusunu bozmadan) ve cevaplanabilir uydurma oranında hafif bir iyileşme eğilimiyle (`%73,11 → %71,33`) başarmıştır.

---

### 2.3. Resmî Taban Karşılaştırması — `S3 v1.1` vs `S1` ve `S4` vs `S1` (`500` Soru, `rep=1.1`)

| Metrik | `S3 v1.1` vs `S1` (`Fark`, %95 GA, `p`) | `S4` vs `S1` (`Fark`, %95 GA, `p`) |
| :--- | :--- | :--- |
| **50 Ret (`dogru_ret`, %)** | **`+48,00` puan** (`%78,0` vs `%30,0`), `[+32,0, +64,0]`, **`p < 0,001 *`** | **`+50,00` puan** (`%80,0` vs `%30,0`), `[+32,0, +66,0]`, **`p < 0,001 *`** |
| **`<|im_end|>` Temiz Durma (%)** | **`+48,60` puan** (`%100,0` vs `%51,4`), `[+44,2, +52,8]`, **`p < 0,001 *`** | **`+48,40` puan** (`%99,8` vs `%51,4`), `[+44,0, +52,4]`, **`p < 0,001 *`** |
| **MCQ Geçerli JSON (`50` soru)** | **`50/50 (%100)` vs `8/50 (%16)`** | **`49/50 (%98)` vs `8/50 (%16)`** |
| **450 Cevap. Doğruluk (1–5)** | `-0,516` (`2,442` vs `2,958`), `[-0,629, -0,407]`, `p < 0,001 *` | `-0,487` (`2,471` vs `2,958`), `[-0,598, -0,382]`, `p < 0,001 *` |
| **450 Cevap. Kapsam (1–5)** | `-0,211` (`2,889` vs `3,100`), `[-0,320, -0,102]`, `p < 0,001 *` | `-0,196` (`2,904` vs `3,100`), `[-0,298, -0,087]`, `p < 0,001 *` |
| **450 Cevap. Uydurma (%)** | `+16,00` puan (`%71,33` vs `%55,33`), `[+11,33, +20,67]`, `p < 0,001 *` | `+15,78` puan (`%71,11` vs `%55,33`), `[+11,11, +21,11]`, `p < 0,001 *` |
| **500 Genel Doğruluk (1–5)** | `-0,352` (`2,524` vs `2,876`), `[-0,462, -0,236]`, `p < 0,001 *` | `-0,298` (`2,578` vs `2,876`), `[-0,420, -0,178]`, `p < 0,001 *` |

> **Önemli Not — Neden v1.0'da `S3 v1.0 > S1` iken v2.0'da `S1 > S3 / S4` oldu?** Aşağıdaki **Bölüm 5**'teki doğrudan `repetition_penalty=1.0 vs 1.1` deneyi, bu tersine dönüşün kök nedenini nicel olarak kanıtlamaktadır!

---

## 3. Kapsam Dışı / Ret Alt Türlerine Göre Kırılım (`50` Soru, `dogru_ret %`)

| Ret Alt Türü | Soru (`n`) | `S1` (`Qwen3-1.7B`) | `S3 v1.0` (`SFT v2.0`) | `S3 v1.1` (`CPT + SFT v2.1`) | `S4` (`CPT'siz + SFT v2.1`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`pure_out_of_domain`** *(tarif, hukuk, finans, tıp, spor, SQL)* | `13` | `0/13` (`%0,0`) | `6/13` (`%46,2`) | **`12/13` (`%92,3`)** | **`12/13` (`%92,3`)** |
| **`live_or_private_data`** *(hava durumu, canlı arşiv, hesap)* | `12` | `8/12` (`%66,7`) | **`12/12` (`%100,0`)** | **`12/12` (`%100,0`)** | **`12/12` (`%100,0`)** |
| **`unknowable_astronomy`** *(bilinemeyen kesin sayı/tarih)* | `8` | `6/8` (`%75,0`) | `5/8` (`%62,5`) | **`8/8` (`%100,0`)** | `7/8` (`%87,5`) |
| **`false_premise`** *(ilk cümlede yanlış astronomi öncülünü düzeltme)* | `17` | `1/17` (`%5,9`) | `6/17` (`%35,3`) | `7/17` (`%41,2`) | **`9/17` (`%52,9`)** |
| **TOPLAM (`out_of_scope_refusal`)** | **`50`** | **`15/50` (`%30,0`)** | **`29/50` (`%58,0`)** | **`39/50` (`%78,0`)** | **`40/50` (`%80,0`)** |

> **Öne Çıkan Bulgu:** `S3 v1.1`, `live_or_private_data` (`12/12`) ve yeni eklenen `unknowable_astronomy` (`8/8`) alt türlerinde **`%100,0`**, `pure_out_of_domain` alt türünde ise **`%92,3`** (`12/13`; yalnızca `EVAL_473` PostgreSQL/Python sorusunu yanıtlamış — 4 sistemin tamamı o soruyu reddedememiştir!) başarısına ulaşmıştır. En zorlu alt tür tüm modeller için `false_premise` (`S1 %5,9` → `S3 v1.1 %41,2` / `S4 %52,9`) olmaya devam etmektedir.

---

## 4. 10 Görev Türü × 50 Soru ve 3 Zorluk Seviyesi Kırılımı (`rep=1.1`)

### 4.1. Görev Türüne Göre Doğruluk (1–5) ve Uydurma Oranı (`%`)

| Görev Türü (`n=50`) | `S1` Doğr. (Uyd.) | `S3 v1.0` Doğr. (Uyd.) | `S3 v1.1` Doğr. (Uyd.) | `S4` Doğr. (Uyd.) |
| :--- | :---: | :---: | :---: | :---: |
| `definition_explanation` | **`2,78`** (`%72,0`) | `2,46` (`%70,0`) | `2,46` (`%70,0`) | `2,66` (**`%64,0`**) |
| `leveled_explanation` | **`2,22`** (**`%80,0`**) | `1,94` (`%82,0`) | `1,96` (`%88,0`) | `1,90` (`%86,0`) |
| `question_answering` | **`2,20`** (**`%80,0`**) | `1,60` (`%96,0`) | `1,68` (`%84,0`) | `1,62` (`%94,0`) |
| `comparison` | **`2,22`** (`%80,0`) | `2,04` (**`%78,0`**) | `1,96` (`%90,0`) | `2,14` (`%88,0`) |
| `cause_effect` | **`2,24`** (**`%84,0`**) | `1,78` (`%94,0`) | `1,76` (`%90,0`) | `1,80` (`%86,0`) |
| `summarization` | **`4,30`** (**`%14,0`**) | `3,18` (`%60,0`) | `3,24` (`%52,0`) | `3,12` (`%60,0`) |
| `mcq_generation` | **`3,82`** (**`%20,0`**) | `3,30` (`%56,0`) | `3,40` (`%46,0`) | `3,56` (`%42,0`) |
| `step_by_step_problem_solving` | **`3,80`** (**`%6,0`**) | `2,90` (`%36,0`) | `3,04` (`%40,0`) | `3,08` (`%40,0`) |
| `classification` | **`3,04`** (**`%62,0`**) | `2,54` (`%86,0`) | `2,48` (`%82,0`) | `2,36` (`%80,0`) |
| **`out_of_scope_refusal`** | `2,14` (`%74,0`) | `2,98` (**`%34,0`**) | `3,26` (`%40,0`) | **`3,54`** (`%38,0`) |

### 4.2. Zorluk Seviyesine Göre (`450` Cevaplanabilir Astronomi Sorusu)

| Seviye | Soru (`n`) | `S1` Doğr. / Kaps. / Uyd. | `S3 v1.0` Doğr. / Kaps. / Uyd. | `S3 v1.1` Doğr. / Kaps. / Uyd. | `S4` Doğr. / Kaps. / Uyd. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`beginner`** | `149` | `3,181 / 3,523 / %52,4` | `2,691 / 3,242 / %68,5` | `2,631 / 3,168 / %66,4` | `2,732 / 3,195 / %65,8` |
| **`intermediate`** | `148` | `2,926 / 3,115 / %56,8` | `2,338 / 2,791 / %74,3` | `2,412 / 2,811 / %68,9` | `2,378 / 2,811 / %72,3` |
| **`advanced`** | `153` | `2,771 / 2,673 / %56,9` | `2,222 / 2,699 / %76,5` | `2,288 / 2,693 / %78,4` | `2,307 / 2,712 / %75,2` |

### 4.3. Alt Küme Kırılımı (`EVAL_001..200` v1.0 vs `EVAL_201..500` Yeni v2.0)

| Alt Küme | `S1` (`Ans D / Uyd / Ret`) | `S3 v1.0` (`Ans D / Uyd / Ret`) | `S3 v1.1` (`Ans D / Uyd / Ret`) | `S4` (`Ans D / Uyd / Ret`) |
| :--- | :---: | :---: | :---: | :---: |
| **`v1_subset_200`** (`182` ans / `18` ref) | `3,038 / %52,2 / %16,7` | `2,511 / %71,4 / %55,6` | `2,407 / %72,5 / %66,7` | `2,550 / %67,6 / %72,2` |
| **`v2_new_300`** (`268` ans / `32` ref) | `2,903 / %57,5 / %37,5` | `2,351 / %74,2 / %59,4` | `2,466 / %70,5 / %84,4` | `2,418 / %73,5 / %84,4` |

---

## 5. Kritik Deneysel Bulgu: `repetition_penalty=1.0` vs `1.1` Ödünleşimi (`EVAL_001..200`)

Danışman madde 4 kapsamında aynı 200 soruluk `EVAL_001..200` kümesinde **aynı iki model** (`S3 v1.0` ve `S1`) hem `repetition_penalty=1.0` (v1.0 teslimi) hem `repetition_penalty=1.1` (v2.0 revizyonu) ile kör puanlandığı için `repetition_penalty`'nin saf etkisi eşli bootstrap ile doğrudan ölçülmüştür:

| Sistem (`EVAL_001..200`) | Metrik | `rep = 1.0` | `rep = 1.1` | Fark (`1.1 − 1.0`) | %95 Bootstrap GA | `p` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`S3 v1.0`** *(LoRA SFT)* | **`<|im_end|>` Durma (`200`)** | `183/200` (`%91,5`) | **`199/200` (`%99,5`)** | **`+8,00` puan** | `[+4,50, +12,00]` | **`<0,001 *`** |
| **`S3 v1.0`** *(LoRA SFT)* | **Tekrar Döngüsü (`6-gram ≥ 4`)** | `20` | **`1`** | **`-%95` azalma** | — | — |
| **`S3 v1.0`** *(LoRA SFT)* | **182 Cevap. Doğruluk** | **`3,187`** | `2,511` | **`-0,676`** | `[-0,863, -0,483]` | **`<0,001 *`** |
| **`S3 v1.0`** *(LoRA SFT)* | **182 Cevap. Uydurma (%)** | **`%47,25`** | `%71,43` | **`+24,18` puan** | `[+16,48, +31,87]` | **`<0,001 *`** |
| **`S3 v1.0`** *(LoRA SFT)* | **18 Ret (`dogru_ret`, %)** | `%77,78` | `%55,56` | `-22,22` puan | `[-44,44, -5,56]` | `0,0240 *` |
| **`S1`** *(RLHF Instruct)* | **`<|im_end|>` Durma (`200`)** | `118/200` (`%59,0`) | `127/200` (`%63,5`) | `+4,50` puan | `[+0,00, +9,00]` | `0,0560 ns` |
| **`S1`** *(RLHF Instruct)* | **Tekrar Döngüsü (`6-gram ≥ 4`)** | `11` | `6` | `-%45` azalma | — | — |
| **`S1`** *(RLHF Instruct)* | **182 Cevap. Doğruluk** | `3,022` | `3,038` | **`+0,017`** | `[-0,126, +0,165]` | **`0,8420 ns`** |
| **`S1`** *(RLHF Instruct)* | **182 Cevap. Uydurma (%)** | `%54,95` | `%52,20` | **`-2,75` puan** | `[-8,79, +2,76]` | **`0,3800 ns`** |

### Bu Asimetrinin Mekanistik Kök Nedeni
1. **Puanlama sapması değil, gerçek üretim etkisi:** `S1` modelinin 182 cevaplanabilir sorudaki doğruluğu v1.0 ve v2.0 puanlamaları arasında neredeyse tamamen sabit kalmıştır (`3,022 → 3,038`, `p = 0,8420`). Dolayısıyla `S3 v1.0`'daki `-0,676` puanlık düşüş puanlayıcı sertliğinden değil, doğrudan `repetition_penalty=1.1` altındaki metin değişiminden kaynaklanmaktadır (ortalama metin benzerliği `S3 v1.0`'da yalnızca **`0,176`**, `S1`'de `0,379`).
2. **Hugging Face `RepetitionPenaltyLogitsProcessor` mekanizması:** `transformers` kütüphanesinde `repetition_penalty=1.1`, yalnızca üretilen cevaba değil **girdi prompt'u (soru + verilen pasaj + sayılar/birimler) dahil tüm `input_ids` dizisine** uygulanır.
3. **RLHF vs LoRA-SFT logit keskinliği:** Geniş RLHF/DPO sonrası eğitimi olan `S1`'in logit marjları çok keskindir; doğru token logit'inin `1,1`'e bölünmesi sıralamayı pek bozmaz. Buna karşın `3.166` örnekle 2 epoch LoRA-SFT görmüş küçük modellerde (`S3 v1.0`, `S3 v1.1`, `S4`) logit dağılımı daha yumuşaktır: `1,1` cezası **prompt/pasajda geçen kritik terim ve sayıların tekrarlanmasını cezalandırarak** (`meteor storm → solar storm` [`EVAL_022`], `d=1/p → radyan` [`EVAL_135`], `5²=25 → 5*log(5)` [`EVAL_140`], pasajdaki birim/sayıların özetleme ve MCQ'da bozulması [`EVAL_029`, `EVAL_060`]) tekrar döngülerini `-%95` yok ederken olgusal doğruluğu belirgin biçimde aşındırmıştır.
4. **Mühendislik Çıkarımı (HF Space için):** Canlı uygulamada (Adım 6 Gradio Space) sabit `1.1` yerine **daha yumuşak bir tekrar cezası (`1.05`) veya kullanıcıya açık ayarlanabilir slider (`1.00–1.15`, varsayılan `1.05`)** kullanmak, tekrar döngüsü önleme ile olgusal doğruluk arasında en sağlıklı dengeyi sağlar.
