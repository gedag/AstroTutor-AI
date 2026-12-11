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
- educational-assistant
- lora-merged
- qwen3
- astrotutor
---

# AstroTutor Domain Assistant v1.0 (`S3`)

> **Hugging Face Deposu:** `astrotutor-sdu/astrotutor-domain-assistant-v1.0` *(Private — akademik değerlendirme amaçlı)*  
> **Temel Alan Modeli (`S2`):** `astrotutor-sdu/astrotutor-domain-base-v1.0` · **SFT LoRA Yedeği:** `edag07/astrotutor-sft-adapter-v1.0`  
> **GitHub Deposu:** [gedag/AstroTutor-AI](https://github.com/gedag/AstroTutor-AI)

---

## 1. Özet

**AstroTutor Domain Assistant v1.0 (`S3`)**, `Domain Base v1.0` (`S2`, `Qwen/Qwen3-1.7B-Base` + CPT) modelinin **3.011 İngilizce uzay ve astronomi talimat örneği** (Instruction Dataset v2.0) ile **Supervised Fine-Tuning (SFT)** yapılarak eğitilmiş, LoRA (`r=16`) + 4 sohbet kontrol token'ı (`trainable_token_indices`) ağırlıkları ana modele kalıcı olarak birleştirilmiş (**merged, `3,20 GB` safetensors**, `eos_token_id=151645` [`<|im_end|>`]) alana özel eğitim asistanıdır.

---

## 2. Kullanım Amacı

- **Hedef kullanıcı:** Ortaokul, lise ve lisans düzeyindeki öğrenciler ile İngilizce astronomi öğrenen meraklılar (`beginner` / `intermediate` / `advanced`).
- **Kapsam içi görevler (10 görev türü):** Seviyeye göre İngilizce konu anlatımı, astronomi kavram tanımlama, neden–sonuç analizi, kavram/gök cismi karşılaştırma, adım adım astronomi problem çözme, özetleme, sınıflandırma, verilen metinden **JSON biçiminde 4 seçenekli çoktan seçmeli soru (MCQ) üretme**, kapsam dışı/canlı veri sorularını reddetme ve yanlış öncüllü astronomi sorularını düzeltme.
- **Kapsam dışı konular:** Astronomi dışındaki konular (finans/yatırım, tıbbi teşhis veya ilaç dozu, yemek tarifleri, spor bahisleri/tahminleri), gerçek zamanlı/canlı veriler (hava durumu, anlık ISS geçişleri, güncel arşiv sayıları), kişisel hesap/garanti sorguları, ileri matematiksel astrofizik türetmeleri, roket mühendisliği ve astroloji.

---

## 3. Eğitim

- **Başlangıç modeli (`S2`):** `astrotutor-sdu/astrotutor-domain-base-v1.0` (`S0` `Qwen/Qwen3-1.7B-Base` + 13,55M token CPT).
- **Eğitim ve doğrulama verisi (İngilizce Instruction Dataset v2.0):**
  - `train`: **3.011** örnek · `validation`: **175** örnek (`test` 133 örnek ve 68 elle yazılmış eval sorusuyla `0` örtüşme).
  - Tüm 10 görev türü ve 3 seviye dengeli temsil edilir; tüm örnekler `Qwen/Qwen3-1.7B` chat template'i ile `≤ 1.024` token uzunluğundadır (`maks = 934`).
- **Yöntem ve hiperparametreler (`Final Rehberi §11` + v2.1 sohbet kontrol token düzeltmesi):**
  - **LoRA:** `r=16`, `lora_alpha=32`, `lora_dropout=0.05`, `target_modules="all-linear"`.
  - **Özel kontrol token eğitimi (`v2.1`):** Base modelde donmuş ve eğitilmemiş olan 4 Qwen3 sohbet token'ı (`<|im_start|>=151644`, `<|im_end|>=151645`, `<think>=151667`, `</think>=151668`; `step=0` `<|im_end|>` NLL `= 22,28`) için `peft==0.21.2` `trainable_token_indices` açıldı (`+8.192` parametre; toplam `17.440.768` eğitilebilir parametre = `%1,0035`) ve TRL `1.17.1` `_fused_forward` çakışmasını önleyen `NoFusedSFTTrainer` kullanıldı.
  - **Kayıp ve şablon:** `assistant_only_loss=True`, `eos_token="<|im_end|>"`, `packing=False`, `max_length=1024`.
  - **Optimizasyon:** `2 epoch` (`378` adım), `batch=2`, `grad_accum=8` (`eff_bs=16`), `learning_rate=1e-4`, `cosine`, `warmup_steps=0.03`, `fp16=True` (`bf16=False`, eğitilebilir ağırlıklar `fp32`), `gradient_checkpointing=True`, `eval_steps=50`, `save_steps=50`, `load_best_model_at_end=True`, `seed=42`.
- **Yazılım sürümleri:** `transformers==5.22.1`, `trl==1.17.1`, `peft==0.21.2`, `datasets==5.1.0`, `accelerate==1.15.0`, `lm-eval==0.4.13`.
- **Donanım ve süre:** Kaggle Tesla T4 GPU (tek GPU `cuda:0`, pik VRAM `6,45 GB / 15 GB`), **40,40 dakika**.
- **Loss profili:** `train_loss: 1,9160 → 1,4281`; `eval_loss: 1,9350 (S2 step=0) → 1,5857 (adım 50) → 1,5529 (100) → 1,5362 (150) → 1,5308 (200) → 1,5287 (250) → 1,5282 (300) → 1,5270 (350) → 1,5270 (adım 378, en iyi checkpoint; toplam düşüş -0,4080)`. Merge öncesi `generation_config.eos_token_id = 151645` (`<|im_end|>`) olarak sabitlendi.

---

## 4. Kullanım Biçimi

Model **İngilizce**, **düşünme modu kapalı (`enable_thinking=False`)**, aşağıdaki **sabit sistem mesajı** ve Qwen3 chat template'i ile kullanılmalıdır. Canlı/üretim kullanımda uzun forum tarzı istemlerde tekrar döngülerini önlemek için hafif bir `repetition_penalty=1.12` önerilir (resmî değerlendirmede `S1` ile birebir eşitlik için `repetition_penalty=1.0`, `do_sample=False` kullanılmıştır):

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "astrotutor-sdu/astrotutor-domain-assistant-v1.0"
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
        repetition_penalty=1.12,
        eos_token_id=im_end_id,
        pad_token_id=tokenizer.pad_token_id,
    )

answer = tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
print(answer)
```

---

## 5. Değerlendirme

`S3` (`Domain Assistant v1.0`), hazır instruct başlangıç modeli `S1` (`Qwen/Qwen3-1.7B`) ile **200 soruluk `Evaluation Dataset v1.0`** üzerinde birebir aynı üretim ayarlarıyla (`enable_thinking=False`, `do_sample=False`, `max_new_tokens=512`, `eos_token_id=<|im_end|>`) ve **tam 57-ders 5-shot İngilizce MMLU** (`lm-eval==0.4.13`) üzerinde karşılaştırılmıştır. 400 cevap (`200 S1 + 200 S3`) sistem adları gizlenerek tam kör ön puanlamadan (`Gemini (tam kör ön puanlama)`) geçirilmiş, kalibrasyon ve nihai onay Eda Gögebakan tarafından verildikten sonra anahtar açılmış ve 1.000 tekrarlı eşli bootstrap %95 güven aralıkları (`seed=42`) hesaplanmıştır:

| Ölçüt | `S0` (Ham Base) | `S1` (Hazır Instruct) | `S2` (Domain Base) | `S3` (Domain Assistant) | `S3 vs S1` / İstatistiksel Anlamlılık |
|---|---:|---:|---:|---:|---|
| **MMLU (57 ders, ağırlıklı, 5-shot)** ↑ | `%62,65` | `%60,30` | `%63,02` | **`%62,89`** | **`+2,59` puan** (`S0`'dan bile `+0,24` yüksek) |
| **MMLU Astronomy (152 soru)** ↑ | `%72,37` | `%70,39` | `%73,68` | **`%74,34`** | **4 sistemde en yüksek (`+3,95` puan)** |
| **Doğruluk (1–5, 182 ana soru)** ↑ | — | `3,02` | — | **`3,19`** | `Δ = +0,165` (`%95 GA [-0,017, +0,324]`, `p=0,078`) |
| **Doğruluk (1–5, tüm 200 soru)** ↑ | — | `2,96` | — | **`3,25`** | **`Δ = +0,295`** (`[+0,110, +0,475]`, **`p<0,001`**) |
| **Kapsam (1–5, 182 ana / 200 tüm)** ↑ | — | `3,20` / `3,14` | — | **`3,24`** / **`3,27`** | 3,5× daha özlü yanıtlarla eşit/üstün kapsam |
| **Uydurma % (182 ana / 200 tüm)** ↓ | — | `%54,95` / `%56,50` | — | **`%47,25`** / **`%45,00`** | 200 soruda **`-11,50 pp`** (`[-19,50, -3,99]`, **`p=0,002`**) |
| **Doğru Ret (18 refusal sorusu)** ↑ | — | `%44,4` *(8/18)* | — | **`%77,8`** *(14/18)* | **`+33,3 pp`** (`[+5,6, +61,1]`, **`p=0,024`**) |
| **Elle Yazılmış Sorular (56 ana / 68 tüm)** ↑ | — | `3,41` / `3,22` | — | **`3,79`** / **`3,88`** | **`+0,375` (`p=0,004`)** / **`+0,662` (`p<0,001`)** |
| **`<\|im_end\|>` Temiz Durma (200 soru)** ↑ | — | `%59,0` *(118/200)* | — | **`%91,5`** *(183/200)* | Medyan token: `454,5 → 130,0` |
| **MCQ Geçerli JSON Uyumu (26 soru)** ↑ | — | `%30,8` *(8/26)* | — | **`%100,0`** *(26/26)* | Sıfır JSON sözdizimi hatası |

**En güçlü görevler:** `out_of_scope_refusal` (`+1,61`, canlı/kişisel veride `4/4 = %100`), `comparison` (`+0,74`), `cause_effect` (`+0,47`), `mcq_generation` (`+0,38`, `%100` geçerli JSON), `definition_explanation` (`+0,33`), `step_by_step_problem_solving` (`4,47/5`, **`%0,0` uydurma**).

---

## 6. Bilinen Problemler ve Sınırlılıklar

`S3`'ün `dogruluk ≤ 2` aldığı **tüm 72/200** cevabın tam kök neden analizi (bkz. GitHub `reports/error_analysis.md`) şu sınırlılıkları ortaya koymuştur:

1. **Genel astronomi kavram/fizik hataları (`24/72` = `%33,3`):** 1,7B parametrik kapasite ve tek epoch CPT nedeniyle bazı ince ayrımlarda (ör. Tip Ia vs II süpernova kalıntısı, C/S/M asteroit konumları, meteor türleri) kavramsal hatalar görülebilir.
2. **Niş makale / güncel görev ayrıntısı halüsinasyonu (`21/72` = `%29,2`; `20/21`'inde `S1` de başarısız):** Eğitimde görülmeyen belirli arXiv makalelerinin veya yakın tarihli eROSITA/Voyager istatistiklerinin kapalı kitap olarak sorulması hâlinde model sayı/cihaz ayrıntısı uydurabilir. Bu sınıf hataların kalıcı çözümü, projenin sonraki aşamasında planlanan **RAG (Retrieval-Augmented Generation)** entegrasyonudur.
3. **Ham çok-paragraflı forum sorularında tekrar döngüsü (`18/72` = `%25,0`):** Greedy decoding (`repetition_penalty=1.0`) ile uzun, çok paragraflı StackExchange forum tarzı sorularda `17` vakada tekrar döngüsü oluşmuştur (`512`-token sınırına takılan `17` cevabın `15`'i buradan gelir; çıkarımda `repetition_penalty=1.10–1.15` önerilir).
4. **Alan dışı ret sınırları (`5/72` = `%6,9`):** Canlı/kişisel veride `4/4` doğru ret sağlansa da yemek tarifi gibi nadir saf alan dışı isteklerde (`1/4`) ve bazı örtük yanlış öncüllerde (`3/10`) model hâlâ cevap üretme eğilimi gösterebilir.
5. **Yöntemsel sınırlılık (`Final Rehberi §1`):** `S1` ile `S3` arasında hem CPT hem farklı SFT verisi bulunduğu için cevap kalitesi farkının ne kadarının CPT'den, ne kadarının SFT verisinden geldiği tek başına `S1` vs `S3` kıyaslamasından ayrıştırılamaz (CPT'nin bağımsız etkisi `S0` vs `S2` karşılaştırmasında ayrıca kanıtlanmıştır).
6. **Uzman yerine geçmez:** Model yalnızca eğitsel destek aracıdır; bilimsel araştırma, gözlem planlaması, tıbbi/finansal veya kritik kararlar için bir uzmanın veya birincil kaynakların yerine geçmez.

---

## 7. Lisans

- **Temel model:** `Qwen/Qwen3-1.7B-Base` — **Apache 2.0**.
- **Veri seti lisans kısıtları:** Eğitimde kullanılan Domain Corpus v2.0 ve Instruction Dataset v2.0, **OpenStax Astronomy 2e (`CC BY-NC-SA 4.0`)**, **İngilizce Wikipedia (`CC BY-SA 4.0`)** ve **Stack Exchange Space/Astronomy (`CC BY-SA 3.0 / 4.0`)** kaynaklarından türetilmiştir.
- **Paylaşım koşulu:** `CC BY-NC-SA 4.0` nedeniyle model **yalnızca akademik ve ticari olmayan** kullanım içindir; Hugging Face deposu **private** tutulmakta ve danışman/jüri erişimine açılmaktadır.

---

## 8. Sürüm Geçmişi ve Hazırlayanlar

- **v1.0 (03.12.2026):** İlk kararlı `Domain Assistant v1.0` (`S3`) sürümü — SFT v2.1 (`trainable_token_indices`, `best_step=378`, `eval_loss=1,5270`), merge, 200 soruluk tam kör değerlendirme, 57-ders MMLU (`%62,89`, Astronomy `%74,34`) ve 72/72 hata analizi tamamlandı.
- **Hazırlayan:** Eda Gögebakan (2211012069) — Süleyman Demirel Üniversitesi, Bilgisayar Mühendisliği
- **Proje Danışmanı:** Asım Sinan Yüksel
