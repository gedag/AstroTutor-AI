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
- continued-pretraining
- cpt
- lora-merged
- qwen3
- astrotutor
---

# AstroTutor Domain Base v1.0 (`S2`)

> **Hugging Face Deposu:** `astrotutor-sdu/astrotutor-domain-base-v1.0` *(Private — akademik değerlendirme amaçlı)*  
> **GitHub Deposu:** [gedag/AstroTutor-AI](https://github.com/gedag/AstroTutor-AI)

---

## 1. Özet

**AstroTutor Domain Base v1.0 (`S2`)**, `Qwen/Qwen3-1.7B-Base` (`S0`) temel dil modelinin **13,55 milyon token** (%90 İngilizce uzay ve astronomi alan korpusu + %10 genel İngilizce Wikipedia replay) üzerinde **Continued Pretraining (CPT)** ile LoRA (`r=32`) kullanılarak uyarlanmış ve ana ağırlıklarla kalıcı olarak birleştirilmiş (**merged, `3,20 GB` safetensors**) alana özel **base** modelidir.

Bu model bir sohbet asistanı değil, metin devam ettirme ve sonraki **SFT (`Domain Assistant v1.0`)** aşaması için temel (foundation) modeldir.

---

## 2. Kullanım Amacı

- **Hedef kitle ve kullanım:** Uzay ve astronomi alanında eğitsel dil modelleri geliştiren araştırmacılar/öğrenciler için SFT başlangıç noktası, astronomi metin tamamlama ve alan uyarlama (CPT) deneyi referansı.
- **Kapsam içi konular:** Güneş Sistemi, gezegenler ve uydular, yıldızlar ve yıldız evrimi, gökadalar, temel kozmoloji, ötegezegenler, uzay araçları ve keşif görevleri, gözlemevleri ve teleskoplar (İngilizce).
- **Kapsam dışı konular:** Doğrudan soru–cevap / sohbet asistanlığı (bunun için `astrotutor-sdu/astrotutor-domain-assistant-v1.0` kullanılmalıdır), ileri matematiksel astrofizik türetmeleri, ham teleskop görüntüsü işleme, roket mühendisliği, ticari uzay sektörü, astroloji ve astronomi dışı tüm alanlar.

---

## 3. Eğitim

- **Başlangıç modeli (`S0`):** `Qwen/Qwen3-1.7B-Base` (`1,72B` parametre)
- **Eğitim verisi (`cpt_train.jsonl`, 13.870 doküman, 13.549.782 token):**
  - **Alan verisi (%89,99):** İngilizce **Domain Corpus v2.0** `train.jsonl`'in tamamı (`13.223` doküman, `12.193.842` token — NASA Science, NASA APOD, OpenStax Astronomy 2e, arXiv `astro-ph` özetleri, İngilizce Wikipedia astronomi maddeleri).
  - **Genel İngilizce replay (%10,01):** Catastrophic forgetting'i önlemek amacıyla `wikimedia/wikipedia` (`20231101.en`) akışından `647` makale (`1.355.940` token; `genel_test.jsonl`, `validation.jsonl` ve `test.jsonl` ile `0` örtüşme).
- **Doğrulama verisi (`cpt_validation.jsonl`):** `300` hold-out astronomi dokümanı (`268.176` token, `263` paketli blok).
- **Yöntem ve temel ayarlar (`Final Rehberi §8`, değişiklik yok):**
  - **LoRA:** `r=32`, `lora_alpha=32`, `target_modules="all-linear"` (`34.865.152` eğitilebilir parametre = `%1,99`), ardından `merge_and_unload()` ile bağımsız modele birleştirildi.
  - **Sekans & paketleme:** `max_length=1024`, `packing=True`, `packing_strategy="wrapped"` (`13.252` paketli eğitim bloğu).
  - **Optimizasyon:** `1 epoch` (`829` adım), `per_device_train_batch_size=4`, `gradient_accumulation_steps=4` (`eff_bs=16`), `learning_rate=1e-4`, `lr_scheduler_type="cosine"`, `warmup_steps=0.03`, `fp16=True` (`bf16=False`, eğitilebilir LoRA ağırlıkları `fp32`), `gradient_checkpointing=True`, `seed=42`.
- **Yazılım sürümleri:** `transformers==5.22.1`, `trl==1.17.1`, `peft==0.21.2`, `datasets==5.1.0`, `accelerate==1.15.0`.
- **Donanım ve süre:** Google Colab Tesla T4 GPU (tek kesintisiz oturum), **256,79 dakika (~4 saat 17 dk)**.
- **Loss profili:** `train_loss: 2,1804 → 2,1376`; `eval_loss: 2,1888 (adım 200) → 2,1814 (400) → 2,1774 (600) → 2,1766 (800) → 2,1766 (adım 829, eval_ppl = 8,8166)`. Tüm değerler sonludur (`0` NaN), eğri monoton düşüş ve kararlı düzleşme gösterir (ezberleme yok).

---

## 4. Kullanım Biçimi

`Domain Base v1.0` bir **base (temel)** modeldir; sohbet şablonu veya sistem mesajıyla doğrudan soru–cevap için değil, metin devam ettirme ya da SFT başlangıç ağırlığı olarak kullanılır:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "astrotutor-sdu/astrotutor-domain-base-v1.0"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    dtype=torch.float16,
    device_map="auto",
)

prompt = "In stellar evolution, when a massive star exhausts nuclear fuel in its iron core,"
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
out = model.generate(**inputs, max_new_tokens=80, do_sample=False)
print(tokenizer.decode(out[0], skip_special_tokens=True))
```

> **Not:** Soru–cevap, seviyeli ders anlatımı ve JSON çoktan seçmeli soru üretimi için bu modelin SFT sonrası sürümü olan **`astrotutor-sdu/astrotutor-domain-assistant-v1.0` (`S3`)** kullanılmalıdır.

---

## 5. Değerlendirme

`S0` (`Qwen/Qwen3-1.7B-Base`) ile `S2` (`Domain Base v1.0`) birebir aynı test verileri, `1.024`-token parçalama ve `lm-eval==0.4.13` (`5-shot`, `batch_size=4`, `fp16`) ayarlarıyla ölçülmüştür:

| Ölçüt | `S0` (Ham Base) | `S2` (Domain Base v1.0) | Fark (`S2 − S0`) |
|---|---:|---:|---:|
| **Alan Test Perplexity** *(300 astronomi test dok.)* ↓ | `9,3041` | **`8,7685`** | **`-0,5356` (`-%5,76`)** |
| **Genel Test Perplexity** *(300 Wiki EN makale)* ↓ | `10,4401` | **`10,1922`** | **`-0,2479` (`-%2,37`)** |
| **MMLU (57 ders, ağırlıklı, 5-shot)** ↑ | `%62,65` | **`%63,02`** | **`+0,37` puan** |
| **MMLU (57 ders, makro)** ↑ | `%65,12` | **`%65,37`** | **`+0,25` puan** |
| **MMLU Astronomy (152 soru)** ↑ | `%72,37` | **`%73,68`** | **`+1,31` puan** |
| MMLU STEM / Humanities / Social Sci. / Other | `61,72 / 53,62 / 72,57 / 67,46` | **`61,81 / 54,18 / 73,29 / 67,46`** | 4 grupta `0` gerileme |

**Sonuç:** %10 genel İngilizce Wikipedia replay stratejisi catastrophic forgetting'i tamamen önlemiş; alan perplexity'sini `%5,76` düşürürken genel İngilizce perplexity'sini (`-%2,37`), genel 57-ders MMLU'yu (`+0,37`) ve MMLU Astronomy'yi (`+1,31`) eş zamanlı iyileştirmiştir.

---

## 6. Bilinen Problemler ve Sınırlılıklar

- **Base model davranışı:** Bu model talimat takip etmek veya `<|im_end|>` ile durmak üzere eğitilmemiştir (`step=0` SFT doğrulama ölçümünde `<|im_end|>` ortalama NLL'si `22,28` olarak ölçülmüştür). Sohbet/asistan kullanımı için SFT aşamasından geçmiş `S3` kullanılmalıdır.
- **1,7B parametrik bellek ve zaman sınırı:** Bilgisi eğitim korpusunun toplandığı tarihle sınırlıdır; canlı veri (ör. güncel ötegezegen sayısı, hava durumu, anlık ISS geçişleri) veya görmediği niş araştırma makalelerinin kesin sayısal değerleri için güvenilmemelidir.
- **Akademik/eğitsel araç sınırı:** Bilimsel araştırma, mühendislik veya kritik kararlarda bir alan uzmanının ya da birincil NASA/akademik kaynakların yerine geçmez.

---

## 7. Lisans

- **Temel model:** `Qwen/Qwen3-1.7B-Base` — **Apache 2.0**.
- **Eğitim verisi kısıtları:** Domain Corpus v2.0 içinde **OpenStax Astronomy 2e (`CC BY-NC-SA 4.0`)** ve **İngilizce Wikipedia (`CC BY-SA 4.0`)** içerikleri yer almaktadır (`NASA Science/APOD` kamuya açık atıf, `arXiv metadata` `CC0 1.0`).
- **Paylaşım koşulu:** `CC BY-NC-SA 4.0` kısıtı nedeniyle bu model **yalnızca akademik ve ticari olmayan (non-commercial)** kullanım için hazırlanmıştır; Hugging Face deposu **private** tutulmakta ve yalnızca proje danışmanı/jüri erişimine açılmaktadır.

---

## 8. Sürüm Geçmişi ve Hazırlayanlar

- **v1.0 (02.12.2026):** İlk kararlı `Domain Base v1.0` (`S2`) sürümü — CPT (`829` adım) tamamlandı, merge edildi ve `S0` vs `S2` perplexity + 57-ders MMLU ile doğrulandı.
- **Hazırlayan:** Eda Gögebakan (2211012069) — Süleyman Demirel Üniversitesi, Bilgisayar Mühendisliği
- **Proje Danışmanı:** Asim Sinan Yüksel
