# AstroTutor-AI — Alana Özel Uzay ve Astronomi Dil Modeli

**Süleyman Demirel Üniversitesi, Bilgisayar Mühendisliği — Bitirme Projesi**  
**Proje:** Uzay ve Astronomi Eğitiminde SLM ve RAG Tabanlı Etkileşimli Öğrenme ve Test Sistemi (AstroTutor AI)  
**Hazırlayan:** Eda GÖGEBAKAN (2211012069) · **Danışman:** Asım Sinan YÜKSEL

AstroTutor-AI, `Qwen/Qwen3-1.7B-Base` küçük dil modelini iki aşamalı eğitim (**CPT → SFT**) ile uzay ve astronomi eğitimine uyarlayan; **6 sistemi (`S0`, `S1`, `S2`, `S3 v1.0`, `S3 v1.1`, `S4` CPT'siz ablation)** 57-ders İngilizce MMLU ve **500 soruluk (`10 × 50`) tam kör değerlendirme** (`2.000` satır) üzerinde kontrollü biçimde kıyaslayan uçtan uca bir bitirme projesidir.

---

## 1. Modeller, Canlı Demo ve Veri Setleri

### Eğitilen Modeller ve Etkileşimli Demo (Hugging Face Hub — Private, Akademik Erişimli)

| Sistem | Model / Uygulama Adı | Hugging Face Deposu | Kart / Kod | Açıklama |
| :--- | :--- | :--- | :--- | :--- |
| **`S0`** | Hazır Base Model | [`Qwen/Qwen3-1.7B-Base`](https://huggingface.co/Qwen/Qwen3-1.7B-Base) | — | Hiç eğitim yapılmamış başlangıç base modeli |
| **`S1`** | Hazır Instruct Baseline | [`Qwen/Qwen3-1.7B`](https://huggingface.co/Qwen/Qwen3-1.7B) | — | Üreticinin hazır asistan sürümü (karşılaştırma tabanı) |
| **`S2`** | **Domain Base v1.0** | [`astrotutor-sdu/astrotutor-domain-base-v1.0`](https://huggingface.co/astrotutor-sdu/astrotutor-domain-base-v1.0) *(private, 3,20 GB)* | [Model Card](reports/model_cards/domain_base_v1.0_README.md) | `S0` + %90 Alan / %10 Wiki EN Replay CPT (`13,55M` token, LoRA `r=32`, merge) |
| **`S3 v1.0`** | **Domain Assistant v1.0** | [`astrotutor-sdu/astrotutor-domain-assistant-v1.0`](https://huggingface.co/astrotutor-sdu/astrotutor-domain-assistant-v1.0) *(private, 3,20 GB)* | [Model Card](reports/model_cards/domain_assistant_v1.0_README.md) | `S2` + SFT v2.0 (`3.011` örnek, LoRA `r=16` + 4 sohbet token'ı, merge) |
| **`S3 v1.1`** | **Domain Assistant v1.1** *(Önerilen)* | [`astrotutor-sdu/astrotutor-domain-assistant-v1.1`](https://huggingface.co/astrotutor-sdu/astrotutor-domain-assistant-v1.1) *(private, 3,20 GB)* | [Model Card](reports/model_cards/domain_assistant_v1.1_README.md) | `S2` + SFT v2.1 (`3.166` örnek, `+170` "bilmiyorum / ret" genişletmesi, merge) |
| **`S4`** | **SFT-Only v1.0** *(CPT'siz Ablation)* | [`astrotutor-sdu/astrotutor-sft-only-v1.0`](https://huggingface.co/astrotutor-sdu/astrotutor-sft-only-v1.0) *(private, 3,20 GB)* | [Model Card](reports/model_cards/sft_only_v1.0_README.md) | Doğrudan `S0` + birebir aynı SFT v2.1 (`CPT` etkisini ayrıştırma deneyi, merge) |
| **Demo** | **AstroTutor-AI Gradio Space** | [`edag07/astrotutor-demo`](https://huggingface.co/spaces/edag07/astrotutor-demo) *(Public, ZeroGPU Free → Private `S3 v1.1`)* | [space/app.py](space/app.py) | `S3 v1.1` canlı sohbet arayüzü (`@spaces.GPU`, `TextIteratorStreamer`, ayarlanabilir `repetition_penalty`) |

> **Büyük dosyalar nerede?** Merge edilmiş model ağırlıkları (`3,20 GB`) Hugging Face Hub'da (private depolar), büyük eğitim veri setleri yerelde `data/final/` ve Google Drive (`bitirme/data/final/`) altındadır; GitHub deposunda yalnızca kodlar, değerlendirme dosyaları, kartlar, raporlar ve küçük örnekler (`data/samples/`) yer alır. Vize v1.0 arşivi (53 MB): [Google Drive v1.0](https://drive.google.com/file/d/1XFhiMaWvBgCL82-XzocDW-9LbvpNTjwW/view?usp=sharing).

### Veri Setleri ve Kartlar

| Veri Seti | Kapsam ve Boyut | Amaç | Kart |
| :--- | :--- | :--- | :--- |
| **Domain Corpus v2.0** (İngilizce) | `14.683` doküman (`train 13.223 / val 735 / test 725`), `12,19M` Qwen3 train token + `1,36M` Wiki EN replay (`%10,01`) | CPT (`S0 → S2`) | [DATASET_CARD.md](DATASET_CARD.md) |
| **Instruction Dataset v2.0 & v2.1** (İngilizce) | v2.0: `3.319` (`3.011 / 175 / 133`) · **v2.1:** **`+170` abstention** (`train 3.166 / val 190`, `%9,85` ret, `0` sızıntı) | SFT (`S3 v1.0`, `S3 v1.1`, `S4`) | [INSTRUCTION_CARD.md](INSTRUCTION_CARD.md) |
| **Evaluation Dataset v1.0 & v2.0** (İngilizce) | v1.0: `200` soru · **v2.0:** **`500` soru (`10 × 50`)**, `450` cevaplanabilir + `50` ret (4 alt tür), `0` sızıntı | 6 Sistemli Tam Kör Değerlendirme | [EVAL_CARD.md](EVAL_CARD.md) |

---

## 2. Ana Sonuçlar (`eval_v2.0`, 500 Soru, `rep=1.1` & Tam 57-Ders MMLU)

Tüm otomatik ölçümler (`1.024`-token parçalama perplexity; `lm-eval==0.4.13` 5-shot tam 57-ders İngilizce MMLU, `14.042` soru) ve `4 × 500 = 2.000` cevap (`enable_thinking=False`, `do_sample=False`, `max_new_tokens=512`, `repetition_penalty=1.1`, `eos_token_id=<|im_end|>`) birebir aynı ayarlarla üretilmiş; sistem adları gizlenerek tam kör puanlanmış ([puanlama_v2_dolu.csv](eval/puanlama_v2_dolu.csv)) ve `1.000` tekrarlı eşli bootstrap (`seed=42`) ile analiz edilmiştir:

| Sistem | Alan PPL ↓ | Genel PPL ↓ | MMLU (57 Ders) ↑ | MMLU Astro ↑ | 450 Cevap. Doğr. ↑ | 450 Cevap. Kaps. ↑ | 450 Uydurma ↓ | Aşırı Ret (`450`) ↓ | 50 Ret (`dogru_ret`) ↑ | 500 Genel Doğr. ↑ | `<\|im_end\|>` Durma ↑ | MCQ JSON ↑ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S0`** (`Qwen3-1.7B-Base`) | `9,3041` | `10,4401` | `%62,65` | `%72,37` | — | — | — | — | — | — | — | — |
| **`S2`** (`Domain Base v1.0`) | **`8,7685`** | **`10,1922`** | **`%63,02`** | `%73,68` | — | — | — | — | — | — | — | — |
| **`S1`** (`Qwen3-1.7B`) | — | — | `%60,30` | `%70,39` | **`2,958`** | **`3,100`** | **`%55,33`** | `%0,00` | `%30,0` | **`2,876`** | `%51,4` | `8/50` |
| **`S3 v1.0`** (`CPT+SFT v2.0`) | — | — | `%62,89` | **`%74,34`** | `2,416` | `2,909` | `%73,11` | `%0,00` | `%58,0` | `2,472` | `%99,8` | **`50/50`** |
| **`S3 v1.1`** (`CPT+SFT v2.1`) | — | — | `%62,56` | `%73,03` | `2,442` | `2,889` | `%71,33` | **`%0,00`** | `%78,0` | `2,524` | **`%100,0`** | **`50/50`** |
| **`S4`** (`CPT'siz+SFT v2.1`) | — | — | `%62,63` | `%72,37` | `2,471` | `2,904` | `%71,11` | **`%0,00`** | **`%80,0`** | `2,578` | `%99,8` | `49/50` |

### Temel Bilimsel Bulgular (1.000 Tekrarlı Eşli Bootstrap)

1. **`+170` Abstention ("Bilmiyorum") Verisinin Etkisi (`S3 v1.1` vs `S3 v1.0`):**
   - 50 ret sorusunda doğru ret başarımı **`%58,0 → %78,0`** (**`+20,0` puan**, `%95 GA [+6,0, +34,0]`, **`p = 0,0060 *`**) sıçradı: `live_or_private_data` **`%100,0` (`12/12`)**, `unknowable_astronomy` **`%100,0` (`8/8`)**, `pure_out_of_domain` **`%92,3` (`12/13`; `S1: %0,0`)**, `false_premise` `%41,2` (`7/17`; `S1: %5,9`).
   - **Aşırı ret (`asiri_ret`) = `%0,00` (`0 / 450`):** Geçerli astronomi sorularında hiçbir gereksiz ret oluşmadı ve temiz `<|im_end|>` durma **`500/500 (%100,0)`** oldu.
2. **Kontrollü CPT Ablation (`S3 v1.1` [CPT+SFT] vs `S4` [CPT'siz SFT]):**
   - **Dil modellemesi ve çoktan seçmeli alan bilgisi:** CPT, alan perplexity'sini `-0,5356` (`-%5,76`) düşürdü ve **MMLU Astronomy**'yi ham `S0`/CPT'siz `S4` (`%72,37`) düzeyinden `S2` (`%73,68`), `S3 v1.1` (`%73,03`, `+0,66` puan) ve `S3 v1.0` (`%74,34`, `+1,97` puan) düzeyine çıkardı (sıfır katastrofik unutma).
   - **Açık uçlu 500 soru:** `S3 v1.1` ile `S4` arasında istatistiksel olarak anlamlı fark yoktur (`450` Doğruluk `2,442 vs 2,471`, `p = 0,5300 ns`; Uydurma `%71,33 vs %71,11`, `p = 0,9840 ns`). Temiz durma, MCQ JSON ve kapsam reddi kazanımlarının ana kaynağı **SFT**'dir; `13,55M` token'lık `r=32` LoRA CPT açık uçlu doğrulukta tek başına istatistiksel fark oluşturacak ölçeğin altındadır.
3. **`repetition_penalty = 1.0` vs `1.1` Ödünleşimi (`EVAL_001..200` Kontrollü Deneyi):**
   - `v1.0` (`rep=1.0`, `200` soru) değerlendirmesinde `S3 v1.0`, `S1`'i açık uçlu doğrulukta geçmişti (`3,19 vs 3,02` [182 ana] / `3,25 vs 2,96` [200 tüm, `p < 0,001 *`], uydurma `%45,0 vs %56,5`).
   - Aynı `S3 v1.0` modelinde `rep=1.0 → 1.1` geçişi tekrar döngülerini **`20 → 1 (-%95)`** düşürüp EOS durmasını `%91,5 → %99,5` (`p < 0,001 *`) çıkarırken, 182 cevaplanabilir soruda doğruluğu **`3,187 → 2,511` (`-0,676`, `p < 0,001 *`)** düşürdü; aynı sorularda `S1` sabit kaldı (`3,022 → 3,038`, `p = 0,8420 ns`). Kök neden: Hugging Face `RepetitionPenaltyLogitsProcessor` prompt/pasaj token'larını da cezalandırarak yumuşak logitli LoRA-SFT modellerinde olgusal kaymaya yol açmaktadır. Canlı demo Space'te bu nedenle varsayılan **`repetition_penalty = 1.05`** (ayarlanabilir `1.00–1.15`) kullanılmaktadır.

Ayrıntılı raporlar: [reports/final_results_v2.md](reports/final_results_v2.md) · [reports/error_analysis_v2.md](reports/error_analysis_v2.md) · [eval/sonuclar_v2.json](eval/sonuclar_v2.json) *(v1.0 arşivi: [reports/final_results.md](reports/final_results.md), [eval/sonuclar.json](eval/sonuclar.json))*.

---

## 3. Grafikler (300 DPI)

### 6 Sistemli Genel Kıyaslama (MMLU & Davranış Disiplini)
![6 Sistemli MMLU ve Davranış Kontrolü](reports/figures/v2_six_system_mmlu_and_eval.png)

### 50 Ret Sorusunun 4 Alt Türe Göre Kırılımı (`+170` Abstention Etkisi)
![50 Ret Sorusunun 4 Alt Türe Göre Başarımı](reports/figures/v2_refusal_4subtypes.png)

### CPT Ablation Eğrisi (`S3 v1.1` vs `S4`) ve Eşli Bootstrap Güven Aralıkları
![CPT Ablation Loss Eğrisi ve Eşli Bootstrap GA](reports/figures/v2_sft_ablation_loss_curve.png)

### 10 Görev Türü × 50 Soru Detaylı Kırılım (`eval_v2.0`, `rep=1.1`)
![10 Görev Türü Performans Kırılımı](reports/figures/v2_task_breakdown_10x50.png)

### `repetition_penalty = 1.0` vs `1.1` Kontrollü Karşılaştırması (`EVAL_001..200`)
![repetition_penalty 1.0 vs 1.1 Ödünleşimi](reports/figures/v2_rep_penalty_tradeoff.png)

### Temel CPT (`S0 → S2`) ve İlk SFT (`v1 → v2.1` `<|im_end|>` Düzeltmesi) Eğrileri
![CPT Loss Eğrisi ve Test Perplexity](reports/figures/cpt_loss_curve.png)

![SFT v1 vs v2.1 Loss Eğrisi](reports/figures/sft_loss_curve.png)

---

## 4. Depo Yapısı

```text
AstroTutor-AI/
├── README.md                     Proje özeti, 6 sistemli sonuçlar, HF bağlantıları ve 300-DPI grafikler
├── DATASET_CARD.md               Domain Corpus v2.0 veri kartı (14.683 İngilizce doküman)
├── INSTRUCTION_CARD.md           Instruction Dataset v2.0 & v2.1 (+170 abstention) veri kartı
├── EVAL_CARD.md                  Evaluation Dataset v1.0 (200) & v2.0 (500, 10x50) değerlendirme kartı
├── experiments.md                Tarihli uçtan uca deney ve karar günlüğü (Vize + Final + Revizyon)
├── requirements.txt              Sabit kütüphane sürümleri
├── config.yaml                   Veri hazırlama yolları, eşikler ve seed=42 yapılandırması
├── space/                        Hugging Face Gradio Space uygulaması (edag07/astrotutor-demo, ZeroGPU Free)
│   ├── app.py                    S3 v1.1 akışlı (TextIteratorStreamer) Gradio arayüzü (varsayılan rep=1.05)
│   ├── requirements.txt          Space bağımlılıkları
│   └── README.md                 HF Space YAML metadata ve kurulum açıklaması
├── eval/
│   ├── eval_v1.0.jsonl / eval_v2.0.jsonl           200 (v1.0) ve 500 (v2.0, 10x50) kilitli değerlendirme setleri
│   ├── eval_v2_additions.jsonl                     300 yeni v2.0 sorusu (268 corpus_test + 32 elle_yazildi_v2)
│   ├── cevaplar_S1.jsonl / cevaplar_S3.jsonl       v1.0 (200 soru, rep=1.0) cevapları
│   ├── cevaplar_v2_{S1,S3_v1.0,S3_v1.1,S4}.jsonl   v2.0 (4 x 500 = 2.000 soru, rep=1.1) cevapları
│   ├── puanlama_dolu.csv / anahtar.csv             v1.0 (400 satır) onaylı kör puanlama & anahtar
│   ├── puanlama_v2_dolu.csv / anahtar_v2.csv       v2.0 (2.000 satır) onaylı kör puanlama & anahtar
│   ├── sonuclar.json / sonuclar_v2_mmlu.json       v1.0 & v2.0 otomatik PPL/MMLU metrikleri
│   └── sonuclar_v2.json                            6 sistemli birleşik nihai analiz ve bootstrap JSON'u
├── notebooks/
│   ├── 01_corpus_exploration.ipynb                 Vize keşifsel veri analizi
│   ├── 02..09_final_...ipynb                       Final v1.0 (S0, S1, CPT, S2, SFT, S3, step=0, demo)
│   ├── 10a_sft_v2_1_S3_v1_1.ipynb                  Revizyon Adım 3a: S3 v1.1 (S2 + SFT v2.1) eğitim & merge
│   ├── 10b_sft_v2_1_S4_ablation.ipynb              Revizyon Adım 3b: S4 (S0 CPT'siz + SFT v2.1) ablation & merge
│   ├── 11a_eval_v2_S3v1_1_and_S4.ipynb             Revizyon Adım 4a: S3 v1.1 & S4 500 cevap (rep=1.1) + MMLU
│   └── 11b_eval_v2_S3v1_0_and_S1.ipynb             Revizyon Adım 4b: S3 v1.0 & S1 500 cevap (rep=1.1)
├── scripts/
│   ├── 01_download.py ... 20_generate_figures.py   Vize & Final v1.0 uçtan uca pipeline
│   ├── 21_build_eval_v2.py                         500 soruluk eval_v2.0 birleştirme ve 15/15 sızıntı denetimi
│   ├── 22_build_instruction_v2_1.py                +170 abstention örneği ile Instruction v2.1 (12/12 [OK])
│   ├── 23_prepare_scoring_v2.py                    2.000 satırlık kör puanlama tablosu ve gizli anahtar üretimi
│   ├── 24_analyze_results_v2.py                    6 sistemli analiz, 1.000 eşli bootstrap & rep=1.0 vs 1.1
│   └── 25_generate_figures_v2.py                   5 adet 300-DPI v2.0 rapor/sunum grafiği üreticisi
├── reports/
│   ├── final_results_v2.md / error_analysis_v2.md  6 sistemli nihai rapor ve S3 v1.1 hata analizi
│   ├── eval_v2.0_report.md / instruction_v2.1_report.md / blind_review_v2_for_eda.md
│   ├── model_cards/                                4 HF Model Card (S2, S3 v1.0, S3 v1.1, S4)
│   └── figures/                                    Vize + Final v1.0 + Revizyon v2.0 300-DPI grafikleri
└── data/samples/                                   Her veri setinden küçük temsili örnekler
```

---

## 5. Kurulum ve Tekrar Üretilebilirlik

```bash
python -m venv .venv
.venv\Scripts\activate              # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 6 sistemli v2.0 istatistiksel analiz ve 1.000 tekrarlı eşli bootstrap
python scripts/24_analyze_results_v2.py

# 5 adet 300-DPI v2.0 rapor/sunum grafiğini yeniden üret
python scripts/25_generate_figures_v2.py
```

GPU eğitim ve değerlendirme defterleri (`notebooks/02..11b`) tek Tesla T4 GPU (`fp16=True`, `bf16=False`) ve sabit sürümlerle (`transformers==5.22.1`, `trl==1.17.1`, `peft==0.21.2`, `datasets==5.1.0`, `accelerate==1.15.0`, `lm-eval==0.4.13`) çalışır; `HF_TOKEN` yalnız Secrets üzerinden okunur.

---

## 6. Lisans ve Etik

- **Temel model:** `Qwen/Qwen3-1.7B-Base` (**Apache 2.0**).
- **Veri ve türev modeller:** Veri setleri akademik, ticari olmayan amaçla hazırlanmıştır. **OpenStax Astronomy 2e (`CC BY-NC-SA 4.0`)** ve **Wikipedia / Stack Exchange (`CC BY-SA 3.0 / 4.0`)** kısıtları nedeniyle eğitilen tüm model ağırlıkları Hugging Face Hub'da (`astrotutor-sdu`) **private** olarak barındırılmaktadır; canlı demo Space ([`edag07/astrotutor-demo`](https://huggingface.co/spaces/edag07/astrotutor-demo), Public, ZeroGPU Free) ağırlıkları dışarı açmadan yalnızca `HF_TOKEN` (Read) sırrı üzerinden çıkarım sunar.
- **Şeffaflık ve gizlilik:** `0` PII; `400` (v1.0) ve `2.000` (v2.0) satırlık tam kör ön puanlamada yapay zekâ desteği, üslup kaynaklı körlük sınırı (`S1` vs `S3/S4`), kalibrasyon düzeltmeleri ve nihai insan onayı [EVAL_CARD.md](EVAL_CARD.md) içinde şeffaf biçimde belgelenmiştir.
