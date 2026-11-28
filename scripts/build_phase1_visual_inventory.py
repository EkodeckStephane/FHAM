#!/usr/bin/env python3
"""Inventory figures and algorithms in the published revision package."""
from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "submission/SPIC_revision_2026-11/revised/source"


def arg(block: str, macro: str) -> str:
    m = re.search(re.escape(macro) + r"(?:\[[^\]]*\])?\s*\{", block)
    if not m:
        return ""
    start, depth = m.end(), 1
    for i in range(start, len(block)):
        if block[i] == "{": depth += 1
        elif block[i] == "}":
            depth -= 1
            if depth == 0: return " ".join(block[start:i].split())
    return ""


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


def main() -> None:
    tex = PKG / "FHAM_SPIC_article.tex"
    source = tex.read_text(encoding="utf-8")
    rows = []
    for kind, env in (("figure", r"figure\*?"), ("algorithm", r"algorithm\*?")):
        for block in re.findall(rf"\\begin\{{{env}\}}.*?\\end\{{{env}\}}", source, re.S):
            label = arg(block, r"\label")
            caption = arg(block, r"\caption")
            images = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", block)
            asset_results = []
            for name in images:
                candidates = [PKG / name, PKG / (name + ".png"), PKG / (name + ".pdf"), PKG / (name + ".jpg")]
                asset = next((p for p in candidates if p.is_file()), candidates[0])
                asset_results.append(f"{asset.relative_to(ROOT).as_posix()}#sha256={sha(asset)}")
            rows.append({
                "object_type": kind,
                "article_label": label,
                "article_caption": caption,
                "source_tex": tex.relative_to(ROOT).as_posix(),
                "source_tex_sha256": sha(tex),
                "embedded_assets_and_sha256": ";".join(asset_results),
                "asset_status": "all embedded assets present and hashed" if all("#sha256=" in x and x.split("#sha256=")[1] for x in asset_results) else ("no embedded raster/vector asset" if not images else "MISSING ASSET"),
            })
    out = ROOT / "reports/phase1_figure_algorithm_inventory_2b5071f.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"figures={sum(r['object_type']=='figure' for r in rows)} algorithms={sum(r['object_type']=='algorithm' for r in rows)} missing_assets={sum(r['asset_status']=='MISSING ASSET' for r in rows)} output={out}")


if __name__ == "__main__": main()
