"""Explore the runtime and archived-label agreement of the interval Hall test.

This script reads the 100-byte message files and archived feasibility inputs.
It writes one standalone diagnostic to reports/; it does not alter existing
results, image files, or experimental labels.
"""
from __future__ import annotations

import csv
import gzip
import json
import platform
import statistics
import sys
import time
import zlib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/stability_step1/step1ter"
OUT = ROOT / "reports/interval_hall_predicate_benchmark_2026-11-29.json"
DESCRIPTORS = {"mean_ordinal", "dct_sumabs"}
BOUNDS = {2, 4, 8}
FAMILIES = {"uniform_bytes", "printable_ascii", "natural_text", "adversarial_repeated"}
REPEATS = 30


def read_rows(path: Path):
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def main() -> None:
    positions: dict[tuple[str, str], list[int]] = defaultdict(list)
    position_files = sorted((BASE / "step4b_screen").glob("*_positions.csv.gz"))
    for path in position_files:
        with gzip.open(path, "rt", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["descriptor"] in DESCRIPTORS and int(row["robust"]):
                    positions[(row["cover"], row["descriptor"])].append(int(row["hash_value"]))

    messages = []
    for family in sorted(FAMILIES):
        for path in sorted((ROOT / "dataset/messages" / family).glob(f"{family}_100_*.bin")):
            payload = zlib.compress(path.read_bytes(), 9)
            demand = np.bincount(np.frombuffer(payload, dtype=np.uint8), minlength=256)
            messages.append((family, path.stem.rsplit("_", 1)[1], demand))

    labels = {}
    for path in sorted((BASE / "step4b_ceiling").glob("*_ceiling.csv")):
        for row in read_rows(path):
            if row["descriptor"] not in DESCRIPTORS or row["family"] not in FAMILIES:
                continue
            bound = int(row["bound"])
            if bound not in BOUNDS or int(row["source_length"]) != 100 or row["family"] == "ALL12":
                continue
            key = (row["cover"], row["descriptor"], bound, row["family"], str(int(row["index"])).zfill(2))
            labels[key] = int(float(row["feasible"]))

    u, v = np.triu_indices(256)
    latencies = []
    cases = calls = total_ns = 0
    for (cover, descriptor), values in sorted(positions.items()):
        capacity = np.bincount(np.asarray(values, dtype=np.uint8), minlength=256)
        prefix_capacity = np.concatenate(([0], np.cumsum(capacity, dtype=np.int64)))
        for bound in sorted(BOUNDS):
            supply = prefix_capacity[np.minimum(255, v + bound) + 1] - prefix_capacity[np.maximum(0, u - bound)]
            for family, index, demand in messages:
                prefix_demand = np.concatenate(([0], np.cumsum(demand, dtype=np.int64)))
                interval_demand = prefix_demand[v + 1] - prefix_demand[u]
                key = (cover, descriptor, bound, family, index)
                if key not in labels:
                    continue

                def decide() -> bool:
                    return bool(np.all(interval_demand <= supply))

                observed = int(decide())
                if observed != labels[key]:
                    raise AssertionError((key, observed, labels[key]))
                start = time.perf_counter_ns()
                for _ in range(REPEATS):
                    decide()
                elapsed = time.perf_counter_ns() - start
                latencies.append(elapsed / REPEATS)
                total_ns += elapsed
                calls += REPEATS
                cases += 1

    if not cases:
        raise RuntimeError("No matching evaluated cases found")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "title": "Exploratory interval-Hall predicate timing on evaluated 100-byte cases",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "exploratory implementation benchmark; not a confirmatory experiment",
        "inputs": {
            "position_directory": str((BASE / "step4b_screen").relative_to(ROOT)),
            "feasibility_directory": str((BASE / "step4b_ceiling").relative_to(ROOT)),
            "message_families": sorted(FAMILIES),
            "position_files_available": len(position_files),
            "cover_descriptor_pairs": len(positions),
        },
        "method": {
            "alphabet_size": 256,
            "worst_case_intervals_per_decision": 32896,
            "repetitions_per_case": REPEATS,
            "cases_checked_against_recorded_feasibility": cases,
            "predicate_calls": calls,
            "implementation": "NumPy vectorized prefix-sum interval demand and expanded supply; all interval inequalities are checked",
            "scope": "feasibility predicate only; excludes feature extraction, codebook construction, assignment optimization, serialization, and decoding",
        },
        "timing_ns_per_case": {
            "median": statistics.median(latencies),
            "p95": float(np.quantile(np.asarray(latencies), 0.95)),
            "mean": statistics.mean(latencies),
            "aggregate_seconds": total_ns / 1e9,
        },
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
        },
        "recorded_feasibility_agreement": f"{cases}/{cases}",
        "existing_results_modified": False,
        "interpretation_limit": "Timing is machine-specific and exploratory; it does not establish an end-to-end speedup over the assignment solver.",
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"cases={cases}; agreement={cases}/{cases}; median_ns={report['timing_ns_per_case']['median']:.0f}; p95_ns={report['timing_ns_per_case']['p95']:.0f}")
    print(f"output={OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
