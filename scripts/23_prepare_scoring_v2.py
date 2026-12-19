"""23 — Danışman Revizyonu Adım 5: 4 sistemin (S1, S3 v1.0, S3 v1.1, S4) 500'er cevabından
2.000 satırlık tam kör puanlama tablosu (eval/puanlama_v2.csv + gizli eval/anahtar_v2.csv) oluşturur.

Girdiler:
  - eval/eval_v2.0.jsonl            (kilitli 500 soru + referans cevaplar)
  - eval/cevaplar_v2_S1.jsonl       (S1'in 500 cevabı, rep=1.1)
  - eval/cevaplar_v2_S3_v1.0.jsonl  (S3 v1.0'ın 500 cevabı, rep=1.1)
  - eval/cevaplar_v2_S3_v1.1.jsonl  (S3 v1.1'in 500 cevabı, rep=1.1)
  - eval/cevaplar_v2_S4.jsonl       (S4'ün 500 cevabı, rep=1.1)

Çıktılar:
  - eval/puanlama_v2.csv            (2.000 karıştırılmış satır, C0001..C2000; sistem adı GİZLİ!
                                     asiri_ret sütunu dahil!)
  - eval/anahtar_v2.csv             (C0001..C2000 -> eval_id + system; puanlama onaylanana kadar AÇILMAZ!)
"""
from __future__ import annotations

import csv
import random
import sys
from collections import Counter
from pathlib import Path

from common import ROOT, get_logger, read_jsonl

log = get_logger("23_prepare_scoring_v2")

EVAL_DIR = ROOT / "eval"
EVAL_PATH = EVAL_DIR / "eval_v2.0.jsonl"
SYSTEM_FILES = [
    ("S1", EVAL_DIR / "cevaplar_v2_S1.jsonl"),
    ("S3_v1.0", EVAL_DIR / "cevaplar_v2_S3_v1.0.jsonl"),
    ("S3_v1.1", EVAL_DIR / "cevaplar_v2_S3_v1.1.jsonl"),
    ("S4", EVAL_DIR / "cevaplar_v2_S4.jsonl"),
]
PUANLAMA_PATH = EVAL_DIR / "puanlama_v2.csv"
ANAHTAR_PATH = EVAL_DIR / "anahtar_v2.csv"

SEED = 42


def main() -> int:
    if not EVAL_PATH.exists():
        raise SystemExit(f"Eksik girdi dosyası: {EVAL_PATH}")
    eval_rows = list(read_jsonl(EVAL_PATH))
    eval_by_id = {r["id"]: r for r in eval_rows}
    assert len(eval_rows) == 500, f"eval_v2.0.jsonl 500 satır olmalı (bulunan: {len(eval_rows)})"

    ans_by_sys: dict[str, dict[str, dict]] = {}
    for sys_name, path in SYSTEM_FILES:
        if not path.exists():
            raise SystemExit(f"Eksik cevap dosyası: {path}")
        rows = list(read_jsonl(path))
        by_id = {r["id"]: r for r in rows}
        assert len(rows) == 500 and set(by_id) == set(eval_by_id), f"{sys_name} ID kümesi eval_v2.0 ile eşleşmiyor!"
        ans_by_sys[sys_name] = by_id

    # 2.000 satırlık birleşik havuz (4 sistem x 500 soru)
    pool: list[dict] = []
    for eid in sorted(eval_by_id.keys()):
        ev = eval_by_id[eid]
        for sys_name, _ in SYSTEM_FILES:
            ans_row = ans_by_sys[sys_name][eid]
            ans_text = (ans_row.get("answer") or "").strip()
            assert ans_text, f"Boş cevap bulundu: {sys_name} / {eid}"
            pool.append({
                "eval_id": eid,
                "system": sys_name,
                "task_type": ev["task_type"],
                "origin": ev["origin"],
                "level": ev["level"],
                "question": ev["question"],
                "reference_answer": ev["reference_answer"],
                "model_answer": ans_text,
                "gen_tokens": ans_row.get("gen_tokens", ""),
                "stopped_by_eos": ans_row.get("stopped_by_eos", ""),
                "repetition_penalty": ans_row.get("repetition_penalty", ""),
            })

    # Deterministik rastgele karıştırma (tam körlük)
    rng = random.Random(SEED)
    rng.shuffle(pool)

    puanlama_fields = [
        "kod",
        "gorev_turu",
        "seviye",
        "soru",
        "referans_cevap",
        "model_cevabi",
        "dogruluk",
        "kapsam",
        "uydurma",
        "dogru_ret",
        "asiri_ret",
        "puanlayan",
        "not",
    ]
    anahtar_fields = [
        "kod",
        "eval_id",
        "system",
        "task_type",
        "origin",
        "level",
        "gen_tokens",
        "stopped_by_eos",
        "repetition_penalty",
    ]

    with PUANLAMA_PATH.open("w", encoding="utf-8-sig", newline="") as fp, \
            ANAHTAR_PATH.open("w", encoding="utf-8-sig", newline="") as fa:
        wp = csv.DictWriter(fp, fieldnames=puanlama_fields)
        wa = csv.DictWriter(fa, fieldnames=anahtar_fields)
        wp.writeheader()
        wa.writeheader()

        for idx, item in enumerate(pool, 1):
            kod = f"C{idx:04d}"
            wp.writerow({
                "kod": kod,
                "gorev_turu": item["task_type"],
                "seviye": item["level"],
                "soru": item["question"],
                "referans_cevap": item["reference_answer"],
                "model_cevabi": item["model_answer"],
                "dogruluk": "",
                "kapsam": "",
                "uydurma": "",
                "dogru_ret": "",
                "asiri_ret": "",
                "puanlayan": "",
                "not": "",
            })
            wa.writerow({
                "kod": kod,
                "eval_id": item["eval_id"],
                "system": item["system"],
                "task_type": item["task_type"],
                "origin": item["origin"],
                "level": item["level"],
                "gen_tokens": item["gen_tokens"],
                "stopped_by_eos": item["stopped_by_eos"],
                "repetition_penalty": item["repetition_penalty"],
            })

    # Körlük ve bütünlük doğrulaması (hiçbir kod <-> sistem eşleşmesi ekrana yazdırılmaz!)
    with PUANLAMA_PATH.open("r", encoding="utf-8-sig", newline="") as fp:
        p_rows = list(csv.DictReader(fp))
    with ANAHTAR_PATH.open("r", encoding="utf-8-sig", newline="") as fa:
        a_rows = list(csv.DictReader(fa))

    sys_counts = Counter(r["system"] for r in a_rows)
    refusal_count = sum(1 for r in p_rows if r["gorev_turu"] == "out_of_scope_refusal")
    answerable_count = len(p_rows) - refusal_count
    assert len(p_rows) == 2000 and len(a_rows) == 2000
    assert sys_counts == {"S1": 500, "S3_v1.0": 500, "S3_v1.1": 500, "S4": 500}
    assert "system" not in p_rows[0] and "eval_id" not in p_rows[0]
    assert all(r["dogruluk"] == "" and r["kapsam"] == "" and r["asiri_ret"] == "" for r in p_rows)

    log.info(f"[OK] Kör puanlama tablosu hazır -> {PUANLAMA_PATH} (2.000 satır, C0001..C2000)")
    log.info(f"[OK] Gizli anahtar tablosu hazır -> {ANAHTAR_PATH} (4 x 500 — puanlama onaylanana kadar AÇILMAYACAK!)")
    log.info(f"[OK] Görev dağılımı: {answerable_count} cevaplanabilir astronomi cevabı (asiri_ret ölçülür) + {refusal_count} out_of_scope_refusal cevabı (dogru_ret ölçülür).")
    log.info(f"[OK] Dosya boyutu: puanlama_v2.csv = {PUANLAMA_PATH.stat().st_size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
