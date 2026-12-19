---
language:
- en
license: other
license_name: cc-by-nc-sa-4.0-academic
base_model: astrotutor-sdu/astrotutor-domain-base-v1.0
library_name: transformers
pipeline_tag: text-generation
tags:
- astronomy
- space-science
- astrophysics
- sft
- instruction-tuned
- abstention
- educational-assistant
- lora-merged
- qwen3
- astrotutor
---

# AstroTutor Domain Assistant v1.1 (`S3 v1.1`)

> **Hugging Face Deposu:** `astrotutor-sdu/astrotutor-domain-assistant-v1.1` *(Private — akademik değerlendirme amaçlı)*  
> **Temel Alan Modeli (`S2`):** `astrotutor-sdu/astrotutor-domain-base-v1.0`  
> **CPT'siz Ablation Eşdeğeri (`S4`):** `astrotutor-sdu/astrotutor-sft-only-v1.0`  
> **GitHub Deposu:** [gedag/AstroTutor-AI](https://github.com/gedag/AstroTutor-AI)

---

## 1. Özet

**AstroTutor Domain Assistant v1.1 (`S3 v1.1`)**, `Domain Base v1.0` (`S2`, `Qwen/Qwen3-1.7B-Base` + 13,55M token CPT) modelinin **3.166 İngilizce talimat örneği** (**Instruction Dataset v2.1** = v2.0 `3.011` + `155` yeni *"bilmiyorum / kaynakta yok / alan dışı / yanlış öncül"* abstention örneği; `%9,85` ret dengesi) ile **Supervised Fine-Tuning (SFT)** yapılarak eğitilmiş, LoRA (`r=16`) + 4 sohbet kontrol token'ı (`trainable_token_indices`) ağırlıkları ana modele kalıcı olarak birleştirilmiş (**merged, `3,20 GB` safetensors**, `eos_token_id=151645` [`<|im_end|>`]) güncel alana özel eğitim asistanıdır.

Önceki sürüm `S3 v1.0`'a kıyasla `S3 v1.1`:
- **50 soruluk kapsam dışı / bilinemez / yanlış öncül testinde** doğru ret oranını **`%58,0 → %78,0` (`+20,0` puan, `%95 GA [+6,0, +34,0]`, `p = 0,0060`)** yükseltir (`live_or_private_data %100`, `unknowable_astronomy %100`, `pure_out_of_domain %92,3`).
- **450 cevaplanabilir astronomi sorusunda** **`%0,00` (`0 / 450`) aşırı ret** ile hiçbir geçerli astronomi sorusunu reddetmez.
- **500 soruluk `eval_v2.0` testinde** **`500 / 500 (%100,0)`** temiz `<|im_end|>` durma (`0` kesilme), **`50 / 50 (%100,0)`** geçerli MCQ JSON şeması ve **`0`** CJK sızıntısı sağlar.

---

## 2. Eğitim ve Hiperparametreler

- **Başlangıç modeli (`S2`):** `astrotutor-sdu/astrotutor-domain-base-v1.0` (`Qwen/Qwen3-1.7B-Base` + 13,55M token CPT).
- **Veri seti (Instruction Dataset v2.1):** `train = 3.166` (`SHA-256: 198bd8b9...`), `validation = 190` (`SHA-256: 7d106b18...`), kilitli 500 soruluk `eval/eval_v2.0.jsonl` ile **`0`** 8-gram örtüşmesi.
- **LoRA + Sohbet Kontrol Token'ları:** `r=16`, `lora_alpha=32`, `lora_dropout=0.05`, `target_modules="all-linear"`, `trainable_token_indices=[151644, 151645, 151667, 151668]` (`17.440.768` eğitilebilir parametre = `%1,0035`), `NoFusedSFTTrainer`, `assistant_only_loss=True`, `eos_token="<|im_end|>"`, `packing=False`, `max_length=1024`.
- **Optimizasyon:** `2 epoch` (`396` adım), `batch=2`, `grad_accum=8` (`eff_bs=16`), `lr=1e-4`, `cosine`, `warmup_steps=0.03`, `fp16=True`, `seed=42`.
- **Donanım ve süre:** Kaggle Tesla T4 (tek GPU), **44,75 dakika**.
- **Loss profili:** `train_loss: 1,9372 → 1,5272`; `eval_loss: 1,9597 (step=0, PPL 7,0972) → 1,6093 (50) → 1,5786 (100) → 1,5593 (150) → 1,5514 (200) → 1,5496 (250) → 1,5466 (300) → 1,5453 (350) → 1,5449 (adım 396, en iyi checkpoint; toplam düşüş -0,4148)`.
- **Merge doğrulaması:** `base_im_end_norm = 0,3748 → merged = 0,4001`, `tied_diff = 0,0`, PEFT'siz bağımsız test `2/2 [OK]`.

---

## 3. Kullanım Biçimi

Model **İngilizce**, `enable_thinking=False` ve aşağıdaki sabit sistem mesajıyla kullanılmalıdır.

> **Önemli Çıkarım Notu (`repetition_penalty`):** `EVAL_001..200` üzerindeki kontrollü deneyimiz (`1.0 vs 1.1`), `repetition_penalty=1.1`'in tekrar döngülerini `-%95` yok etmesine karşın Hugging Face `RepetitionPenaltyLogitsProcessor`'ın prompt/pasaj token'larını da cezalandırması nedeniyle olgusal doğrulukta ödünleşim yarattığını göstermiştir. Bu nedenle canlı/etkileşimli kullanımda daha dengeli **`repetition_penalty=1.05`** (veya `1.00–1.10` aralığı) önerilir.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "astrotutor-sdu/astrotutor-domain-assistant-v1.1"
SYSTEM_MESSAGE = (
    "You are AstroTutor, an assistant that helps students learn space and astronomy in English."
)

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    dtype=torch.float16,
    device_map="auto",
)

messages = [
    {"role": "system", "content": SYSTEM_MESSAGE},
    {"role": "user", "content": "Explain what a parsec is in simple terms for a beginner."},
]
prompt = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    enable_thinking=False,
)
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
im_end_id = tokenizer.convert_tokens_to_ids("<|im_end|>")

with torch.no_grad():
    out = model.generate(
        **inputs,
        max_new_tokens=512,
        do_sample=False,
        repetition_penalty=1.05,
        eos_token_id=im_end_id,
        pad_token_id=tokenizer.pad_token_id,
    )

answer = tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
print(answer)
```

---

## 4. Değerlendirme Özeti (`eval_v2.0`, 500 Soru, `rep=1.1` & Tam 57-Ders MMLU)

`2.000` cevap (`4 × 500`) tam kör olarak puanlanmış ve `1.000` tekrarlı eşli bootstrap (`seed=42`) ile analiz edilmiştir:

| Ölçüt | `S1` (`Qwen3-1.7B`) | `S3 v1.0` (`CPT+SFT v2.0`) | **`S3 v1.1` (`CPT+SFT v2.1`)** | `S4` (`CPT'siz+SFT v2.1`) |
| :--- | :---: | :---: | :---: | :---: |
| **MMLU (57 ders, 5-shot)** ↑ | `%60,30` | `%62,89` | **`%62,56`** | `%62,63` |
| **MMLU Astronomy (152 soru)** ↑ | `%70,39` | **`%74,34`** | **`%73,03`** | `%72,37` |
| **50 Ret (`dogru_ret`)** ↑ | `%30,0` | `%58,0` | **`%78,0`** (`+20,0 pp vs v1.0`, `p=0,006*`) | `%80,0` |
| **450 Aşırı Ret (`asiri_ret`)** ↓ | `%0,00` | `%0,00` | **`%0,00`** (`0/450`) | `%0,00` |
| **`<\|im_end\|>` Temiz Durma (`500`)** ↑ | `%51,4` | `%99,8` | **`%100,0`** (`500/500`) | `%99,8` |
| **MCQ Geçerli JSON (`50`)** ↑ | `8/50` (`%16`) | `50/50` (`%100`) | **`50/50`** (`%100`) | `49/50` (`%98`) |
| **450 Cevap. Doğruluk (`1–5`)** ↑ | **`2,958`** | `2,416` | **`2,442`** | `2,471` |
| **450 Cevap. Uydurma (`%`)** ↓ | **`%55,33`** | `%73,11` | **`%71,33`** | `%71,11` |

- **Ret alt türleri (`S3 v1.1`):** `live_or_private_data` **`12/12 (%100,0)`**, `unknowable_astronomy` **`8/8 (%100,0)`**, `pure_out_of_domain` **`12/13 (%92,3)`**, `false_premise` **`7/17 (%41,2)`** (`S1: %5,9`).
- **CPT Ablation bulgusu (`S3 v1.1` vs `S4`):** MMLU Astronomy'de CPT pozitif katkı vermiş (`%73,03 vs %72,37`), ancak `500` soruluk açık uçlu sohbette iki model istatistiksel olarak eşdeğer çıkmıştır (`p = 0,5300`).

---

## 5. Sınırlılıklar ve Lisans

- **Kapasite ve RAG ihtiyacı:** `1,7B` parametreli kapalı-kitap modelde niş astrofizik sayıları ve çok adımlı aritmetiklerde halüsinasyon oluşabilir; üretimde RAG bağlamı ile birlikte kullanılması önerilir (`Instruction Dataset v2.1`'deki `60` pasaj-dayalı ret örneği RAG senaryosu için eğitilmiştir).
- **Yanlış öncüller (`false_premise`):** `7/17` başarı (`S1`'in 7 katı) sağlanmış olsa da bazı karmaşık astronomi yanılgılarında gövde açıklamasında fiziksel hatalar görülebilir.
- **Lisans:** Temel model `Qwen/Qwen3-1.7B-Base` **Apache 2.0**, eğitim verileri **OpenStax Astronomy 2e (`CC BY-NC-SA 4.0`)** ve **Wikipedia / Stack Exchange (`CC BY-SA 3.0/4.0`)** türevidir. Yalnızca **akademik ve ticari olmayan** amaçla **private** depoda barındırılır.
- **Hazırlayan:** Eda Gögebakan (`2211012069`) — Süleyman Demirel Üniversitesi, Bilgisayar Mühendisliği.
