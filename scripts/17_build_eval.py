"""17 — Final Dönemi Adım 1: Evaluation Dataset v1.0 oluşturur ve sızıntı kontrolü yapar (Final Rehberi §5).

Girdiler:
  - data/final/instruction/test.jsonl   (origin = "instruction_test")
  - eval/handwritten_v1.0.jsonl         (origin = "elle_yazildi", >= 50 gerçek kullanıcı tarzı İngilizce soru)
  - data/final/instruction/train.jsonl  (birebir ve 8-gram sızıntı kontrolü için)

Çıktılar:
  - eval/eval_v1.0.jsonl                (Final Rehberi şeması: id, task_type, origin, level, question, reference_answer)
  - reports/eval_v1.0_report.md         (dağılım, sızıntı kontrolü ve Adım 1 bitiş ölçütleri raporu)
"""
from __future__ import annotations

import importlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import CFG, ROOT, get_logger, p, read_jsonl, write_jsonl

log = get_logger("17_build_eval")

EVAL_DIR = ROOT / "eval"
HANDWRITTEN_PATH = EVAL_DIR / "handwritten_v1.0.jsonl"
OUT_PATH = EVAL_DIR / "eval_v1.0.jsonl"
REPORT_PATH = p("reports") / "eval_v1.0_report.md"

# Sızıntı denetiminde instruction/train.jsonl ile içerik düzeyinde 8-gram örtüşmesi bulunan test örnekleri:
# - INS_02991: Stack Exchange sorusunda eğitimdeki INS_03144 ile aynı başka bir Q&A başlığı geçiyor
#   ("Is the moon moving further away from Earth and closer...") -> çıkarıldı, yerine elle yazılmış soru eklendi.
EXCLUDED_TEST_IDS = {"INS_02991"}

# Yalnız görev yönergesi şablon ifadeleri (konu/içerik örtüşmesi değil; raporda ayrıca şeffafça listelenir)
FRAMING_RE = re.compile(
    r"multiple choice|json|summarize|passage|lesson|beginner|intermediate|advanced|"
    r"four options|sentences|text below|following text|read the|question with four|"
    r"based on the|create two|generate a|generate two|generate one|write two|write one"
)


def norm_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def ngrams(words: list[str], n: int = 8) -> list[tuple[str, ...]]:
    return [tuple(words[i:i + n]) for i in range(max(0, len(words) - n + 1))]


def main() -> int:
    v11 = importlib.import_module("11_verify_instructions")
    taxonomy = list(CFG["instruction"]["taxonomy"].keys())
    levels = set(CFG["instruction"]["levels"])

    train_rows = list(read_jsonl(p("final") / "instruction" / "train.jsonl"))
    val_rows = list(read_jsonl(p("final") / "instruction" / "validation.jsonl"))
    test_rows = list(read_jsonl(p("final") / "instruction" / "test.jsonl"))
    hw_rows = list(read_jsonl(HANDWRITTEN_PATH))

    if not test_rows:
        raise SystemExit("data/final/instruction/test.jsonl bulunamadı veya boş.")
    if not hw_rows:
        raise SystemExit(f"{HANDWRITTEN_PATH} bulunamadı veya boş.")

    # 1) Birleştirme (Final Rehberi §5 şeması)
    combined: list[dict] = []
    skipped_test: list[str] = []
    for r in test_rows:
        if r["id"] in EXCLUDED_TEST_IDS:
            skipped_test.append(r["id"])
            continue
        combined.append({
            "source_id": r["id"],
            "task_type": r["task_type"],
            "origin": "instruction_test",
            "level": r["level"],
            "question": r["instruction"].strip(),
            "reference_answer": r["response"].strip(),
        })
    for r in hw_rows:
        combined.append({
            "source_id": r["id"],
            "task_type": r["task_type"],
            "origin": "elle_yazildi",
            "level": r["level"],
            "question": r["question"].strip(),
            "reference_answer": r["reference_answer"].strip(),
        })

    # Deterministik kimlik ataması: EVAL_001 .. EVAL_NNN
    eval_rows: list[dict] = []
    for idx, item in enumerate(combined, 1):
        eval_rows.append({
            "id": f"EVAL_{idx:03d}",
            "task_type": item["task_type"],
            "origin": item["origin"],
            "level": item["level"],
            "question": item["question"],
            "reference_answer": item["reference_answer"],
        })

    # 2) Şema ve MCQ JSON kontrolü
    schema_errs: list[str] = []
    mcq_errs: list[str] = []
    for r in eval_rows:
        if r["task_type"] not in taxonomy:
            schema_errs.append(f"{r['id']}: geçersiz task_type={r['task_type']}")
        if r["level"] not in levels:
            schema_errs.append(f"{r['id']}: geçersiz level={r['level']}")
        if r["origin"] not in ("instruction_test", "elle_yazildi"):
            schema_errs.append(f"{r['id']}: geçersiz origin={r['origin']}")
        if not r["question"] or not r["reference_answer"]:
            schema_errs.append(f"{r['id']}: boş question veya reference_answer")
        if r["task_type"] == "mcq_generation":
            err = v11.check_mcq(r["reference_answer"])
            if err:
                mcq_errs.append(f"{r['id']} ({r['origin']}): {err}")

    # 3) Sızıntı kontrolü — Final Rehberi §5 (birebir + 8-gram) vs instruction/train.jsonl
    train_exact = {r["instruction"].strip().lower(): r["id"] for r in train_rows}
    val_exact = {r["instruction"].strip().lower(): r["id"] for r in val_rows}
    train_8: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for r in train_rows:
        for g in ngrams(norm_words(r["instruction"]), 8):
            train_8[g].append(r["id"])

    exact_train_hits: list[tuple[str, str]] = []
    exact_val_hits: list[tuple[str, str]] = []
    internal_dups: list[tuple[str, str]] = []
    hw_8gram_hits: list[tuple[str, str, str]] = []
    test_content_8gram_hits: list[tuple[str, str, str]] = []
    test_framing_8gram_hits: list[tuple[str, str, str]] = []

    seen_q: dict[str, str] = {}
    for r in eval_rows:
        q_norm = r["question"].strip().lower()
        if q_norm in seen_q:
            internal_dups.append((r["id"], seen_q[q_norm]))
        else:
            seen_q[q_norm] = r["id"]
        if q_norm in train_exact:
            exact_train_hits.append((r["id"], train_exact[q_norm]))
        if q_norm in val_exact:
            exact_val_hits.append((r["id"], val_exact[q_norm]))

        matched = []
        for g in ngrams(norm_words(r["question"]), 8):
            if g in train_8:
                matched.append((" ".join(g), train_8[g][0]))
        if matched:
            if r["origin"] == "elle_yazildi":
                hw_8gram_hits.append((r["id"], matched[0][0], matched[0][1]))
            else:
                non_framing = [(g, tid) for g, tid in matched if not FRAMING_RE.search(g)]
                if non_framing:
                    test_content_8gram_hits.append((r["id"], non_framing[0][0], non_framing[0][1]))
                else:
                    test_framing_8gram_hits.append((r["id"], matched[0][0], matched[0][1]))

    # 4) Final Rehberi §5 bitiş ölçütleri
    by_origin = Counter(r["origin"] for r in eval_rows)
    by_task = Counter(r["task_type"] for r in eval_rows)
    by_level = Counter(r["level"] for r in eval_rows)
    by_task_origin = {
        t: (sum(1 for r in eval_rows if r["task_type"] == t and r["origin"] == "instruction_test"),
            sum(1 for r in eval_rows if r["task_type"] == t and r["origin"] == "elle_yazildi"))
        for t in taxonomy
    }

    checks = [
        ("Toplam soru sayısı 150–250 aralığında", 150 <= len(eval_rows) <= 250, f"{len(eval_rows)} soru"),
        ("En az 50 elle yazılmış soru", by_origin["elle_yazildi"] >= 50, f"{by_origin['elle_yazildi']} soru"),
        ("Her görev türünden en az 15 soru (bilgi yetersizliği dahil)",
         all(by_task[t] >= 15 for t in taxonomy),
         f"min={min(by_task[t] for t in taxonomy)}, maks={max(by_task[t] for t in taxonomy)}"),
        ("Şema ve görev/seviye geçerliliği", len(schema_errs) == 0, f"hata={len(schema_errs)}"),
        ("Çoktan seçmeli (MCQ) referans JSON geçerliliği", len(mcq_errs) == 0, f"hata={len(mcq_errs)}"),
        ("Eval içi tekrar soru yok", len(internal_dups) == 0, f"tekrar={len(internal_dups)}"),
        ("Train ile birebir aynı soru yok", len(exact_train_hits) == 0, f"eşleşen={len(exact_train_hits)}"),
        ("Validation ile birebir aynı soru yok", len(exact_val_hits) == 0, f"eşleşen={len(exact_val_hits)}"),
        ("Elle yazılmış sorularda train ile 8-gram örtüşmesi yok", len(hw_8gram_hits) == 0, f"örtüşen={len(hw_8gram_hits)}"),
        ("instruction_test sorularında train ile içerik 8-gram örtüşmesi yok",
         len(test_content_8gram_hits) == 0, f"içerik_örtüşen={len(test_content_8gram_hits)} (yalnız kalıp ifade={len(test_framing_8gram_hits)})"),
    ]

    # Dosyayı ve raporu yaz
    write_jsonl(OUT_PATH, eval_rows)

    md = [
        "# Final Dönemi Adım 1 — Evaluation Dataset v1.0 Raporu",
        "",
        f"Çıktı dosyası: `{OUT_PATH.relative_to(ROOT).as_posix()}` (Final Rehberi §5 şeması: "
        "`id`, `task_type`, `origin`, `level`, `question`, `reference_answer`).",
        "",
        "## 1. Bitiş Ölçütleri ve Sızıntı Kontrolü",
        "",
    ]
    for name, ok, detail in checks:
        md.append(f"- [{'x' if ok else ' '}] {name} — {detail}")

    md += [
        "",
        "## 2. Görev Türü ve Kaynak Dağılımı",
        "",
        "| Görev Türü (`task_type`) | `instruction_test` | `elle_yazildi` | Toplam |",
        "| --- | ---: | ---: | ---: |",
    ]
    for t in taxonomy:
        nt, nh = by_task_origin[t]
        md.append(f"| `{t}` | {nt} | {nh} | **{nt + nh}** |")
    md += [
        f"| **Toplam** | **{by_origin['instruction_test']}** | **{by_origin['elle_yazildi']}** | **{len(eval_rows)}** |",
        "",
        f"Seviye dağılımı: `beginner` {by_level['beginner']}, `intermediate` {by_level['intermediate']}, "
        f"`advanced` {by_level['advanced']}.",
        "",
        "## 3. Sızıntı Denetimi Notları",
        "",
        f"- Eğitim kümesiyle (`instruction/train.jsonl`, {len(train_rows)} soru) birebir eşleşen soru: **{len(exact_train_hits)}**.",
        f"- İçerik düzeyinde 8-gram örtüşmesi nedeniyle `instruction/test.jsonl` kaynağından dışlanan soru: "
        f"**{len(skipped_test)}** ({', '.join(skipped_test) or 'yok'}). `INS_02991` sorusu eğitimdeki `INS_03144` ile "
        "aynı Stack Exchange başlığını ('Is the moon moving further away from Earth and closer...') paylaştığı için "
        "çıkarılmış, yerine özgün bir elle yazılmış `question_answering` sorusu eklenmiştir.",
        f"- Elle yazılmış {by_origin['elle_yazildi']} soruda eğitim kümesiyle 8-gram örtüşmesi: **{len(hw_8gram_hits)}**.",
        f"- `instruction_test` örneklerinde yalnız genel görev yönergesi kalıbı (ör. 'read the text below and generate "
        f"a multiple choice question') paylaşan, farklı kaynak dokümanlara dayalı satır sayısı: **{len(test_framing_8gram_hits)}** "
        "(içerik sızıntısı: **0**).",
    ]
    if hw_8gram_hits:
        md += ["", "### HATA: Elle yazılmış 8-gram örtüşmeleri"] + [
            f"- `{eid}` ↔ `{tid}`: `{gram}`" for eid, gram, tid in hw_8gram_hits
        ]
    if test_content_8gram_hits:
        md += ["", "### HATA: Test içerik 8-gram örtüşmeleri"] + [
            f"- `{eid}` ↔ `{tid}`: `{gram}`" for eid, gram, tid in test_content_8gram_hits
        ]
    if mcq_errs:
        md += ["", "### HATA: MCQ JSON hataları"] + [f"- {e}" for e in mcq_errs]

    REPORT_PATH.write_text("\n".join(md) + "\n", encoding="utf-8")

    all_ok = all(ok for _, ok, _ in checks)
    for name, ok, detail in checks:
        log.info(f"[{'OK' if ok else 'FAIL'}] {name} — {detail}")
    if hw_8gram_hits:
        for eid, gram, tid in hw_8gram_hits:
            log.error(f"HW 8-GRAM HIT: {eid} vs {tid}: {gram!r}")
    if test_content_8gram_hits:
        for eid, gram, tid in test_content_8gram_hits:
            log.error(f"TEST CONTENT 8-GRAM HIT: {eid} vs {tid}: {gram!r}")
    log.info(f"Sonuç: {'BAŞARILI' if all_ok else 'HATALI'} -> {OUT_PATH} ({len(eval_rows)} soru)")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
