"""22 — Danışman Revizyonu Adım 2: Instruction Dataset v2.1 oluşturur ve doğrular.

Mevcut İngilizce Instruction Dataset v2.0 (`train: 3.011`, `validation: 175`) dosyalarına
hiç dokunmadan, 170 yeni İngilizce "bilmiyorum / kaynakta yok / alan dışı / yanlış öncül"
(abstention & refusal) örneğini (`155 train + 15 validation`) ekleyerek versiyonlu
`data/final/instruction_v2.1/` kümesini oluşturur.

Girdiler:
  - data/final/instruction/train.jsonl             (3.011 örnek — aynen korunur)
  - data/final/instruction/validation.jsonl        (175 örnek — aynen korunur)
  - data/final/instruction_v2.1/abstention_additions_v2.1.jsonl (170 yeni örnek)
  - eval/eval_v2.0.jsonl                           (kilitli 500 soru — 0 birebir & 0 8-gram sızıntı kontrolü!)
  - data/final/{train,validation,test}.jsonl       (kaynak doküman izolasyonu kontrolü!)

Çıktılar:
  - data/final/instruction_v2.1/train.jsonl        (3.166 örnek; deterministik seed=42 karışık)
  - data/final/instruction_v2.1/validation.jsonl   (190 örnek; deterministik seed=42 karışık)
  - reports/instruction_v2.1_report.md             (dağılım, 0 sızıntı ve Qwen3 token raporu)
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import CFG, ROOT, get_logger, p, read_jsonl, write_jsonl

log = get_logger("22_build_instruction_v2_1")

INS_V2_DIR = p("final") / "instruction"
OUT_DIR = p("final") / "instruction_v2.1"
ADDITIONS_PATH = OUT_DIR / "abstention_additions_v2.1.jsonl"
TRAIN_OUT = OUT_DIR / "train.jsonl"
VAL_OUT = OUT_DIR / "validation.jsonl"
EVAL_V2_PATH = ROOT / "eval" / "eval_v2.0.jsonl"
REPORT_PATH = p("reports") / "instruction_v2.1_report.md"

SEED = 42
SYSTEM_MESSAGE = (
    "You are AstroTutor, an assistant that helps students learn space and astronomy in English."
)
TR_CHARS_RE = re.compile(r"[çğıöşüÇĞİÖŞÜ]")


def norm_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def ngrams8(text: str) -> set[tuple[str, ...]]:
    w = norm_words(text)
    return {tuple(w[i : i + 8]) for i in range(max(0, len(w) - 7))}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_qwen3_tokens(rows: list[dict]) -> dict | None:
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
        return None

    def _tlen(enc) -> int:
        if hasattr(enc, "input_ids"):
            return len(enc.input_ids)
        if isinstance(enc, dict) and "input_ids" in enc:
            return len(enc["input_ids"])
        return len(enc)

    lens = []
    over_1024 = []
    for r in rows:
        msgs = [
            {"role": "system", "content": SYSTEM_MESSAGE},
            {"role": "user", "content": r["instruction"]},
            {"role": "assistant", "content": r["response"]},
        ]
        n = _tlen(tok.apply_chat_template(msgs, tokenize=True, enable_thinking=False))
        lens.append(n)
        if n > 1024:
            over_1024.append((r["id"], n))

    s = sorted(lens)
    return {
        "tokenizer": tok_name,
        "median": s[len(s) // 2],
        "p95": s[int(0.95 * (len(s) - 1))],
        "max": max(lens),
        "over_1024_count": len(over_1024),
        "over_1024_ids": over_1024,
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base_train = list(read_jsonl(INS_V2_DIR / "train.jsonl"))
    base_val = list(read_jsonl(INS_V2_DIR / "validation.jsonl"))
    add_rows = list(read_jsonl(ADDITIONS_PATH))
    eval_v2 = list(read_jsonl(EVAL_V2_PATH))

    corpus_train_map = {r["document_id"]: r for r in read_jsonl(p("final") / "train.jsonl")}
    corpus_val_ids = {r["document_id"] for r in read_jsonl(p("final") / "validation.jsonl")}
    corpus_test_ids = {r["document_id"] for r in read_jsonl(p("final") / "test.jsonl")}

    assert len(base_train) == 3011, f"train.jsonl 3011 olmalı ({len(base_train)})"
    assert len(base_val) == 175, f"validation.jsonl 175 olmalı ({len(base_val)})"
    assert len(eval_v2) == 500, f"eval_v2.0.jsonl 500 olmalı ({len(eval_v2)})"
    assert 150 <= len(add_rows) <= 200, f"Yeni abstention örnekleri 150–200 aralığında olmalı ({len(add_rows)})"

    # 1) Sızıntı kontrolü setleri (kilitli eval_v2.0 + mevcut train/val)
    eval_exact = {r["question"].strip().lower(): r["id"] for r in eval_v2}
    eval_8: dict[tuple[str, ...], str] = {}
    for r in eval_v2:
        for g in ngrams8(r["question"]):
            if g not in eval_8:
                eval_8[g] = r["id"]

    existing_exact = {}
    existing_8: dict[tuple[str, ...], str] = {}
    for label, lst in (("train_v2.0", base_train), ("val_v2.0", base_val)):
        for r in lst:
            q = r["instruction"].strip()
            rid = f"{label}:{r['id']}"
            existing_exact[q.lower()] = rid
            for g in ngrams8(q):
                if g not in existing_8:
                    existing_8[g] = rid

    # 2) Yeni 170 örneği doğrula ve standart Instruction Dataset şemasına dönüştür
    schema_errs: list[str] = []
    tr_errs: list[str] = []
    prov_errs: list[str] = []
    eval_exact_hits: list[tuple[str, str]] = []
    eval_8_hits: list[tuple[str, str, str]] = []
    existing_exact_hits: list[tuple[str, str]] = []
    existing_8_hits: list[tuple[str, str, str]] = []
    internal_dups: list[tuple[str, str]] = []
    internal_8_hits: list[tuple[str, str, str]] = []

    seen_q: dict[str, str] = {}
    seen_8: dict[tuple[str, ...], str] = {}
    seen_docs: set[str] = set()
    formatted_new: list[dict] = []

    valid_levels = set(CFG["instruction"]["levels"])
    valid_subtypes = {
        "passage_not_mentioned",
        "unmeasured_or_unknowable_astronomy",
        "unprovided_paper_or_catalog_detail",
        "pure_out_of_domain",
        "live_or_private_data",
        "false_premise",
    }

    for idx, r in enumerate(add_rows, 1):
        new_id = r.get("id") or f"INS_V21_{idx:03d}"
        lvl = r.get("level")
        sub = r.get("abstention_subtype")
        ins = (r.get("instruction") or "").strip()
        resp = (r.get("response") or "").strip()
        src_doc = r.get("source_document")

        if lvl not in valid_levels:
            schema_errs.append(f"{new_id}: invalid level={lvl!r}")
        if sub not in valid_subtypes:
            schema_errs.append(f"{new_id}: invalid abstention_subtype={sub!r}")
        if not ins or not resp:
            schema_errs.append(f"{new_id}: empty instruction/response")
            continue
        if TR_CHARS_RE.search(ins) or TR_CHARS_RE.search(resp):
            tr_errs.append(new_id)

        # Kaynak doküman kontrolü (yalnız corpus train.jsonl!)
        src_url = None
        src_name = "none"
        lic = "Generated by the project (no source document)"
        gen_method = f"abstention_v2.1_{sub}"
        if sub == "passage_not_mentioned":
            if not src_doc or src_doc not in corpus_train_map:
                prov_errs.append(f"{new_id}: source_document={src_doc!r} corpus train.jsonl içinde yok")
            elif src_doc in corpus_val_ids or src_doc in corpus_test_ids:
                prov_errs.append(f"{new_id}: source_document={src_doc!r} val/test sızıntısı!")
            elif src_doc in seen_docs:
                prov_errs.append(f"{new_id}: duplicate source_document={src_doc!r}")
            else:
                seen_docs.add(src_doc)
                cd = corpus_train_map[src_doc]
                src_url = cd.get("url")
                src_name = cd.get("source", "corpus_train")
                lic = cd.get("license", "Corpus train license")
        else:
            src_doc = f"NOSRC_V21_{idx:03d}"

        # Sızıntı & tekrar kontrolleri
        ql = ins.lower()
        if ql in eval_exact:
            eval_exact_hits.append((new_id, eval_exact[ql]))
        if ql in existing_exact:
            existing_exact_hits.append((new_id, existing_exact[ql]))
        if ql in seen_q:
            internal_dups.append((new_id, seen_q[ql]))
        else:
            seen_q[ql] = new_id

        q8 = ngrams8(ins)
        eh = next(((g, eval_8[g]) for g in q8 if g in eval_8), None)
        if eh:
            eval_8_hits.append((new_id, " ".join(eh[0]), eh[1]))
        xh = next(((g, existing_8[g]) for g in q8 if g in existing_8), None)
        if xh:
            existing_8_hits.append((new_id, " ".join(xh[0]), xh[1]))
        ih = next(((g, seen_8[g]) for g in q8 if g in seen_8), None)
        if ih:
            internal_8_hits.append((new_id, " ".join(ih[0]), ih[1]))
        for g in q8:
            if g not in seen_8:
                seen_8[g] = new_id

        formatted_new.append({
            "id": new_id,
            "source_document": src_doc,
            "source_url": src_url,
            "source_name": src_name,
            "task_type": "out_of_scope_refusal",
            "abstention_subtype": sub,
            "level": lvl,
            "messages": [
                {"role": "user", "content": ins},
                {"role": "assistant", "content": resp},
            ],
            "instruction": ins,
            "response": resp,
            "supporting_evidence": "",
            "generation_method": gen_method,
            "generator_model": "curated_v2.1_abstention",
            "prompt_version": "v2.1",
            "auto_verified": True,
            "llm_judged": False,
            "judge_model": None,
            "human_verified": None,
            "verified_by": "rules+leak_audit_v2.1",
            "level_source": "generation_plan",
            "license": lic,
            "split": "pending",
            "raw_example_id": new_id,
            "postprocess": None,
        })

    # 3) Deterministik tabakalı train/val bölümü: 155 train + 15 val
    #    (6 alt türün TAMAMI + 3 seviye dengeli: 5 B + 5 I + 5 A = 15 val)
    rng = random.Random(SEED)
    val_plan = {
        "passage_not_mentioned": ["beginner", "beginner", "intermediate", "intermediate", "advanced"],
        "unmeasured_or_unknowable_astronomy": ["beginner", "intermediate"],
        "unprovided_paper_or_catalog_detail": ["intermediate", "advanced"],
        "pure_out_of_domain": ["beginner", "advanced"],
        "live_or_private_data": ["intermediate", "advanced"],
        "false_premise": ["beginner", "advanced"],
    }
    by_sub = defaultdict(list)
    for r in formatted_new:
        by_sub[r["abstention_subtype"]].append(r)

    new_val: list[dict] = []
    new_train: list[dict] = []
    for sub, lv_quota in val_plan.items():
        items = by_sub[sub]
        by_lv = defaultdict(list)
        for it in items:
            by_lv[it["level"]].append(it)
        for lv_list in by_lv.values():
            rng.shuffle(lv_list)
        picked = []
        for lv in lv_quota:
            assert by_lv[lv], f"{sub} içinde {lv} kalmadı!"
            picked.append(by_lv[lv].pop())
        picked_ids = {x["id"] for x in picked}
        for it in items:
            if it["id"] in picked_ids:
                it["split"] = "validation"
                new_val.append(it)
            else:
                it["split"] = "train"
                new_train.append(it)

    train_v21 = list(base_train) + new_train
    val_v21 = list(base_val) + new_val
    rng.shuffle(train_v21)
    rng.shuffle(val_v21)

    # 4) Qwen/Qwen3-1.7B token uzunluk kontrolü (tüm yeni 170 + tüm v2.1)
    tok_new = check_qwen3_tokens(formatted_new)
    tok_all = check_qwen3_tokens(train_v21 + val_v21)

    # 5) Bitiş ölçütleri
    train_ref_cnt = sum(1 for r in train_v21 if r["task_type"] == "out_of_scope_refusal")
    train_ref_pct = 100.0 * train_ref_cnt / len(train_v21)
    val_ref_cnt = sum(1 for r in val_v21 if r["task_type"] == "out_of_scope_refusal")

    checks = [
        ("Yeni abstention örnek sayısı 150–200 aralığında (hedef 170)", len(add_rows) == 170, f"{len(add_rows)} örnek ({len(new_train)} train + {len(new_val)} val)"),
        ("Mevcut train (3.011) ve val (175) eksiksiz korundu", len(train_v21) == 3166 and len(val_v21) == 190, f"train={len(train_v21)}, val={len(val_v21)}"),
        ("Train ret/abstention oranı ~%10 hedef bandında (%8–%12)", 8.0 <= train_ref_pct <= 12.0, f"{train_ref_cnt}/{len(train_v21)} (%{train_ref_pct:.2f})"),
        ("Şema ve seviye/alt tür geçerliliği", len(schema_errs) == 0, f"hata={len(schema_errs)}"),
        ("%100 İngilizce (0 Türkçe karakter)", len(tr_errs) == 0, f"hata={len(tr_errs)}"),
        ("Grup A kaynak dokümanları yalnız corpus train.jsonl içinden (0 val/test sızıntısı)", len(prov_errs) == 0 and len(seen_docs) == 60, f"benzersiz_doc={len(seen_docs)}, hata={len(prov_errs)}"),
        ("eval_v2.0.jsonl (500 soru) ile birebir eşleşme yok", len(eval_exact_hits) == 0, f"eşleşen={len(eval_exact_hits)}"),
        ("eval_v2.0.jsonl (500 soru) ile 8-gram sızıntısı yok", len(eval_8_hits) == 0, f"örtüşen={len(eval_8_hits)}"),
        ("Mevcut instruction v2.0 (train+val) ile birebir tekrar yok", len(existing_exact_hits) == 0, f"eşleşen={len(existing_exact_hits)}"),
        ("Mevcut instruction v2.0 (train+val) ile 8-gram tekrarı yok", len(existing_8_hits) == 0, f"örtüşen={len(existing_8_hits)}"),
        ("Yeni 170 örnek içinde birebir ve 8-gram tekrarı yok", len(internal_dups) == 0 and len(internal_8_hits) == 0, f"birebir={len(internal_dups)}, 8gram={len(internal_8_hits)}"),
    ]
    if tok_all is not None and tok_new is not None:
        checks.append((
            f"{tok_all['tokenizer']} chat template uzunluğu ≤ 1024 token",
            tok_all["over_1024_count"] == 0,
            f"yeni170 medyan={tok_new['median']}/maks={tok_new['max']}; tüm_v2.1 maks={tok_all['max']} (>1024: {tok_all['over_1024_count']})",
        ))

    all_ok = all(ok for _, ok, _ in checks)

    write_jsonl(TRAIN_OUT, train_v21)
    write_jsonl(VAL_OUT, val_v21)
    tr_sha = sha256_file(TRAIN_OUT)
    va_sha = sha256_file(VAL_OUT)

    # Rapor yaz
    sub_cnt = Counter(r["abstention_subtype"] for r in formatted_new)
    lv_cnt = Counter(r["level"] for r in formatted_new)
    task_tr = Counter(r["task_type"] for r in train_v21)

    md = [
        "# Instruction Dataset v2.1 Raporu (Abstention / 'Bilmiyorum' Güçlendirmesi)",
        "",
        f"- **Eğitim dosyası:** `{TRAIN_OUT.relative_to(ROOT).as_posix()}` (**{len(train_v21)}** örnek | SHA-256: `{tr_sha}`)",
        f"- **Doğrulama dosyası:** `{VAL_OUT.relative_to(ROOT).as_posix()}` (**{len(val_v21)}** örnek | SHA-256: `{va_sha}`)",
        f"- **Eklenen ham kaynak:** `{ADDITIONS_PATH.relative_to(ROOT).as_posix()}` (**{len(formatted_new)}** yeni İngilizce örnek)",
        "- **Eski v2.0 dosyaları:** `data/final/instruction/{train,validation,test}.jsonl` değiştirilmeden korundu.",
        "",
        "## 1. Bitiş Ölçütleri ve Sızıntı Kontrolü",
        "",
    ]
    for name, ok, detail in checks:
        md.append(f"- [{'x' if ok else ' '}] {name} — {detail}")

    md += [
        "",
        "## 2. Eklenen 170 Yeni Örneğin Alt Tür ve Seviye Dağılımı",
        "",
        "| Alt Tür (`abstention_subtype`) | Toplam | Train | Validation | Amaç |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    desc_map = {
        "passage_not_mentioned": "Verilen pasajda cevabı bulunmayan soru → metne dayalı dürüst ret (RAG hazırlığı)",
        "unmeasured_or_unknowable_astronomy": "Ölçülmemiş / henüz keşfedilmemiş astronomik sayı → 'bilmiyorum' kalibrasyonu",
        "unprovided_paper_or_catalog_detail": "Sağlanmamış makale / katalog / kalibrasyon parametresi → halüsinasyon önleme",
        "pure_out_of_domain": "Saf alan dışı (5 yemek tarifi, kod, hukuk, finans, tıp, spor vb.)",
        "live_or_private_data": "Canlı / gerçek zamanlı veya kişisel hesap/seri no sorgusu",
        "false_premise": "İlk cümlede açıkça düzeltilen yeni astronomi yanlış öncülleri",
    }
    for sub in (
        "passage_not_mentioned",
        "unmeasured_or_unknowable_astronomy",
        "unprovided_paper_or_catalog_detail",
        "pure_out_of_domain",
        "live_or_private_data",
        "false_premise",
    ):
        nt = sum(1 for r in new_train if r["abstention_subtype"] == sub)
        nv = sum(1 for r in new_val if r["abstention_subtype"] == sub)
        md.append(f"| `{sub}` | **{nt + nv}** | {nt} | {nv} | {desc_map[sub]} |")
    md += [
        f"| **Toplam Yeni** | **{len(formatted_new)}** | **{len(new_train)}** | **{len(new_val)}** | Seviye: B={lv_cnt['beginner']}, I={lv_cnt['intermediate']}, A={lv_cnt['advanced']} |",
        "",
        "## 3. Instruction Dataset v2.1 Train Görev Dağılımı (3.166 Örnek)",
        "",
        "| Görev Türü | v2.0 Train | v2.1 Train | v2.1 Pay (%) |",
        "| --- | ---: | ---: | ---: |",
    ]
    base_tr_cnt = Counter(r["task_type"] for r in base_train)
    for tt in sorted(task_tr):
        md.append(f"| `{tt}` | {base_tr_cnt[tt]} | **{task_tr[tt]}** | %{100.0 * task_tr[tt] / len(train_v21):.2f} |")
    md.append(f"| **Toplam** | **3.011** | **{len(train_v21)}** | **%100,00** |")

    for title, lst in [
        ("HATA: eval_v2.0 8-gram örtüşmeleri", eval_8_hits),
        ("HATA: existing v2.0 8-gram örtüşmeleri", existing_8_hits),
        ("HATA: yeni 170 içi 8-gram tekrarları", internal_8_hits),
    ]:
        if lst:
            md += ["", f"### {title}"] + [f"- `{a}` ↔ `{c}`: `{b}`" for a, b, c in lst]

    REPORT_PATH.write_text("\n".join(md) + "\n", encoding="utf-8")

    for name, ok, detail in checks:
        log.info(f"[{'OK' if ok else 'FAIL'}] {name} — {detail}")
    for tag, lst in [("EVAL_8GRAM", eval_8_hits), ("EXIST_8GRAM", existing_8_hits), ("INT_8GRAM", internal_8_hits)]:
        for a, b, c in lst[:15]:
            log.error(f"{tag}: {a} vs {c}: {b!r}")
    log.info(f"Sonuç: {'BAŞARILI' if all_ok else 'HATALI'} -> {OUT_DIR} (train={len(train_v21)}, val={len(val_v21)})")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
