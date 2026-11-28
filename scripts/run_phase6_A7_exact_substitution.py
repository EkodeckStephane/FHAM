"""Exploratory A7 exact-matching substitution on frozen D-msg candidates."""
from __future__ import annotations

import hashlib
import json
import math
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_step1quater as q4  # noqa: E402

CANDIDATES = ROOT / "results/step2/detection/dmsg_candidates.csv"
CANDIDATE_SHA = "fe8c9482aea7f786a4b1f638c0d0a4421e7441a96cac929bfa0c9dc8dbbf7a73"
DB_MANIFEST = ROOT / "results/stability_step1/step1quater/manifest/D_b_images_sha256.csv"
DB_SHA = "73d14ff3b9ce16c6668224215491b72a8995b72e4e555c9d1925078b5097ad9f"
BASELINE = ROOT / "results/step2/detection/dmsg_feasibility_all.csv"
OUT = ROOT / "results/phase6_existing_evidence"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def allowed_positions(codeword_len, robust, stability):
    allowed = robust.copy()
    cap = math.floor(0.05 * codeword_len)
    unstable = np.flatnonzero(~robust)
    order = sorted(unstable.tolist(), key=lambda j: (-float(stability[j]), j))
    if cap:
        allowed[np.asarray(order[:cap], dtype=np.int32)] = True
    return allowed


def exact_segment(source: bytes, cover_id: str, cache: dict):
    compressed = zlib.compress(source, level=9)
    codeword, blocks = q4.rs_encode(compressed, 10)
    key = (cover_id, codeword)
    if key in cache:
        return cache[key]
    _locations, hashes, robust, stability = q4.load_codebook(cover_id)
    allowed = allowed_positions(len(codeword), robust, stability)
    assignment = q4.assignment_graph(
        codeword, hashes, stability, robust, allowed, 0, blocks, 10, 5
    )
    result = {
        "feasible": bool(assignment["parity_ok"]),
        "erasures": int(assignment["erasures"].sum()),
        "codeword_len": len(codeword),
        "compressed_len": len(compressed),
    }
    cache[key] = result
    return result


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if digest(CANDIDATES) != CANDIDATE_SHA:
        raise RuntimeError("D-msg candidate manifest SHA-256 mismatch")
    if digest(DB_MANIFEST) != DB_SHA:
        raise RuntimeError("D-b manifest SHA-256 mismatch")
    candidates = pd.read_csv(CANDIDATES, keep_default_na=False)
    baseline = pd.read_csv(BASELINE, keep_default_na=False)
    if len(candidates) != 10_000 or len(baseline) != 10_000:
        raise RuntimeError("expected 10,000 candidate and baseline rows")
    if candidates.candidate_id.tolist() != baseline.candidate_id.tolist():
        raise RuntimeError("A6 baseline candidate order differs from frozen manifest")
    if candidates.groupby("family").size().to_dict() != {
        "adversarial_repeated": 2500,
        "natural_text": 2500,
        "printable_ascii": 2500,
        "uniform_bytes": 2500,
    }:
        raise RuntimeError("candidate family counts differ from frozen plan")

    cache = {}
    rows = []
    for index, candidate in enumerate(candidates.itertuples(index=False), start=1):
        message_path = ROOT / candidate.path
        source = message_path.read_bytes()
        actual_sha = hashlib.sha256(source).hexdigest()
        if actual_sha != candidate.sha256 or len(source) != 100:
            raise RuntimeError(f"message hash/length mismatch: {candidate.candidate_id}")
        pair = (candidate.cover0_id, candidate.cover1_id)
        selected_cover = []
        segment_results = []
        for segment in (source[:50], source[50:]):
            result = None
            chosen = ""
            for cover_id in pair:
                attempt = exact_segment(segment, cover_id, cache)
                if attempt["feasible"]:
                    result, chosen = attempt, cover_id
                    break
                if result is None:
                    result = attempt
            segment_results.append(result)
            selected_cover.append(chosen)
        feasible = int(all(item["feasible"] for item in segment_results))
        rows.append({
            "candidate_id": candidate.candidate_id,
            "family": candidate.family,
            "sha256": actual_sha,
            "A6_B4_feasible": int(baseline.iloc[index - 1].feasible),
            "A7_B0_feasible": feasible,
            "segment0_feasible": int(segment_results[0]["feasible"]),
            "segment1_feasible": int(segment_results[1]["feasible"]),
            "segment0_cover": selected_cover[0],
            "segment1_cover": selected_cover[1],
            "segment0_erasures": segment_results[0]["erasures"],
            "segment1_erasures": segment_results[1]["erasures"],
            "segment0_codeword_len": segment_results[0]["codeword_len"],
            "segment1_codeword_len": segment_results[1]["codeword_len"],
        })
        if index % 500 == 0:
            print(f"A7 exact substitution {index}/10000; cached solves={len(cache)}", flush=True)

    raw = pd.DataFrame(rows)
    if not raw.A6_B4_feasible.eq(baseline.feasible.astype(int)).all():
        raise RuntimeError("A6 baseline pairing mismatch")
    raw_path = OUT / "A7_exact_substitution_raw.csv"
    raw.to_csv(raw_path, index=False)
    summary = raw.groupby("family", as_index=False).agg(
        candidates=("candidate_id", "size"),
        A6_B4_feasible=("A6_B4_feasible", "sum"),
        A7_B0_feasible=("A7_B0_feasible", "sum"),
        A6_to_A7_failures=("A6_B4_feasible", lambda x: 0),
    )
    paired = raw.assign(
        A6_to_A7_failure=(raw.A6_B4_feasible.eq(1) & raw.A7_B0_feasible.eq(0)).astype(int),
        A7_only_success=(raw.A6_B4_feasible.eq(0) & raw.A7_B0_feasible.eq(1)).astype(int),
    ).groupby("family", as_index=False).agg(
        A6_to_A7_failures=("A6_to_A7_failure", "sum"),
        A7_only_successes=("A7_only_success", "sum"),
    )
    summary = summary.drop(columns="A6_to_A7_failures").merge(paired, on="family")
    overall = pd.DataFrame([{
        "family": "ALL",
        "candidates": len(raw),
        "A6_B4_feasible": int(raw.A6_B4_feasible.sum()),
        "A7_B0_feasible": int(raw.A7_B0_feasible.sum()),
        "A6_to_A7_failures": int(((raw.A6_B4_feasible == 1) & (raw.A7_B0_feasible == 0)).sum()),
        "A7_only_successes": int(((raw.A6_B4_feasible == 0) & (raw.A7_B0_feasible == 1)).sum()),
    }])
    summary = pd.concat([summary, overall], ignore_index=True)
    summary.to_csv(OUT / "A7_exact_substitution_summary.csv", index=False)
    metadata = {
        "analysis": "retrospective exploratory paired A7; not confirmatory",
        "candidate_manifest_sha256": digest(CANDIDATES),
        "D_b_manifest_sha256": digest(DB_MANIFEST),
        "candidate_count": len(raw),
        "candidate_rows_sha256": digest(raw_path),
        "unique_exact_assignment_solves": len(cache),
        "primary_metric": "both 50-byte segments satisfy the same per-block RS erasure allowance",
        "A6": "existing D-msg B=4 feasibility; same ordered pair and compression/RS/stability/fallback profile",
        "A7": "B=0 exact matching; all other assignment rules fixed; pair order retained",
        "interpretation_limit": "D-b, 100-byte messages, four frozen families only; exploratory because this substitution was not preregistered before the D-msg run",
    }
    (OUT / "A7_exact_substitution_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(summary.to_string(index=False))
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
