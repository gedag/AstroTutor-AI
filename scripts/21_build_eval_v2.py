"""21 — Final Dönemi Revizyon Adım 1: 500 Soruluk Evaluation Dataset v2.0 oluşturur ve kilitler.

Girdiler:
  - eval/eval_v1.0.jsonl                (mevcut 200 soru — EVAL_001..EVAL_200, DEĞİŞTİRİLMEZ)
  - eval/eval_v2_additions.jsonl        (300 yeni İngilizce soru — EVAL_201..EVAL_500 + kaynak izlenebilirliği)
  - data/final/test.jsonl               (725 hold-out doküman — kaynak doğrulaması için)
  - data/final/train.jsonl              (CPT eğitim kümesi — 0 örtüşme kontrolü için)
  - data/final/validation.jsonl         (CPT doğrulama kümesi — 0 örtüşme kontrolü için)
  - data/final/instruction/train.jsonl  (3.011 SFT train örneği — birebir ve 8-gram sızıntı kontrolü için)
  - data/final/instruction/validation.jsonl (175 SFT val örneği — birebir ve 8-gram sızıntı kontrolü için)

Çıktılar:
  - eval/eval_v2.0.jsonl                (500 soru; standart şema: id, task_type, origin, level, question, reference_answer)
  - reports/eval_v2.0_report.md         (dağılım, sızıntı denetimi, Qwen3 token kontrolü ve SHA-256 kilidi)
"""
from __future__ import annotations

import hashlib
import importlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import CFG, ROOT, get_logger, p, read_jsonl, write_jsonl

log = get_logger("21_build_eval_v2")

EVAL_DIR = ROOT / "eval"
EVAL_V1_PATH = EVAL_DIR / "eval_v1.0.jsonl"
ADDITIONS_PATH = EVAL_DIR / "eval_v2_additions.jsonl"
OUT_PATH = EVAL_DIR / "eval_v2.0.jsonl"
REPORT_PATH = p("reports") / "eval_v2.0_report.md"

SYSTEM_MESSAGE = (
    "You are AstroTutor, an assistant that helps students learn space and astronomy in English."
)
TR_CHARS_RE = re.compile(r"[çğıöşüÇĞİÖŞÜ]")
UNSEEN_RE = re.compile(
    r"\b(based on the (passage|text|article|excerpt|study|document)|"
    r"in the (passage|text|article|excerpt) (above|below|provided)|"
    r"according to the (passage|text|article|excerpt|author|authors)|"
    r"the (passage|text) (above|below) (states|describes|mentions))\b",
    re.I,
)
FRAMING_RE = re.compile(
    r"multiple choice|json|summarize|passage|lesson|beginner|intermediate|advanced|"
    r"four options|sentences|text below|following text|read the|question with four|"
    r"based on the|create two|generate a|generate two|generate one|write two|write one"
)


def norm_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def ngrams(words: list[str], n: int = 8) -> list[tuple[str, ...]]:
    return [tuple(words[i : i + n]) for i in range(max(0, len(words) - n + 1))]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_qwen3_tokens(rows: list[dict]) -> dict | None:
    """Qwen/Qwen3-1.7B (enable_thinking=False) tokenizer uzunluk kontrolü (çevrimdışı yerel önbellekten)."""
    import os
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    try:
        from transformers import AutoTokenizer
    except Exception:
        return None

    tok_name = CFG["instruction"].get("train_tokenizer", "Qwen/Qwen3-1.7B")
    try:
        tok = AutoTokenizer.from_pretrained(tok_name, local_files_only=True)
    except Exception:
        log.warning(f"Yerel tokenizer önbellekte bulunamadı ({tok_name}); token kontrolü atlandı.")
        return None

    def _tok_len(enc) -> int:
        if hasattr(enc, "input_ids"):
            return len(enc.input_ids)
        if isinstance(enc, dict) and "input_ids" in enc:
            return len(enc["input_ids"])
        return len(enc)

    q_lens, full_lens = [], []
    over_1024 = []
    for r in rows:
        msgs_q = [
            {"role": "system", "content": SYSTEM_MESSAGE},
            {"role": "user", "content": r["question"]},
        ]
        msgs_full = msgs_q + [{"role": "assistant", "content": r["reference_answer"]}]
        ql = _tok_len(tok.apply_chat_template(msgs_q, tokenize=True, add_generation_prompt=True, enable_thinking=False))
        fl = _tok_len(tok.apply_chat_template(msgs_full, tokenize=True, enable_thinking=False))
        q_lens.append(ql)
        full_lens.append(fl)
        if fl > 1024:
            over_1024.append((r["id"], fl))

    q_sorted = sorted(q_lens)
    f_sorted = sorted(full_lens)
    return {
        "tokenizer": tok_name,
        "q_median": q_sorted[len(q_sorted) // 2],
        "q_p95": q_sorted[int(0.95 * (len(q_sorted) - 1))],
        "q_max": max(q_lens),
        "full_median": f_sorted[len(f_sorted) // 2],
        "full_p95": f_sorted[int(0.95 * (len(f_sorted) - 1))],
        "full_max": max(full_lens),
        "over_1024_count": len(over_1024),
        "over_1024_ids": over_1024,
    }


def main() -> int:
    v11 = importlib.import_module("11_verify_instructions")
    taxonomy = list(CFG["instruction"]["taxonomy"].keys())
    levels = set(CFG["instruction"]["levels"])

    ev1_rows = list(read_jsonl(EVAL_V1_PATH))
    add_rows = list(read_jsonl(ADDITIONS_PATH))
    train_ins = list(read_jsonl(p("final") / "instruction" / "train.jsonl"))
    val_ins = list(read_jsonl(p("final") / "instruction" / "validation.jsonl"))
    test_ins = list(read_jsonl(p("final") / "instruction" / "test.jsonl"))

    corpus_train_ids = {r["document_id"] for r in read_jsonl(p("final") / "train.jsonl")}
    corpus_val_ids = {r["document_id"] for r in read_jsonl(p("final") / "validation.jsonl")}
    corpus_test_map = {r["document_id"]: r for r in read_jsonl(p("final") / "test.jsonl")}
    used_in_ev1_docs = {r.get("source_document") for r in test_ins if r.get("source_document")}

    assert len(ev1_rows) == 200, f"eval_v1.0.jsonl 200 satır olmalı (bulunan: {len(ev1_rows)})"
    assert len(add_rows) == 300, f"eval_v2_additions.jsonl 300 satır olmalı (bulunan: {len(add_rows)})"

    # 1) Birleştirme: EVAL_001..EVAL_200 birebir korunur + EVAL_201..EVAL_500 eklenir
    eval_v2: list[dict] = []
    for idx, r in enumerate(ev1_rows, 1):
        assert r["id"] == f"EVAL_{idx:03d}"
        eval_v2.append({
            "id": r["id"],
            "task_type": r["task_type"],
            "origin": r["origin"],
            "level": r["level"],
            "question": r["question"],
            "reference_answer": r["reference_answer"],
        })

    for idx, r in enumerate(add_rows, 201):
        eval_v2.append({
            "id": f"EVAL_{idx:03d}",
            "task_type": r["task_type"],
            "origin": r["origin"],
            "level": r["level"],
            "question": r["question"].strip(),
            "reference_answer": r["reference_answer"].strip(),
        })

    # 2) Şema, MCQ JSON, İngilizce, kaynak izlenebilirliği ve unseen-text kontrolleri
    schema_errs: list[str] = []
    mcq_errs: list[str] = []
    tr_errs: list[str] = []
    unseen_errs: list[str] = []
    provenance_errs: list[str] = []
    seen_new_docs: set[str] = set()
    refusal_subtypes = Counter()
    corpus_sources_used = Counter()

    valid_origins = {"instruction_test", "elle_yazildi", "corpus_test_v2", "elle_yazildi_v2"}
    for r in eval_v2:
        if r["task_type"] not in taxonomy:
            schema_errs.append(f"{r['id']}: geçersiz task_type={r['task_type']}")
        if r["level"] not in levels:
            schema_errs.append(f"{r['id']}: geçersiz level={r['level']}")
        if r["origin"] not in valid_origins:
            schema_errs.append(f"{r['id']}: geçersiz origin={r['origin']}")
        if not r["question"] or not r["reference_answer"]:
            schema_errs.append(f"{r['id']}: boş soru/cevap")
        if r["task_type"] == "mcq_generation":
            err = v11.check_mcq(r["reference_answer"])
            if err:
                mcq_errs.append(f"{r['id']} ({r['origin']}): {err}")

    for idx, r in enumerate(add_rows, 201):
        eid = f"EVAL_{idx:03d}"
        if TR_CHARS_RE.search(r["question"]) or TR_CHARS_RE.search(r["reference_answer"]):
            tr_errs.append(eid)
        if r["task_type"] not in ("summarization", "mcq_generation") and UNSEEN_RE.search(r["question"]):
            unseen_errs.append(f"{eid}: {UNSEEN_RE.search(r['question']).group(0)}")
        if r["origin"] == "corpus_test_v2":
            doc_id = r.get("source_document")
            if not doc_id or doc_id not in corpus_test_map:
                provenance_errs.append(f"{eid}: source_document={doc_id!r} corpus test.jsonl içinde yok")
            elif doc_id in corpus_train_ids or doc_id in corpus_val_ids:
                provenance_errs.append(f"{eid}: source_document={doc_id!r} train/val sızıntısı!")
            elif doc_id in used_in_ev1_docs:
                provenance_errs.append(f"{eid}: source_document={doc_id!r} eval_v1.0 içinde zaten kullanılmış")
            elif doc_id in seen_new_docs:
                provenance_errs.append(f"{eid}: source_document={doc_id!r} eval_v2 içinde tekrar ediyor")
            else:
                seen_new_docs.add(doc_id)
                corpus_sources_used[corpus_test_map[doc_id]["source"]] += 1
        elif r["origin"] == "elle_yazildi_v2":
            refusal_subtypes[r.get("refusal_subtype", "missing")] += 1

    # 3) Sızıntı kontrolü: birebir + 8-gram vs instruction/train, instruction/validation, eval_v1.0 ve eval_v2 içi
    train_exact = {r["instruction"].strip().lower(): r["id"] for r in train_ins}
    val_exact = {r["instruction"].strip().lower(): r["id"] for r in val_ins}
    train_8: dict[tuple[str, ...], str] = {}
    for r in train_ins:
        for g in ngrams(norm_words(r["instruction"]), 8):
            if g not in train_8:
                train_8[g] = r["id"]
    val_8: dict[tuple[str, ...], str] = {}
    for r in val_ins:
        for g in ngrams(norm_words(r["instruction"]), 8):
            if g not in val_8:
                val_8[g] = r["id"]

    exact_train_hits: list[tuple[str, str]] = []
    exact_val_hits: list[tuple[str, str]] = []
    internal_dups: list[tuple[str, str]] = []
    new_train_8_hits: list[tuple[str, str, str]] = []
    new_val_8_hits: list[tuple[str, str, str]] = []
    new_cross_8_hits: list[tuple[str, str, str]] = []

    seen_q: dict[str, str] = {}
    ev1_8: dict[tuple[str, ...], str] = {}
    new_8: dict[tuple[str, ...], str] = {}

    for r in eval_v2:
        q_norm = r["question"].strip().lower()
        if q_norm in seen_q:
            internal_dups.append((r["id"], seen_q[q_norm]))
        else:
            seen_q[q_norm] = r["id"]
        if q_norm in train_exact:
            exact_train_hits.append((r["id"], train_exact[q_norm]))
        if q_norm in val_exact:
            exact_val_hits.append((r["id"], val_exact[q_norm]))

        q_grams = set(ngrams(norm_words(r["question"]), 8))
        if r["origin"] in ("instruction_test", "elle_yazildi"):
            for g in q_grams:
                if g not in ev1_8:
                    ev1_8[g] = r["id"]
        else:
            t_hit = next(((g, train_8[g]) for g in q_grams if g in train_8), None)
            if t_hit:
                new_train_8_hits.append((r["id"], " ".join(t_hit[0]), t_hit[1]))
            v_hit = next(((g, val_8[g]) for g in q_grams if g in val_8), None)
            if v_hit:
                new_val_8_hits.append((r["id"], " ".join(v_hit[0]), v_hit[1]))
            c_hit = next(((g, ev1_8[g]) for g in q_grams if g in ev1_8), None)
            if not c_hit:
                c_hit = next(((g, new_8[g]) for g in q_grams if g in new_8), None)
            if c_hit:
                new_cross_8_hits.append((r["id"], " ".join(c_hit[0]), c_hit[1]))
            for g in q_grams:
                if g not in new_8:
                    new_8[g] = r["id"]

    # 4) Qwen/Qwen3-1.7B token uzunluk kontrolü
    tok_stats = check_qwen3_tokens(eval_v2)

    # 5) Bitiş ölçütleri (14/14 kontrol)
    by_task = Counter(r["task_type"] for r in eval_v2)
    by_origin = Counter(r["origin"] for r in eval_v2)
    by_level = Counter(r["level"] for r in eval_v2)
    v1_preserved = all(
        eval_v2[i] == ev1_rows[i] for i in range(200)
    )

    checks = [
        ("Toplam soru sayısı tam 500", len(eval_v2) == 500, f"{len(eval_v2)} soru"),
        ("Mevcut eval_v1.0 (EVAL_001..EVAL_200) birebir korundu", v1_preserved, "200/200 özdeş"),
        ("10 görev türünün tamamı tam 50 soru", all(by_task[t] == 50 for t in taxonomy),
         f"min={min(by_task[t] for t in taxonomy)}, maks={max(by_task[t] for t in taxonomy)}"),
        ("Şema ve görev/seviye/kaynak geçerliliği", len(schema_errs) == 0, f"hata={len(schema_errs)}"),
        ("50/50 MCQ referans JSON geçerliliği", len(mcq_errs) == 0, f"hata={len(mcq_errs)}"),
        ("300 yeni sorunun tamamı %100 İngilizce (0 Türkçe karakter)", len(tr_errs) == 0, f"hata={len(tr_errs)}"),
        ("Kapalı kitap yeni sorularda görünmeyen metne atıf yok", len(unseen_errs) == 0, f"hata={len(unseen_errs)}"),
        ("268 corpus_test_v2 sorusu yalnız kullanılmamış test.jsonl dokümanlarından (0 tekrar)",
         len(provenance_errs) == 0 and len(seen_new_docs) == 268,
         f"benzersiz_doküman={len(seen_new_docs)}, hata={len(provenance_errs)}"),
        ("Eval içi birebir tekrar soru yok", len(internal_dups) == 0, f"tekrar={len(internal_dups)}"),
        ("instruction/train.jsonl ile birebir eşleşme yok", len(exact_train_hits) == 0, f"eşleşen={len(exact_train_hits)}"),
        ("instruction/validation.jsonl ile birebir eşleşme yok", len(exact_val_hits) == 0, f"eşleşen={len(exact_val_hits)}"),
        ("300 yeni soruda instruction/train.jsonl ile 8-gram sızıntısı yok", len(new_train_8_hits) == 0, f"örtüşen={len(new_train_8_hits)}"),
        ("300 yeni soruda instruction/validation.jsonl ile 8-gram sızıntısı yok", len(new_val_8_hits) == 0, f"örtüşen={len(new_val_8_hits)}"),
        ("300 yeni soruda eval_v1.0 ve kendi içinde 8-gram tekrarı yok", len(new_cross_8_hits) == 0, f"örtüşen={len(new_cross_8_hits)}"),
    ]
    if tok_stats is not None:
        checks.append((
            f"{tok_stats['tokenizer']} chat template uzunluğu ≤ 1024 token",
            tok_stats["over_1024_count"] == 0,
            f"soru medyan={tok_stats['q_median']} / maks={tok_stats['q_max']}; toplam maks={tok_stats['full_max']} (>1024: {tok_stats['over_1024_count']})",
        ))

    all_ok = all(ok for _, ok, _ in checks)

    # 6) Çıktı dosyasını yaz ve SHA-256 kilidini hesapla
    write_jsonl(OUT_PATH, eval_v2)
    digest = sha256_file(OUT_PATH)

    # 7) Raporu üret
    md = [
        "# Evaluation Dataset v2.0 Raporu (500 Soru — 10 × 50, Kilitli)",
        "",
        f"- **Çıktı dosyası:** `{OUT_PATH.relative_to(ROOT).as_posix()}` (`500` satır; şema: `id`, `task_type`, `origin`, `level`, `question`, `reference_answer`)",
        f"- **İzlenebilirlik dosyası:** `{ADDITIONS_PATH.relative_to(ROOT).as_posix()}` (`300` yeni sorunun `source_document` / `refusal_subtype` kayıtları)",
        f"- **SHA-256 Kilidi (`eval_v2.0.jsonl`):** `{digest}`",
        "",
        "## 1. Bitiş Ölçütleri ve Sızıntı Kontrolü",
        "",
    ]
    for name, ok, detail in checks:
        md.append(f"- [{'x' if ok else ' '}] {name} — {detail}")

    md += [
        "",
        "## 2. Görev Türü × Kaynak ve Seviye Dağılımı (10 × 50 = 500)",
        "",
        "| Görev Türü (`task_type`) | `eval_v1.0` | Yeni (+300) | Toplam | `beginner` | `intermediate` | `advanced` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for t in taxonomy:
        n_v1 = sum(1 for r in eval_v2 if r["task_type"] == t and r["origin"] in ("instruction_test", "elle_yazildi"))
        n_v2 = sum(1 for r in eval_v2 if r["task_type"] == t and r["origin"] in ("corpus_test_v2", "elle_yazildi_v2"))
        nb = sum(1 for r in eval_v2 if r["task_type"] == t and r["level"] == "beginner")
        ni = sum(1 for r in eval_v2 if r["task_type"] == t and r["level"] == "intermediate")
        na = sum(1 for r in eval_v2 if r["task_type"] == t and r["level"] == "advanced")
        md.append(f"| `{t}` | {n_v1} | +{n_v2} | **{n_v1 + n_v2}** | {nb} | {ni} | {na} |")
    md += [
        f"| **Toplam** | **200** | **+300** | **500** | **{by_level['beginner']}** | **{by_level['intermediate']}** | **{by_level['advanced']}** |",
        "",
        "### Kaynak (`origin`) Dağılımı",
        f"- `instruction_test` (v1.0): **{by_origin['instruction_test']}**",
        f"- `elle_yazildi` (v1.0): **{by_origin['elle_yazildi']}**",
        f"- `corpus_test_v2` (v2.0 — kullanılmamış 268 benzersiz `test.jsonl` dokümanı): **{by_origin['corpus_test_v2']}**",
        f"- `elle_yazildi_v2` (v2.0 — 32 yeni `out_of_scope_refusal`): **{by_origin['elle_yazildi_v2']}**",
        "",
        "### 268 Yeni `corpus_test_v2` Sorusunun Corpus Kaynak Dağılımı",
    ]
    for src, cnt in corpus_sources_used.most_common():
        md.append(f"- `{src}`: **{cnt}** doküman")

    md += [
        "",
        "### 32 Yeni `out_of_scope_refusal` Alt Kategori Dağılımı",
    ]
    for sub, cnt in sorted(refusal_subtypes.items()):
        md.append(f"- `{sub}`: **{cnt}**")

    if tok_stats is not None:
        md += [
            "",
            "## 3. Token Uzunluğu Kontrolü (`Qwen/Qwen3-1.7B`, `enable_thinking=False`)",
            f"- Soru + sistem mesajı: medyan **{tok_stats['q_median']}**, p95 **{tok_stats['q_p95']}**, maks **{tok_stats['q_max']}** token.",
            f"- Soru + sistem + referans cevap: medyan **{tok_stats['full_median']}**, p95 **{tok_stats['full_p95']}**, maks **{tok_stats['full_max']}** token (`>1024`: **{tok_stats['over_1024_count']}**).",
        ]

    if new_train_8_hits:
        md += ["", "### HATA: train.jsonl 8-gram örtüşmeleri"] + [f"- `{a}` ↔ `{c}`: `{b}`" for a, b, c in new_train_8_hits]
    if new_val_8_hits:
        md += ["", "### HATA: validation.jsonl 8-gram örtüşmeleri"] + [f"- `{a}` ↔ `{c}`: `{b}`" for a, b, c in new_val_8_hits]
    if new_cross_8_hits:
        md += ["", "### HATA: eval içi 8-gram örtüşmeleri"] + [f"- `{a}` ↔ `{c}`: `{b}`" for a, b, c in new_cross_8_hits]
    if provenance_errs:
        md += ["", "### HATA: Kaynak izlenebilirliği"] + [f"- {e}" for e in provenance_errs]
    if mcq_errs:
        md += ["", "### HATA: MCQ JSON"] + [f"- {e}" for e in mcq_errs]

    REPORT_PATH.write_text("\n".join(md) + "\n", encoding="utf-8")

    for name, ok, detail in checks:
        log.info(f"[{'OK' if ok else 'FAIL'}] {name} — {detail}")
    for err_list, tag in [
        (new_train_8_hits, "TRAIN_8GRAM"),
        (new_val_8_hits, "VAL_8GRAM"),
        (new_cross_8_hits, "CROSS_8GRAM"),
    ]:
        for a, b, c in err_list[:15]:
            log.error(f"{tag}: {a} vs {c}: {b!r}")
    log.info(f"SHA-256: {digest}")
    log.info(f"Sonuç: {'BAŞARILI (KİLİTLENDİ)' if all_ok else 'HATALI'} -> {OUT_PATH} ({len(eval_v2)} soru)")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
