---
title: AstroTutor-AI
emoji: 🔭
colorFrom: indigo
colorTo: blue
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
pinned: false
license: other
short_description: Astronomy tutor (Qwen3-1.7B CPT + SFT v2.1)
---

# AstroTutor-AI — Space & Astronomy Tutoring Demo (`S3 v1.1`)

Public **ZeroGPU Free** Gradio demo (`edag07/astrotutor-demo`) serving the **private** academic model **`astrotutor-sdu/astrotutor-domain-assistant-v1.1`** (`Qwen/Qwen3-1.7B-Base` + 13.55M-token Astronomy CPT + 3,166-example SFT v2.1 with abstention calibration). Model weights remain 100% private inside `astrotutor-sdu`.

## Required Space Secret (Private Model Access)
Because `astrotutor-sdu/astrotutor-domain-assistant-v1.1` is a **private** academic repository:
1. Open **Space Settings → Variables and secrets**.
2. Add a **New secret** named `HF_TOKEN` containing a Hugging Face **Read** access token from an account with access to `astrotutor-sdu`.
3. *(Optional)* Set a Space variable `MODEL_ID` if you want to switch to another model (default: `astrotutor-sdu/astrotutor-domain-assistant-v1.1`).

## Inference & Hardware Defaults
- **ZeroGPU Free:** Uses `@spaces.GPU(duration=60)` with `TextIteratorStreamer` streaming (`float16` on GPU; automatic CPU `float32` fallback locally when `spaces` is not installed).
- `enable_thinking=False`, `eos_token_id=<|im_end|>` (`151645`)
- `repetition_penalty=1.05` *(adjustable `1.00–1.20` — selected based on our controlled `1.0 vs 1.1` evaluation trade-off)*
