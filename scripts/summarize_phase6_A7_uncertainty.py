"""Cluster-aware uncertainty summary for the exploratory A7 candidate results."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INFILE = ROOT / "results/phase6_existing_evidence/A7_exact_substitution_raw.csv"
OUTFILE = ROOT / "results/phase6_existing_evidence/A7_exact_substitution_cluster_summary.csv"
SEED = 20261128
BOOTSTRAPS = 10_000


def main() -> None:
    data = pd.read_csv(INFILE)
    rng = np.random.default_rng(SEED)
    rows = []
    for family, group in data.groupby("family", sort=True):
        # Duplicate candidate IDs with one message hash are one content cluster.
        unique = group.drop_duplicates("sha256").copy()
        consistency = group.groupby("sha256").agg(
            content_rows=("candidate_id", "size"),
            a6_values=("A6_B4_feasible", "nunique"),
            a7_values=("A7_B0_feasible", "nunique"),
        )
        if (consistency[["a6_values", "a7_values"]] > 1).any().any():
            raise ValueError(f"duplicate message content has inconsistent outcomes: {family}")
        samples = rng.integers(0, len(unique), size=(BOOTSTRAPS, len(unique)))
        a6_draws = unique.A6_B4_feasible.to_numpy()[samples].mean(axis=1)
        a7_draws = unique.A7_B0_feasible.to_numpy()[samples].mean(axis=1)
        paired_drop_draws = (
            unique.A6_B4_feasible.to_numpy()[samples]
            - unique.A7_B0_feasible.to_numpy()[samples]
        ).mean(axis=1)
        rows.append({
            "family": family,
            "candidate_rows": len(group),
            "unique_content_clusters": len(unique),
            "A6_candidate_weighted_rate": float(group.A6_B4_feasible.mean()),
            "A7_candidate_weighted_rate": float(group.A7_B0_feasible.mean()),
            "candidate_weighted_paired_drop": float((group.A6_B4_feasible - group.A7_B0_feasible).mean()),
            "A6_unique_content_rate": float(unique.A6_B4_feasible.mean()),
            "A6_unique_cluster_bootstrap_95_low": float(np.quantile(a6_draws, 0.025)),
            "A6_unique_cluster_bootstrap_95_high": float(np.quantile(a6_draws, 0.975)),
            "A7_unique_content_rate": float(unique.A7_B0_feasible.mean()),
            "A7_unique_cluster_bootstrap_95_low": float(np.quantile(a7_draws, 0.025)),
            "A7_unique_cluster_bootstrap_95_high": float(np.quantile(a7_draws, 0.975)),
            "unique_content_paired_drop": float((unique.A6_B4_feasible - unique.A7_B0_feasible).mean()),
            "paired_drop_cluster_bootstrap_95_low": float(np.quantile(paired_drop_draws, 0.025)),
            "paired_drop_cluster_bootstrap_95_high": float(np.quantile(paired_drop_draws, 0.975)),
            "bootstrap_unit": "unique source-message SHA-256 within family",
            "bootstrap_replicates": BOOTSTRAPS,
            "seed": SEED,
            "interpretation": "exploratory; fixed D-b covers; CI targets equally weighted distinct contents, while candidate-weighted rate preserves generated multiplicities",
        })
    pd.DataFrame(rows).to_csv(OUTFILE, index=False)
    h = hashlib.sha256(INFILE.read_bytes()).hexdigest()
    print(f"A7 raw SHA-256={h}; cluster summaries={len(rows)}; output={OUTFILE.relative_to(ROOT)}")
    print(pd.DataFrame(rows)[[
        "family", "candidate_rows", "unique_content_clusters",
        "A6_candidate_weighted_rate", "A7_candidate_weighted_rate",
        "A6_unique_content_rate", "A7_unique_content_rate",
        "A7_unique_cluster_bootstrap_95_low", "A7_unique_cluster_bootstrap_95_high",
        "unique_content_paired_drop", "paired_drop_cluster_bootstrap_95_low",
        "paired_drop_cluster_bootstrap_95_high",
    ]].to_string(index=False))


if __name__ == "__main__":
    main()
