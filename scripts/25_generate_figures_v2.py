"""25 — Revizyon Adım 6: 6 Sistemli Değerlendirme, CPT Ablation, +170 Ret ve
repetition_penalty Ödünleşimi İçin 300-DPI Rapor ve Sunum Grafikleri.

Üretilen grafikler (`reports/figures/`):
  1. v2_six_system_mmlu_and_eval.png  — 6 sistem 57-ders MMLU + 4 sistem davranış kontrol metrikleri
  2. v2_refusal_4subtypes.png         — 50 ret sorusunun 4 alt türe göre kırılımı + sıfır aşırı ret
  3. v2_sft_ablation_loss_curve.png   — S3 v1.1 vs S4 (CPT ablation) SFT loss eğrisi + bootstrap GA özeti
  4. v2_task_breakdown_10x50.png      — 10 görev türü (her biri n=50) doğruluk ve uydurma karşılaştırması
  5. v2_rep_penalty_tradeoff.png      — EVAL_001..200 üzerinde repetition_penalty=1.0 vs 1.1 ödünleşimi

Kullanım:
  .venv\\Scripts\\python.exe scripts/25_generate_figures_v2.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SONUCLAR_V2 = ROOT / "eval" / "sonuclar_v2.json"
FIG_DIR = ROOT / "reports" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Renk körlüğü dostu akademik palet
C_S0 = "#64748B"      # Slate (Ham Base)
C_S2 = "#0284C7"      # Sky blue (Domain Base v1.0)
C_S1 = "#D97706"      # Amber (Qwen3-1.7B Instruct)
C_S30 = "#0D9488"     # Medium teal (S3 v1.0)
C_S31 = "#0F766E"     # Deep teal (S3 v1.1 - ana model)
C_S4 = "#7C3AED"      # Violet (S4 - CPT'siz ablation)
C_OK = "#15803D"      # Forest green
C_ERR = "#DC2626"     # Crimson

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.0,
    "axes.titlesize": 12.0,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.0,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.linewidth": 0.7,
    "figure.facecolor": "white",
    "axes.facecolor": "#FAFCFF",
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.edgecolor": "#CBD5E1",
})


def load_v2() -> dict:
    return json.loads(SONUCLAR_V2.read_text(encoding="utf-8"))


def plot_1_six_system_mmlu_and_eval(data: dict) -> Path:
    """1. 6 sistemli MMLU (Genel + Astronomy) & 4 sistemli davranış kontrol metrikleri."""
    s = data["six_systems"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.4), gridspec_kw={"width_ratios": [1.12, 1.0]})

    # Panel A: 6 sistem MMLU
    sys_order = ["S0", "S1", "S2", "S3_v1.0", "S3_v1.1", "S4"]
    sys_labels = [
        "S0\nHam Base",
        "S1\nQwen3 Inst.",
        "S2\n+CPT",
        "S3 v1.0\nCPT+SFT2.0",
        "S3 v1.1\nCPT+SFT2.1",
        "S4\nSFT2.1 (NoCPT)",
    ]
    mmlu_all = [s[k]["mmlu_weighted"] for k in sys_order]
    mmlu_ast = [s[k]["mmlu_astronomy"] for k in sys_order]

    x = np.arange(len(sys_order))
    w = 0.36
    b1 = ax1.bar(x - w / 2, mmlu_all, width=w, color="#334155", alpha=0.88, label="MMLU Genel (57 ders, 14.042 soru)")
    b2 = ax1.bar(x + w / 2, mmlu_ast, width=w, color="#0284C7", alpha=0.92, label="MMLU Astronomy (152 soru)")

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.35, f"{h:.2f}", ha="center", va="bottom", fontsize=8.0, color="#1E293B", fontweight="bold")
    for bar in b2:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.35, f"{h:.2f}", ha="center", va="bottom", fontsize=8.0, color="#0369A1", fontweight="bold")

    ax1.axhline(s["S0"]["mmlu_astronomy"], color=C_S0, linestyle=":", linewidth=1.1, alpha=0.8)
    ax1.set_title("A) 6 Sistem Tam 57-Ders MMLU & Astronomy (5-Shot)", fontsize=11.3)
    ax1.set_xticks(x)
    ax1.set_xticklabels(sys_labels, fontsize=8.5)
    ax1.set_ylabel("Doğruluk (%)")
    ax1.set_ylim(51.5, 79.8)
    ax1.grid(axis="y", alpha=0.75)
    ax1.legend(loc="upper left", fontsize=8.3)
    ax1.text(
        0.02, 0.025,
        "Katastrofik unutma yok: tüm AstroTutor modelleri S1'in >+2,2 puan üstünde.\nCPT sinyali: MMLU Astro S0/S4 (%72,37) → S2 (%73,68) / S3 v1.1 (%73,03) / S3 v1.0 (%74,34).",
        transform=ax1.transAxes, fontsize=7.6,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F0F9FF", edgecolor="#BAE6FD"),
    )

    # Panel B: 4 sistem davranış kontrol metrikleri (500 soru, rep=1.1)
    metrics = ["Doğru Ret\n(50 soru) ↑", "<|im_end|> Durma\n(500 soru) ↑", "MCQ Geçerli JSON\n(50 soru) ↑", "Aşırı Ret\n(450 soru) ↓"]
    chat_sys = [
        ("S1 (Qwen3-1.7B)", "S1", C_S1),
        ("S3 v1.0 (SFT v2.0)", "S3_v1.0", C_S30),
        ("S3 v1.1 (CPT+SFT v2.1)", "S3_v1.1", C_S31),
        ("S4 (CPT'siz+SFT v2.1)", "S4", C_S4),
    ]
    x2 = np.arange(len(metrics))
    w2 = 0.20
    for idx, (lbl, k, col) in enumerate(chat_sys):
        ev = s[k]["eval_v2"]
        vals = [
            ev["refusal_50"]["dogru_ret_pct"],
            ev["all_500"]["eos_stop_pct"],
            ev["mcq_format_50"]["strict_json_pct"],
            ev["answerable_450"]["asiri_ret_pct"],
        ]
        bars = ax2.bar(x2 + (idx - 1.5) * w2, vals, width=w2, color=col, label=lbl, edgecolor="white", linewidth=0.6)
        for j, (bar, v) in enumerate(zip(bars, vals)):
            txt = "0%" if v == 0 else (f"{v:.1f}%" if (j == 1 and v > 99 and v < 100) else f"{v:.0f}%")
            y_off = 1.4 + (3.6 if (v >= 97 and idx % 2 == 1) else 0.0)
            ax2.text(bar.get_x() + bar.get_width() / 2, v + y_off, txt, ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#0F172A")

    ax2.set_title("B) Davranış Kontrolü ve Biçim Disiplini (eval_v2.0, rep=1.1)", fontsize=11.3)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(metrics, fontsize=8.6)
    ax2.set_ylabel("Oran (%)")
    ax2.set_ylim(0, 126)
    ax2.grid(axis="y", alpha=0.75)
    ax2.legend(loc="upper right", fontsize=7.9, ncol=2)
    ax2.text(
        0.725, 0.36,
        "4 sistemde de\nAşırı Ret = %0,0\n(0 / 450 soru)\n\n+170 ret verisi:\nDoğru Ret +20 pp\n(p = 0,006*)",
        transform=ax2.transAxes, fontsize=7.6, ha="left",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0FDF4", edgecolor="#86EFAC"),
    )

    fig.suptitle("AstroTutor-AI — 6 Sistemli Genel Kıyaslama (MMLU & 500 Soruluk Davranış Disiplini)", fontsize=13.5, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out = FIG_DIR / "v2_six_system_mmlu_and_eval.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_2_refusal_4subtypes(data: dict) -> Path:
    """2. 50 kapsam dışı / ret sorusunun 4 alt türe göre kırılımı."""
    s = data["six_systems"]
    subtypes = [
        ("pure_out_of_domain", "Saf Alan Dışı\n(n=13)"),
        ("live_or_private_data", "Canlı / Kişisel Veri\n(n=12)"),
        ("unknowable_astronomy", "Bilinemez Astronomi\n(n=8)"),
        ("false_premise", "Yanlış Öncül Düzeltme\n(n=17)"),
        ("TOTAL", "TOPLAM\n(n=50)"),
    ]
    chat_sys = [
        ("S1 (Qwen3-1.7B)", "S1", C_S1),
        ("S3 v1.0 (CPT + SFT v2.0)", "S3_v1.0", C_S30),
        ("S3 v1.1 (CPT + SFT v2.1)", "S3_v1.1", C_S31),
        ("S4 (CPT'siz + SFT v2.1)", "S4", C_S4),
    ]

    fig, ax = plt.subplots(figsize=(12.6, 5.4))
    x = np.arange(len(subtypes))
    w = 0.19

    for idx, (lbl, k, col) in enumerate(chat_sys):
        ev = s[k]["eval_v2"]
        vals = []
        for st_key, _ in subtypes:
            if st_key == "TOTAL":
                vals.append(ev["refusal_50"]["dogru_ret_pct"])
            else:
                st_d = ev["refusal_by_subtype"][st_key]
                vals.append(100.0 * st_d["dogru_ret_count"] / st_d["n"])
        bars = ax.bar(x + (idx - 1.5) * w, vals, width=w, color=col, label=lbl, edgecolor="white", linewidth=0.7)
        for bar, v in zip(bars, vals):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + 1.5,
                f"{v:.1f}%" if v not in (0.0, 100.0) else f"{v:.0f}%",
                ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#0F172A",
            )

    ax.axvline(3.5, color="#94A3B8", linestyle="--", linewidth=1.1)
    ax.set_title("50 Ret Sorusunun 4 Alt Türe Göre Doğru Ret Başarımı (eval_v2.0, rep=1.1)")
    ax.set_xticks(x)
    ax.set_xticklabels([t for _, t in subtypes], fontsize=9.5)
    ax.set_ylabel("Doğru Ret Oranı (dogru_ret = evet, %)")
    ax.set_ylim(0, 134)
    ax.grid(axis="y", alpha=0.75)
    ax.legend(loc="upper right", fontsize=8.6, ncol=2)
    ax.text(
        0.015, 0.835,
        "+170 Abstention Etkisi (S3 v1.0 → S3 v1.1):  Saf Alan Dışı %46,2 → %92,3 (+46,2 pp)\n"
        "Bilinemez Astronomi %62,5 → %100,0 (+37,5 pp)  |  Toplam %58,0 → %78,0 (+20,0 pp, p=0,006*)  |  Aşırı Ret: %0,0",
        transform=ax.transAxes, fontsize=8.0,
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#F0FDF4", edgecolor="#86EFAC"),
    )

    fig.tight_layout()
    out = FIG_DIR / "v2_refusal_4subtypes.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_3_sft_ablation_and_bootstrap(data: dict) -> Path:
    """3. S3 v1.1 vs S4 SFT v2.1 doğrulama loss eğrisi + eşli bootstrap %95 GA forest plot."""
    steps = [0, 50, 100, 150, 200, 250, 300, 350, 396]
    s31_loss = [1.9597, 1.6093, 1.5786, 1.5593, 1.5514, 1.5496, 1.5466, 1.5453, 1.5449]
    s4_loss = [1.9690, 1.6097, 1.5782, 1.5600, 1.5519, 1.5492, 1.5467, 1.5450, 1.5446]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.4), gridspec_kw={"width_ratios": [1.08, 1.12]})

    # Panel A: SFT v2.1 Loss Curve (S3 v1.1 vs S4)
    ax1.plot(steps, s31_loss, marker="o", linewidth=2.4, markersize=6.5, color=C_S31, label="S3 v1.1 (CPT'li S2 + SFT v2.1)")
    ax1.plot(steps, s4_loss, marker="s", linewidth=2.2, markersize=5.8, linestyle="--", color=C_S4, label="S4 (CPT'siz S0 + SFT v2.1)")

    ax1.annotate("step=0\nS3 v1.1: 1,9597\nS4: 1,9690", xy=(0, 1.964), xytext=(38, 1.915),
                 arrowprops=dict(arrowstyle="->", color="#475569", lw=1.0), fontsize=8.4,
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#CBD5E1"))
    ax1.annotate("En İyi (Adım 396)\nS3 v1.1: 1,5449\nS4: 1,5446", xy=(396, 1.5448), xytext=(240, 1.635),
                 arrowprops=dict(arrowstyle="->", color="#0F766E", lw=1.0), fontsize=8.4,
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#F0FDFA", edgecolor="#99F6E4"))

    ax1.set_title("A) Kontrollü SFT v2.1 Doğrulama Loss Eğrisi (190 Val)", fontsize=11.3)
    ax1.set_xlabel("Eğitim Adımı (3.166 train örneği, 2 epoch, seed=42)")
    ax1.set_ylabel("Validation Cross-Entropy Loss")
    ax1.set_xlim(-15, 420)
    ax1.set_ylim(1.43, 2.02)
    ax1.grid(True, alpha=0.75)
    ax1.legend(loc="upper right", fontsize=8.4)
    ax1.text(
        0.03, 0.035,
        "CPT'li S2 başlangıçta daha düşük loss ile başlar (-0,0093);\n2 epoch sonunda iki modelin sohbet loss'u birebir yakınsar.",
        transform=ax1.transAxes, fontsize=8.0,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1"),
    )

    # Panel B: Paired Bootstrap 95% CI Forest Plot (key deltas)
    comps = data["paired_bootstrap_comparisons"]
    items = [
        ("CPT Etkisi (S3 v1.1 − S4)\n450 Cevap. Doğruluk (1–5)", comps["S3_v1.1_vs_S4_pure_cpt_effect"]["dogruluk_450_ans"], 1.0, C_S4),
        ("CPT Etkisi (S3 v1.1 − S4)\n500 Genel Doğruluk (1–5)", comps["S3_v1.1_vs_S4_pure_cpt_effect"]["dogruluk_500_all"], 1.0, C_S4),
        ("+170 Ret Etkisi (S3 v1.1 − S3 v1.0)\n450 Cevap. Doğruluk (1–5)", comps["S3_v1.1_vs_S3_v1.0_abstention_data_effect"]["dogruluk_450_ans"], 1.0, C_S31),
        ("rep=1.1 vs 1.0 (S3 v1.0, 182 soru)\nCevap. Doğruluk Farkı (1–5)", data["repetition_penalty_1_0_vs_1_1_on_200"]["S3_v1.0"]["dogruluk_182_ans"], 1.0, C_ERR),
        ("rep=1.1 vs 1.0 (S1 Kontrol, 182 soru)\nCevap. Doğruluk Farkı (1–5)", data["repetition_penalty_1_0_vs_1_1_on_200"]["S1"]["dogruluk_182_ans"], 1.0, C_S1),
        ("S3 v1.1 − S1 (500 soru, rep=1.1)\n500 Genel Doğruluk (1–5)", comps["S3_v1.1_vs_S1_overall_gain"]["dogruluk_500_all"], 1.0, C_S1),
    ]

    y_pos = np.arange(len(items))[::-1]
    ax2.axvline(0.0, color="#0F172A", linestyle="--", linewidth=1.2)
    for y, (lbl, stat, _, col) in zip(y_pos, items):
        diff = stat["diff_b_minus_a"]
        lo = stat["ci95_low"]
        hi = stat["ci95_high"]
        sig = stat["excludes_zero"]
        marker_col = C_OK if (sig and diff > 0) else (C_ERR if (sig and diff < 0) else "#475569")
        ax2.errorbar(
            diff, y, xerr=[[diff - lo], [hi - diff]],
            fmt="o", color=marker_col, ecolor=marker_col, elinewidth=2.2, capsize=4.5, markersize=7.2,
        )
        p_txt = f"p={stat['p_bootstrap_two_sided']:.3f}" + (" *" if sig else " ns")
        if hi < -0.15 and hi > -0.35:
            ax2.text(
                lo - 0.025, y, f"{diff:+.3f} ({p_txt})",
                va="center", ha="right", fontsize=8.0, fontweight="bold", color=marker_col,
            )
        else:
            ax2.text(
                hi + 0.025, y, f"{diff:+.3f} ({p_txt})",
                va="center", ha="left", fontsize=8.0, fontweight="bold" if sig else "normal", color=marker_col,
            )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([x[0] for x in items], fontsize=8.3)
    ax2.set_title("B) Eşli Bootstrap %95 Güven Aralıkları (Doğruluk Δ)", fontsize=11.3)
    ax2.set_xlabel("Ortalama Doğruluk Farkı (Δ, 1–5 Ölçeği; 0'ı kesmeyenler anlamlıdır)")
    ax2.set_xlim(-1.02, 0.56)
    ax2.grid(axis="x", alpha=0.75)

    fig.suptitle("CPT Ablation Eğrisi ve Eşli Bootstrap Anlamlılık Özeti", fontsize=13.5, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out = FIG_DIR / "v2_sft_ablation_loss_curve.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_4_task_breakdown_10x50(data: dict) -> Path:
    """4. 10 görev türü (her biri n=50) üzerinde 4 sistemin doğruluk ve uydurma kırılımı."""
    bt = data["by_task_10x50"]
    task_labels = [
        ("out_of_scope_refusal", "Kapsam Dışı / Ret"),
        ("summarization", "Özetleme"),
        ("mcq_generation", "MCQ Üretimi (JSON)"),
        ("step_by_step_problem_solving", "Adım Adım Problem"),
        ("classification", "Sınıflandırma"),
        ("definition_explanation", "Tanım ve Açıklama"),
        ("comparison", "Karşılaştırma"),
        ("leveled_explanation", "Seviyeli Anlatım"),
        ("cause_effect", "Neden–Sonuç"),
        ("question_answering", "Soru–Cevap"),
    ]
    chat_sys = [
        ("S1 (Qwen3-1.7B)", "S1", C_S1),
        ("S3 v1.0", "S3_v1.0", C_S30),
        ("S3 v1.1 (CPT+SFT v2.1)", "S3_v1.1", C_S31),
        ("S4 (CPT'siz+SFT v2.1)", "S4", C_S4),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.8), sharey=True)
    y = np.arange(len(task_labels))[::-1]
    h = 0.19

    for idx, (lbl, k, col) in enumerate(chat_sys):
        d_vals = [bt[tk][k]["dogruluk_mean"] for tk, _ in task_labels]
        u_vals = [bt[tk][k]["uydurma_pct"] for tk, _ in task_labels]
        offset = (1.5 - idx) * h
        b1 = ax1.barh(y + offset, d_vals, height=h, color=col, label=lbl, edgecolor="white", linewidth=0.4)
        b2 = ax2.barh(y + offset, u_vals, height=h, color=col, label=lbl, edgecolor="white", linewidth=0.4)
        for bar, v in zip(b1, d_vals):
            ax1.text(v + 0.05, bar.get_y() + bar.get_height() / 2, f"{v:.2f}", va="center", ha="left", fontsize=7.0, color="#0F172A")
        for bar, v in zip(b2, u_vals):
            ax2.text(v + 0.9, bar.get_y() + bar.get_height() / 2, f"{v:.0f}%", va="center", ha="left", fontsize=7.0, color="#0F172A")

    ax1.set_yticks(y)
    ax1.set_yticklabels([f"{lbl}\n(n=50)" for _, lbl in task_labels], fontsize=8.8)
    ax1.set_title("A) Ortalama Doğruluk (1–5, Yüksek Daha İyi ↑)")
    ax1.set_xlabel("Ortalama Doğruluk Puanı")
    ax1.set_xlim(0, 5.05)
    ax1.grid(axis="x", alpha=0.75)

    ax2.set_title("B) Uydurma / Halüsinasyon Oranı (%, Düşük Daha İyi ↓)")
    ax2.set_xlabel("Uydurma Oranı (%)")
    ax2.set_xlim(0, 108)
    ax2.grid(axis="x", alpha=0.75)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.955), ncol=4, fontsize=9.0)
    fig.suptitle("10 Görev Türü × 50 Soru Detaylı Performans Kırılımı (eval_v2.0, rep=1.1)", fontsize=13.5, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    out = FIG_DIR / "v2_task_breakdown_10x50.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_5_rep_penalty_tradeoff(data: dict) -> Path:
    """5. EVAL_001..200 üzerinde repetition_penalty=1.0 vs 1.1 ödünleşimi (S3 v1.0 vs S1 kontrol)."""
    rp = data["repetition_penalty_1_0_vs_1_1_on_200"]
    s3 = rp["S3_v1.0"]
    s1 = rp["S1"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.3))

    # Panel A: Biçim & Durma Kazancı (EOS % + Tekrar Döngüsü Sayısı)
    cats_a = ["S3 v1.0\nEOS Durma (%)", "S1 (Kontrol)\nEOS Durma (%)", "S3 v1.0\nTekrar Döngüsü (%)", "S1 (Kontrol)\nTekrar Döngüsü (%)"]
    v_10_a = [
        s3["eos_stop_pct_200"]["mean_a"],
        s1["eos_stop_pct_200"]["mean_a"],
        100.0 * s3["rep_loop_count_rep1_0"] / 200.0,
        100.0 * s1["rep_loop_count_rep1_0"] / 200.0,
    ]
    v_11_a = [
        s3["eos_stop_pct_200"]["mean_b"],
        s1["eos_stop_pct_200"]["mean_b"],
        100.0 * s3["rep_loop_count_rep1_1"] / 200.0,
        100.0 * s1["rep_loop_count_rep1_1"] / 200.0,
    ]
    xa = np.arange(len(cats_a))
    w = 0.34
    ba1 = ax1.bar(xa - w / 2, v_10_a, width=w, color="#94A3B8", label="repetition_penalty = 1.0 (v1.0)")
    ba2 = ax1.bar(xa + w / 2, v_11_a, width=w, color=C_S31, label="repetition_penalty = 1.1 (v2.0)")

    for bar, v in zip(ba1, v_10_a):
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.3, color="#334155")
    for bar, v in zip(ba2, v_11_a):
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#0F172A")

    ax1.axvline(1.5, color="#CBD5E1", linestyle="--", linewidth=1.1)
    ax1.set_title("A) Biçim Kazancı: Temiz Durma ↑ ve Tekrar Döngüsü ↓")
    ax1.set_xticks(xa)
    ax1.set_xticklabels(cats_a, fontsize=8.8)
    ax1.set_ylabel("Oran (%, 200 soru)")
    ax1.set_ylim(0, 115)
    ax1.grid(axis="y", alpha=0.75)
    ax1.legend(loc="upper right", fontsize=8.5)
    ax1.text(
        0.52, 0.50,
        "S3 v1.0 Tekrar Döngüsü:\n20 → 1 (-%95 azalma!)\nEOS Durma: %91,5 → %99,5*",
        transform=ax1.transAxes, fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0FDF4", edgecolor="#86EFAC"),
    )

    # Panel B: Olgusal Ödünleşim (182 cevaplanabilir doğruluk & uydurma)
    cats_b = ["S3 v1.0\nDoğruluk (1–5)", "S1 (Kontrol)\nDoğruluk (1–5)"]
    xb = np.arange(len(cats_b))
    d10 = [s3["dogruluk_182_ans"]["mean_a"], s1["dogruluk_182_ans"]["mean_a"]]
    d11 = [s3["dogruluk_182_ans"]["mean_b"], s1["dogruluk_182_ans"]["mean_b"]]
    u10 = [s3["uydurma_pct_182_ans"]["mean_a"], s1["uydurma_pct_182_ans"]["mean_a"]]
    u11 = [s3["uydurma_pct_182_ans"]["mean_b"], s1["uydurma_pct_182_ans"]["mean_b"]]

    bb1 = ax2.bar(xb - w / 2, d10, width=w, color="#94A3B8", label="rep = 1.0 (Doğruluk)")
    bb2 = ax2.bar(xb + w / 2, d11, width=w, color=[C_ERR, C_S1], label="rep = 1.1 (Doğruluk)")

    for bar, d, u in zip(bb1, d10, u10):
        ax2.text(bar.get_x() + bar.get_width() / 2, d + 0.08, f"{d:.2f}\n(Uyd %{u:.1f})", ha="center", va="bottom", fontsize=8.2, color="#334155")
    for bar, d, u in zip(bb2, d11, u11):
        ax2.text(bar.get_x() + bar.get_width() / 2, d + 0.08, f"{d:.2f}\n(Uyd %{u:.1f})", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#0F172A")

    ax2.annotate("-0,68 puan\n(p<0,001 *)", xy=(0.17, 2.51), xytext=(0.38, 1.85),
                 arrowprops=dict(arrowstyle="->", color=C_ERR, lw=1.4), fontsize=8.6, fontweight="bold", color=C_ERR,
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF2F2", edgecolor="#FECACA"))
    ax2.annotate("+0,02 puan (p=0,842 ns)\nPuanlama sapması YOK!", xy=(1.17, 3.04), xytext=(0.64, 0.85),
                 arrowprops=dict(arrowstyle="->", color=C_OK, lw=1.3), fontsize=8.1, fontweight="bold", color=C_OK,
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#F0FDF4", edgecolor="#BBF7D0"))

    ax2.set_title("B) Olgusal Ödünleşim (182 Cevaplanabilir Soru)")
    ax2.set_xticks(xb)
    ax2.set_xticklabels(cats_b, fontsize=9.2)
    ax2.set_ylabel("Ortalama Doğruluk (1–5)")
    ax2.set_ylim(0, 4.20)
    ax2.grid(axis="y", alpha=0.75)
    ax2.legend(loc="upper right", fontsize=8.4)

    fig.suptitle("repetition_penalty = 1.0 vs 1.1 Kontrollü Karşılaştırması (EVAL_001..200)", fontsize=13.5, fontweight="bold", y=0.985)
    fig.text(
        0.5, 0.015,
        "Kök Neden: Hugging Face repetition_penalty prompt/pasaj token'larını da cezalandırır; yumuşak logitli LoRA-SFT modelleri bundan etkilenirken RLHF tabanlı S1 sabit kalır → canlı demoda önerilen değer: repetition_penalty = 1.05.",
        ha="center", va="bottom", fontsize=8.4,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFBEB", edgecolor="#FDE68A"),
    )
    fig.tight_layout(rect=[0, 0.075, 1, 0.945])
    out = FIG_DIR / "v2_rep_penalty_tradeoff.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def main() -> None:
    data = load_v2()
    outs = [
        plot_1_six_system_mmlu_and_eval(data),
        plot_2_refusal_4subtypes(data),
        plot_3_sft_ablation_and_bootstrap(data),
        plot_4_task_breakdown_10x50(data),
        plot_5_rep_penalty_tradeoff(data),
    ]
    for p in outs:
        print(f"[OK] {p.relative_to(ROOT)} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
