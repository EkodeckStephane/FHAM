"""Read-only recalculation of selected manuscript claims from archived trials.

This is a reanalysis of saved results, not a new confirmatory experiment.
It deliberately excludes C-geo from estimates and does not open or rerun C/F.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/phase6_existing_evidence"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def record(rows, claim, path, metric, numerator, denominator, value, note=""):
    source = ROOT / path
    rows.append({
        "claim": claim,
        "source": path,
        "source_sha256": sha256(source),
        "metric": metric,
        "numerator": numerator,
        "denominator": denominator,
        "value": value,
        "note": note,
    })


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []

    for name, path in (
        ("controlled", "results/mapping_comparison_controlled_raw.csv"),
        ("stress", "results/mapping_comparison_stress_raw.csv"),
    ):
        data = pd.read_csv(ROOT / path)
        data = data.loc[data["length"].eq(200)]
        for metric in ("fham_success", "abdulsattar_success", "wysawis_success"):
            valid = data[metric].dropna()
            record(
                rows, f"B2_length200_{name}", path, metric,
                int(valid.sum()), int(valid.size), float(valid.mean()),
                "pooled trial estimate; covers/messages are not treated as independent image clusters",
            )

    path = "results/message_family_coverage_raw.csv"
    data = pd.read_csv(ROOT / path)
    data = data.loc[data["length"].eq(200)]
    for family, group in data.groupby("family", sort=True):
        record(
            rows, f"family_length200_{family}", path, "assignment_feasibility",
            int(group["success"].sum()), len(group), float(group["success"].mean()),
            f"covers={group['image'].nunique()}; repeated trials/messages may share covers",
        )

    path = "results/causal_codebook_ablation_raw.csv"
    data = pd.read_csv(ROOT / path)
    for (codebook, strategy), group in data.groupby(["codebook", "strategy"], sort=True):
        record(
            rows, f"causal_{codebook}_{strategy}", path, "assignment_feasibility",
            int(group["success"].sum()), len(group), float(group["success"].mean()),
            f"covers={group['image'].nunique()}; same archived trial rows crossed by strategy",
        )

    raw_path = "results/raw/stratified_robustness/stratified_robustness_raw.csv"
    raw = pd.read_csv(ROOT / raw_path)
    processed_path = "results/processed/stratified_robustness/stratified_robustness.csv"
    processed = pd.read_csv(ROOT / processed_path)
    recalculated = raw.groupby(["dataset", "transform"], as_index=False).agg(
        images=("image", "nunique"),
        trials=("exact_recovery", "size"),
        exact_recovery=("exact_recovery", "mean"),
        character_accuracy=("character_accuracy", "mean"),
    )
    merged = recalculated.merge(
        processed,
        on=["dataset", "transform"],
        suffixes=("_raw", "_processed"),
        validate="one_to_one",
    )
    for _, row in merged.iterrows():
        matches = (
            row.images_raw == row.images_processed
            and row.trials_raw == row.trials_processed
            and abs(row.exact_recovery_raw - row.exact_recovery_processed) < 1e-12
            and abs(row.character_accuracy_raw - row.character_accuracy_processed) < 1e-10
        )
        record(
            rows, f"stratified_{row['dataset']}_{row['transform']}", raw_path,
            "raw_to_processed_match", int(matches), 1, float(matches),
            f"processed source: {processed_path}; images={int(row['images_raw'])}; trials={int(row['trials_raw'])}",
        )

    path = "results/ecc_repetition_raw.csv"
    data = pd.read_csv(ROOT / path)
    for (domain, repeat), group in data.groupby(["domain", "repeat"], sort=True):
        record(
            rows, f"ecc_{domain}_repeat{repeat}", path, "conditional_exact_recovery",
            int(group["exact_recovery"].sum()), len(group),
            float(group["exact_recovery"].mean()),
            f"conditional on emitted rows; images={group['image'].nunique()}; does not include assignment-infeasible trials",
        )

    # The archived experiment runner omits every transformation row when the
    # pre-channel assignment is infeasible. Restore the planned denominator.
    ecc_rows = []
    ecc_boot_rng = np.random.default_rng(20261128)
    ecc_boot_replicates = 10_000
    expected_messages = {
        (image, trial, repeat)
        for image in sorted(data["image"].unique())
        for trial in range(int(data["trial"].max()) + 1)
        for repeat in sorted(data["repeat"].unique())
    }
    for (domain, repeat), group in data.groupby(["domain", "repeat"], sort=True):
        transforms = sorted(group["transform"].unique())
        domain_messages = {
            key for key in expected_messages if key[2] == repeat
        }
        observed_msg_keys = set(zip(group["image"], group["trial"], group["repeat"]))
        missing_messages = domain_messages - observed_msg_keys
        by_message = group.groupby(["image", "trial"])["transform"].nunique()
        if not by_message.eq(len(transforms)).all():
            raise ValueError(f"partial transformation rows found for ECC {domain=} {repeat=}")
        expected_rows = len(domain_messages) * len(transforms)
        per_cover = []
        for image in sorted(data.image.unique()):
            cover_rows = group.loc[group.image.eq(image)]
            planned_cover_rows = (int(data.trial.max()) + 1) * len(transforms)
            observed_per_cover_trials = cover_rows.groupby("trial")["transform"].nunique()
            if not observed_per_cover_trials.eq(len(transforms)).all():
                raise ValueError(f"partial transformation rows for {image=} {domain=} {repeat=}")
            per_cover.append({
                "image": image,
                "assignment_feasibility": float(cover_rows["trial"].nunique() / (int(data.trial.max()) + 1)),
                "exact_rate": float(cover_rows.exact_recovery.sum() / planned_cover_rows),
                "character_accuracy": float(cover_rows.character_accuracy.sum() / planned_cover_rows),
            })
        per_cover = pd.DataFrame(per_cover)
        draws = ecc_boot_rng.integers(
            0, len(per_cover), size=(ecc_boot_replicates, len(per_cover))
        )
        exact_draws = per_cover.exact_rate.to_numpy()[draws].mean(axis=1)
        char_draws = per_cover.character_accuracy.to_numpy()[draws].mean(axis=1)
        feasibility_draws = per_cover.assignment_feasibility.to_numpy()[draws].mean(axis=1)
        ecc_rows.append({
            "domain": domain,
            "repeat": int(repeat),
            "planned_messages": len(domain_messages),
            "assignable_messages": len(observed_msg_keys),
            "assignment_failures": len(missing_messages),
            "transforms_per_message": len(transforms),
            "planned_trials": expected_rows,
            "exact_recoveries": int(group["exact_recovery"].sum()),
            "unconditional_exact_recovery": float(group["exact_recovery"].sum() / expected_rows),
            "conditional_exact_recovery": float(group["exact_recovery"].mean()),
            "unconditional_character_accuracy": float(group["character_accuracy"].sum() / expected_rows),
            "conditional_character_accuracy": float(group["character_accuracy"].mean()),
            "cover_cluster_bootstrap_exact_95_low": float(np.quantile(exact_draws, 0.025)),
            "cover_cluster_bootstrap_exact_95_high": float(np.quantile(exact_draws, 0.975)),
            "cover_cluster_bootstrap_character_95_low": float(np.quantile(char_draws, 0.025)),
            "cover_cluster_bootstrap_character_95_high": float(np.quantile(char_draws, 0.975)),
            "cover_cluster_bootstrap_feasibility_95_low": float(np.quantile(feasibility_draws, 0.025)),
            "cover_cluster_bootstrap_feasibility_95_high": float(np.quantile(feasibility_draws, 0.975)),
            "cover_cluster_bootstrap_replicates": ecc_boot_replicates,
            "cover_cluster_bootstrap_seed": 20261128,
            "note": "assignment-infeasible messages counted as zero recovery; identity/value/geometric domains retain separate denominators",
        })
    pd.DataFrame(ecc_rows).to_csv(OUT / "ecc_repetition_unconditional_by_domain.csv", index=False)

    for label, path in (
        ("g2_d_b", "results/step2/geometry/g2_d_b_summary.csv"),
        ("p4_e_geo", "results/step2/geometry/p4_E_geo_summary.csv"),
    ):
        data = pd.read_csv(ROOT / path)
        if "exact_rate" in data.columns:
            denominator_column = "attempts" if "attempts" in data.columns else "n_message_attempts"
            for keys, group in data.groupby(
                [column for column in ("family", "transform", "chain") if column in data.columns],
                dropna=False,
            ):
                record(
                    rows, f"{label}_{keys}", path, "exact_rate",
                    None, int(group[denominator_column].sum()),
                    float((group["exact_rate"] * group[denominator_column]).sum() / group[denominator_column].sum()),
                    "weighted archived summary; not a C-geo/F-geo estimate",
                )

    result = pd.DataFrame(rows)
    result.to_csv(OUT / "recalculated_claim_metrics.csv", index=False)
    manifest = pd.DataFrame([
        {"path": str(path.relative_to(ROOT)), "sha256": sha256(path), "bytes": path.stat().st_size}
        for path in (ROOT / "results").rglob("*.csv")
        if "phase6_existing_evidence" not in path.parts
    ])
    manifest.to_csv(OUT / "csv_source_manifest.csv", index=False)
    print(f"recalculated rows={len(result)}; stratified raw/processed cells={len(merged)}")
    print(f"outputs={OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
