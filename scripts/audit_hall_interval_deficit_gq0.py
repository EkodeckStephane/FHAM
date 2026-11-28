"""Post-hoc interval-Hall deficit audit on the already archived G-Q0 inputs.

Reads only saved robust hash positions, fixed zlib-9 messages, and archived
feasibility labels. It performs no image processing, assignment, or channel
perturbation. H_B is the maximum single-interval Hall shortage, not the total
matching deficiency.
"""
from __future__ import annotations

import csv
import gzip
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results" / "stability_step1" / "step1ter"
OUT = BASE / "audit_diagnostics" / "GQ0_posthoc"
DESCRIPTORS = ("mean_ordinal", "dct_sumabs")
BOUNDS = (2, 4, 8)
FAMILIES = ("uniform_bytes", "printable_ascii", "natural_text", "adversarial_repeated")


def rows(path: Path):
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        yield from csv.DictReader(handle)


def main() -> None:
    positions: dict[tuple[str, str], list[int]] = defaultdict(list)
    for path in sorted((BASE / "step4b_screen").glob("*_positions.csv.gz")):
        with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row["descriptor"] in DESCRIPTORS and int(row["robust"]):
                    positions[(row["cover"], row["descriptor"])].append(int(row["hash_value"]))

    messages = []
    for family in FAMILIES:
        for index in range(3):
            raw = (ROOT / "dataset" / "messages" / family / f"{family}_100_{index:02d}.bin").read_bytes()
            payload = zlib.compress(raw, 9)
            counts = np.bincount(np.frombuffer(payload, dtype=np.uint8), minlength=256)
            messages.append((family, index, len(payload), counts))

    archived = {}
    for path in sorted((BASE / "step4b_ceiling").glob("*_ceiling.csv")):
        for row in rows(path):
            if row["descriptor"] in DESCRIPTORS and int(row["source_length"]) == 100 and row["family"] != "ALL12":
                key = (row["cover"], row["descriptor"], int(row["bound"]), row["family"], int(row["index"]))
                archived[key] = int(float(row["feasible"]))
    matching_deficit = {}
    deficit_file = OUT / "message_deficits.csv"
    for row in rows(deficit_file):
        key = (row["cover"], row["descriptor"], int(row["B"]), row["family"], int(row["message_index"]))
        matching_deficit[key] = int(row["deficit_d"])

    u, v = np.triu_indices(256)
    detail = []
    grouped: dict[tuple[str, int, str], list[dict]] = defaultdict(list)
    checked = 0
    for (cover, descriptor), hash_values in sorted(positions.items()):
        c = np.bincount(np.asarray(hash_values, dtype=np.uint8), minlength=256)
        c_prefix = np.concatenate(([0], np.cumsum(c, dtype=np.int64)))
        for bound in BOUNDS:
            lo = np.maximum(0, u - bound)
            hi = np.minimum(255, v + bound) + 1
            interval_supply = c_prefix[hi] - c_prefix[lo]
            for family, index, n, demand in messages:
                d_prefix = np.concatenate(([0], np.cumsum(demand, dtype=np.int64)))
                interval_demand = d_prefix[v + 1] - d_prefix[u]
                h_b = int(max(0, int(np.max(interval_demand - interval_supply))))
                key = (cover, descriptor, bound, family, index)
                if key not in archived:
                    raise RuntimeError(f"Missing archived feasibility label: {key}")
                feasible = int(h_b == 0)
                if feasible != archived[key]:
                    raise AssertionError((key, h_b, feasible, archived[key]))
                total_deficit = matching_deficit[key]
                if h_b > total_deficit:
                    raise AssertionError(("interval_shortage_exceeds_total_deficit", key, h_b, total_deficit))
                row = {
                    "cover": cover, "descriptor": descriptor, "B": bound,
                    "family": family, "message_index": index,
                    "compressed_symbols_n": n, "H_B": h_b,
                    "H_B_over_n": h_b / n if n else 0.0,
                    "total_matching_deficit_d": total_deficit,
                    "H_B_less_than_total_deficit": int(h_b < total_deficit),
                    "interval_feasible": feasible,
                }
                detail.append(row)
                grouped[(descriptor, bound, family)].append(row)
                checked += 1

    OUT.mkdir(parents=True, exist_ok=True)
    detail_path = OUT / "interval_hall_deficit_by_message_cover.csv"
    with detail_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(detail[0]))
        writer.writeheader()
        writer.writerows(detail)

    summary = []
    for (descriptor, bound, family), values in sorted(grouped.items()):
        h = np.asarray([row["H_B"] for row in values], dtype=np.int64)
        ratio = np.asarray([row["H_B_over_n"] for row in values], dtype=float)
        less = np.asarray([row["H_B_less_than_total_deficit"] for row in values], dtype=np.int64)
        summary.append({
            "descriptor": descriptor, "B": bound, "family": family,
            "message_cover_cases": len(values),
            "infeasible_cases": int(np.count_nonzero(h)),
            "infeasible_rate": float(np.mean(h > 0)),
            "H_B_median": float(np.median(h)),
            "H_B_mean": float(np.mean(h)),
            "H_B_q90": float(np.quantile(h, 0.90)),
            "H_B_max": int(np.max(h)),
            "H_B_over_n_mean": float(np.mean(ratio)),
            "cases_H_B_below_total_deficit": int(np.sum(less)),
        })
    summary_path = OUT / "interval_hall_deficit_summary.csv"
    with summary_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)

    print(f"cases={checked} archived_feasibility_agreement={checked}/{checked} result=PASS")
    print(f"detail={detail_path.relative_to(ROOT)}")
    print(f"summary={summary_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
