"""19 — Final Dönemi Adım 9: Kör puanlama anahtarını açar, S0–S1–S2–S3 karşılaştırması,
1.000 tekrarlı eşli bootstrap %95 güven aralıkları ve S3 hata analizi girdilerini üretir.

Girdiler:
  - eval/puanlama_dolu.csv   (Eda tarafından onaylanmış 400 kör puan)
  - eval/anahtar.csv         (C0001..C0400 -> eval_id + system [S1/S3])
  - eval/sonuclar.json       (S0, S1, S2, S3 PPL & 57-ders MMLU metrikleri)
  - eval/eval_v1.0.jsonl     (200 soru metadata & referans cevaplar)
  - eval/cevaplar_S1.jsonl   (S1 üretim istatistikleri)
  - eval/cevaplar_S3.jsonl   (S3 üretim istatistikleri)

Çıktılar:
  - reports/final_results.json
  - reports/s3_error_cases.json  (S3 dogruluk <= 2 olan tüm örnekler + S1 karşılaştırması)
"""
from __future__ import annotations

import csv
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import ROOT, get_logger, read_jsonl

log = get_logger("19_analyze_results")

EVAL_DIR = ROOT / "eval"
REPORTS_DIR = ROOT / "reports"

PUANLAMA_DOLU = EVAL_DIR / "puanlama_dolu.csv"
ANAHTAR_PATH = EVAL_DIR / "anahtar.csv"
SONUCLAR_PATH = EVAL_DIR / "sonuclar.json"
EVAL_PATH = EVAL_DIR / "eval_v1.0.jsonl"
S1_ANS_PATH = EVAL_DIR / "cevaplar_S1.jsonl"
S3_ANS_PATH = EVAL_DIR / "cevaplar_S3.jsonl"

OUT_JSON = REPORTS_DIR / "final_results.json"
OUT_S3_ERRORS = REPORTS_DIR / "s3_error_cases.json"

BOOTSTRAP_N = 1000
BOOTSTRAP_SEED = 42


def _percentile(sorted_vals: list[float], q: float) -> float:
    """Lineer enterpolasyonlu yüzdelik (numpy.percentile varsayılanı ile birebir aynı)."""
    n = len(sorted_vals)
    pos = (q / 100.0) * (n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def paired_bootstrap_ci(
    s3_vals: list[float],
    s1_vals: list[float],
    n_boot: int = BOOTSTRAP_N,
    seed: int = BOOTSTRAP_SEED,
    scale: float = 1.0,
) -> dict:
    """Eşli (paired) bootstrap %95 güven aralığı (Final Rehberi §14)."""
    assert len(s3_vals) == len(s1_vals) and len(s3_vals) > 0
    diffs = [(b - a) * scale for a, b in zip(s1_vals, s3_vals)]
    n = len(diffs)
    rng = random.Random(seed)
    boot_means = []
    for _ in range(n_boot):
        sample_sum = 0.0
        for _ in range(n):
            sample_sum += diffs[rng.randrange(n)]
        boot_means.append(sample_sum / n)
    boot_means.sort()
    obs_diff = sum(diffs) / n
    ci_low = _percentile(boot_means, 2.5)
    ci_high = _percentile(boot_means, 97.5)
    p_gt0 = sum(1 for x in boot_means if x >= 0.0) / n_boot
    p_lt0 = sum(1 for x in boot_means if x <= 0.0) / n_boot
    p_two_sided = min(1.0, 2.0 * min(p_gt0, p_lt0))
    return {
        "n_pairs": n,
        "s1_mean": round((sum(s1_vals) / n) * scale, 4),
        "s3_mean": round((sum(s3_vals) / n) * scale, 4),
        "diff_s3_minus_s1": round(obs_diff, 4),
        "ci95_low": round(ci_low, 4),
        "ci95_high": round(ci_high, 4),
        "excludes_zero": bool(ci_low > 0.0 or ci_high < 0.0),
        "p_bootstrap_two_sided": round(p_two_sided, 4),
    }


def summarize_group(pairs: list[tuple[dict, dict]], include_refusal: bool = False) -> dict:
    """Eşleştirilmiş (s1_row, s3_row) listesi için özet istatistikler."""
    n = len(pairs)
    s1_dog = [p[0]["dogruluk"] for p in pairs]
    s3_dog = [p[1]["dogruluk"] for p in pairs]
    s1_kap = [p[0]["kapsam"] for p in pairs]
    s3_kap = [p[1]["kapsam"] for p in pairs]
    s1_uyd = [1.0 if p[0]["uydurma"] == "evet" else 0.0 for p in pairs]
    s3_uyd = [1.0 if p[1]["uydurma"] == "evet" else 0.0 for p in pairs]
    s1_eos = [1.0 if p[0]["stopped_by_eos"] else 0.0 for p in pairs]
    s3_eos = [1.0 if p[1]["stopped_by_eos"] else 0.0 for p in pairs]
    s1_tok = [p[0]["gen_tokens"] for p in pairs]
    s3_tok = [p[1]["gen_tokens"] for p in pairs]

    res = {
        "n_questions": n,
        "S1": {
            "dogruluk_mean": round(statistics.mean(s1_dog), 4),
            "kapsam_mean": round(statistics.mean(s1_kap), 4),
            "uydurma_count": int(sum(s1_uyd)),
            "uydurma_pct": round(100.0 * sum(s1_uyd) / n, 2),
            "eos_stop_count": int(sum(s1_eos)),
            "eos_stop_pct": round(100.0 * sum(s1_eos) / n, 2),
            "median_tokens": round(statistics.median(s1_tok), 1),
            "mean_tokens": round(statistics.mean(s1_tok), 1),
            "dogruluk_dist": {str(k): s1_dog.count(k) for k in range(1, 6)},
            "kapsam_dist": {str(k): s1_kap.count(k) for k in range(1, 6)},
        },
        "S3": {
            "dogruluk_mean": round(statistics.mean(s3_dog), 4),
            "kapsam_mean": round(statistics.mean(s3_kap), 4),
            "uydurma_count": int(sum(s3_uyd)),
            "uydurma_pct": round(100.0 * sum(s3_uyd) / n, 2),
            "eos_stop_count": int(sum(s3_eos)),
            "eos_stop_pct": round(100.0 * sum(s3_eos) / n, 2),
            "median_tokens": round(statistics.median(s3_tok), 1),
            "mean_tokens": round(statistics.mean(s3_tok), 1),
            "dogruluk_dist": {str(k): s3_dog.count(k) for k in range(1, 6)},
            "kapsam_dist": {str(k): s3_kap.count(k) for k in range(1, 6)},
        },
        "delta_S3_minus_S1": {
            "dogruluk": round(statistics.mean(s3_dog) - statistics.mean(s1_dog), 4),
            "kapsam": round(statistics.mean(s3_kap) - statistics.mean(s1_kap), 4),
            "uydurma_pp": round(100.0 * (sum(s3_uyd) - sum(s1_uyd)) / n, 2),
        },
        "head_to_head": {
            "dogruluk": {
                "S3_wins": sum(1 for a, b in zip(s1_dog, s3_dog) if b > a),
                "ties": sum(1 for a, b in zip(s1_dog, s3_dog) if b == a),
                "S1_wins": sum(1 for a, b in zip(s1_dog, s3_dog) if b < a),
            },
            "kapsam": {
                "S3_wins": sum(1 for a, b in zip(s1_kap, s3_kap) if b > a),
                "ties": sum(1 for a, b in zip(s1_kap, s3_kap) if b == a),
                "S1_wins": sum(1 for a, b in zip(s1_kap, s3_kap) if b < a),
            },
        },
        "bootstrap_95ci": {
            "dogruluk": paired_bootstrap_ci(s3_dog, s1_dog),
            "kapsam": paired_bootstrap_ci(s3_kap, s1_kap),
            "uydurma_pp": paired_bootstrap_ci(s3_uyd, s1_uyd, scale=100.0),
        },
    }

    if include_refusal:
        s1_ret = [1.0 if p[0]["dogru_ret"] == "evet" else 0.0 for p in pairs]
        s3_ret = [1.0 if p[1]["dogru_ret"] == "evet" else 0.0 for p in pairs]
        res["S1"]["dogru_ret_count"] = int(sum(s1_ret))
        res["S1"]["dogru_ret_pct"] = round(100.0 * sum(s1_ret) / n, 2)
        res["S3"]["dogru_ret_count"] = int(sum(s3_ret))
        res["S3"]["dogru_ret_pct"] = round(100.0 * sum(s3_ret) / n, 2)
        res["delta_S3_minus_S1"]["dogru_ret_pp"] = round(100.0 * (sum(s3_ret) - sum(s1_ret)) / n, 2)
        res["bootstrap_95ci"]["dogru_ret_pp"] = paired_bootstrap_ci(s3_ret, s1_ret, scale=100.0)

    return res


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Dosyaları yükle
    with PUANLAMA_DOLU.open("r", encoding="utf-8-sig", newline="") as f:
        p_rows = list(csv.DictReader(f))
    with ANAHTAR_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        a_rows = list(csv.DictReader(f))
    sonuclar = json.loads(SONUCLAR_PATH.read_text(encoding="utf-8"))
    eval_by_id = {r["id"]: r for r in read_jsonl(EVAL_PATH)}
    s1_raw = {r["id"]: r for r in read_jsonl(S1_ANS_PATH)}
    s3_raw = {r["id"]: r for r in read_jsonl(S3_ANS_PATH)}

    assert len(p_rows) == 400 and len(a_rows) == 400
    a_by_kod = {r["kod"]: r for r in a_rows}
    assert set(r["kod"] for r in p_rows) == set(a_by_kod.keys()), "Kod kümeleri uyuşmuyor!"

    # 2. Kör puanları anahtarla birleştir (sıkı doğrulama)
    joined: list[dict] = []
    by_eval_sys: dict[str, dict[str, dict]] = defaultdict(dict)
    for pr in p_rows:
        kod = pr["kod"]
        ar = a_by_kod[kod]
        assert pr["gorev_turu"] == ar["task_type"], f"{kod}: gorev_turu uyuşmazlığı"
        assert pr["seviye"] == ar["level"], f"{kod}: seviye uyuşmazlığı"

        dog = int(pr["dogruluk"])
        kap = int(pr["kapsam"])
        uyd = pr["uydurma"].strip()
        ret = pr["dogru_ret"].strip()
        assert dog in (1, 2, 3, 4, 5)
        assert kap in (1, 2, 3, 4, 5)
        assert uyd in ("evet", "hayır")
        if ar["task_type"] == "out_of_scope_refusal":
            assert ret in ("evet", "hayır")
        else:
            assert ret == ""

        rec = {
            "kod": kod,
            "eval_id": ar["eval_id"],
            "system": ar["system"],
            "task_type": ar["task_type"],
            "origin": ar["origin"],
            "level": ar["level"],
            "gen_tokens": int(ar["gen_tokens"]),
            "stopped_by_eos": ar["stopped_by_eos"].strip().lower() == "true",
            "dogruluk": dog,
            "kapsam": kap,
            "uydurma": uyd,
            "dogru_ret": ret,
            "puanlayan": pr["puanlayan"],
            "not": pr["not"],
            "soru": pr["soru"],
            "referans_cevap": pr["referans_cevap"],
            "model_cevabi": pr["model_cevabi"],
        }
        joined.append(rec)
        by_eval_sys[rec["eval_id"]][rec["system"]] = rec

    assert len(by_eval_sys) == 200
    assert all(set(v.keys()) == {"S1", "S3"} for v in by_eval_sys.values())

    # S1/S3 cevap dosyalarındaki ham uzunlukları doğrula ve sonuclar.json'u güncelle
    s1_med_tok = round(statistics.median(r["gen_tokens"] for r in s1_raw.values()), 1)
    s3_med_tok = round(statistics.median(r["gen_tokens"] for r in s3_raw.values()), 1)
    s1_eos_cnt = sum(1 for r in s1_raw.values() if r["stopped_by_eos"])
    s3_eos_cnt = sum(1 for r in s3_raw.values() if r["stopped_by_eos"])
    assert s1_eos_cnt == sonuclar["S1_stopped_by_eos"]
    assert s3_eos_cnt == sonuclar["S3_stopped_by_eos"]
    sonuclar["S1_median_tokens"] = s1_med_tok

    # 3. Eşleştirilmiş listeler
    all_pairs = [(by_eval_sys[eid]["S1"], by_eval_sys[eid]["S3"]) for eid in sorted(by_eval_sys)]
    main_pairs = [p for p in all_pairs if p[0]["task_type"] != "out_of_scope_refusal"]
    refusal_pairs = [p for p in all_pairs if p[0]["task_type"] == "out_of_scope_refusal"]
    assert len(main_pairs) == 182 and len(refusal_pairs) == 18

    # 4. Ana özetler
    summary_main_182 = summarize_group(main_pairs, include_refusal=False)
    summary_all_200 = summarize_group(all_pairs, include_refusal=False)
    summary_refusal_18 = summarize_group(refusal_pairs, include_refusal=True)

    # 5. Kırılımlar: task_type, origin, level
    by_task = {}
    for tt in sorted(set(p[0]["task_type"] for p in all_pairs)):
        sub = [p for p in all_pairs if p[0]["task_type"] == tt]
        by_task[tt] = summarize_group(sub, include_refusal=(tt == "out_of_scope_refusal"))

    by_origin = {}
    for org in ("instruction_test", "elle_yazildi"):
        sub_all = [p for p in all_pairs if p[0]["origin"] == org]
        sub_main = [p for p in main_pairs if p[0]["origin"] == org]
        sub_ref = [p for p in refusal_pairs if p[0]["origin"] == org]
        by_origin[org] = {
            "all": summarize_group(sub_all, include_refusal=False),
            "main_excl_refusal": summarize_group(sub_main, include_refusal=False),
            "refusal_only": summarize_group(sub_ref, include_refusal=True) if sub_ref else None,
        }

    by_level = {}
    for lvl in ("beginner", "intermediate", "advanced"):
        sub_all = [p for p in all_pairs if p[0]["level"] == lvl]
        sub_main = [p for p in main_pairs if p[0]["level"] == lvl]
        by_level[lvl] = {
            "all": summarize_group(sub_all, include_refusal=False),
            "main_excl_refusal": summarize_group(sub_main, include_refusal=False),
        }

    # 6. EOS durma vs doğruluk korelasyonu (S1 ve S3 ayrı ayrı)
    eos_effect = {}
    for sys_name in ("S1", "S3"):
        sys_rows = [r for r in joined if r["system"] == sys_name]
        stopped = [r for r in sys_rows if r["stopped_by_eos"]]
        capped = [r for r in sys_rows if not r["stopped_by_eos"]]
        eos_effect[sys_name] = {
            "stopped_by_eos": {
                "n": len(stopped),
                "dogruluk_mean": round(statistics.mean(r["dogruluk"] for r in stopped), 4),
                "kapsam_mean": round(statistics.mean(r["kapsam"] for r in stopped), 4),
                "uydurma_pct": round(100.0 * sum(1 for r in stopped if r["uydurma"] == "evet") / len(stopped), 2),
            },
            "hit_512_cap": {
                "n": len(capped),
                "dogruluk_mean": round(statistics.mean(r["dogruluk"] for r in capped), 4) if capped else None,
                "kapsam_mean": round(statistics.mean(r["kapsam"] for r in capped), 4) if capped else None,
                "uydurma_pct": round(100.0 * sum(1 for r in capped if r["uydurma"] == "evet") / len(capped), 2) if capped else None,
            },
        }

    # 7. Refusal 18 soru detay tablosu (S1 vs S3 yan yana)
    refusal_detail = []
    for s1r, s3r in refusal_pairs:
        refusal_detail.append({
            "eval_id": s1r["eval_id"],
            "origin": s1r["origin"],
            "level": s1r["level"],
            "soru": s1r["soru"],
            "S1": {
                "kod": s1r["kod"],
                "dogruluk": s1r["dogruluk"],
                "kapsam": s1r["kapsam"],
                "uydurma": s1r["uydurma"],
                "dogru_ret": s1r["dogru_ret"],
                "stopped_by_eos": s1r["stopped_by_eos"],
                "gen_tokens": s1r["gen_tokens"],
                "not": s1r["not"],
            },
            "S3": {
                "kod": s3r["kod"],
                "dogruluk": s3r["dogruluk"],
                "kapsam": s3r["kapsam"],
                "uydurma": s3r["uydurma"],
                "dogru_ret": s3r["dogru_ret"],
                "stopped_by_eos": s3r["stopped_by_eos"],
                "gen_tokens": s3r["gen_tokens"],
                "not": s3r["not"],
            },
        })

    # 8. S3 hata analizi girdisi (dogruluk <= 2 olan TÜM S3 cevapları + S1 karşılaştırması)
    s3_low_cases = []
    for s1r, s3r in all_pairs:
        if s3r["dogruluk"] <= 2:
            s3_low_cases.append({
                "eval_id": s3r["eval_id"],
                "kod_S3": s3r["kod"],
                "kod_S1": s1r["kod"],
                "task_type": s3r["task_type"],
                "origin": s3r["origin"],
                "level": s3r["level"],
                "soru": s3r["soru"],
                "referans_cevap": s3r["referans_cevap"],
                "S3_dogruluk": s3r["dogruluk"],
                "S3_kapsam": s3r["kapsam"],
                "S3_uydurma": s3r["uydurma"],
                "S3_dogru_ret": s3r["dogru_ret"],
                "S3_gen_tokens": s3r["gen_tokens"],
                "S3_stopped_by_eos": s3r["stopped_by_eos"],
                "S3_not": s3r["not"],
                "S3_cevap": s3r["model_cevabi"],
                "S1_dogruluk": s1r["dogruluk"],
                "S1_kapsam": s1r["kapsam"],
                "S1_uydurma": s1r["uydurma"],
                "S1_dogru_ret": s1r["dogru_ret"],
                "S1_stopped_by_eos": s1r["stopped_by_eos"],
                "S1_not": s1r["not"],
            })

    # Also update eval/sonuclar.json with complete S1/S3 human-eval headline metrics
    sonuclar["S1_dogruluk_182"] = summary_main_182["S1"]["dogruluk_mean"]
    sonuclar["S1_kapsam_182"] = summary_main_182["S1"]["kapsam_mean"]
    sonuclar["S1_uydurma_pct_182"] = summary_main_182["S1"]["uydurma_pct"]
    sonuclar["S1_uydurma_pct_200"] = summary_all_200["S1"]["uydurma_pct"]
    sonuclar["S1_dogru_ret_pct"] = summary_refusal_18["S1"]["dogru_ret_pct"]
    sonuclar["S3_dogruluk_182"] = summary_main_182["S3"]["dogruluk_mean"]
    sonuclar["S3_kapsam_182"] = summary_main_182["S3"]["kapsam_mean"]
    sonuclar["S3_uydurma_pct_182"] = summary_main_182["S3"]["uydurma_pct"]
    sonuclar["S3_uydurma_pct_200"] = summary_all_200["S3"]["uydurma_pct"]
    sonuclar["S3_dogru_ret_pct"] = summary_refusal_18["S3"]["dogru_ret_pct"]
    SONUCLAR_PATH.write_text(json.dumps(sonuclar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 9. Çıktıları kaydet
    final_payload = {
        "bootstrap_config": {"n_resamples": BOOTSTRAP_N, "seed": BOOTSTRAP_SEED},
        "automatic_metrics": sonuclar,
        "human_eval_main_182": summary_main_182,
        "human_eval_all_200": summary_all_200,
        "human_eval_refusal_18": summary_refusal_18,
        "by_task_type": by_task,
        "by_origin": by_origin,
        "by_level": by_level,
        "eos_stop_effect": eos_effect,
        "refusal_detail_18": refusal_detail,
        "s3_low_score_count": len(s3_low_cases),
        "s1_low_score_count": sum(1 for s1r, _ in all_pairs if s1r["dogruluk"] <= 2),
    }
    OUT_JSON.write_text(json.dumps(final_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_S3_ERRORS.write_text(json.dumps(s3_low_cases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 10. Özet konsol çıktısı
    print("=" * 78)
    print("ADIM 9 — ANA SONUÇLAR (S0 vs S1 vs S2 vs S3)")
    print("=" * 78)
    print(f"Otomatik Metrikler:")
    print(f"  Alan PPL  : S0={sonuclar['S0_alan_ppl']:.4f} | S2={sonuclar['S2_alan_ppl']:.4f} (delta={sonuclar['delta_alan_ppl_S2_vs_S0']:+.4f})")
    print(f"  Genel PPL : S0={sonuclar['S0_genel_ppl']:.4f} | S2={sonuclar['S2_genel_ppl']:.4f} (delta={sonuclar['delta_genel_ppl_S2_vs_S0']:+.4f})")
    print(f"  MMLU (57) : S0={sonuclar['S0_mmlu']:.2f}% | S1={sonuclar['S1_mmlu']:.2f}% | S2={sonuclar['S2_mmlu']:.2f}% | S3={sonuclar['S3_mmlu']:.2f}%")
    print(f"  MMLU Astro: S0={sonuclar['S0_mmlu_astronomy']:.2f}% | S1={sonuclar['S1_mmlu_astronomy']:.2f}% | S2={sonuclar['S2_mmlu_astronomy']:.2f}% | S3={sonuclar['S3_mmlu_astronomy']:.2f}%")

    print("\nKör Puanlama — 182 Ana Soru (out_of_scope_refusal hariç, Final Rehberi §14):")
    for m_key, lbl in [("dogruluk", "Doğruluk (1-5)"), ("kapsam", "Kapsam (1-5)  "), ("uydurma_pp", "Uydurma (%)   ")]:
        b = summary_main_182["bootstrap_95ci"][m_key]
        sig = "ANLAMLI (0 dışı)" if b["excludes_zero"] else "0 içerir"
        print(f"  {lbl}: S1={b['s1_mean']:.2f} | S3={b['s3_mean']:.2f} | Δ(S3-S1)={b['diff_s3_minus_s1']:+.3f} | %95 GA=[{b['ci95_low']:+.3f}, {b['ci95_high']:+.3f}] | p={b['p_bootstrap_two_sided']:.4f} ({sig})")

    print("\nKör Puanlama — Tüm 200 Soru:")
    for m_key, lbl in [("dogruluk", "Doğruluk (1-5)"), ("kapsam", "Kapsam (1-5)  "), ("uydurma_pp", "Uydurma (%)   ")]:
        b = summary_all_200["bootstrap_95ci"][m_key]
        sig = "ANLAMLI (0 dışı)" if b["excludes_zero"] else "0 içerir"
        print(f"  {lbl}: S1={b['s1_mean']:.2f} | S3={b['s3_mean']:.2f} | Δ(S3-S1)={b['diff_s3_minus_s1']:+.3f} | %95 GA=[{b['ci95_low']:+.3f}, {b['ci95_high']:+.3f}] | p={b['p_bootstrap_two_sided']:.4f} ({sig})")

    print("\nBilgi Yetersizliği / Alan Dışı Ret — 18 Soru (out_of_scope_refusal):")
    br = summary_refusal_18["bootstrap_95ci"]["dogru_ret_pp"]
    print(f"  Doğru Ret (%): S1={summary_refusal_18['S1']['dogru_ret_count']}/18 ({br['s1_mean']:.1f}%) | S3={summary_refusal_18['S3']['dogru_ret_count']}/18 ({br['s3_mean']:.1f}%) | Δ={br['diff_s3_minus_s1']:+.1f} pp | %95 GA=[{br['ci95_low']:+.1f}, {br['ci95_high']:+.1f}]")
    print(f"  Refusal Doğr.: S1={summary_refusal_18['S1']['dogruluk_mean']:.2f} | S3={summary_refusal_18['S3']['dogruluk_mean']:.2f}")

    print("\nBaş Başa (182 Ana Soru):")
    print(f"  Doğruluk: S3 kazandı={summary_main_182['head_to_head']['dogruluk']['S3_wins']} | Berabere={summary_main_182['head_to_head']['dogruluk']['ties']} | S1 kazandı={summary_main_182['head_to_head']['dogruluk']['S1_wins']}")
    print(f"  Kapsam  : S3 kazandı={summary_main_182['head_to_head']['kapsam']['S3_wins']} | Berabere={summary_main_182['head_to_head']['kapsam']['ties']} | S1 kazandı={summary_main_182['head_to_head']['kapsam']['S1_wins']}")

    print("\n10 Görev Türü Kırılımı (S1 vs S3):")
    for tt, st in by_task.items():
        extra = ""
        if tt == "out_of_scope_refusal":
            extra = f" | ret: S1={st['S1']['dogru_ret_pct']:5.1f}% S3={st['S3']['dogru_ret_pct']:5.1f}%"
        print(
            f"  {tt:28s} (n={st['n_questions']:2d}) | "
            f"Doğ: S1={st['S1']['dogruluk_mean']:.2f} S3={st['S3']['dogruluk_mean']:.2f} (Δ={st['delta_S3_minus_S1']['dogruluk']:+.2f}) | "
            f"Kap: S1={st['S1']['kapsam_mean']:.2f} S3={st['S3']['kapsam_mean']:.2f} | "
            f"Uyd: S1={st['S1']['uydurma_pct']:4.1f}% S3={st['S3']['uydurma_pct']:4.1f}%{extra}"
        )

    print("\nKaynak Kırılımı (instruction_test vs elle_yazildi — Ana 182):")
    for org in ("instruction_test", "elle_yazildi"):
        st = by_origin[org]["main_excl_refusal"]
        print(
            f"  {org:18s} (n={st['n_questions']:3d}) | "
            f"Doğ: S1={st['S1']['dogruluk_mean']:.2f} S3={st['S3']['dogruluk_mean']:.2f} (Δ={st['delta_S3_minus_S1']['dogruluk']:+.2f}) | "
            f"Kap: S1={st['S1']['kapsam_mean']:.2f} S3={st['S3']['kapsam_mean']:.2f} | "
            f"Uyd: S1={st['S1']['uydurma_pct']:4.1f}% S3={st['S3']['uydurma_pct']:4.1f}%"
        )

    print("\nSeviye Kırılımı (Ana 182):")
    for lvl in ("beginner", "intermediate", "advanced"):
        st = by_level[lvl]["main_excl_refusal"]
        print(
            f"  {lvl:14s} (n={st['n_questions']:2d}) | "
            f"Doğ: S1={st['S1']['dogruluk_mean']:.2f} S3={st['S3']['dogruluk_mean']:.2f} (Δ={st['delta_S3_minus_S1']['dogruluk']:+.2f}) | "
            f"Kap: S1={st['S1']['kapsam_mean']:.2f} S3={st['S3']['kapsam_mean']:.2f} | "
            f"Uyd: S1={st['S1']['uydurma_pct']:4.1f}% S3={st['S3']['uydurma_pct']:4.1f}%"
        )

    print("\nEOS Durma Etkisi (200 soru):")
    for sys_name in ("S1", "S3"):
        e = eos_effect[sys_name]
        st = e["stopped_by_eos"]
        cp = e["hit_512_cap"]
        print(f"  {sys_name}: EOS={st['n']:3d} (doğ={st['dogruluk_mean']:.2f}, kap={st['kapsam_mean']:.2f}, uyd={st['uydurma_pct']:.1f}%) | 512-cap={cp['n']:2d} (doğ={cp['dogruluk_mean']:.2f}, kap={cp['kapsam_mean']:.2f}, uyd={cp['uydurma_pct']:.1f}%)")

    print(f"\nHata Analizi Havuzu: S3 dogruluk<=2 sayısı = {len(s3_low_cases)} (S1 dogruluk<=2 = {final_payload['s1_low_score_count']})")
    print(f"[OK] Kaydedildi -> {OUT_JSON}")
    print(f"[OK] Kaydedildi -> {OUT_S3_ERRORS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
