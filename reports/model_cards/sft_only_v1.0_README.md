---
language:
- en
license: other
license_name: cc-by-nc-sa-4.0-academic
base_model: Qwen/Qwen3-1.7B-Base
library_name: transformers
pipeline_tag: text-generation
tags:
- astronomy
- space-science
- astrophysics
- sft
- ablation
- sft-only
- instruction-tuned
- lora-merged
- qwen3
- astrotutor
---

# AstroTutor SFT-Only v1.0 (`S4` — CPT'siz Ablation Modeli)

> **Hugging Face Deposu:** `astrotutor-sdu/astrotutor-sft-only-v1.0` *(Private — akademik değerlendirme amaçlı)*  
> **Temel Model (`S0`):** `Qwen/Qwen3-1.7B-Base` *(CPT uygulanmadan doğrudan SFT)*  
> **CPT+SFT Eşdeğeri (`S3 v1.1`):** `astrotutor-sdu/astrotutor-domain-assistant-v1.1`  
> **GitHub Deposu:** [gedag/AstroTutor-AI](https://github.com/gedag/AstroTutor-AI)

---

## 1. Amaç (Kontrollü CPT Ablation Deneyi)

**AstroTutor SFT-Only v1.0 (`S4`)**, AstroTutor-AI bitirme projesinde elde edilen asistan kazanımlarının ne kadarının **Continued Pretraining (CPT)** aşamasından, ne kadarının **Supervised Fine-Tuning (SFT)** aşamasından geldiğini bilimsel olarak ayrıştırmak için üretilmiş **kontrollü ablation modelidir**.

Bu model, `astrotutor-sdu/astrotutor-domain-assistant-v1.1` (`S3 v1.1`) ile:
- **Birebir aynı** `Instruction Dataset v2.1` (`3.166` train / `190` val; aynı SHA-256 kilitleri),
- **Birebir aynı** LoRA (`r=16`, `alpha=32`, `all-linear`) + `trainable_token_indices=[151644, 151645, 151667, 151668]` (`17.440.768` parametre = `%1,0035`),
- **Birebir aynı** `2 epoch` (`396` adım), `lr=1e-4`, `eff_bs=16`, `seed=42`, `NoFusedSFTTrainer` kodu

kullanılarak eğitilmiş; **tek değişken** olarak `S2` (Domain Base v1.0, CPT'li) yerine doğrudan ham **`S0` (`Qwen/Qwen3-1.7B-Base`, CPT'siz)** kullanılmıştır (**merged, `3,20 GB` safetensors**, `eos_token_id=151645`).

---

## 2. Eğitim Özeti

- **Donanım ve süre:** Kaggle Tesla T4 (tek GPU), **40,99 dakika** (`notebooks/10b_sft_v2_1_S4_ablation.ipynb`).
- **Loss profili:** `train_loss: 1,9438 → 1,5289`; `eval_loss: 1,9690 (step=0, PPL 7,1638) → 1,6097 (50) → 1,5782 (100) → 1,5600 (150) → 1,5519 (200) → 1,5492 (250) → 1,5467 (300) → 1,5450 (350) → 1,5446 (adım 396, en iyi checkpoint; toplam düşüş -0,4244)`.
- **Merge doğrulaması:** `base_im_end_norm = 0,3748 → merged = 0,4007`, `tied_diff = 0,0`, 7 soruluk canlı duman testinde `7/7` `<|im_end|>` temiz durma.

---

## 3. Ablation Sonuçları (`S4` vs `S3 v1.1` — `eval_v2.0`, 500 Soru & 57-Ders MMLU)

| Ölçüt | `S4` (`CPT'siz + SFT v2.1`) | `S3 v1.1` (`CPT + SFT v2.1`) | Fark (`S3 v1.1 − S4`) | `p` (1.000 Bootstrap) |
| :--- | :---: | :---: | :---: | :---: |
| **MMLU Genel (57 ders, 5-shot)** ↑ | `%62,63` | `%62,56` | `-0,07` puan | — |
| **MMLU Astronomy (152 soru)** ↑ | `%72,37` *(ham `S0` ile aynı)* | **`%73,03`** | **`+0,66` puan** | — |
| **450 Cevap. Doğruluk (`1–5`)** ↑ | `2,471` | `2,442` | `-0,029` (`[-0,113, +0,053]`) | `0,5300` (`ns`) |
| **450 Cevap. Uydurma (`%`)** ↓ | `%71,11` | `%71,33` | `+0,22` puan (`[-3,78, +4,00]`) | `0,9840` (`ns`) |
| **450 Aşırı Ret (`asiri_ret`)** ↓ | **`%0,00`** (`0/450`) | **`%0,00`** (`0/450`) | `0,00` puan | — |
| **50 Ret (`dogru_ret`, `%`)** ↑ | **`%80,0`** | `%78,0` | `-2,00` puan (`[-12,0, +8,0]`) | `0,8220` (`ns`) |
| **`<\|im_end\|>` Temiz Durma (`500`)** ↑ | `%99,8` (`499/500`) | **`%100,0`** (`500/500`) | `+0,20` puan | `0,7340` (`ns`) |
| **MCQ Geçerli JSON (`50`)** ↑ | `49/50` (`%98`) | **`50/50`** (`%100`) | `+2,0` puan | — |

### Bilimsel Çıkarım
1. **Biçim, durma ve ret kazanımlarının ana kaynağı SFT'dir:** `S4`, CPT görmeden de `S1` (`Qwen3-1.7B`) tabanına kıyasla temiz durmada (`%99,8 vs %51,4`), MCQ JSON'da (`49/50 vs 8/50`) ve kapsam reddinde (`%80,0 vs %30,0`, `+50,0 pp`, `p < 0,001`) dev kazanımlar elde etmiştir.
2. **CPT etkisi PPL ve MMLU Astronomy'de görünür, açık uçlu sohbette henüz anlamlı değildir:** `13,55M` token'lık `r=32` LoRA CPT, alan perplexity'sini (`-0,5356`) ve MMLU Astronomy'yi (`%72,37 → %73,03` / `S3 v1.0 %74,34`) iyileştirirken, `500` soruluk açık uçlu sohbette `S4`'e karşı istatistiksel olarak anlamlı bir fark yaratmamıştır (`p = 0,5300`).

---

## 4. Kullanım ve Lisans

Kullanım şablonu `astrotutor-sdu/astrotutor-domain-assistant-v1.1` ile birebir aynıdır (`model_id = "astrotutor-sdu/astrotutor-sft-only-v1.0"`, `enable_thinking=False`, önerilen canlı `repetition_penalty=1.05`).

- **Lisans:** Temel model `Qwen/Qwen3-1.7B-Base` **Apache 2.0**; eğitim verisi `CC BY-NC-SA 4.0` / `CC BY-SA 3.0–4.0` türevidir. Yalnızca **akademik ve ticari olmayan** kullanım için **private** barındırılır.
- **Hazırlayan:** Eda Gögebakan (`2211012069`) — Süleyman Demirel Üniversitesi, Bilgisayar Mühendisliği.
