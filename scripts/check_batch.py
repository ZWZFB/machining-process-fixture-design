# -*- coding: utf-8 -*-
"""Validate one or more extraction batches.

Usage:
    python E:\\GEMINI\\kcsj\\scripts\\check_batch.py B01 [B02 ...]
    python E:\\GEMINI\\kcsj\\scripts\\check_batch.py --all
Exit code 0 only if every checked batch passes.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "extracted"
PLAN = json.loads((ROOT / "batch_plan.json").read_text(encoding="utf-8"))
BY_ID = {b["id"]: b for b in PLAN}

TABLE_KEYS = ["table_id", "title", "book_pages", "pdf_pages", "modules",
              "is_continuation", "headers", "rows", "notes", "unclear_cells"]
FORMULA_KEYS = ["formula_id", "name", "formula_latex", "formula_plain",
                "symbols", "conditions", "book_page", "pdf_page", "modules"]
FIGURE_KEYS = ["figure_id", "title", "book_page", "pdf_page", "type",
               "定位元件", "夹紧方式", "导向对刀件", "夹具体与连接件",
               "适用工序", "关键标注"]


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(bid, strict_figures=True):
    b = BY_ID[bid]
    issues = []
    files = {
        "md": EXT / f"{bid}.md",
        "tables": EXT / f"{bid}_tables.json",
        "formulas": EXT / f"{bid}_formulas.json",
        "figures": EXT / f"{bid}_figures.json",
    }
    for k in ("md", "tables", "formulas"):
        if not files[k].exists():
            issues.append(f"missing {files[k].name}")
    if not files["figures"].exists():
        if strict_figures:
            issues.append(f"missing {files['figures'].name}")

    md = files["md"].read_text(encoding="utf-8") if files["md"].exists() else ""
    if md and len(md) < 1500:
        issues.append(f"md too short ({len(md)} chars)")

    # page coverage from page-level headings (formats vary between batches):
    #   "## PDF p.16 / 书 p.6", "## 书 p.11（PDF p.21）", "## 第 30–31 页：… PDF p.40–41",
    #   "## 一、PDF p.42–43，书 p.32–33 …"
    seen = set()
    pat_range = re.compile(
        r"PDF\s*(?:第)?\s*[pP]?\.?\s*(\d+)(?:\s*[–—~\-－]\s*(?:[pP]\.?\s*)?(\d+))?")
    for line in md.splitlines():
        if not line.startswith("#"):
            continue
        for m in pat_range.finditer(line):
            a = int(m.group(1))
            z = int(m.group(2)) if m.group(2) else a
            if z < a:
                a, z = z, a
            seen.update(range(a, z + 1))
    want = set(range(b["pdf_start"], b["pdf_end"] + 1))
    missing = sorted(want - seen)
    extra = sorted(seen - want)
    if missing:
        issues.append(f"md missing page headings: {missing}")
    if extra:
        issues.append(f"md has out-of-range page headings: {extra}")

    def check_pages(label, pages):
        for p in pages:
            if not isinstance(p, int):
                try:
                    p = int(p)
                except Exception:
                    issues.append(f"{label}: non-int pdf page {p!r}")
                    continue
            if p not in want:
                issues.append(f"{label}: pdf page {p} out of batch range")

    tables = formulas = figures = []
    if files["tables"].exists():
        try:
            tables = load_json(files["tables"])
            if not isinstance(tables, list):
                issues.append("tables json is not a list")
        except Exception as e:
            issues.append(f"tables json parse error: {e}")
    if files["formulas"].exists():
        try:
            formulas = load_json(files["formulas"])
            if not isinstance(formulas, list):
                issues.append("formulas json is not a list")
        except Exception as e:
            issues.append(f"formulas json parse error: {e}")
    if files["figures"].exists():
        try:
            figures = load_json(files["figures"])
            if not isinstance(figures, list):
                issues.append("figures json is not a list")
        except Exception as e:
            issues.append(f"figures json parse error: {e}")

    for i, t in enumerate(tables if isinstance(tables, list) else []):
        miss = [k for k in TABLE_KEYS if k not in t]
        if miss:
            issues.append(f"table#{i} missing keys {miss}")
        check_pages(f"table#{i}", t.get("pdf_pages", []))
        h = t.get("headers") or []
        for ri, row in enumerate(t.get("rows") or []):
            if len(row) != len(h):
                issues.append(f"table#{i} row {ri} has {len(row)} cells != {len(h)} headers")

    for i, f in enumerate(formulas if isinstance(formulas, list) else []):
        miss = [k for k in FORMULA_KEYS if k not in f]
        if miss:
            issues.append(f"formula#{i} missing keys {miss}")
        if not f.get("formula_latex") and not f.get("formula_plain"):
            issues.append(f"formula#{i} has no formula text")
        if not f.get("conditions"):
            issues.append(f"formula#{i} missing conditions")
        for s in f.get("symbols") or []:
            if not isinstance(s, dict) or "symbol" not in s or "meaning" not in s:
                issues.append(f"formula#{i} bad symbol entry {s!r}")
                break
        p = f.get("pdf_page")
        if p is not None:
            check_pages(f"formula#{i}", [p])

    for i, f in enumerate(figures if isinstance(figures, list) else []):
        miss = [k for k in FIGURE_KEYS if k not in f]
        if miss:
            issues.append(f"figure#{i} missing keys {miss}")
        p = f.get("pdf_page")
        if p is not None:
            check_pages(f"figure#{i}", [p])

    if "## 需人工核对清单" not in md:
        issues.append("md missing '## 需人工核对清单' section")

    counts = dict(tables=len(tables) if isinstance(tables, list) else -1,
                  formulas=len(formulas) if isinstance(formulas, list) else -1,
                  figures=len(figures) if isinstance(figures, list) else -1,
                  unclear_markers=md.count("无法识别，需人工核对"),
                  md_chars=len(md))
    return counts, issues


def main():
    ids = sys.argv[1:]
    if ids == ["--all"]:
        ids = [b["id"] for b in PLAN if b["id"] != "B00"]
    if not ids:
        print("usage: check_batch.py B01 [...] | --all")
        return 2
    bad = 0
    for bid in ids:
        if bid not in BY_ID:
            print(f"{bid}: unknown batch")
            bad += 1
            continue
        counts, issues = check(bid)
        status = "OK" if not issues else "ISSUES"
        print(f"{bid}: {status} tables={counts['tables']} formulas={counts['formulas']} "
              f"figures={counts['figures']} unclear={counts['unclear_markers']} md_chars={counts['md_chars']}")
        for it in issues:
            print(f"  - {it}")
        bad += bool(issues)
    print(f"\n{len(ids) - bad}/{len(ids)} batches OK")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
