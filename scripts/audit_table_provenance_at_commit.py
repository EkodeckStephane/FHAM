#!/usr/bin/env python3
"""Cross-check table manifests against the byte hashes at a frozen Git commit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
from pathlib import Path


def git_bytes(*args: str) -> bytes:
    proc = subprocess.run(["git", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    return proc.stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("commit")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    with args.inventory.open(encoding="utf-8", newline="") as handle:
        inventory = {row["path"]: row for row in csv.DictReader(handle)}

    manifests = sorted(
        path for path in inventory
        if path.startswith("paper/tables/generated/") and path.endswith(".provenance.json")
    )
    tables = sorted(
        path for path in inventory
        if path.startswith("paper/tables/generated/") and path.endswith(".tex")
    )
    rows: list[dict[str, str]] = []
    covered_tables: set[str] = set()
    checkout_hashes: dict[str, str] = {}

    def checkout_sha(path: str) -> str:
        if not path:
            return ""
        if path not in checkout_hashes:
            payload = git_bytes("cat-file", "--filters", f"{args.commit}:{path}")
            checkout_hashes[path] = hashlib.sha256(payload).hexdigest()
        return checkout_hashes[path]

    for manifest_path in manifests:
        blob = git_bytes("show", f"{args.commit}:{manifest_path}")
        manifest = json.loads(blob.decode("utf-8"))
        table = manifest.get("table", Path(manifest_path).name.removesuffix(".provenance.json"))
        output_path = manifest.get("output_file", f"paper/tables/generated/{table}.tex").replace("\\", "/")
        output_row = inventory.get(output_path)
        covered_tables.add(output_path)
        input_files = manifest.get("input_files", [])
        input_hashes = manifest.get("input_sha256", {})
        for input_path in input_files or [""]:
            input_path = input_path.replace("\\", "/")
            input_row = inventory.get(input_path)
            expected_in = input_hashes.get(input_path, input_hashes.get(input_path.replace("/", "\\"), ""))
            blob_in = input_row["stored_blob_sha256"] if input_row else ""
            actual_in = checkout_sha(input_path) if input_row else ""
            expected_out = manifest.get("output_sha256", "")
            blob_out = output_row["stored_blob_sha256"] if output_row else ""
            actual_out = checkout_sha(output_path) if output_row else ""
            rows.append({
                "commit": args.commit,
                "table": table,
                "manifest_path": manifest_path,
                "manifest_blob_sha": inventory[manifest_path]["git_blob_sha"],
                "manifest_generated_commit": manifest.get("git_commit", ""),
                "generator": manifest.get("script", ""),
                "configuration": "not_recorded_in_manifest",
                "input_path": input_path,
                "input_git_blob_sha": input_row["git_blob_sha"] if input_row else "",
                "input_git_blob_sha256": blob_in,
                "expected_input_sha256": expected_in,
                "observed_input_sha256": actual_in,
                "input_exists": str(bool(input_row)).lower(),
                "input_hash_match": str(bool(input_row) and expected_in == actual_in).lower(),
                "output_path": output_path,
                "output_git_blob_sha256": blob_out,
                "expected_output_sha256": expected_out,
                "observed_output_sha256": actual_out,
                "output_exists": str(bool(output_row)).lower(),
                "output_hash_match": str(bool(output_row) and expected_out == actual_out).lower(),
            })

    for table_path in tables:
        if table_path not in covered_tables:
            rows.append({
                "commit": args.commit, "table": Path(table_path).stem,
                "manifest_path": "", "manifest_blob_sha": "",
                "manifest_generated_commit": "", "generator": "",
                "configuration": "not_recorded", "input_path": "",
                "input_git_blob_sha": "", "expected_input_sha256": "",
                "input_git_blob_sha256": "", "observed_input_sha256": "", "input_exists": "",
                "input_hash_match": "", "output_path": table_path,
                "output_git_blob_sha256": inventory[table_path]["stored_blob_sha256"],
                "expected_output_sha256": "",
                "observed_output_sha256": checkout_sha(table_path),
                "output_exists": "true", "output_hash_match": "no_manifest",
            })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"tables={len(tables)} manifests={len(manifests)} rows={len(rows)} output={args.output}")
    print(f"tables_without_manifest={sum(r['output_hash_match'] == 'no_manifest' for r in rows)}")
    print(f"input_hash_mismatches={sum(r['input_exists'] == 'true' and r['input_hash_match'] == 'false' for r in rows)}")
    print(f"output_hash_mismatches={sum(r['output_exists'] == 'true' and r['output_hash_match'] == 'false' for r in rows)}")


if __name__ == "__main__":
    main()
