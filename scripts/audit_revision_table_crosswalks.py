#!/usr/bin/env python3
"""Verify local revision-table audit crosswalks against their referenced files."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    rows: list[dict[str, str]] = []
    for crosswalk in sorted((ROOT / "paper/tables/generated").glob("*.audit_provenance.json")):
        data = json.loads(crosswalk.read_text(encoding="utf-8"))
        table = data.get("table", crosswalk.name)
        categories = [
            ("table", [data.get("table_path") or data.get("revision_table_path", "")],
             {data.get("table_path") or data.get("revision_table_path", ""): data.get("table_sha256") or data.get("revision_table_sha256", "")}),
            ("input", data.get("input_files", []), data.get("input_sha256", {})),
            ("supporting", data.get("supporting_files", []), data.get("supporting_sha256", {})),
            ("protocol", data.get("protocol_files", []), data.get("protocol_sha256", {})),
        ]
        if data.get("generator"):
            categories.append(("generator", [data["generator"]], {data["generator"]: data.get("generator_sha256", "")}))
        for kind, paths, hashes in categories:
            for raw in paths:
                if not raw:
                    continue
                rel = raw.replace("\\", "/")
                path = ROOT / rel
                expected = hashes.get(raw, hashes.get(rel, ""))
                actual = sha(path) if path.is_file() else ""
                if not path.is_file():
                    status = "missing_referenced_path"
                elif not expected:
                    status = "present_unhashed"
                elif expected.lower() == actual.lower():
                    status = "hash_match"
                else:
                    status = "hash_mismatch"
                rows.append({"crosswalk": str(crosswalk.relative_to(ROOT)).replace("\\", "/"),
                             "table": table, "kind": kind, "path": rel,
                             "expected_sha256": expected, "observed_sha256": actual,
                             "status": status})

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"crosswalks={len({r['crosswalk'] for r in rows})} references={len(rows)} output={args.output}")
    for status in sorted({r["status"] for r in rows}):
        print(f"{status}={sum(r['status'] == status for r in rows)}")


if __name__ == "__main__":
    main()
