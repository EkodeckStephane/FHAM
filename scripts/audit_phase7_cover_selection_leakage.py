"""Exploratory paired audit of message-conditioned cover choice in frozen D-msg."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/step2/detection"
CANDIDATES = DATA / "dmsg_candidates.csv"
FEASIBILITY = DATA / "dmsg_feasibility_all.csv"
SELECTED = DATA / "dmsg_selected_2000_per_family.csv.gz"
COVER_MANIFEST = ROOT / "results/stability_step1/step1quater/manifest/D_b_images_sha256.csv"
OUT = ROOT / "results/phase7_security"
FAMILIES = ("adversarial_repeated", "natural_text", "printable_ascii", "uniform_bytes")
SEED = 20261128
REPLICATES = 10_000
N_COVERS = 100


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def matrices(frame: pd.DataFrame, id_to_index: dict[str, int]):
    pair0_ids = frame[["cover0_id", "cover0_id"]].astype(str).to_numpy()
    pair1_ids = frame[["cover1_id", "cover1_id"]].astype(str).to_numpy()
    chosen_ids = frame[["chosen_segment0", "chosen_segment1"]].astype(str).to_numpy()
    encode = np.vectorize(id_to_index.__getitem__, otypes=[np.int16])
    return encode(pair0_ids), encode(pair1_ids), encode(chosen_ids)


def counts(values: np.ndarray) -> np.ndarray:
    return np.bincount(values.reshape(-1), minlength=N_COVERS)


def tv_distance(pair0: np.ndarray, pair1: np.ndarray, chosen: np.ndarray) -> float:
    observed = counts(chosen)
    reference = 0.5 * (counts(pair0) + counts(pair1))
    total = float(chosen.size)
    return float(0.5 * np.abs(observed / total - reference / total).sum())


def randomization_pvalue(pair0, pair1, observed_tv, rng) -> float:
    extreme = 0
    for _ in range(REPLICATES):
        take0 = rng.integers(0, 2, size=pair0.shape, dtype=np.int8).astype(bool)
        extreme += tv_distance(pair0, pair1, np.where(take0, pair0, pair1)) >= observed_tv - 1e-15
    return (extreme + 1) / (REPLICATES + 1)


def bootstrap_cover0_interval(pair0, chosen, rng) -> tuple[float, float]:
    """Cluster bootstrap for the scalar probability of selecting pair endpoint 0."""
    selected_first = chosen == pair0
    estimates = np.empty(REPLICATES, dtype=np.float64)
    n = len(selected_first)
    for index in range(REPLICATES):
        sample = rng.integers(0, n, size=n)
        estimates[index] = float(selected_first[sample].mean())
    low, high = np.quantile(estimates, [0.025, 0.975])
    return float(low), float(high)


def holm_adjust(values: list[float]) -> list[float]:
    order = np.argsort(values)
    adjusted = np.empty(len(values), dtype=np.float64)
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(values) - rank) * values[index]))
        adjusted[index] = running
    return adjusted.tolist()


def validate_and_collapse():
    candidates = pd.read_csv(CANDIDATES, keep_default_na=False)
    feasibility = pd.read_csv(FEASIBILITY, keep_default_na=False)
    selected = pd.read_csv(SELECTED, compression="gzip", keep_default_na=False)
    covers = pd.read_csv(COVER_MANIFEST, keep_default_na=False)
    if len(candidates) != 10_000 or len(feasibility) != 10_000:
        raise RuntimeError("frozen D-msg candidate/feasibility row counts changed")
    if len(selected) != 8_000 or len(covers) != N_COVERS:
        raise RuntimeError("frozen selected cohort or D-b catalogue size changed")
    d = selected.merge(
        candidates[["candidate_id", "sha256", "family", "cover0_id", "cover1_id"]],
        on="candidate_id", suffixes=("_selected", "_candidate"),
        how="left", validate="one_to_one",
    )
    d = d.merge(
        feasibility[["candidate_id", "feasible"]].rename(
            columns={"feasible": "feasible_recalculated"}
        ), on="candidate_id",
        how="left", validate="one_to_one",
    )
    if (d["feasible_recalculated"].isna().any()
            or not d["feasible_recalculated"].astype(int).eq(1).all()
            or not d["feasible"].astype(int).eq(1).all()):
        raise RuntimeError("a retained D-msg candidate is marked infeasible")
    if d["sha256_candidate"].isna().any() or not d["sha256_selected"].eq(d["sha256_candidate"]).all():
        raise RuntimeError("selected message hash differs from frozen manifest")
    for column in ("family", "cover0_id", "cover1_id"):
        if not d[f"{column}_selected"].eq(d[f"{column}_candidate"]).all():
            raise RuntimeError(f"selected {column} differs from frozen manifest")
    rows = []
    for row in d.itertuples(index=False):
        c0, c1 = str(row.cover0_id_selected), str(row.cover1_id_selected)
        chosen = (str(row.selected_cover_segment0), str(row.selected_cover_segment1))
        if c0 == c1 or any(item not in (c0, c1) for item in chosen):
            raise RuntimeError("chosen cover is outside its distinct preassigned pair")
        rows.append({
            "candidate_id": str(row.candidate_id), "family": str(row.family_selected),
            "message_sha256": str(row.sha256_selected), "cover0_id": c0, "cover1_id": c1,
            "chosen_segment0": chosen[0], "chosen_segment1": chosen[1],
        })
    candidate_rows = pd.DataFrame(rows)
    keys = ["family", "message_sha256"]
    fields = ["cover0_id", "cover1_id", "chosen_segment0", "chosen_segment1"]
    unique = candidate_rows.drop_duplicates(keys).copy()
    for _, group in candidate_rows.groupby(keys, sort=False):
        if len(group[fields].drop_duplicates()) != 1:
            raise RuntimeError("duplicate contents have inconsistent pair/selection")
    multiplicity = candidate_rows.groupby(keys, as_index=False).size().rename(
        columns={"size": "candidate_multiplicity"})
    unique = unique.merge(multiplicity, on=keys, validate="one_to_one")
    id_to_index = {str(row.source_id): i for i, row in enumerate(covers.itertuples(index=False))}
    for frame in (candidate_rows, unique):
        for name in fields:
            if set(frame[name].astype(str)) - set(id_to_index):
                raise RuntimeError("selected cover ID is absent from frozen catalogue")
    metadata = {
        "candidate_rows": len(candidate_rows), "unique_content_rows": len(unique),
        "family_counts": {
            str(f): {"candidate_rows": int(len(g)), "unique_contents": int(g.message_sha256.nunique())}
            for f, g in candidate_rows.groupby("family", sort=True)
        },
        "candidate_manifest_sha256": sha256(CANDIDATES),
        "feasibility_sha256": sha256(FEASIBILITY),
        "selected_assignments_sha256": sha256(SELECTED),
        "cover_manifest_sha256": sha256(COVER_MANIFEST), "catalogue_size": len(covers),
    }
    return candidate_rows, unique, id_to_index, metadata


def analyze_primary(frame, id_to_index, rng) -> dict:
    pair0, pair1, chosen = matrices(frame, id_to_index)
    tv = tv_distance(pair0, pair1, chosen)
    cover0_low, cover0_high = bootstrap_cover0_interval(pair0, chosen, rng)
    p = randomization_pvalue(pair0, pair1, tv, rng)
    return {
        "candidate_rows": int(frame.candidate_multiplicity.sum()),
        "unique_contents": int(frame.message_sha256.nunique()),
        "segment_choices": int(chosen.size),
        "cover0_choice_rate": float(np.mean(chosen == pair0)),
        "tv_from_pairwise_uniform_reference": tv,
        "cover0_rate_bootstrap_95_low": cover0_low,
        "cover0_rate_bootstrap_95_high": cover0_high,
        "pairwise_randomization_p": p,
    }


def candidate_weighted_tv(frame, id_to_index) -> tuple[float, float]:
    pair0, pair1, chosen = matrices(frame, id_to_index)
    return tv_distance(pair0, pair1, chosen), float(np.mean(chosen == pair0))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    candidate_rows, unique_rows, id_to_index, inputs = validate_and_collapse()
    rng = np.random.default_rng(SEED)
    records, p_values = [], []
    for family in (*FAMILIES, "ALL"):
        primary = unique_rows if family == "ALL" else unique_rows[unique_rows.family.eq(family)]
        candidate = candidate_rows if family == "ALL" else candidate_rows[candidate_rows.family.eq(family)]
        result = analyze_primary(primary, id_to_index, rng)
        candidate_tv, candidate_cover0 = candidate_weighted_tv(candidate, id_to_index)
        records.append({
            "family": family, **result, "candidate_weighted_tv": candidate_tv,
            "candidate_weighted_cover0_choice_rate": candidate_cover0,
            "bootstrap_unit": "unique message SHA-256; fixed D-b catalogue",
            "randomization": "independent fair swap within each frozen pair and segment",
        })
        p_values.append(result["pairwise_randomization_p"])
    adjusted = holm_adjust(p_values)
    for row, p_adj in zip(records, adjusted):
        row["holm_adjusted_p"] = p_adj
        row["reject_at_0_05_after_holm"] = bool(p_adj < 0.05)
    out_csv = OUT / "cover_selection_leakage_by_family.csv"
    out_json = OUT / "cover_selection_leakage_summary.json"
    pd.DataFrame(records).to_csv(out_csv, index=False)
    summary = {
        "analysis": "post hoc exploratory paired cover-selection leakage audit",
        "protocol": "protocols/phase7_cover_selection_leakage_2026-11-28.md",
        "amendment": "protocols/phase7_cover_selection_leakage_amendment_2026-11-28.md",
        "seed": SEED, "randomization_replicates": REPLICATES, "bootstrap_replicates": REPLICATES,
        "primary_estimand": "TV between selected covers and equal-weight endpoints of the same frozen pairs, equally weighted by unique content",
        "interpretation_limit": "not an image steganalysis classifier; fixed D-b catalogue and D-msg cohort only",
        "input_manifest": inputs, "results": records,
    }
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = {
        **inputs,
        "protocol_sha256": sha256(ROOT / "protocols/phase7_cover_selection_leakage_2026-11-28.md"),
        "amendment_sha256": sha256(ROOT / "protocols/phase7_cover_selection_leakage_amendment_2026-11-28.md"),
        "script_sha256": sha256(Path(__file__)),
        "output_csv_sha256": sha256(out_csv), "output_json_sha256": sha256(out_json),
    }
    (OUT / "cover_selection_input_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(pd.DataFrame(records).to_string(index=False))
    print(f"outputs={OUT}")


if __name__ == "__main__":
    main()
