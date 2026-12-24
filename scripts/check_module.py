# -*- coding: utf-8 -*-
"""Light sanity check for a finished module document.

Usage: python scripts\\check_module.py M1 [M2 ...]
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
MODDIR = ROOT / "modules"

FILES = {
    "M1": "M1_设计任务步骤与生产类型.md",
    "M2": "M2_零件工艺分析与工艺路线.md",
    "M3": "M3_加工余量工序尺寸与公差.md",
    "M4": "M4_切削用量与时间定额.md",
    "M5": "M5_专用夹具设计.md",
    "M6": "M6_夹具典型结构图例.md",
    "M7": "M7_图样规范技术要求与说明书.md",
    "Ch5": "Ch5_课程设计题目选编.md",
}

FORMS = json.loads((ROOT / "indexes" / "formulas_all.json").read_text(encoding="utf-8"))
FORM_IDS = {f.get("formula_id") for f in FORMS}


def main(ids):
    bad = 0
    for m in ids:
        p = MODDIR / FILES[m]
        issues = []
        if not p.exists():
            print(f"{m}: MISSING {p}")
            bad += 1
            continue
        t = p.read_text(encoding="utf-8")
        if len(t) < 3000:
            issues.append(f"too short ({len(t)} chars)")
        if t.count("PDF p.") + t.count("PDF p") < 5:
            issues.append("few page citations")
        if m not in ("Ch5",) and "[" not in t and "formula_id" not in t:
            pass
        # formula ids referenced must exist (ignore malformed examples in text)
        refs = set(re.findall(r"F-p\d+-\d+", t)) - FORM_IDS
        if refs:
            issues.append(f"unknown formula ids referenced: {sorted(refs)[:12]}")
        if "无法识别" in t and "无法识别，需人工核对" not in t:
            issues.append("unclear marker variant found")
        print(f"{m}: {'OK' if not issues else 'ISSUES'} chars={len(t)} citations={t.count('PDF p')}")
        for it in issues:
            print("  -", it)
        bad += bool(issues)
    print(f"{len(ids)-bad}/{len(ids)} module docs OK")
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main(sys.argv[1:] or list(FILES))
