"""20 — Final Dönemi Sunum ve Rapor Grafikleri Üreticisi (300 DPI).

Üretilen grafikler (`reports/figures/`):
  1. cpt_loss_curve.png             — CPT doğrulama loss/PPL eğrisi + S0->S2 test perplexity
  2. sft_loss_curve.png             — SFT v1 vs v2.1 doğrulama loss eğrisi (isteğe bağlı --s2-step0-loss ile)
  3. system_comparison_mmlu_ppl.png — S0–S1–S2–S3 57-ders MMLU, MMLU Astronomy ve alt grup karşılaştırması
  4. blind_eval_s1_vs_s3.png        — 400 satırlık kör değerlendirme ana sonuçları (doğruluk, uydurma, ret, EOS, JSON)
  5. task_breakdown_s1_vs_s3.png    — 10 görev türüne göre S1 vs S3 ortalama doğruluk kırılımı
  6. s3_error_analysis.png          — S3 (dogruluk <= 2) tüm 72 hatanın 5 kök neden kategorisine dağılımı

Kullanım:
  .venv\\Scripts\\python.exe scripts/20_generate_figures.py
  .venv\\Scripts\\python.exe scripts/20_generate_figures.py --s2-step0-loss 2.4512
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
EVAL_DIR = ROOT / "eval"
REPORTS_DIR = ROOT / "reports"
FIG_DIR = REPORTS_DIR / "figures"

# Kurumsal / akademik renk paleti (renk körlüğü dostu)
C_S0 = "#64748B"      # Slate gray (Ham Base)
C_S1 = "#D97706"      # Warm amber (Hazır Instruct)
C_S2 = "#0284C7"      # Deep sky blue (Domain Base)
C_S3 = "#0F766E"      # Deep teal (Domain Assistant)
C_V1 = "#94A3B8"      # Muted gray (SFT v1)
C_ERR = "#DC2626"     # Crimson (Uyarı / Hata)
C_OK = "#15803D"      # Forest green (İyileşme)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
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


def load_data() -> tuple[dict, dict, list[dict]]:
    sonuclar = json.loads((EVAL_DIR / "sonuclar.json").read_text(encoding="utf-8"))
    final_res = json.loads((REPORTS_DIR / "final_results.json").read_text(encoding="utf-8"))
    s3_errs = json.loads((REPORTS_DIR / "s3_error_cases.json").read_text(encoding="utf-8"))
    return sonuclar, final_res, s3_errs


def plot_cpt_loss_curve(sonuclar: dict) -> Path:
    """1. CPT doğrulama eğrisi + S0->S2 test perplexity karşılaştırması."""
    steps = [200, 400, 600, 800, 829]
    eval_loss = [2.1888, 2.1814, 2.1774, 2.1766, 2.1766]
    eval_ppl = [8.9242, 8.8590, 8.8236, 8.8165, 8.8166]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Panel A: CPT Validation Loss Curve
    ax1.plot(steps, eval_loss, marker="o", linewidth=2.5, markersize=7, color=C_S2, label="CPT Doğrulama Loss (300 doküman)")
    ax1.fill_between(steps, eval_loss, min(eval_loss) - 0.004, color=C_S2, alpha=0.08)
    for x, y, p in zip(steps, eval_loss, eval_ppl):
        offset_y = 0.0014 if x != 800 else -0.0024
        va = "bottom" if x != 800 else "top"
        ax1.annotate(
            f"{y:.4f}\n(PPL {p:.2f})",
            xy=(x, y),
            xytext=(x, y + offset_y),
            ha="center",
            va=va,
            fontsize=8.5,
            color="#0F172A",
            fontweight="bold" if x == 829 else "normal",
        )
    ax1.axvline(829, color=C_OK, linestyle=":", linewidth=1.4, label="Final Checkpoint (Adım 829, 1 Epoch)")
    ax1.set_title("A) CPT Doğrulama Loss Eğrisi (S0 → S2)")
    ax1.set_xlabel("Eğitim Adımı (13,55M token, %10,01 Wikipedia Replay)")
    ax1.set_ylabel("Validation Cross-Entropy Loss")
    ax1.set_xlim(150, 890)
    ax1.set_ylim(2.171, 2.195)
    ax1.grid(True, alpha=0.8)
    ax1.legend(loc="upper right", fontsize=8.8)
    ax1.text(
        0.03,
        0.06,
        "Train Loss: 2.1804 → 2.1376 (0 NaN, 256.8 dk)\nProfil: Final Rehberi §9 Şekil 2 (Sağlıklı Eğitim)",
        transform=ax1.transAxes,
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0F9FF", edgecolor="#BAE6FD"),
    )

    # Panel B: S0 vs S2 Held-Out Test Perplexity
    labels = ["Alan Test PPL\n(300 Astronomi Dok.)", "Genel Test PPL\n(300 Wiki EN Makale)"]
    s0_vals = [sonuclar["S0_alan_ppl"], sonuclar["S0_genel_ppl"]]
    s2_vals = [sonuclar["S2_alan_ppl"], sonuclar["S2_genel_ppl"]]
    x = np.arange(len(labels))
    w = 0.34
    b1 = ax2.bar(x - w / 2, s0_vals, width=w, color=C_S0, label="S0 (Qwen3-1.7B-Base)")
    b2 = ax2.bar(x + w / 2, s2_vals, width=w, color=C_S2, label="S2 (Domain Base v1.0)")

    for bar in b1:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.14, f"{h:.2f}", ha="center", va="bottom", fontsize=9.5, color="#334155")
    for bar, d_pct in zip(b2, ["-5.76%", "-2.37%"]):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.14, f"{h:.2f}\n({d_pct})", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=C_OK)

    ax2.set_title("B) Test Perplexity Karşılaştırması (Düşük = İyi)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_ylabel("Perplexity (1024-token parçalama)")
    ax2.set_ylim(0, 12.2)
    ax2.grid(True, axis="y", alpha=0.8)
    ax2.legend(loc="upper left", fontsize=8.8)

    fig.suptitle("AstroTutor-AI — Adım 4 & 5: Sürekli Ön Eğitim (CPT) Sonuçları", fontsize=13.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    out = FIG_DIR / "cpt_loss_curve.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_sft_loss_curve(s2_step0_loss: float | None = None) -> Path:
    """2. SFT v1 vs v2.1 doğrulama loss eğrisi (opsiyonel gerçek S2 step=0 ölçümüyle)."""
    steps = [50, 100, 150, 200, 250, 300, 350, 378]
    v1_eval = [1.6436, 1.6062, 1.5891, 1.5829, 1.5804, 1.5799, 1.5786, 1.5785]
    v2_eval = [1.5857, 1.5529, 1.5362, 1.5308, 1.5287, 1.5282, 1.5270, 1.5270]

    fig, ax = plt.subplots(figsize=(9.8, 5.2))

    if s2_step0_loss is not None:
        x_plot = [0] + steps
        y_v1 = [s2_step0_loss] + v1_eval
        y_v2 = [s2_step0_loss] + v2_eval
    else:
        x_plot = steps
        y_v1 = v1_eval
        y_v2 = v2_eval

    ax.plot(
        x_plot,
        y_v1,
        marker="s",
        linestyle="--",
        linewidth=2.0,
        markersize=6,
        color=C_V1,
        label="Deneme 1 (v1 — lm_head donuk, <|im_end|> durma hatası)",
    )
    ax.plot(
        x_plot,
        y_v2,
        marker="o",
        linewidth=2.7,
        markersize=7,
        color=C_S3,
        label="Deneme 2 (v2.1 — trainable_token_indices, <|im_end|> çözüldü)",
    )
    ax.axvline(378, color=C_OK, linestyle=":", linewidth=1.6, label="En İyi Checkpoint (Adım 378, eval_loss = 1.5270)")

    # Etiketler
    if s2_step0_loss is not None:
        ax.annotate(
            f"S2 Başlangıç (Adım 0)\nloss = {s2_step0_loss:.4f}",
            xy=(0, s2_step0_loss),
            xytext=(24, s2_step0_loss + 0.03),
            arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.2),
            fontsize=9.0,
            fontweight="bold",
            color="#0F172A",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF3C7", edgecolor="#F59E0B"),
        )
        # v2 adım 50 ve 378 etiketleri
        ax.annotate(f"Adım 50: {v2_eval[0]:.4f}\n(-0.3493)", xy=(50, v2_eval[0]), xytext=(68, v2_eval[0] - 0.14),
                    arrowprops=dict(arrowstyle="->", color=C_S3, lw=1.1), fontsize=8.8, color=C_S3, fontweight="bold")
        ax.annotate(f"v2.1 Final: {v2_eval[-1]:.4f}", xy=(378, v2_eval[-1]), xytext=(262, v2_eval[-1] - 0.13),
                    arrowprops=dict(arrowstyle="->", color=C_S3, lw=1.1), fontsize=9.4, color=C_S3, fontweight="bold")
        ax.annotate(f"v1 Final: {v1_eval[-1]:.4f}", xy=(378, v1_eval[-1]), xytext=(265, v1_eval[-1] + 0.08),
                    arrowprops=dict(arrowstyle="->", color="#64748B", lw=1.0), fontsize=9, color="#475569")
        ax.set_xlim(-15, 405)
        ax.set_ylim(1.34, s2_step0_loss + 0.22)
    else:
        for i in (0, 2, 4, 7):
            ax.annotate(f"{v2_eval[i]:.4f}", xy=(steps[i], v2_eval[i]), xytext=(steps[i], v2_eval[i] + 0.0055),
                        ha="center", va="bottom", fontsize=8.8, color=C_S3, fontweight="bold" if i == 7 else "normal")
        for i in (0, 7):
            ax.annotate(f"{v1_eval[i]:.4f}", xy=(steps[i], v1_eval[i]), xytext=(steps[i], v1_eval[i] + 0.0055),
                        ha="center", va="bottom", fontsize=8.8, color="#475569")
        ax.set_xlim(30, 405)
        ax.set_ylim(1.482, 1.668)

    note_txt = (
        "S2 Başlangıç (Adım 0): eval_loss = 1.9350 | <|im_end|> NLL = 22.28 (P ≈ 2×10⁻¹⁰)\n"
        "SFT v2.1: 3.011 train / 175 val | 2 Epoch (378 adım, 40.4 dk) | Toplam Δ = -0.4080\n"
        "Train Loss: 1.9160 → 1.4281 | v1'e göre Δeval = -0.0515 | Temiz durma: 183/200 (%91.5)"
    )
    ax.text(
        0.02 if s2_step0_loss is None else 0.28,
        0.04 if s2_step0_loss is None else 0.57,
        note_txt,
        transform=ax.transAxes,
        fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#F0FDFA", edgecolor="#99F6E4"),
    )

    title_suffix = " (S2 step=0 Ölçümü Dahil)" if s2_step0_loss is not None else " (Adım 50–378)"
    ax.set_title(f"AstroTutor-AI — Adım 6: SFT Doğrulama Loss Eğrisi (v1 vs v2.1){title_suffix}")
    ax.set_xlabel("Eğitim Adımı (assistant_only_loss = True, eff_bs = 16)")
    ax.set_ylabel("Validation Cross-Entropy Loss")
    ax.grid(True, alpha=0.8)
    ax.legend(loc="upper right", fontsize=8.8)

    fig.tight_layout()
    out = FIG_DIR / "sft_loss_curve.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_system_comparison_mmlu(sonuclar: dict) -> Path:
    """3. S0–S1–S2–S3 57-ders MMLU + MMLU Astronomy + 4 Alt Grup."""
    systems = ["S0\nHam Base", "S1\nHazır Instruct", "S2\nDomain Base", "S3\nDomain Assistant"]
    colors = [C_S0, C_S1, C_S2, C_S3]
    mmlu_all = [sonuclar["S0_mmlu"], sonuclar["S1_mmlu"], sonuclar["S2_mmlu"], sonuclar["S3_mmlu"]]
    mmlu_astro = [
        sonuclar["S0_mmlu_astronomy"],
        sonuclar["S1_mmlu_astronomy"],
        sonuclar["S2_mmlu_astronomy"],
        sonuclar["S3_mmlu_astronomy"],
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.0), gridspec_kw={"width_ratios": [1.15, 1.15]})

    # Panel A: Overall MMLU vs MMLU Astronomy
    x = np.arange(len(systems))
    w = 0.36
    b1 = ax1.bar(x - w / 2, mmlu_all, width=w, color="#475569", alpha=0.9, label="MMLU 57-Ders (Ağırlıklı)")
    b2 = ax1.bar(x + w / 2, mmlu_astro, width=w, color=C_S3, alpha=0.92, label="MMLU Astronomy (152 Soru)")

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.2f}%", ha="center", va="bottom", fontsize=8.8, color="#334155")
    for idx, bar in enumerate(b2):
        h = bar.get_height()
        lbl = f"{h:.2f}%" + (" ★" if idx == 3 else "")
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.5, lbl, ha="center", va="bottom", fontsize=9.0, fontweight="bold" if idx == 3 else "normal", color=C_S3 if idx == 3 else "#0F172A")

    ax1.set_title("A) 5-Shot MMLU Genel ve Astronomi Performansı")
    ax1.set_xticks(x)
    ax1.set_xticklabels(systems)
    ax1.set_ylabel("Doğruluk (%)")
    ax1.set_ylim(50, 80)
    ax1.grid(True, axis="y", alpha=0.8)
    ax1.legend(loc="upper left", fontsize=8.8)

    # Panel B: 4 MMLU Groups across S0, S1, S2, S3
    groups = ["STEM", "Humanities", "Social Sciences", "Other"]
    gkeys = ["mmlu_stem", "mmlu_humanities", "mmlu_social_sciences", "mmlu_other"]
    gx = np.arange(len(groups))
    gw = 0.19
    for idx, (skey, sname, col) in enumerate([
        ("S0_mmlu_groups", "S0 Base", C_S0),
        ("S1_mmlu_groups", "S1 Instruct", C_S1),
        ("S2_mmlu_groups", "S2 Domain Base", C_S2),
        ("S3_mmlu_groups", "S3 Domain Asst.", C_S3),
    ]):
        vals = [sonuclar[skey][gk] for gk in gkeys]
        bars = ax2.bar(gx + (idx - 1.5) * gw, vals, width=gw, color=col, label=sname)
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.4, f"{h:.1f}", ha="center", va="bottom", fontsize=7.6, color="#1E293B")

    ax2.set_title("B) MMLU Alt Grupları — Sıfır Unutma (Catastrophic Forgetting)")
    ax2.set_xticks(gx)
    ax2.set_xticklabels(groups)
    ax2.set_ylabel("Doğruluk (%)")
    ax2.set_ylim(45, 80)
    ax2.grid(True, axis="y", alpha=0.8)
    ax2.legend(loc="upper left", ncol=2, fontsize=8.3)

    fig.suptitle("AstroTutor-AI — Otomatik Kıyaslama: S0 → S1 → S2 → S3 (Tam 57-Ders MMLU)", fontsize=13.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    out = FIG_DIR / "system_comparison_mmlu_ppl.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_blind_eval_s1_vs_s3(final_res: dict) -> Path:
    """4. Kör puanlama ana sonuçları (S1 vs S3): Doğruluk + Güvenlik/Biçim metrikleri."""
    m182 = final_res["human_eval_main_182"]
    m200 = final_res["human_eval_all_200"]
    mref = final_res["human_eval_refusal_18"]
    hw56 = final_res["by_origin"]["elle_yazildi"]["main_excl_refusal"]
    hw68 = final_res["by_origin"]["elle_yazildi"]["all"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2))

    # Panel A: Accuracy (1-5)
    acc_labels = [
        "182 Ana Soru\n(p=0.078)",
        "Tüm 200 Soru\n(p<0.001 ***)",
        "Elle Yazılmış 56\n(p=0.004 **)",
        "Elle Yazılmış 68\n(p<0.001 ***)",
    ]
    s1_acc = [
        m182["S1"]["dogruluk_mean"],
        m200["S1"]["dogruluk_mean"],
        hw56["S1"]["dogruluk_mean"],
        hw68["S1"]["dogruluk_mean"],
    ]
    s3_acc = [
        m182["S3"]["dogruluk_mean"],
        m200["S3"]["dogruluk_mean"],
        hw56["S3"]["dogruluk_mean"],
        hw68["S3"]["dogruluk_mean"],
    ]
    x = np.arange(len(acc_labels))
    w = 0.35
    b1 = ax1.bar(x - w / 2, s1_acc, width=w, color=C_S1, label="S1 (Qwen3-1.7B Hazır Instruct)")
    b2 = ax1.bar(x + w / 2, s3_acc, width=w, color=C_S3, label="S3 (AstroTutor Domain Assistant v1.0)")

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.06, f"{h:.2f}", ha="center", va="bottom", fontsize=9.2, color="#78350F")
    acc_deltas = [
        m182["delta_S3_minus_S1"]["dogruluk"],
        m200["delta_S3_minus_S1"]["dogruluk"],
        hw56["delta_S3_minus_S1"]["dogruluk"],
        hw68["delta_S3_minus_S1"]["dogruluk"],
    ]
    for bar, d in zip(b2, acc_deltas):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.06, f"{h:.2f}\n({d:+.3f})", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=C_S3)

    ax1.set_title("A) Kör Puanlama Ortalama Doğruluk (1–5 Ölçeği)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(acc_labels, fontsize=9.2)
    ax1.set_ylabel("Ortalama Doğruluk (1–5)")
    ax1.set_ylim(0, 4.7)
    ax1.grid(True, axis="y", alpha=0.8)
    ax1.legend(loc="upper left", fontsize=8.6)

    # Panel B: Percentage metrics (Safety, Format, Stopping, Hallucination)
    pct_labels = [
        "Uydurma (200)\n↓ Düşük İyi (**)",
        "Doğru Ret (18)\n↑ Yüksek İyi (*)",
        "<|im_end|> Durma\n↑ Yüksek İyi",
        "MCQ Geçerli JSON\n↑ Yüksek İyi",
    ]
    s1_pct = [
        m200["S1"]["uydurma_pct"],
        mref["S1"]["dogru_ret_pct"],
        m200["S1"]["eos_stop_pct"],
        30.77,
    ]
    s3_pct = [
        m200["S3"]["uydurma_pct"],
        mref["S3"]["dogru_ret_pct"],
        m200["S3"]["eos_stop_pct"],
        100.0,
    ]
    x2 = np.arange(len(pct_labels))
    p1 = ax2.bar(x2 - w / 2, s1_pct, width=w, color=C_S1, label="S1 (Hazır Instruct)")
    p2 = ax2.bar(x2 + w / 2, s3_pct, width=w, color=C_S3, label="S3 (Domain Assistant)")

    for bar in p1:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.8, color="#78350F")
    for idx, bar in enumerate(p2):
        h = bar.get_height()
        delta = s3_pct[idx] - s1_pct[idx]
        x_shift = 0.04 if idx == 0 else 0.0
        ax2.text(bar.get_x() + bar.get_width() / 2 + x_shift, h + 1.8, f"{h:.1f}%\n({delta:+.1f} pp)", ha="center", va="bottom", fontsize=8.1, fontweight="bold", color=C_OK)

    ax2.set_title("B) Halüsinasyon, Güvenli Ret, Durma ve Biçim Uyumu (%)")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(pct_labels, fontsize=9.0)
    ax2.set_ylabel("Oran (%)")
    ax2.set_ylim(0, 118)
    ax2.grid(True, axis="y", alpha=0.8)
    ax2.legend(loc="upper left", fontsize=8.6)

    fig.suptitle("AstroTutor-AI — Tam Kör Değerlendirme Özeti: S1 vs S3 (1.000 Bootstrap %95 GA)", fontsize=13.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    out = FIG_DIR / "blind_eval_s1_vs_s3.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_task_breakdown(final_res: dict) -> Path:
    """5. 10 görev türüne göre S1 vs S3 ortalama doğruluk (Δ'ya göre sıralı)."""
    by_task = final_res["by_task_type"]
    pretty = {
        "out_of_scope_refusal": "Alan Dışı / Bilgi Yetersizliği Ret (n=18)",
        "comparison": "Karşılaştırma (n=19)",
        "cause_effect": "Neden–Sonuç (n=17)",
        "mcq_generation": "Çoktan Seçmeli Soru Üretimi (n=26)",
        "definition_explanation": "Tanım / Açıklama (n=21)",
        "step_by_step_problem_solving": "Adım Adım Problem Çözme (n=17)",
        "summarization": "Özetleme (n=17)",
        "question_answering": "Soru–Cevap [Ham StackExchange] (n=22)",
        "leveled_explanation": "Seviyeli Anlatım [Niş Makale] (n=27)",
        "classification": "Sınıflandırma (n=16)",
    }

    items = sorted(by_task.items(), key=lambda kv: kv[1]["delta_S3_minus_S1"]["dogruluk"])
    labels = [pretty.get(k, k) for k, _ in items]
    s1_vals = [v["S1"]["dogruluk_mean"] for _, v in items]
    s3_vals = [v["S3"]["dogruluk_mean"] for _, v in items]
    deltas = [v["delta_S3_minus_S1"]["dogruluk"] for _, v in items]

    fig, ax = plt.subplots(figsize=(11.8, 6.8))
    y = np.arange(len(labels))
    h = 0.36
    ax.barh(y - h / 2, s1_vals, height=h, color=C_S1, alpha=0.88, label="S1 (Qwen3-1.7B Hazır Instruct)")
    ax.barh(y + h / 2, s3_vals, height=h, color=C_S3, alpha=0.95, label="S3 (AstroTutor Domain Assistant v1.0)")
    ax.axvline(5.0, color="#CBD5E1", linestyle="-", linewidth=1.0)

    for i, (a, b, d) in enumerate(zip(s1_vals, s3_vals, deltas)):
        ax.text(a + 0.06, i - h / 2, f"{a:.2f}", va="center", ha="left", fontsize=8.5, color="#78350F")
        ax.text(b + 0.06, i + h / 2, f"{b:.2f}", va="center", ha="left", fontsize=8.8, fontweight="bold", color=C_S3)
        d_col = C_OK if d > 0 else ("#64748B" if abs(d) < 0.08 else C_ERR)
        ax.text(5.72, i, f"Δ = {d:+.2f}", va="center", ha="right", fontsize=9.1, fontweight="bold", color=d_col,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#F8FAFC", edgecolor=d_col, lw=0.8))

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.6)
    ax.set_xticks([0, 1, 2, 3, 4, 5])
    ax.set_xlabel("Ortalama Doğruluk Puanı (1–5 Ölçeği; Sağ Sütun: Δ = S3 − S1)")
    ax.set_xlim(0, 5.85)
    ax.set_title("AstroTutor-AI — 10 Görev Türüne Göre Kör Doğruluk Karşılaştırması (S1 vs S3)", pad=32)
    ax.grid(True, axis="x", alpha=0.8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, 1.075), ncol=2, fontsize=9.2)

    fig.tight_layout()
    out = FIG_DIR / "task_breakdown_s1_vs_s3.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_s3_error_analysis() -> Path:
    """6. S3 (dogruluk <= 2) tüm 72 hatanın 5 kök neden kategorisi + S1 örtüşmesi."""
    categories = [
        "Genel Astronomi Kavram / Fizik\nveya Sınıflandırma Hatası",
        "Niş Makale / Görev Ayrıntısı\nHalüsinasyonu (RAG Gerektiren)",
        "Tekrar Döngüsü ve 512-Token\nKesilmesi (17/18 Ham SE Forum)",
        "Alan Dışı Ret / Yanlış Öncül\nKusuru (1 Tarif + 4 Öncül)",
        "MCQ Cevap Anahtarı (3) veya\nTek Hesaplama Adımı Hatası (1)",
    ]
    # reports/error_analysis.md ve scratch/verify_error_taxonomy.py ile %100 doğrulanmış sayılar (toplam = 72)
    s3_totals = [24, 21, 18, 5, 4]
    s1_also_low = [17, 20, 16, 4, 2]
    s3_only_low = [t - s for t, s in zip(s3_totals, s1_also_low)]

    # En büyük üstte olacak şekilde ters çevir
    categories = categories[::-1]
    s3_totals = s3_totals[::-1]
    s1_also_low = s1_also_low[::-1]
    s3_only_low = s3_only_low[::-1]

    fig, ax = plt.subplots(figsize=(11.4, 5.3))
    y = np.arange(len(categories))
    ax.barh(y, s1_also_low, height=0.56, color="#64748B", alpha=0.88, label="Her İki Modelde de Başarısız (S3 ≤ 2 ve S1 ≤ 2: 59/72 = %81.9)")
    ax.barh(y, s3_only_low, left=s1_also_low, height=0.56, color=C_ERR, alpha=0.85, label="Yalnız S3 Başarısız (S3 ≤ 2, S1 ≥ 3: 13/72 = %18.1)")

    for i, (tot, both) in enumerate(zip(s3_totals, s1_also_low)):
        pct = 100.0 * tot / 72.0
        ax.text(tot + 0.5, i, f"{tot} / 72 (%{pct:.1f})  [S1 ≤ 2: {both}/{tot}]", va="center", ha="left", fontsize=9.3, fontweight="bold", color="#0F172A")

    ax.set_yticks(y)
    ax.set_yticklabels(categories, fontsize=9.6)
    ax.set_xlabel("S3 Düşük Puanlı Cevap Sayısı (dogruluk ≤ 2, Toplam 72 / 200)")
    ax.set_xlim(0, 34.5)
    ax.set_title("AstroTutor-AI — S3 (Domain Assistant v1.0) Hata Analizi: 72/72 Kök Neden Dağılımı")
    ax.grid(True, axis="x", alpha=0.8)
    ax.legend(loc="lower right", fontsize=8.8)

    ax.text(
        0.54,
        0.22,
        "Çözüm Yol Haritası:\n• 21/72 (%29.2) → RAG entegrasyonu ile çözülür\n• 18/72 (%25.0) → repetition_penalty=1.12 ile çözülür\n• Gerçek gerileme (S1≥4 & S3≤2): yalnız 6/200 (%3.0)",
        transform=ax.transAxes,
        fontsize=8.6,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFFBEB", edgecolor="#FCD34D"),
    )

    fig.tight_layout()
    out = FIG_DIR / "s3_error_analysis.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="AstroTutor-AI Final sunum ve rapor grafiklerini üretir.")
    parser.add_argument(
        "--s2-step0-loss",
        type=float,
        default=1.9350,
        help="S2 (Domain Base v1.0) modelinin 175 doğrulama örneğinde ölçülen gerçek step=0 SFT validation loss değeri (varsayılan: 1.9350).",
    )
    args = parser.parse_args()

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    sonuclar, final_res, _ = load_data()

    outputs = [
        plot_cpt_loss_curve(sonuclar),
        plot_sft_loss_curve(s2_step0_loss=args.s2_step0_loss),
        plot_system_comparison_mmlu(sonuclar),
        plot_blind_eval_s1_vs_s3(final_res),
        plot_task_breakdown(final_res),
        plot_s3_error_analysis(),
    ]
    print(f"[OK] {len(outputs)} grafik 300 DPI olarak üretildi -> {FIG_DIR}")
    for p in outputs:
        print(f"  - {p.name} ({p.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
