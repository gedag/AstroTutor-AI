"""18 — Final Dönemi Adım 8: S1 ve S3 cevaplarından kör puanlama tablosu (puanlama.csv + anahtar.csv) oluşturur.

Girdiler:
  - eval/eval_v1.0.jsonl      (200 değerlendirme sorusu + referans cevaplar)
  - eval/cevaplar_S1.jsonl    (S1'in 200 cevabı)
  - eval/cevaplar_S3.jsonl    (S3'ün 200 cevabı)

Çıktılar (Final Rehberi §13):
  - eval/puanlama.csv         (400 karıştırılmış satır, C0001..C0400; sistem adı GİZLİ!)
  - eval/anahtar.csv          (C0001..C0400 -> eval_id + system [S1/S3]; puanlama bitene kadar AÇILMAZ!)
"""
from __future__ import annotations

import csv
import random
import sys
from collections import Counter
from pathlib import Path

from common import ROOT, get_logger, read_jsonl

log = get_logger("18_prepare_scoring")

EVAL_DIR = ROOT / "eval"
EVAL_PATH = EVAL_DIR / "eval_v1.0.jsonl"
S1_PATH = EVAL_DIR / "cevaplar_S1.jsonl"
S3_PATH = EVAL_DIR / "cevaplar_S3.jsonl"
PUANLAMA_PATH = EVAL_DIR / "puanlama.csv"
ANAHTAR_PATH = EVAL_DIR / "anahtar.csv"

SEED = 42


def main() -> int:
    for path in (EVAL_PATH, S1_PATH, S3_PATH):
        if not path.exists():
            raise SystemExit(f"Eksik girdi dosyası: {path}")

    eval_rows = list(read_jsonl(EVAL_PATH))
    s1_rows = list(read_jsonl(S1_PATH))
    s3_rows = list(read_jsonl(S3_PATH))

    eval_by_id = {r["id"]: r for r in eval_rows}
    s1_by_id = {r["id"]: r for r in s1_rows}
    s3_by_id = {r["id"]: r for r in s3_rows}

    assert len(eval_rows) == 200, f"eval_v1.0.jsonl 200 satır olmalı (bulunan: {len(eval_rows)})"
    assert set(eval_by_id) == set(s1_by_id) == set(s3_by_id), "S1, S3 ve eval_v1.0 ID kümeleri eşleşmiyor!"

    # 400 satırlık birleşik havuz (200 S1 + 200 S3)
    pool: list[dict] = []
    for eid in sorted(eval_by_id.keys()):
        ev = eval_by_id[eid]
        for sys_name, ans_row in (("S1", s1_by_id[eid]), ("S3", s3_by_id[eid])):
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
            })

    # Deterministik rastgele karıştırma (Final Rehberi §13)
    rng = random.Random(SEED)
    rng.shuffle(pool)

    # UTF-8 BOM (utf-8-sig): Google Sheets ve Excel'de Türkçe başlıklar bozulmadan açılır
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
            })

    # Körlük ve bütünlük doğrulaması (hiçbir kod <-> sistem eşleşmesi ekrana yazdırılmaz!)
    p_text = PUANLAMA_PATH.read_text(encoding="utf-8-sig")
    with PUANLAMA_PATH.open("r", encoding="utf-8-sig", newline="") as fp:
        p_rows = list(csv.DictReader(fp))
    with ANAHTAR_PATH.open("r", encoding="utf-8-sig", newline="") as fa:
        a_rows = list(csv.DictReader(fa))

    sys_counts = Counter(r["system"] for r in a_rows)
    refusal_count = sum(1 for r in p_rows if r["gorev_turu"] == "out_of_scope_refusal")
    assert len(p_rows) == 400 and len(a_rows) == 400
    assert sys_counts == {"S1": 200, "S3": 200}
    assert "system" not in p_rows[0] and "eval_id" not in p_rows[0]
    assert all(r["dogruluk"] == "" and r["kapsam"] == "" for r in p_rows)

    log.info(f"[OK] Kör puanlama tablosu hazır -> {PUANLAMA_PATH} (400 satır, C0001..C0400)")
    log.info(f"[OK] Gizli anahtar tablosu hazır -> {ANAHTAR_PATH} (S1=200, S3=200 — puanlama bitene kadar AÇMAYIN!)")
    log.info(f"[OK] Görev dağılımı: 364 normal astronomi cevabı + {refusal_count} bilgi yetersizliği (out_of_scope_refusal) cevabı.")
    log.info(f"[OK] Dosya boyutu: puanlama.csv = {len(p_text.encode('utf-8'))/1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
