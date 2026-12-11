# AstroTutor-AI — Alana Özel Uzay ve Astronomi Dil Modeli

**Süleyman Demirel Üniversitesi, Bilgisayar Mühendisliği — Bitirme Projesi**  
**Proje:** Uzay ve Astronomi Eğitiminde SLM ve RAG Tabanlı Etkileşimli Öğrenme ve Test Sistemi (AstroTutor AI)  
**Hazırlayan:** Eda GÖGEBAKAN (2211012069) · **Danışman:** Asım Sinan YÜKSEL

AstroTutor-AI, `Qwen/Qwen3-1.7B-Base` küçük dil modelini iki aşamalı eğitim (**CPT → SFT**) ile uzay ve astronomi eğitimine uyarlayan, aynı mimari ve değerlendirme cetveliyle **dört sistemi (`S0`, `S1`, `S2`, `S3`)** sistematik biçimde kıyaslayan uçtan uca bir bitirme projesidir.

---

## 1. Modeller ve Veri Setleri

### Eğitilen Modeller (Hugging Face Hub — Private, Danışman/Jüri Erişimli)

| Sistem | Model Adı | Hugging Face Deposu | Model Card | Açıklama |
|---|---|---|---|---|
| **`S0`** | Hazır Base Model | [`Qwen/Qwen3-1.7B-Base`](https://huggingface.co/Qwen/Qwen3-1.7B-Base) | — | Hiç eğitim yapılmamış başlangıç base modeli |
| **`S1`** | Hazır Instruct Baseline | [`Qwen/Qwen3-1.7B`](https://huggingface.co/Qwen/Qwen3-1.7B) | — | Üreticinin hazır asistan sürümü (yalnız karşılaştırma için) |
| **`S2`** | **Domain Base v1.0** | [`astrotutor-sdu/astrotutor-domain-base-v1.0`](https://huggingface.co/astrotutor-sdu/astrotutor-domain-base-v1.0) *(private, 3,20 GB)* | [Model Card](reports/model_cards/domain_base_v1.0_README.md) | `S0` + %90 Alan / %10 Wikipedia Replay CPT (`13,55M` token, LoRA `r=32`, merge) |
| **`S3`** | **Domain Assistant v1.0** | [`astrotutor-sdu/astrotutor-domain-assistant-v1.0`](https://huggingface.co/astrotutor-sdu/astrotutor-domain-assistant-v1.0) *(private, 3,20 GB)* | [Model Card](reports/model_cards/domain_assistant_v1.0_README.md) | `S2` + SFT v2.1 (`3.011` örnek, LoRA `r=16` + 4 sohbet kontrol token'ı, merge) |
| — | SFT LoRA Adapter (Yedek) | [`edag07/astrotutor-sft-adapter-v1.0`](https://huggingface.co/edag07/astrotutor-sft-adapter-v1.0) *(private, 66,6 MB)* | — | En iyi SFT v2.1 checkpoint'i (`adım 378`, `eval_loss=1,5270`) |

> **Büyük dosyalar nerede?** Model ağırlıkları Hugging Face Hub'da (private depolar), büyük eğitim veri setleri yerelde `data/final/` ve Google Drive (`bitirme/data/final/`) altındadır; GitHub deposunda yalnızca kodlar, değerlendirme dosyaları, kartlar, raporlar ve küçük örnekler (`data/samples/`) yer alır. Vize teslimi v1.0 arşivi (53 MB, `SHA-256: 8aaceb1bd7cab39b5c45491294df58b1c3ff5c01ef8b36f637fa39e319b9c4c0`): [Google Drive v1.0](https://drive.google.com/file/d/1XFhiMaWvBgCL82-XzocDW-9LbvpNTjwW/view?usp=sharing).

### Veri Setleri ve Kartlar

| Veri Seti | Kapsam ve Boyut | Amaç | Kart |
|---|---|---|---|
| **Domain Corpus v2.0** (İngilizce) | `14.683` doküman (`train 13.223 / val 735 / test 725`), `12,19M` Qwen3 train token + `1,36M` Wiki EN replay (`%10,01`) | CPT (`S0 → S2`) | [DATASET_CARD.md](DATASET_CARD.md) |
| **Instruction Dataset v2.0** (İngilizce) | `3.319` örnek (`train 3.011 / val 175 / test 133`), 10 görev türü, 3 seviye, 0 sızıntı | SFT (`S2 → S3`) | [INSTRUCTION_CARD.md](INSTRUCTION_CARD.md) |
| **Evaluation Dataset v1.0** (İngilizce) | `200` soru (`132 instruction_test + 68 elle_yazildi`), 10 görev türü (`16–27`/tür), 0 sızıntı | `S1` vs `S3` Tam Kör Değerlendirme | [EVAL_CARD.md](EVAL_CARD.md) |

---

## 2. Ana Sonuçlar (`S0`–`S1`–`S2`–`S3`)

Tüm otomatik ölçümler (`1.024`-token parçalama perplexity; `lm-eval==0.4.13` 5-shot tam 57-ders İngilizce MMLU) ve 200 soruluk deterministik cevap üretimi (`enable_thinking=False`, `do_sample=False`, `max_new_tokens=512`, `eos_token_id=<|im_end|>`) birebir aynı ayarlarla gerçekleştirildi. 400 cevap (`200 S1 + 200 S3`) sistem adları gizlenerek tam kör puanlandı ([puanlama_dolu.csv](eval/puanlama_dolu.csv)) ve 1.000 tekrarlı eşli bootstrap %95 güven aralıkları (`seed=42`) hesaplandı:

| Ölçüt | `S0` (Ham Base) | `S1` (Hazır Instruct) | `S2` (Domain Base v1.0) | `S3` (Domain Assistant v1.0) | Özet Fark / Anlamlılık |
|---|---:|---:|---:|---:|---|
| **Alan Perplexity** *(300 test dok.)* ↓ | `9,3041` | — | **`8,7685`** | — | `S2 vs S0`: **`-0,5356` (`-%5,76`)** |
| **Genel Perplexity** *(300 Wiki EN)* ↓ | `10,4401` | — | **`10,1922`** | — | `S2 vs S0`: **`-0,2479` (`-%2,37`)** — unutma yok |
| **MMLU (57 ders, ağırlıklı, 5-shot)** ↑ | `%62,65` | `%60,30` | **`%63,02`** | **`%62,89`** | `S3 vs S1`: **`+2,59` puan** (`S0`'dan `+0,24` yüksek) |
| **MMLU Astronomy (152 soru)** ↑ | `%72,37` | `%70,39` | `%73,68` | **`%74,34`** | **4 sistemde en yüksek (`S3 vs S1`: `+3,95` puan)** |
| **Doğruluk (1–5, 182 ana soru)** ↑ | — | `3,02` | — | **`3,19`** | `Δ = +0,165` (`%95 GA [-0,017, +0,324]`, `p=0,078`) |
| **Doğruluk (1–5, tüm 200 soru)** ↑ | — | `2,96` | — | **`3,25`** | **`Δ = +0,295`** (`[+0,110, +0,475]`, **`p<0,001` ANLAMLI**) |
| **Kapsam (1–5, 182 ana / 200 tüm)** ↑ | — | `3,20` / `3,14` | — | **`3,24`** / **`3,27`** | 3,5× daha özlü yanıtlarla eşit/üstün kapsam |
| **Uydurma % (182 ana / 200 tüm)** ↓ | — | `%54,95` / `%56,50` | — | **`%47,25`** / **`%45,00`** | Tüm 200'de **`-11,50 pp`** (`[-19,50, -3,99]`, **`p=0,002` ANLAMLI**) |
| **Doğru Ret (18 refusal sorusu)** ↑ | — | `%44,4` *(8/18)* | — | **`%77,8`** *(14/18)* | **`+33,3 pp`** (`[+5,6, +61,1]`, **`p=0,024` ANLAMLI**) |
| **Elle Yazılmış (56 ana / 68 tüm)** ↑ | — | `3,41` / `3,22` | — | **`3,79`** / **`3,88`** | **`+0,375` (`p=0,004`)** / **`+0,662` (`p<0,001`) ANLAMLI** |
| **`<\|im_end\|>` ile Temiz Durma** ↑ | — | `%59,0` *(118/200)* | — | **`%91,5`** *(183/200)* | Medyan token: `454,5 → 130,0` |
| **MCQ Geçerli JSON Uyumu (26 soru)** ↑ | — | `%30,8` *(8/26)* | — | **`%100,0`** *(26/26)* | Sıfır JSON sözdizimi hatası |

> **Yöntemsel Sınırlılık (`Final Rehberi §1`):** `S1` ile `S3` arasında hem CPT hem de farklı bir SFT veri seti bulunduğundan, cevap kalitesindeki farkın ne kadarının CPT'den ne kadarının SFT verisinden geldiği tek başına `S1` vs `S3` ile ayrıştırılamaz. CPT'nin bağımsız katkısı, aynı temel model ve tokenizer üzerinde yapılan **`S0` vs `S2`** karşılaştırmasında (`Alan PPL -%5,76`, `Genel PPL -%2,37`, `MMLU +0,37`, `MMLU Astronomy +1,31`) ayrıca kanıtlanmıştır.

Ayrıntılı istatistiksel rapor: [reports/final_results.md](reports/final_results.md) · Ham veriler: [eval/sonuclar.json](eval/sonuclar.json), [reports/final_results.json](reports/final_results.json).

---

## 3. Eğitim Loss Eğrileri ve Değerlendirme Grafikleri

### CPT Eğitimi (`S0 → S2`) ve SFT Eğitimi (`S2 → S3`)

![CPT Loss Eğrisi ve Test Perplexity](reports/figures/cpt_loss_curve.png)

![SFT Loss Eğrisi v1 vs v2.1 (S2 step=0 Ölçümü Dahil)](reports/figures/sft_loss_curve.png)

> **Mühendislik Teşhisi (`SFT v1 → v2.1`):** İlk SFT denemesinde loss sağlıklı düşse de (`1,5785`), `S2` base modelinde donmuş kalan `<|im_end|>` (`151645`) satırının başlangıç NLL'si **`22,28`** (`P ≈ 2×10⁻¹⁰`, embedding norm `0,3748` vs `<|endoftext|>` `1,8832`) olduğundan model cevabın sonunda duramadı. Tek değişkenli değişiklikle `peft==0.21.2` `trainable_token_indices=[151644, 151645, 151667, 151668]` (`+8.192` parametre) ve `NoFusedSFTTrainer` eklenerek `eval_loss` `1,9350 (step=0) → 1,5270 (step=378)` seviyesine indirildi ve 200 değerlendirme sorusunda temiz `<|im_end|>` durma oranı **`%91,5` (`183/200`)** oldu.

### Otomatik Kıyaslama (MMLU) ve Kör Değerlendirme (`S1` vs `S3`)

![S0-S1-S2-S3 Tam 57-Ders MMLU](reports/figures/system_comparison_mmlu_ppl.png)

![Tam Kör Değerlendirme Özeti S1 vs S3](reports/figures/blind_eval_s1_vs_s3.png)

![10 Görev Türü Kırılımı S1 vs S3](reports/figures/task_breakdown_s1_vs_s3.png)

### `S3` Derin Hata Analizi (72 / 72 Düşük Puanlı Cevap)

![S3 Hata Analizi 72/72 Kök Neden Dağılımı](reports/figures/s3_error_analysis.png)

`S3`'ün `dogruluk ≤ 2` aldığı **tüm 72 cevabın** (`S1`'de `91/200`) kök neden analizi ([reports/error_analysis.md](reports/error_analysis.md)):
- **Genel astronomi kavram / fizik / sınıflandırma hatası (`24/72`, `%33,3`):** 1,7B parametrik kapasite ve tek epoch CPT sınırı.
- **Niş makale / görev ayrıntısı halüsinasyonu (`21/72`, `%29,2`; `20/21`'inde `S1` de `≤2`):** Hold-out arXiv/eROSITA makaleleri — üretimde **RAG entegrasyonunun** doğrudan çözeceği sınır.
- **Tekrar döngüsü ve `512`-token kesilmesi (`18/72`, `%25,0`; `17/18`'i ham çok-paragraflı StackExchange `question_answering`):** Greedy decoding (`repetition_penalty=1.0`) kaynaklı; canlı çıkarımda `repetition_penalty=1.12` ile büyük ölçüde önlenir.
- **Alan dışı ret / yanlış öncül (`5/72`, `%6,9`):** Canlı/kişisel veride `4/4` (`%100`) başarı; tek saf alan dışı hata börek tarifi (`EVAL_147`).
- **MCQ cevap anahtarı (3) veya tek hesaplama adımı (1) (`4/72`, `%5,6`):** Tüm 26 MCQ'da JSON sözdizimi `%100` geçerlidir; 17 problem çözme sorusunda `16/17` başarı (`%0` halüsinasyon).

---

## 4. Depo Yapısı

```text
AstroTutor-AI/
├── README.md                     Proje özeti, HF model bağlantıları, ana sonuçlar ve grafikler
├── DATASET_CARD.md               Domain Corpus v2.0 veri kartı (14.683 İngilizce doküman)
├── INSTRUCTION_CARD.md           Instruction Dataset v2.0 veri kartı (3.319 İngilizce örnek)
├── EVAL_CARD.md                  Evaluation Dataset v1.0 değerlendirme kartı (200 soru, kör puanlama)
├── experiments.md                Tarihli uçtan uca deney ve karar günlüğü (Vize + Final)
├── requirements.txt              Sabit Final kütüphane sürümleri + Vize veri hazırlama bağımlılıkları
├── config.yaml                   Veri hazırlama yolları, eşikler ve seed=42 yapılandırması
├── eval/
│   ├── eval_v1.0.jsonl           200 soruluk final değerlendirme seti (0 sızıntı)
│   ├── handwritten_v1.0.jsonl    68 elle yazılmış gerçek kullanıcı tarzı soru
│   ├── cevaplar_S1.jsonl         S1 (Qwen3-1.7B) 200 deterministik cevabı
│   ├── cevaplar_S3.jsonl         S3 (Domain Assistant v1.0) 200 deterministik cevabı
│   ├── puanlama.csv              400 satırlık kör puanlama şablonu (C0001..C0400)
│   ├── puanlama_dolu.csv         Eda onaylı 400 satırlık dolu kör puanlama tablosu
│   ├── anahtar.csv               C0001..C0400 -> eval_id + system (S1/S3) eşleşme anahtarı
│   └── sonuclar.json             S0, S1, S2, S3 tüm otomatik ve kör değerlendirme metrikleri
├── notebooks/
│   ├── 01_corpus_exploration.ipynb                 Vize keşifsel veri analizi
│   ├── 02_final_step2_baseline_S0_S1.ipynb         Adım 2: S0 PPL/MMLU + S1 MMLU & 200 cevap
│   ├── 03_final_step3_cpt_data.ipynb               Adım 3: %90 Alan + %10 Wiki EN replay CPT verisi
│   ├── 04_final_step4_cpt_training.ipynb           Adım 4: CPT eğitimi (S0 -> cpt_adapter)
│   ├── 05_final_step5_domain_base_eval.ipynb       Adım 5: Domain Base v1.0 (S2) merge & ölçüm (Colab)
│   ├── 05_final_step5_domain_base_eval_kaggle.ipynb Adım 5: Domain Base v1.0 (S2) merge & ölçüm (Kaggle)
│   ├── 06_final_step6_sft_training.ipynb           Adım 6: SFT v2.1 (trainable_token_indices + NoFused)
│   ├── 07_final_step7_domain_assistant_eval.ipynb  Adım 7: Domain Assistant v1.0 (S3) merge, 200 cevap & MMLU
│   ├── 08_step0_sft_loss_eval.ipynb                S2 step=0 SFT doğrulama loss & <|im_end|> NLL ölçümü
│   └── 09_final_demo_astrotutor.ipynb              Final sunum canlı demo defteri + 2 HF Model Card yükleyici
├── scripts/
│   ├── 01_download.py ... 16_make_samples.py       Vize uçtan uca veri hazırlama pipeline'ı
│   ├── 17_build_eval.py                            Evaluation Dataset v1.0 birleştirme ve 8-gram sızıntı denetimi
│   ├── 18_prepare_scoring.py                       400 satırlık kör puanlama tablosu ve gizli anahtar üretimi
│   ├── 19_analyze_results.py                       Anahtar açma, S0-S3 tablosu, 1.000 bootstrap %95 GA
│   ├── 20_generate_figures.py                      300-DPI sunum ve rapor grafikleri üreticisi
│   └── validate_datasets.py                        18/18 şema, sızıntı ve chat template doğrulaması
├── reports/
│   ├── final_results.md / .json                    Adım 9 tam değerlendirme ve bootstrap raporu
│   ├── error_analysis.md / s3_error_cases.json     S3 (dogruluk <= 2) tüm 72/72 hatanın kök neden analizi
│   ├── eval_v1.0_report.md                         Evaluation Dataset v1.0 doğrulama raporu
│   ├── model_cards/                                HF Model Card dosyaları (Domain Base & Domain Assistant)
│   ├── figures/                                    Vize + Final 300-DPI grafikleri
│   └── (statistics, quality_control_report, cleaning_rules, source_inventory vb.)
├── prompts/                                        Vize/v2.0 İngilizce talimat üretim ve yargıç prompt'ları
└── data/samples/                                   Her veri setinden küçük temsili örnekler
```

---

## 5. Kurulum ve Tekrar Üretilebilirlik

### Yerel Analiz ve Grafik Üretimi
```bash
python -m venv .venv
.venv\Scripts\activate              # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# Değerlendirme analizini ve bootstrap güven aralıklarını yeniden hesapla
python scripts/19_analyze_results.py

# Tüm 300-DPI sunum ve rapor grafiklerini yeniden üret
python scripts/20_generate_figures.py --s2-step0-loss 1.9350
```

### GPU Eğitimi, Değerlendirme ve Canlı Sunum Demosu (Colab / Kaggle Tesla T4)
Final defterlerinin tamamı (`notebooks/02_...` → `09_...`) tek T4 GPU (`fp16=True`, `bf16=False`) ve sabit sürümlerle (`transformers==5.22.1`, `trl==1.17.1`, `peft==0.21.2`, `datasets==5.1.0`, `accelerate==1.15.0`, `lm-eval==0.4.13`) çalışır; `HF_TOKEN` yalnız Colab/Kaggle Secrets üzerinden okunur ve hiçbir dosyaya/çıktıya yazdırılmaz. Sunum anında değerlendirme ve canlı jüri sorularını çalıştırmak için doğrudan [notebooks/09_final_demo_astrotutor.ipynb](notebooks/09_final_demo_astrotutor.ipynb) defteri açılır.

---

## 6. Lisans ve Etik

- **Temel model:** `Qwen/Qwen3-1.7B-Base` (**Apache 2.0**).
- **Veri ve türev modeller:** Veri setleri akademik, ticari olmayan amaçla hazırlanmıştır. **OpenStax Astronomy 2e (`CC BY-NC-SA 4.0`)** ve **Wikipedia / Stack Exchange (`CC BY-SA 3.0 / 4.0`)** kısıtları nedeniyle eğitilen modeller Hugging Face Hub'da **private** olarak barındırılmakta ve yalnızca akademik değerlendirme (danışman/jüri) erişimine açılmaktadır.
- **Kişisel veri ve şeffaflık:** arXiv yazar adları ve Stack Exchange kullanıcı adları alınmadı; NASA basın bültenlerindeki tüm iletişim bilgileri (e-posta, telefon) temizlendi (`0` PII). Instruction ön kontrolü ve 400 satırlık tam kör ön puanlamada yapay zekâ desteği şeffaf biçimde belgelendi; kalibrasyon ve tüm nihai kararlar Eda Gögebakan tarafından verildi.
