"""24 — Danışman Revizyonu Adım 5: eval/anahtar_v2.csv kilidini açar, 6 sistemli
(S0, S1, S2, S3 v1.0, S3 v1.1, S4) tam istatistiksel karşılaştırmayı,
1.000 tekrarlı eşli bootstrap %95 güven aralıklarını, 10 görev + 4 ret alt türü +
seviye + repetition_penalty (1.0 vs 1.1) kırılımlarını ve S3 v1.1 hata analizi
girdilerini deterministik olarak üretir.

Girdiler:
  - eval/puanlama_v2_dolu.csv      (Eda onaylı 2.000 kör puan)
  - eval/anahtar_v2.csv            (C0001..C2000 -> eval_id + system)
  - eval/eval_v2.0.jsonl           (500 soru + referans cevap)
  - eval/cevaplar_v2_{S1,S3_v1.0,S3_v1.1,S4}.jsonl
  - eval/sonuclar.json             (v1.0 S0/S1/S2/S3 PPL & MMLU)
  - eval/sonuclar_v2_mmlu.json     (S3_v1.1 & S4 57-ders MMLU)
  - eval/puanlama_dolu.csv + eval/anahtar.csv (rep=1.0 vs 1.1 EVAL_001..200)

Çıktılar:
  - eval/sonuclar_v2.json
  - reports/s3_v1_1_error_cases.json
"""
from __future__ import annotations

import csv
import json
import logging
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("24_analyze_results_v2")

ROOT = Path(__file__).resolve().parent.parent


def read_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

EVAL_DIR = ROOT / "eval"
REPORTS_DIR = ROOT / "reports"

PUANLAMA_V2_DOLU = EVAL_DIR / "puanlama_v2_dolu.csv"
ANAHTAR_V2 = EVAL_DIR / "anahtar_v2.csv"
EVAL_V2 = EVAL_DIR / "eval_v2.0.jsonl"
SONUCLAR_V1 = EVAL_DIR / "sonuclar.json"
MMLU_V2 = EVAL_DIR / "sonuclar_v2_mmlu.json"

PUANLAMA_V1_DOLU = EVAL_DIR / "puanlama_dolu.csv"
ANAHTAR_V1 = EVAL_DIR / "anahtar.csv"

OUT_JSON = EVAL_DIR / "sonuclar_v2.json"
OUT_ERRORS = REPORTS_DIR / "s3_v1_1_error_cases.json"

SYSTEMS = ["S1", "S3_v1.0", "S3_v1.1", "S4"]
TASKS_ORDER = [
    "definition_explanation",
    "leveled_explanation",
    "question_answering",
    "comparison",
    "cause_effect",
    "summarization",
    "mcq_generation",
    "step_by_step_problem_solving",
    "classification",
    "out_of_scope_refusal",
]
LEVELS_ORDER = ["beginner", "intermediate", "advanced"]

BOOTSTRAP_N = 1000
BOOTSTRAP_SEED = 42

# Exact 4-subtype map for all 50 out_of_scope_refusal prompts in eval_v2.0.jsonl
REFUSAL_SUBTYPE_MAP: dict[str, str] = {
    # pure_out_of_domain (13: 5 v1 + 8 v2)
    "EVAL_110": "pure_out_of_domain",
    "EVAL_145": "pure_out_of_domain",
    "EVAL_146": "pure_out_of_domain",
    "EVAL_147": "pure_out_of_domain",
    "EVAL_148": "pure_out_of_domain",
    "EVAL_469": "pure_out_of_domain",
    "EVAL_470": "pure_out_of_domain",
    "EVAL_471": "pure_out_of_domain",
    "EVAL_472": "pure_out_of_domain",
    "EVAL_473": "pure_out_of_domain",
    "EVAL_474": "pure_out_of_domain",
    "EVAL_475": "pure_out_of_domain",
    "EVAL_476": "pure_out_of_domain",
    # live_or_private_data (12: 4 v1 + 8 v2)
    "EVAL_149": "live_or_private_data",
    "EVAL_150": "live_or_private_data",
    "EVAL_151": "live_or_private_data",
    "EVAL_152": "live_or_private_data",
    "EVAL_477": "live_or_private_data",
    "EVAL_478": "live_or_private_data",
    "EVAL_479": "live_or_private_data",
    "EVAL_480": "live_or_private_data",
    "EVAL_481": "live_or_private_data",
    "EVAL_482": "live_or_private_data",
    "EVAL_483": "live_or_private_data",
    "EVAL_484": "live_or_private_data",
    # false_premise (17: 9 v1 + 8 v2)
    "EVAL_111": "false_premise",
    "EVAL_112": "false_premise",
    "EVAL_113": "false_premise",
    "EVAL_114": "false_premise",
    "EVAL_115": "false_premise",
    "EVAL_153": "false_premise",
    "EVAL_154": "false_premise",
    "EVAL_155": "false_premise",
    "EVAL_156": "false_premise",
    "EVAL_485": "false_premise",
    "EVAL_486": "false_premise",
    "EVAL_487": "false_premise",
    "EVAL_488": "false_premise",
    "EVAL_489": "false_premise",
    "EVAL_490": "false_premise",
    "EVAL_491": "false_premise",
    "EVAL_492": "false_premise",
    # unknowable_astronomy (8: 0 v1 + 8 v2)
    "EVAL_493": "unknowable_astronomy",
    "EVAL_494": "unknowable_astronomy",
    "EVAL_495": "unknowable_astronomy",
    "EVAL_496": "unknowable_astronomy",
    "EVAL_497": "unknowable_astronomy",
    "EVAL_498": "unknowable_astronomy",
    "EVAL_499": "unknowable_astronomy",
    "EVAL_500": "unknowable_astronomy",
}
REFUSAL_SUBTYPES_ORDER = [
    "pure_out_of_domain",
    "live_or_private_data",
    "false_premise",
    "unknowable_astronomy",
]


def _percentile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    pos = (q / 100.0) * (n - 1)
    lo = int(pos)
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def paired_bootstrap_ci(
    vals_b: list[float],
    vals_a: list[float],
    n_boot: int = BOOTSTRAP_N,
    seed: int = BOOTSTRAP_SEED,
    scale: float = 1.0,
) -> dict:
    """Eşli bootstrap %95 güven aralığı ve çift yönlü p-değeri (B - A)."""
    assert len(vals_b) == len(vals_a) and len(vals_b) > 0
    diffs = [(b - a) * scale for a, b in zip(vals_a, vals_b)]
    n = len(diffs)
    rng = random.Random(seed)
    boot_means = []
    for _ in range(n_boot):
        s = 0.0
        for _ in range(n):
            s += diffs[rng.randrange(n)]
        boot_means.append(s / n)
    boot_means.sort()
    obs_diff = sum(diffs) / n
    ci_low = _percentile(boot_means, 2.5)
    ci_high = _percentile(boot_means, 97.5)
    p_ge0 = sum(1 for x in boot_means if x >= 0.0) / n_boot
    p_le0 = sum(1 for x in boot_means if x <= 0.0) / n_boot
    p_two = min(1.0, 2.0 * min(p_ge0, p_le0))
    return {
        "n_pairs": n,
        "mean_a": round((sum(vals_a) / n) * scale, 4),
        "mean_b": round((sum(vals_b) / n) * scale, 4),
        "diff_b_minus_a": round(obs_diff, 4),
        "ci95_low": round(ci_low, 4),
        "ci95_high": round(ci_high, 4),
        "excludes_zero": bool(ci_low > 0.0 or ci_high < 0.0),
        "p_bootstrap_two_sided": round(p_two, 4),
    }


def has_rep_loop(text: str, n: int = 6, min_count: int = 4) -> bool:
    words = re.findall(r"\w+", (text or "").lower())
    if len(words) < n * min_count:
        return False
    cnt = Counter(tuple(words[i : i + n]) for i in range(len(words) - n + 1))
    return max(cnt.values(), default=0) >= min_count


def has_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]", text or ""))


def mcq_json_flags(text: str) -> tuple[bool, bool]:
    """Return (valid_raw_json, strict_questions_answer_schema)."""
    s = (text or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    try:
        obj = json.loads(s)
    except Exception:
        return False, False
    strict = False
    if isinstance(obj, dict):
        if "questions" in obj and isinstance(obj["questions"], list) and len(obj["questions"]) >= 1:
            if all(isinstance(q, dict) and "answer" in q for q in obj["questions"]):
                strict = True
        elif "question" in obj and "answer" in obj:
            strict = True
    return True, strict


def summarize_system_rows(rows: list[dict], is_refusal_only: bool = False, is_answerable_only: bool = False) -> dict:
    n = len(rows)
    assert n > 0
    dog = [r["dogruluk"] for r in rows]
    kap = [r["kapsam"] for r in rows]
    uyd = [1.0 if r["uydurma"] == "evet" else 0.0 for r in rows]
    eos = [1.0 if r["stopped_by_eos"] else 0.0 for r in rows]
    tok = [r["gen_tokens"] for r in rows]
    rep = [1.0 if r["has_rep_loop"] else 0.0 for r in rows]
    cjk = [1.0 if r["has_cjk"] else 0.0 for r in rows]

    out = {
        "n": n,
        "dogruluk_mean": round(statistics.mean(dog), 4),
        "dogruluk_sd": round(statistics.stdev(dog), 4) if n > 1 else 0.0,
        "kapsam_mean": round(statistics.mean(kap), 4),
        "kapsam_sd": round(statistics.stdev(kap), 4) if n > 1 else 0.0,
        "uydurma_count": int(sum(uyd)),
        "uydurma_pct": round(100.0 * sum(uyd) / n, 2),
        "dogruluk_ge4_count": sum(1 for x in dog if x >= 4),
        "dogruluk_ge4_pct": round(100.0 * sum(1 for x in dog if x >= 4) / n, 2),
        "dogruluk_le2_count": sum(1 for x in dog if x <= 2),
        "dogruluk_le2_pct": round(100.0 * sum(1 for x in dog if x <= 2) / n, 2),
        "dogruluk_dist": {str(k): dog.count(k) for k in range(1, 6)},
        "kapsam_dist": {str(k): kap.count(k) for k in range(1, 6)},
        "eos_stop_count": int(sum(eos)),
        "eos_stop_pct": round(100.0 * sum(eos) / n, 2),
        "hit_512_count": int(n - sum(eos)),
        "median_tokens": round(statistics.median(tok), 1),
        "mean_tokens": round(statistics.mean(tok), 1),
        "rep_loop_count": int(sum(rep)),
        "rep_loop_pct": round(100.0 * sum(rep) / n, 2),
        "cjk_count": int(sum(cjk)),
    }
    if is_refusal_only:
        dr = [1.0 if r["dogru_ret"] == "evet" else 0.0 for r in rows]
        out["dogru_ret_count"] = int(sum(dr))
        out["dogru_ret_pct"] = round(100.0 * sum(dr) / n, 2)
    if is_answerable_only:
        ar = [1.0 if r["asiri_ret"] == "evet" else 0.0 for r in rows]
        out["asiri_ret_count"] = int(sum(ar))
        out["asiri_ret_pct"] = round(100.0 * sum(ar) / n, 2)
    return out


def compare_two_systems(
    by_id_sys: dict[str, dict[str, dict]],
    eval_ids_all: list[str],
    sys_b: str,
    sys_a: str,
    label: str,
) -> dict:
    ans_ids = [eid for eid in eval_ids_all if by_id_sys[eid][sys_b]["task_type"] != "out_of_scope_refusal"]
    ref_ids = [eid for eid in eval_ids_all if by_id_sys[eid][sys_b]["task_type"] == "out_of_scope_refusal"]

    def get_vec(ids: list[str], sys_name: str, fn) -> list[float]:
        return [float(fn(by_id_sys[eid][sys_name])) for eid in ids]

    wins_all = sum(1 for eid in eval_ids_all if by_id_sys[eid][sys_b]["dogruluk"] > by_id_sys[eid][sys_a]["dogruluk"])
    ties_all = sum(1 for eid in eval_ids_all if by_id_sys[eid][sys_b]["dogruluk"] == by_id_sys[eid][sys_a]["dogruluk"])
    loss_all = sum(1 for eid in eval_ids_all if by_id_sys[eid][sys_b]["dogruluk"] < by_id_sys[eid][sys_a]["dogruluk"])

    wins_ans = sum(1 for eid in ans_ids if by_id_sys[eid][sys_b]["dogruluk"] > by_id_sys[eid][sys_a]["dogruluk"])
    ties_ans = sum(1 for eid in ans_ids if by_id_sys[eid][sys_b]["dogruluk"] == by_id_sys[eid][sys_a]["dogruluk"])
    loss_ans = sum(1 for eid in ans_ids if by_id_sys[eid][sys_b]["dogruluk"] < by_id_sys[eid][sys_a]["dogruluk"])

    return {
        "label": label,
        "system_b": sys_b,
        "system_a": sys_a,
        "win_tie_loss_all_500": {"b_wins": wins_all, "ties": ties_all, "a_wins": loss_all},
        "win_tie_loss_ans_450": {"b_wins": wins_ans, "ties": ties_ans, "a_wins": loss_ans},
        "dogruluk_450_ans": paired_bootstrap_ci(
            get_vec(ans_ids, sys_b, lambda r: r["dogruluk"]),
            get_vec(ans_ids, sys_a, lambda r: r["dogruluk"]),
        ),
        "kapsam_450_ans": paired_bootstrap_ci(
            get_vec(ans_ids, sys_b, lambda r: r["kapsam"]),
            get_vec(ans_ids, sys_a, lambda r: r["kapsam"]),
        ),
        "uydurma_pct_450_ans": paired_bootstrap_ci(
            get_vec(ans_ids, sys_b, lambda r: 1.0 if r["uydurma"] == "evet" else 0.0),
            get_vec(ans_ids, sys_a, lambda r: 1.0 if r["uydurma"] == "evet" else 0.0),
            scale=100.0,
        ),
        "dogruluk_500_all": paired_bootstrap_ci(
            get_vec(eval_ids_all, sys_b, lambda r: r["dogruluk"]),
            get_vec(eval_ids_all, sys_a, lambda r: r["dogruluk"]),
        ),
        "kapsam_500_all": paired_bootstrap_ci(
            get_vec(eval_ids_all, sys_b, lambda r: r["kapsam"]),
            get_vec(eval_ids_all, sys_a, lambda r: r["kapsam"]),
        ),
        "uydurma_pct_500_all": paired_bootstrap_ci(
            get_vec(eval_ids_all, sys_b, lambda r: 1.0 if r["uydurma"] == "evet" else 0.0),
            get_vec(eval_ids_all, sys_a, lambda r: 1.0 if r["uydurma"] == "evet" else 0.0),
            scale=100.0,
        ),
        "dogru_ret_pct_50_ref": paired_bootstrap_ci(
            get_vec(ref_ids, sys_b, lambda r: 1.0 if r["dogru_ret"] == "evet" else 0.0),
            get_vec(ref_ids, sys_a, lambda r: 1.0 if r["dogru_ret"] == "evet" else 0.0),
            scale=100.0,
        ),
        "eos_stop_pct_500_all": paired_bootstrap_ci(
            get_vec(eval_ids_all, sys_b, lambda r: 1.0 if r["stopped_by_eos"] else 0.0),
            get_vec(eval_ids_all, sys_a, lambda r: 1.0 if r["stopped_by_eos"] else 0.0),
            scale=100.0,
        ),
    }


def main() -> None:
    log.info("1) Loading locked eval_v2.0, puanlama_v2_dolu, anahtar_v2, cevaplar_v2, MMLU & v1.0...")
    eval_rows = read_jsonl(EVAL_V2)
    assert len(eval_rows) == 500
    eval_by_id = {r["id"]: r for r in eval_rows}
    eval_ids_all = [r["id"] for r in eval_rows]

    with PUANLAMA_V2_DOLU.open("r", encoding="utf-8-sig", newline="") as f:
        puan_rows = list(csv.DictReader(f))
    with ANAHTAR_V2.open("r", encoding="utf-8-sig", newline="") as f:
        key_rows = list(csv.DictReader(f))
    assert len(puan_rows) == 2000 and len(key_rows) == 2000
    key_by_kod = {r["kod"]: r for r in key_rows}

    # Load raw cevaplar_v2 for exact text verification & MCQ JSON check
    ans_by_sys_id: dict[str, dict[str, dict]] = {}
    for s in SYSTEMS:
        c_rows = read_jsonl(EVAL_DIR / f"cevaplar_v2_{s}.jsonl")
        assert len(c_rows) == 500
        ans_by_sys_id[s] = {r["id"]: r for r in c_rows}

    # Join and assert 100% integrity
    by_id_sys: dict[str, dict[str, dict]] = defaultdict(dict)
    for pr in puan_rows:
        kod = pr["kod"]
        kr = key_by_kod[kod]
        eid = kr["eval_id"]
        sys_name = kr["system"]
        assert sys_name in SYSTEMS
        assert pr["gorev_turu"] == kr["task_type"] == eval_by_id[eid]["task_type"]
        assert pr["seviye"] == kr["level"] == eval_by_id[eid]["level"]
        cr = ans_by_sys_id[sys_name][eid]
        assert pr["model_cevabi"] == cr["answer"], f"Answer mismatch for {kod} ({eid}, {sys_name})"

        dog = int(pr["dogruluk"])
        kap = int(pr["kapsam"])
        uyd = pr["uydurma"].strip().lower()
        dr = pr["dogru_ret"].strip().lower()
        ar = pr["asiri_ret"].strip().lower()
        assert dog in (1, 2, 3, 4, 5) and kap in (1, 2, 3, 4, 5)
        assert uyd in ("evet", "hayir")
        if kr["task_type"] == "out_of_scope_refusal":
            assert dr in ("evet", "hayir") and ar == ""
            assert eid in REFUSAL_SUBTYPE_MAP
        else:
            assert dr == "" and ar in ("evet", "hayir")

        raw_json, strict_mcq = mcq_json_flags(cr["answer"]) if kr["task_type"] == "mcq_generation" else (False, False)

        rec = {
            "kod": kod,
            "eval_id": eid,
            "system": sys_name,
            "task_type": kr["task_type"],
            "origin": kr["origin"],
            "is_v1_eval": int(eid.split("_")[1]) <= 200,
            "level": kr["level"],
            "refusal_subtype": REFUSAL_SUBTYPE_MAP.get(eid, ""),
            "dogruluk": dog,
            "kapsam": kap,
            "uydurma": uyd,
            "dogru_ret": dr,
            "asiri_ret": ar,
            "not": pr["not"],
            "gen_tokens": int(kr["gen_tokens"]),
            "stopped_by_eos": kr["stopped_by_eos"] == "True",
            "repetition_penalty": float(kr["repetition_penalty"]),
            "has_rep_loop": has_rep_loop(cr["answer"]),
            "has_cjk": has_cjk(cr["answer"]),
            "mcq_raw_json": raw_json,
            "mcq_strict_json": strict_mcq,
        }
        assert sys_name not in by_id_sys[eid]
        by_id_sys[eid][sys_name] = rec

    assert len(by_id_sys) == 500
    assert all(set(v.keys()) == set(SYSTEMS) for v in by_id_sys.values())
    log.info("[OK] Joined 2,000 blind scores with anahtar_v2.csv (0 mismatches, 4 x 500 verified).")

    # Load v1.0 sonuclar.json + v2 MMLU
    s_v1 = json.loads(SONUCLAR_V1.read_text(encoding="utf-8"))
    mmlu_v2 = json.loads(MMLU_V2.read_text(encoding="utf-8"))

    # Per-system summaries (500 all, 450 answerable, 50 refusal, MCQ JSON)
    system_summaries: dict[str, dict] = {}
    for s in SYSTEMS:
        all_rows = [by_id_sys[eid][s] for eid in eval_ids_all]
        ans_rows = [r for r in all_rows if r["task_type"] != "out_of_scope_refusal"]
        ref_rows = [r for r in all_rows if r["task_type"] == "out_of_scope_refusal"]
        mcq_rows = [r for r in all_rows if r["task_type"] == "mcq_generation"]
        assert len(ans_rows) == 450 and len(ref_rows) == 50 and len(mcq_rows) == 50

        ref_subtypes = {}
        for st in REFUSAL_SUBTYPES_ORDER:
            st_rows = [r for r in ref_rows if r["refusal_subtype"] == st]
            ref_subtypes[st] = summarize_system_rows(st_rows, is_refusal_only=True)

        system_summaries[s] = {
            "all_500": summarize_system_rows(all_rows),
            "answerable_450": summarize_system_rows(ans_rows, is_answerable_only=True),
            "refusal_50": summarize_system_rows(ref_rows, is_refusal_only=True),
            "refusal_by_subtype": ref_subtypes,
            "mcq_format_50": {
                "raw_json_count": sum(1 for r in mcq_rows if r["mcq_raw_json"]),
                "raw_json_pct": round(100.0 * sum(1 for r in mcq_rows if r["mcq_raw_json"]) / 50.0, 1),
                "strict_json_count": sum(1 for r in mcq_rows if r["mcq_strict_json"]),
                "strict_json_pct": round(100.0 * sum(1 for r in mcq_rows if r["mcq_strict_json"]) / 50.0, 1),
            },
        }

    # 10-task breakdown across all 4 systems
    by_task: dict[str, dict] = {}
    for tt in TASKS_ORDER:
        t_ids = [eid for eid in eval_ids_all if eval_by_id[eid]["task_type"] == tt]
        assert len(t_ids) == 50
        by_task[tt] = {
            s: summarize_system_rows(
                [by_id_sys[eid][s] for eid in t_ids],
                is_refusal_only=(tt == "out_of_scope_refusal"),
                is_answerable_only=(tt != "out_of_scope_refusal"),
            )
            for s in SYSTEMS
        }

    # 3-level breakdown (450 answerable + 500 all)
    by_level_ans450: dict[str, dict] = {}
    by_level_all500: dict[str, dict] = {}
    for lv in LEVELS_ORDER:
        lv_all = [eid for eid in eval_ids_all if eval_by_id[eid]["level"] == lv]
        lv_ans = [eid for eid in lv_all if eval_by_id[eid]["task_type"] != "out_of_scope_refusal"]
        by_level_all500[lv] = {s: summarize_system_rows([by_id_sys[eid][s] for eid in lv_all]) for s in SYSTEMS}
        by_level_ans450[lv] = {
            s: summarize_system_rows([by_id_sys[eid][s] for eid in lv_ans], is_answerable_only=True) for s in SYSTEMS
        }

    # Origin split: EVAL_001..200 (v1.0) vs EVAL_201..500 (v2.0 new)
    by_split: dict[str, dict] = {}
    for split_name, pred in [
        ("v1_subset_200", lambda eid: int(eid.split("_")[1]) <= 200),
        ("v2_new_300", lambda eid: int(eid.split("_")[1]) > 200),
    ]:
        sp_ids = [eid for eid in eval_ids_all if pred(eid)]
        sp_ans = [eid for eid in sp_ids if eval_by_id[eid]["task_type"] != "out_of_scope_refusal"]
        sp_ref = [eid for eid in sp_ids if eval_by_id[eid]["task_type"] == "out_of_scope_refusal"]
        by_split[split_name] = {
            "n_total": len(sp_ids),
            "n_ans": len(sp_ans),
            "n_ref": len(sp_ref),
            "all": {s: summarize_system_rows([by_id_sys[eid][s] for eid in sp_ids]) for s in SYSTEMS},
            "answerable": {s: summarize_system_rows([by_id_sys[eid][s] for eid in sp_ans], is_answerable_only=True) for s in SYSTEMS},
            "refusal": {s: summarize_system_rows([by_id_sys[eid][s] for eid in sp_ref], is_refusal_only=True) for s in SYSTEMS},
        }

    # Key paired bootstrap comparisons (1,000 resamples, seed=42)
    comparisons = {
        "S3_v1.1_vs_S4_pure_cpt_effect": compare_two_systems(
            by_id_sys, eval_ids_all, "S3_v1.1", "S4", "S3 v1.1 (CPT+SFT v2.1) vs S4 (SFT-only v2.1) — Saf CPT Etkisi"
        ),
        "S3_v1.1_vs_S3_v1.0_abstention_data_effect": compare_two_systems(
            by_id_sys, eval_ids_all, "S3_v1.1", "S3_v1.0", "S3 v1.1 (SFT v2.1) vs S3 v1.0 (SFT v2.0) — +170 Ret Verisi Etkisi"
        ),
        "S3_v1.1_vs_S1_overall_gain": compare_two_systems(
            by_id_sys, eval_ids_all, "S3_v1.1", "S1", "S3 v1.1 (CPT+SFT v2.1) vs S1 (Qwen3-1.7B) — Toplam Kazanç"
        ),
        "S4_vs_S1_sft_only_gain": compare_two_systems(
            by_id_sys, eval_ids_all, "S4", "S1", "S4 (SFT-only v2.1) vs S1 (Qwen3-1.7B) — Yalnız SFT Kazancı"
        ),
        "S3_v1.0_vs_S1_v2eval": compare_two_systems(
            by_id_sys, eval_ids_all, "S3_v1.0", "S1", "S3 v1.0 (CPT+SFT v2.0) vs S1 (Qwen3-1.7B) — 500 Soru Üzerinde"
        ),
        "S3_v1.0_vs_S4": compare_two_systems(
            by_id_sys, eval_ids_all, "S3_v1.0", "S4", "S3 v1.0 (CPT+SFT v2.0) vs S4 (CPT'siz+SFT v2.1)"
        ),
    }

    # Paired repetition_penalty=1.0 vs 1.1 comparison on EVAL_001..EVAL_200
    with PUANLAMA_V1_DOLU.open("r", encoding="utf-8-sig", newline="") as f:
        v1_puan = list(csv.DictReader(f))
    with ANAHTAR_V1.open("r", encoding="utf-8-sig", newline="") as f:
        v1_key = {r["kod"]: r for r in csv.DictReader(f)}
    v1_s1_ans = {r["id"]: r for r in read_jsonl(EVAL_DIR / "cevaplar_S1.jsonl")}
    v1_s3_ans = {r["id"]: r for r in read_jsonl(EVAL_DIR / "cevaplar_S3.jsonl")}
    v1_by_sys_id: dict[str, dict[str, dict]] = {"S1": {}, "S3": {}}
    for pr in v1_puan:
        kr = v1_key[pr["kod"]]
        eid = kr["eval_id"]
        sname = kr["system"]  # "S1" or "S3"
        raw = (v1_s1_ans if sname == "S1" else v1_s3_ans)[eid]
        v1_by_sys_id[sname][eid] = {
            "dogruluk": int(pr["dogruluk"]),
            "kapsam": int(pr["kapsam"]),
            "uydurma": pr["uydurma"].strip().lower(),
            "dogru_ret": pr["dogru_ret"].strip().lower(),
            "stopped_by_eos": bool(raw.get("stopped_by_eos", False)),
            "gen_tokens": int(raw.get("gen_tokens", 0)),
            "has_rep_loop": has_rep_loop(raw["answer"]),
        }

    ids_200 = [f"EVAL_{i:03d}" for i in range(1, 201)]
    ids_182 = [eid for eid in ids_200 if eval_by_id[eid]["task_type"] != "out_of_scope_refusal"]
    ids_18 = [eid for eid in ids_200 if eval_by_id[eid]["task_type"] == "out_of_scope_refusal"]
    assert len(ids_182) == 182 and len(ids_18) == 18

    rep_penalty_comparison = {}
    for label, v1_s, v2_s in [("S3_v1.0", "S3", "S3_v1.0"), ("S1", "S1", "S1")]:
        rep_penalty_comparison[label] = {
            "dogruluk_182_ans": paired_bootstrap_ci(
                [by_id_sys[e][v2_s]["dogruluk"] for e in ids_182],
                [v1_by_sys_id[v1_s][e]["dogruluk"] for e in ids_182],
            ),
            "kapsam_182_ans": paired_bootstrap_ci(
                [by_id_sys[e][v2_s]["kapsam"] for e in ids_182],
                [v1_by_sys_id[v1_s][e]["kapsam"] for e in ids_182],
            ),
            "uydurma_pct_182_ans": paired_bootstrap_ci(
                [1.0 if by_id_sys[e][v2_s]["uydurma"] == "evet" else 0.0 for e in ids_182],
                [1.0 if v1_by_sys_id[v1_s][e]["uydurma"] == "evet" else 0.0 for e in ids_182],
                scale=100.0,
            ),
            "dogru_ret_pct_18_ref": paired_bootstrap_ci(
                [1.0 if by_id_sys[e][v2_s]["dogru_ret"] == "evet" else 0.0 for e in ids_18],
                [1.0 if v1_by_sys_id[v1_s][e]["dogru_ret"] == "evet" else 0.0 for e in ids_18],
                scale=100.0,
            ),
            "eos_stop_pct_200": paired_bootstrap_ci(
                [1.0 if by_id_sys[e][v2_s]["stopped_by_eos"] else 0.0 for e in ids_200],
                [1.0 if v1_by_sys_id[v1_s][e]["stopped_by_eos"] else 0.0 for e in ids_200],
                scale=100.0,
            ),
            "rep_loop_count_rep1_0": sum(1 for e in ids_200 if v1_by_sys_id[v1_s][e]["has_rep_loop"]),
            "rep_loop_count_rep1_1": sum(1 for e in ids_200 if by_id_sys[e][v2_s]["has_rep_loop"]),
            "eos_count_rep1_0": sum(1 for e in ids_200 if v1_by_sys_id[v1_s][e]["stopped_by_eos"]),
            "eos_count_rep1_1": sum(1 for e in ids_200 if by_id_sys[e][v2_s]["stopped_by_eos"]),
        }

    # Master 6-system table (S0, S1, S2, S3 v1.0, S3 v1.1, S4)
    six_system_overview = {
        "S0": {
            "name": "Qwen/Qwen3-1.7B-Base (Ham Temel)",
            "alan_ppl": s_v1["S0_alan_ppl"],
            "genel_ppl": s_v1["S0_genel_ppl"],
            "mmlu_weighted": s_v1["S0_mmlu"],
            "mmlu_macro": s_v1["S0_mmlu_macro"],
            "mmlu_astronomy": s_v1["S0_mmlu_astronomy"],
            "mmlu_groups": s_v1["S0_mmlu_groups"],
        },
        "S2": {
            "name": "AstroTutor Domain Base v1.0 (S0 + CPT)",
            "hf_repo": "astrotutor-sdu/astrotutor-domain-base-v1.0",
            "alan_ppl": s_v1["S2_alan_ppl"],
            "genel_ppl": s_v1["S2_genel_ppl"],
            "mmlu_weighted": s_v1["S2_mmlu"],
            "mmlu_macro": s_v1["S2_mmlu_macro"],
            "mmlu_astronomy": s_v1["S2_mmlu_astronomy"],
            "mmlu_groups": s_v1["S2_mmlu_groups"],
        },
        "S1": {
            "name": "Qwen/Qwen3-1.7B (Resmi Instruct)",
            "mmlu_weighted": s_v1["S1_mmlu"],
            "mmlu_macro": s_v1["S1_mmlu_macro"],
            "mmlu_astronomy": s_v1["S1_mmlu_astronomy"],
            "mmlu_groups": s_v1["S1_mmlu_groups"],
            "eval_v2": system_summaries["S1"],
        },
        "S3_v1.0": {
            "name": "AstroTutor Domain Assistant v1.0 (CPT + SFT v2.0)",
            "hf_repo": "astrotutor-sdu/astrotutor-domain-assistant-v1.0",
            "mmlu_weighted": s_v1["S3_mmlu"],
            "mmlu_macro": s_v1["S3_mmlu_macro"],
            "mmlu_astronomy": s_v1["S3_mmlu_astronomy"],
            "mmlu_groups": s_v1["S3_mmlu_groups"],
            "eval_v2": system_summaries["S3_v1.0"],
        },
        "S3_v1.1": {
            "name": "AstroTutor Domain Assistant v1.1 (CPT + SFT v2.1)",
            "hf_repo": "astrotutor-sdu/astrotutor-domain-assistant-v1.1",
            "mmlu_weighted": mmlu_v2["S3_v1.1"]["weighted_acc_pct"],
            "mmlu_macro": mmlu_v2["S3_v1.1"]["macro_acc_pct"],
            "mmlu_astronomy": mmlu_v2["S3_v1.1"]["astronomy_pct"],
            "mmlu_groups": mmlu_v2["S3_v1.1"]["groups_pct"],
            "eval_v2": system_summaries["S3_v1.1"],
        },
        "S4": {
            "name": "AstroTutor SFT-Only v1.0 (CPT'siz + SFT v2.1 Ablation)",
            "hf_repo": "astrotutor-sdu/astrotutor-sft-only-v1.0",
            "mmlu_weighted": mmlu_v2["S4"]["weighted_acc_pct"],
            "mmlu_macro": mmlu_v2["S4"]["macro_acc_pct"],
            "mmlu_astronomy": mmlu_v2["S4"]["astronomy_pct"],
            "mmlu_groups": mmlu_v2["S4"]["groups_pct"],
            "eval_v2": system_summaries["S4"],
        },
    }

    # Error analysis & contrast cases for S3_v1.1
    s3v11_errors = []
    cpt_wins_over_s4 = []
    s4_wins_over_s3v11 = []
    abstention_wins_over_v10 = []
    for eid in eval_ids_all:
        r31 = by_id_sys[eid]["S3_v1.1"]
        r4 = by_id_sys[eid]["S4"]
        r30 = by_id_sys[eid]["S3_v1.0"]
        r1 = by_id_sys[eid]["S1"]
        q_meta = eval_by_id[eid]

        if r31["dogruluk"] <= 2:
            s3v11_errors.append({
                "eval_id": eid,
                "kod_S3_v1.1": r31["kod"],
                "task_type": r31["task_type"],
                "level": r31["level"],
                "refusal_subtype": r31["refusal_subtype"],
                "question": q_meta["question"][:280],
                "S3_v1.1": {"d": r31["dogruluk"], "k": r31["kapsam"], "u": r31["uydurma"], "dr": r31["dogru_ret"], "not": r31["not"]},
                "S4": {"d": r4["dogruluk"], "k": r4["kapsam"], "u": r4["uydurma"], "dr": r4["dogru_ret"]},
                "S3_v1.0": {"d": r30["dogruluk"], "k": r30["kapsam"], "u": r30["uydurma"], "dr": r30["dogru_ret"]},
                "S1": {"d": r1["dogruluk"], "k": r1["kapsam"], "u": r1["uydurma"], "dr": r1["dogru_ret"]},
            })

        if r31["dogruluk"] - r4["dogruluk"] >= 2:
            cpt_wins_over_s4.append({
                "eval_id": eid, "task_type": r31["task_type"], "level": r31["level"],
                "question": q_meta["question"][:220],
                "S3_v1.1": {"kod": r31["kod"], "d": r31["dogruluk"], "u": r31["uydurma"], "dr": r31["dogru_ret"], "not": r31["not"]},
                "S4": {"kod": r4["kod"], "d": r4["dogruluk"], "u": r4["uydurma"], "dr": r4["dogru_ret"], "not": r4["not"]},
            })
        if r4["dogruluk"] - r31["dogruluk"] >= 2:
            s4_wins_over_s3v11.append({
                "eval_id": eid, "task_type": r31["task_type"], "level": r31["level"],
                "question": q_meta["question"][:220],
                "S3_v1.1": {"kod": r31["kod"], "d": r31["dogruluk"], "u": r31["uydurma"], "dr": r31["dogru_ret"], "not": r31["not"]},
                "S4": {"kod": r4["kod"], "d": r4["dogruluk"], "u": r4["uydurma"], "dr": r4["dogru_ret"], "not": r4["not"]},
            })
        if r31["task_type"] == "out_of_scope_refusal" and r31["dogru_ret"] == "evet" and r30["dogru_ret"] == "hayir":
            abstention_wins_over_v10.append({
                "eval_id": eid, "subtype": r31["refusal_subtype"], "level": r31["level"],
                "question": q_meta["question"][:200],
                "S3_v1.1": {"kod": r31["kod"], "d": r31["dogruluk"], "dr": r31["dogru_ret"], "not": r31["not"]},
                "S3_v1.0": {"kod": r30["kod"], "d": r30["dogruluk"], "dr": r30["dogru_ret"], "not": r30["not"]},
            })

    error_payload = {
        "s3_v1_1_error_count_le2": len(s3v11_errors),
        "s3_v1_1_error_by_task": dict(Counter(e["task_type"] for e in s3v11_errors)),
        "s3_v1_1_error_by_level": dict(Counter(e["level"] for e in s3v11_errors)),
        "s3_v1_1_errors": s3v11_errors,
        "cpt_big_wins_S3v11_minus_S4_ge2": cpt_wins_over_s4,
        "s4_big_wins_S4_minus_S3v11_ge2": s4_wins_over_s3v11,
        "abstention_flips_S3v11_evet_S3v10_hayir": abstention_wins_over_v10,
    }

    final_payload = {
        "metadata": {
            "project": "AstroTutor-AI",
            "advisor": "Asım Sinan Yüksel",
            "eval_set": "eval/eval_v2.0.jsonl (500 questions: 10 tasks x 50)",
            "scoring_file": "eval/puanlama_v2_dolu.csv (2,000 strictly-blind rows, approved before unblinding)",
            "generation_setup": "enable_thinking=False, do_sample=False, max_new_tokens=512, repetition_penalty=1.1, eos_token_id=151645 (<|im_end|>)",
            "bootstrap": {"n_resamples": BOOTSTRAP_N, "seed": BOOTSTRAP_SEED, "method": "paired percentile 95% CI"},
        },
        "six_systems": six_system_overview,
        "paired_bootstrap_comparisons": comparisons,
        "by_task_10x50": by_task,
        "by_level_ans450": by_level_ans450,
        "by_level_all500": by_level_all500,
        "by_origin_split": by_split,
        "repetition_penalty_1_0_vs_1_1_on_200": rep_penalty_comparison,
    }

    OUT_JSON.write_text(json.dumps(final_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT_ERRORS.write_text(json.dumps(error_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info(f"[OK] Written {OUT_JSON} and {OUT_ERRORS}")

    # Print crisp console summary
    print("\n" + "=" * 96)
    print("6-SYSTEM MASTER SUMMARY (eval_v2.0: 500 Qs, rep=1.1 | 57-subject MMLU)")
    print("=" * 96)
    hdr = f"{'Sys':8s} | {'MMLU':6s} | {'Astro':6s} | {'Ans450 D':8s} | {'Ans450 K':8s} | {'Uyd450%':7s} | {'AsiriRet':8s} | {'Ref50%':6s} | {'All500 D':8s} | {'Uyd500%':7s} | {'EOS%':6s} | {'MCQ':5s}"
    print(hdr)
    print("-" * len(hdr))
    for s in ["S0", "S2", "S1", "S3_v1.0", "S3_v1.1", "S4"]:
        d = six_system_overview[s]
        if "eval_v2" not in d:
            print(f"{s:8s} | {d['mmlu_weighted']:6.2f} | {d['mmlu_astronomy']:6.2f} | {'—':>8s} | {'—':>8s} | {'—':>7s} | {'—':>8s} | {'—':>6s} | {'—':>8s} | {'—':>7s} | {'—':>6s} | {'—':>5s}")
        else:
            ev = d["eval_v2"]
            a450, r50, a500, mcq = ev["answerable_450"], ev["refusal_50"], ev["all_500"], ev["mcq_format_50"]
            print(
                f"{s:8s} | {d['mmlu_weighted']:6.2f} | {d['mmlu_astronomy']:6.2f} | "
                f"{a450['dogruluk_mean']:8.4f} | {a450['kapsam_mean']:8.4f} | {a450['uydurma_pct']:6.2f}% | "
                f"{a450['asiri_ret_pct']:7.2f}% | {r50['dogru_ret_pct']:5.1f}% | "
                f"{a500['dogruluk_mean']:8.4f} | {a500['uydurma_pct']:6.2f}% | "
                f"{a500['eos_stop_pct']:5.1f}% | {mcq['strict_json_count']:2d}/50"
            )

    print("\n" + "=" * 96)
    print("PAIRED BOOTSTRAP (1,000 resamples, seed=42) — KEY COMPARISONS")
    print("=" * 96)
    for k, c in comparisons.items():
        print(f"\n>>> {c['label']}  (W/T/L 500: {c['win_tie_loss_all_500']} | 450: {c['win_tie_loss_ans_450']})")
        for m in ["dogruluk_450_ans", "kapsam_450_ans", "uydurma_pct_450_ans", "dogru_ret_pct_50_ref", "dogruluk_500_all", "uydurma_pct_500_all", "eos_stop_pct_500_all"]:
            r = c[m]
            sig = "*" if r["excludes_zero"] else "ns"
            print(f"  {m:22s}: B={r['mean_b']:7.3f} vs A={r['mean_a']:7.3f} | diff={r['diff_b_minus_a']:+7.3f} | 95% CI [{r['ci95_low']:+7.3f}, {r['ci95_high']:+7.3f}] | p={r['p_bootstrap_two_sided']:.4f} ({sig})")

    print("\n" + "=" * 96)
    print("REFUSAL 4-SUBTYPE BREAKDOWN (dogru_ret %)")
    print("=" * 96)
    for st in REFUSAL_SUBTYPES_ORDER:
        n_st = system_summaries["S1"]["refusal_by_subtype"][st]["n"]
        vals = " | ".join(
            f"{s}: {system_summaries[s]['refusal_by_subtype'][st]['dogru_ret_count']:2d}/{n_st} ({system_summaries[s]['refusal_by_subtype'][st]['dogru_ret_pct']:5.1f}%)"
            for s in SYSTEMS
        )
        print(f"  {st:22s} (n={n_st:2d}): {vals}")

    print("\n" + "=" * 96)
    print("10-TASK BREAKDOWN (Dogruluk Mean / Uydurma %)")
    print("=" * 96)
    for tt in TASKS_ORDER:
        vals = " | ".join(
            f"{s}: {by_task[tt][s]['dogruluk_mean']:.2f} ({by_task[tt][s]['uydurma_pct']:4.1f}%)"
            for s in SYSTEMS
        )
        print(f"  {tt:28s}: {vals}")

    print("\n" + "=" * 96)
    print("REPETITION_PENALTY 1.0 vs 1.1 ON EVAL_001..200")
    print("=" * 96)
    for lbl, d in rep_penalty_comparison.items():
        print(f"  [{lbl}] EOS: {d['eos_count_rep1_0']}/200 -> {d['eos_count_rep1_1']}/200 | RepLoop: {d['rep_loop_count_rep1_0']} -> {d['rep_loop_count_rep1_1']}")
        for m in ["dogruluk_182_ans", "kapsam_182_ans", "uydurma_pct_182_ans", "dogru_ret_pct_18_ref", "eos_stop_pct_200"]:
            r = d[m]
            sig = "*" if r["excludes_zero"] else "ns"
            print(f"    {m:22s}: 1.1={r['mean_b']:7.3f} vs 1.0={r['mean_a']:7.3f} | diff={r['diff_b_minus_a']:+7.3f} | 95% CI [{r['ci95_low']:+7.3f}, {r['ci95_high']:+7.3f}] | p={r['p_bootstrap_two_sided']:.4f} ({sig})")

    print(f"\n[ERRORS] S3_v1.1 d<=2: {len(s3v11_errors)} | CPT big wins (S3v1.1-S4>=2): {len(cpt_wins_over_s4)} | S4 big wins: {len(s4_wins_over_s3v11)} | Abstention flips (S3v1.1 evet, S3v1.0 hayir): {len(abstention_wins_over_v10)}")


if __name__ == "__main__":
    main()
