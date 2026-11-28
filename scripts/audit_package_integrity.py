#!/usr/bin/env python3
"""Compare the local SPIC delivery package with its published Git commit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_git(*args: str) -> bytes:
    proc = subprocess.run(["git", *args], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    return proc.stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("commit")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    prefix = "submission/SPIC_revision_2026-11/"
    tree = run_git("ls-tree", "-r", "-z", "--full-tree", args.commit)
    tracked: dict[str, tuple[str, str]] = {}
    for item in tree.split(b"\0"):
        if not item:
            continue
        header, raw_path = item.split(b"\t", 1)
        mode, kind, oid = header.decode("ascii").split(" ")
        path = raw_path.decode("utf-8", errors="surrogateescape")
        if kind == "blob" and path.startswith(prefix):
            tracked[path] = (mode, oid)

    local_root = ROOT / prefix
    local = {
        prefix + p.relative_to(local_root).as_posix(): p
        for p in local_root.rglob("*") if p.is_file()
    }
    rows = []
    for path in sorted(set(tracked) | set(local)):
        p = local.get(path)
        tracked_row = tracked.get(path)
        if not p or not tracked_row:
            rows.append({"path": path, "status": "missing_local" if not p else "not_in_commit"})
            continue
        mode, oid = tracked_row
        payload = run_git("cat-file", "--filters", f"{args.commit}:{path}")
        local_bytes = p.read_bytes()
        if payload.startswith(b"version https://git-lfs.github.com/spec/v1\n"):
            match = re.search(rb"oid sha256:([0-9a-f]{64})\nsize ([0-9]+)\n", payload)
            if not match:
                raise RuntimeError(f"Malformed LFS pointer: {path}")
            expected_sha = match.group(1).decode("ascii")
            expected_size = int(match.group(2))
            local_sha = hashlib.sha256(local_bytes).hexdigest()
            status = "match_lfs_object" if len(local_bytes) == expected_size and local_sha == expected_sha else "lfs_mismatch"
            rows.append({"path": path, "git_blob_sha": oid, "local_size": len(local_bytes), "expected_size": expected_size,
                         "local_sha256": local_sha, "expected_sha256": expected_sha, "status": status})
        else:
            expected_sha = hashlib.sha256(payload).hexdigest()
            local_sha = hashlib.sha256(local_bytes).hexdigest()
            text_suffixes = {".md", ".tex", ".txt", ".cls"}
            normalize_eol = lambda b: b.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            newline_only = p.suffix.lower() in text_suffixes and normalize_eol(local_bytes) == normalize_eol(payload)
            rows.append({"path": path, "git_blob_sha": oid, "local_size": len(local_bytes), "expected_size": len(payload),
                         "local_sha256": local_sha, "expected_sha256": expected_sha,
                         "status": "match" if local_bytes == payload else "match_newline_normalized" if newline_only else "mismatch"})

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["path", "git_blob_sha", "local_size", "expected_size", "local_sha256", "expected_sha256", "status"]
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"package_files={len(rows)} tracked={len(tracked)} local={len(local)} output={args.output}")
    for status in sorted({row.get("status", "") for row in rows}):
        print(f"{status}={sum(row.get('status') == status for row in rows)}")


if __name__ == "__main__":
    main()
