"""Read-only audit of 1bis evidence required by Step 1ter V1-V5."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
STEP = ROOT / "results" / "stability_step1" / "step1bis"
F2 = STEP / "stability_F2"
OUT = STEP / "audit_1ter_prerequisites"
BOOT = 10000
SEED = 20261118


def paired_bootstrap(values):
    values = np.asarray(values, dtype=float)
    rng = np.random.default_rng(SEED)
    indices = rng.integers(0, len(values), size=(BOOT, len(values)))
    draws = values[indices].mean(axis=1)
    return {"mean": float(values.mean()),
            "ci95_low": float(np.quantile(draws, .025)),
            "ci95_high": float(np.quantile(draws, .975)),
            "covers": int(len(values))}


def main():
    result = {}
    profile_path = STEP / "profile_stage" / "summaries" / "profile_selection.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    profile_rows = profile["profile_scores"]
    result["V1"] = {
        "status": "resolved_from_existing_evidence",
        "profiles_compared": sorted(int(x["profile"]) for x in profile_rows),
        "methods": ["S0", "S3 lambda=0.5"],
        "eligible_profiles": profile["eligible_profiles"],
        "selected_profiles_for_F2": profile["selected_profiles_for_F2"],
        "interpretation": "All four profiles were compared with stability weighting S3; only L=12 met feasibility/cost eligibility. This supports the profile screen as preregistered; S2 empirical scores were not the screen method.",
    }

    assignment_code = (ROOT / "src" / "fham" / "assignment.py").read_text(encoding="utf-8")
    runner_code = (ROOT / "scripts" / "run_step1bis_stability.py").read_text(encoding="utf-8")
    normalized = "abs(target - cover_hash) / residual_scale" in assignment_code
    validation_code = (ROOT / "scripts" / "stability_step1_validation.py").read_text(encoding="utf-8")
    bound_fixed = "BOUND = 2" in runner_code and "residual_scale=BOUND" in validation_code
    result["V2"] = {
        "status": "code_confirmed",
        "normalized_residual": normalized,
        "B": 2 if bound_fixed else None,
        "cost": "lambda*abs(delta)/B + (1-lambda)*(1-stability)",
        "threshold_heuristic": "For a one-symbol one-step trade, compare lambda/B with 1-lambda, giving lambda=B/(B+1)=2/3 for B=2. This is not a global theorem because assignment exchanges can couple symbols.",
    }

    assignments = pd.read_csv(F2 / "B_raw_assignments.csv.gz")
    msg_keys = ["cover", "family", "source_length", "message_index"]
    pivot_d1 = assignments.pivot(index=msg_keys, columns=["method", "lambda"], values="D1")
    s0 = pivot_d1[("S0", 1.0)]
    result["V2_message_level"] = {}
    for lam in (.75, .9):
        values = pivot_d1[("S2", lam)]
        result["V2_message_level"][str(lam)] = {
            "messages": int(len(values)),
            "D1_equal_to_S0_count": int(np.isclose(values, s0, equal_nan=True).sum()),
            "D1_equal_to_S0_all": bool(np.isclose(values, s0, equal_nan=True).all()),
        }

    rec = pd.read_csv(F2 / "B_raw_recovery.csv.gz")
    rec_keys = msg_keys + ["transform", "path"]
    data = rec[rec["method"].isin(["S0", "S2"]) & rec["lambda"].isin([1.0, .75, .9])]
    acc = data.pivot(index=rec_keys, columns=["method", "lambda"], values="accuracy")
    exact = data.pivot(index=rec_keys, columns=["method", "lambda"], values="exact")
    result["V3"] = {}
    for metric_name, frame in (("accuracy", acc), ("exact", exact)):
        left, right = frame[("S2", .75)], frame[("S2", .9)]
        difference = np.abs(left - right)
        result["V3"][metric_name] = {
            "paired_message_path_rows": int(len(left)),
            "lambda_075_equals_090_count": int(np.isclose(left, right, equal_nan=True).sum()),
            "lambda_075_equals_090_all": bool(np.isclose(left, right, equal_nan=True).all()),
            "mean_absolute_difference": float(difference.mean()),
            "maximum_absolute_difference": float(difference.max()),
        }
    result["V3"]["D1"] = result["V2_message_level"]

    q0_path = STEP / "profile_stage" / "summaries" / "recovery_per_cover.csv.gz"
    q0 = pd.read_csv(q0_path)
    q0 = q0[(q0.profile == 12) & (q0.method.isin(["S0", "S3"]))
            & (((q0.corpus == "BOWS2") & (q0.split == "B"))
               | ((q0.corpus == "LFW") & (q0.split == "validation")))
            & (q0.path == "P3") & (q0["transform"].isin(["jpeg75", "noise2", "rotate1", "crop5", "resize0.8"]))]
    q0_summary = (q0.groupby(["corpus", "method", "transform"], dropna=False)
                  .agg(covers=("cover", "nunique"), accuracy=("accuracy", "mean"),
                       feasibility=("feasibility", "mean")).reset_index())
    result["V4_Q0"] = {"status": "available_in_existing_profile_stage", "rows": q0_summary.to_dict(orient="records")}
    result["V4_bit_flip_histogram"] = {
        "status": "not_stored_in_1bis_raw_outputs",
        "available_columns": sorted(rec.columns.tolist()),
        "note": "The F2 rows store recovered-byte accuracy/exactness, not per-hash XOR bits or comparison margins at each flip. Per protocol, new BOWS2-D measurements belong to Step 2 and require the 1ter GO.",
    }

    # Paired P2 differences using the 200-cover frozen B sample; aggregate messages within cover.
    p2 = rec[(rec.path == "P2") & rec["transform"].isin(["rotate1", "crop5"])]
    per_cover = p2.groupby(["cover", "method", "lambda", "transform"], dropna=False).accuracy.mean().reset_index()
    p2_results = []
    for method, lam in (("S2", .5), ("S2", .75), ("S2", .9)):
        candidate = per_cover[(per_cover.method == method) & (per_cover["lambda"] == lam)]
        ref = per_cover[(per_cover.method == "S0")]
        for transform in ("rotate1", "crop5"):
            c = candidate[candidate["transform"] == transform].set_index("cover").accuracy
            r = ref[ref["transform"] == transform].set_index("cover").accuracy
            common = c.index.intersection(r.index)
            estimate = paired_bootstrap((c.loc[common] - r.loc[common]).to_numpy())
            p2_results.append({"method": method, "lambda": lam, "transform": transform, **estimate})
    result["V5_P2_paired_deltas"] = p2_results

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "audit.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    pd.DataFrame(result["V4_Q0"]["rows"]).to_csv(OUT / "q0_summary.csv", index=False)
    pd.DataFrame(p2_results).to_csv(OUT / "p2_paired_deltas.csv", index=False)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
