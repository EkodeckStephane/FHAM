#!/usr/bin/env python3
"""Create a byte-level inventory for every Git blob at a frozen commit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from pathlib import Path


def git_bytes(*args: str, input_bytes: bytes | None = None) -> bytes:
    proc = subprocess.run(
        ["git", *args], input=input_bytes, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    return proc.stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("commit")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    tree = git_bytes("ls-tree", "-r", "-z", "--full-tree", args.commit)
    entries: list[tuple[str, str, str, str]] = []
    for row in tree.split(b"\0"):
        if not row:
            continue
        header, raw_path = row.split(b"\t", 1)
        mode, obj_type, oid = header.decode("ascii").split(" ")
        if obj_type == "blob":
            entries.append((mode, obj_type, oid, raw_path.decode("utf-8", errors="surrogateescape")))

    # One cat-file process avoids a subprocess per file and preserves binary bytes.
    batch_input = b"".join(oid.encode("ascii") + b"\n" for _, _, oid, _ in entries)
    stream = git_bytes("cat-file", "--batch", input_bytes=batch_input)
    cursor = 0
    rows = []
    for mode, obj_type, oid, path in entries:
        end = stream.index(b"\n", cursor)
        header = stream[cursor:end].decode("ascii").split()
        if len(header) != 3 or header[0] != oid or header[1] != "blob":
            raise RuntimeError(f"Unexpected cat-file header for {path}: {header}")
        size = int(header[2])
        start = end + 1
        payload = stream[start : start + size]
        if len(payload) != size or stream[start + size : start + size + 1] != b"\n":
            raise RuntimeError(f"Truncated cat-file payload for {path}")
        is_lfs = payload.startswith(b"version https://git-lfs.github.com/spec/v1\n")
        rows.append(
            {
                "commit": args.commit,
                "path": path,
                "mode": mode,
                "type": obj_type,
                "git_blob_sha": oid,
                "stored_size_bytes": size,
                "stored_blob_sha256": hashlib.sha256(payload).hexdigest(),
                "storage_status": "git_lfs_pointer_only" if is_lfs else "git_blob_bytes_hashed",
            }
        )
        cursor = start + size + 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"commit={args.commit} blobs={len(rows)} output={args.output}")
    print(f"git_lfs_pointers={sum(r['storage_status'] == 'git_lfs_pointer_only' for r in rows)}")


if __name__ == "__main__":
    main()
