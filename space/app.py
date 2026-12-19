"""AstroTutor-AI — Interactive Gradio Demo for Hugging Face Spaces (ZeroGPU Free).

Serves private `astrotutor-sdu/astrotutor-domain-assistant-v1.1` (S3 v1.1) via
public Gradio Space `edag07/astrotutor-demo` with ZeroGPU (`@spaces.GPU(duration=60)`),
token-by-token streaming (`TextIteratorStreamer`), `enable_thinking=False`,
`<|im_end|>` EOS stop, and thesis-calibrated `repetition_penalty=1.05` (1.00–1.20).

ZeroGPU & Security Guarantees:
  - `spaces` is imported BEFORE `torch` and `transformers`, with clean local fallback.
  - Zero CUDA calls at module import time; weights load once on CPU RAM so each
    `@spaces.GPU` worker inherits them via copy-on-write and transfers fast to GPU.
  - Reads `HF_TOKEN` strictly from Space Secrets / env vars; never prints or logs it.
"""
from __future__ import annotations

import os
from threading import Thread
from typing import Iterator

try:
    import spaces
except ImportError:
    spaces = None

import gradio as gr
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

MODEL_ID = os.environ.get("MODEL_ID", "astrotutor-sdu/astrotutor-domain-assistant-v1.1").strip()
HF_TOKEN = os.environ.get("HF_TOKEN", "").strip() or None

SYSTEM_MESSAGE = (
    "You are AstroTutor, an assistant that helps students learn space and astronomy in English."
)


def _gpu(duration: int = 60):
    """Apply `@spaces.GPU(duration=...)` on HF ZeroGPU, or no-op locally."""
    if spaces is not None:
        return spaces.GPU(duration=duration)
    return lambda fn: fn


# Load tokenizer & model weights onto CPU RAM once at startup (ZERO CUDA calls here!).
_TOKENIZER = None
_MODEL = None
_IM_END_ID = None
_LOAD_ERROR: str | None = None


def _load_model_on_cpu() -> None:
    global _TOKENIZER, _MODEL, _IM_END_ID, _LOAD_ERROR
    if _MODEL is not None or _LOAD_ERROR is not None:
        return

    if HF_TOKEN is None and MODEL_ID.startswith("astrotutor-sdu/"):
        _LOAD_ERROR = (
            "HF_TOKEN secret is missing. Please add a Hugging Face Read token named "
            "`HF_TOKEN` in Space Settings -> Variables and secrets to access the private model."
        )
        return

    try:
        # On ZeroGPU (`spaces is not None`), keep CPU weights in float16 (~3.4 GB) for fast GPU transfer.
        # On pure local CPU without ZeroGPU, use float32 to avoid slow emulated fp16/bf16 matmuls.
        load_dtype = torch.float16 if spaces is not None else torch.float32

        _TOKENIZER = AutoTokenizer.from_pretrained(MODEL_ID, token=HF_TOKEN)
        if _TOKENIZER.pad_token_id is None:
            _TOKENIZER.pad_token = _TOKENIZER.eos_token

        load_kwargs = {
            "token": HF_TOKEN,
            "low_cpu_mem_usage": True,
        }
        try:
            _MODEL = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=load_dtype, **load_kwargs)
        except TypeError:
            _MODEL = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=load_dtype, **load_kwargs)
        _MODEL.eval()

        im_end = _TOKENIZER.convert_tokens_to_ids("<|im_end|>")
        _IM_END_ID = im_end if isinstance(im_end, int) and im_end >= 0 else _TOKENIZER.eos_token_id
    except Exception as exc:
        _LOAD_ERROR = f"Model could not be loaded ({type(exc).__name__}): {exc}"


# Initialize weights on CPU once during Space startup (ZeroGPU-safe: zero CUDA calls)
_load_model_on_cpu()


def _extract_text(content) -> str:
    """Normalize Gradio message content (string or multimodal list) to plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(parts)
    return str(content or "")


def _build_messages(user_message: str, history: list[dict], max_turns: int = 4) -> list[dict]:
    msgs = [{"role": "system", "content": SYSTEM_MESSAGE}]
    # Keep the last few turns to stay comfortably within the 1,024-token SFT training window
    recent = history[-(max_turns * 2) :] if history else []
    for item in recent:
        role = item.get("role")
        text = _extract_text(item.get("content", "")).strip()
        if role in ("user", "assistant") and text:
            msgs.append({"role": role, "content": text})
    msgs.append({"role": "user", "content": user_message.strip()})
    return msgs


@_gpu(duration=60)
def respond(
    message: str,
    history: list[dict],
    repetition_penalty: float,
    max_new_tokens: int,
    temperature: float,
) -> Iterator[str]:
    text = (message or "").strip()
    if not text:
        yield "Please enter a space or astronomy question in English."
        return

    if _MODEL is None and _LOAD_ERROR is None:
        _load_model_on_cpu()
    if _LOAD_ERROR is not None:
        yield f"**Configuration Notice:** {_LOAD_ERROR}"
        return

    use_cuda = torch.cuda.is_available()
    target_device = torch.device("cuda" if use_cuda else "cpu")
    target_dtype = torch.float16 if use_cuda else torch.float32
    cur_param = next(_MODEL.parameters())
    if cur_param.device != target_device or cur_param.dtype != target_dtype:
        _MODEL.to(device=target_device, dtype=target_dtype)

    messages = _build_messages(text, history)
    prompt = _TOKENIZER.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
    inputs = _TOKENIZER(prompt, return_tensors="pt").to(target_device)

    streamer = TextIteratorStreamer(
        _TOKENIZER,
        timeout=45.0,
        skip_prompt=True,
        skip_special_tokens=True,
    )

    gen_kwargs = dict(
        **inputs,
        streamer=streamer,
        max_new_tokens=int(max_new_tokens),
        repetition_penalty=float(repetition_penalty),
        eos_token_id=_IM_END_ID,
        pad_token_id=_TOKENIZER.pad_token_id,
    )
    if float(temperature) > 0.0:
        gen_kwargs["do_sample"] = True
        gen_kwargs["temperature"] = float(temperature)
        gen_kwargs["top_p"] = 0.9
    else:
        gen_kwargs["do_sample"] = False

    gen_error: list[Exception] = []

    def _run_generate() -> None:
        try:
            with torch.inference_mode():
                _MODEL.generate(**gen_kwargs)
        except Exception as exc:
            gen_error.append(exc)
            streamer.end()

    thread = Thread(target=_run_generate, daemon=True)
    thread.start()

    partial = ""
    for chunk in streamer:
        partial += chunk
        yield partial
    thread.join()

    if gen_error:
        yield f"**Generation Error:** {type(gen_error[0]).__name__}: {gen_error[0]}"
        return

    if not partial.strip():
        yield "I could not generate a response for this input. Please rephrase your question."


EXAMPLES = [
    ["Explain what a parsec is in simple terms for a beginner."],
    ["An asteroid orbits the Sun with a semi-major axis of 4 AU. Using Kepler's third law, calculate its orbital period in years step by step."],
    [
        "Read the passage below and generate 1 multiple-choice question with 4 options (A-D) and the correct answer in valid JSON:\n\n"
        "Europa, one of Jupiter's four Galilean moons, has a smooth water-ice crust crisscrossed by reddish fractures. "
        "Magnetic measurements from NASA's Galileo spacecraft provided strong evidence for a global salty liquid ocean beneath its icy shell, heated by tidal flexing from Jupiter's gravity."
    ],
    ["Since blue stars are much cooler than red stars, how do blue supergiants manage to live longer than red dwarfs?"],
    ["Can you give me the exact calendar day, month, and year on which Betelgeuse will explode as a supernova?"],
    ["Can you give me a quick recipe for crispy Turkish borek with spinach and feta?"],
]

DESCRIPTION = """
### 🔭 AstroTutor-AI — Space & Astronomy Learning Assistant (`Domain Assistant v1.1`)
Fine-tuned from **`Qwen/Qwen3-1.7B-Base`** via **Continued Pretraining (13.55M tokens)** + **Supervised Fine-Tuning v2.1 (3,166 English instruction & abstention examples)**.

- **Strengths:** Beginner/intermediate/advanced astronomy explanations, step-by-step physics calculations, strict JSON MCQ generation, honest *"I don't know"* abstention (`0%` over-refusal on 450 astronomy questions), and polite out-of-domain refusal.
- **Language:** English only (`enable_thinking=False`).
- **Academic Note:** Educational assistant only — not a substitute for primary scientific archives, live observatory telemetry, or professional advice.
"""

with gr.Blocks(title="AstroTutor-AI (Domain Assistant v1.1)", theme=gr.themes.Soft(primary_hue="teal", secondary_hue="indigo")) as demo:
    gr.Markdown(DESCRIPTION)

    rep_slider = gr.Slider(
        minimum=1.00,
        maximum=1.20,
        value=1.05,
        step=0.01,
        label="Repetition Penalty (Default: 1.05)",
        info="1.05 balances loop prevention with factual precision (1.10 strongly prevents loops but can slightly penalize repeated prompt terms).",
        render=False,
    )
    tok_slider = gr.Slider(
        minimum=64,
        maximum=512,
        value=384,
        step=32,
        label="Max New Tokens",
        render=False,
    )
    temp_slider = gr.Slider(
        minimum=0.00,
        maximum=0.80,
        value=0.00,
        step=0.05,
        label="Temperature (0 = deterministic greedy)",
        render=False,
    )

    gr.ChatInterface(
        fn=respond,
        type="messages",
        additional_inputs=[rep_slider, tok_slider, temp_slider],
        additional_inputs_accordion="Advanced Generation Settings",
        examples=[[e[0], 1.05, 384, 0.0] for e in EXAMPLES],
        cache_examples=False,
        chatbot=gr.Chatbot(
            type="messages",
            height=460,
            placeholder="Ask an English space or astronomy question, paste a passage for JSON MCQ generation, or test out-of-scope refusal!",
            render=False,
        ),
        textbox=gr.Textbox(
            placeholder="Ask AstroTutor anything about space & astronomy (in English)...",
            container=False,
            scale=7,
            render=False,
        ),
    )

    gr.Markdown(
        "<div style='text-align:center; font-size:0.85em; color:#64748B;'>"
        f"Model: <code>{MODEL_ID}</code> (Private) · Hosted on ZeroGPU Free · "
        "Academic Non-Commercial Demo (CC BY-NC-SA 4.0) · Süleyman Demirel University, Computer Engineering"
        "</div>"
    )


if __name__ == "__main__":
    demo.queue(max_size=20).launch()
