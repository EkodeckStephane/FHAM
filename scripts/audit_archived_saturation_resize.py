"""Replay archived controlled robustness trials to audit clipping and resizing.

This diagnostic reconstructs assignments and attacks from the archived
protocol seeds, compares reproduced metrics to the archived CSVs, and records
pre-saturation symbol values. It does not overwrite experiment results.
"""
from __future__ import annotations

import zlib
from pathlib import Path
import sys
import argparse

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fham.ecc import repetition_decode, repetition_encode
from fham.experiments import (
    _location_stabilities,
    _attack,
    _extended_attack,
    _message,
)
from fham.stability import _block_payloads
from fham.methods import (
    BoundedAssignmentMethod,
    OptimalAssignmentMethod,
    StabilityAwareAssignmentMethod,
)

CONTROLLED = ROOT / "dataset" / "controlled"
OUT = ROOT / "results" / "phase4_saturation_resize_audit"


def load_images() -> dict[str, np.ndarray]:
    manifest = pd.read_csv(CONTROLLED / "manifest.csv")
    images = {}
    for row in manifest.itertuples(index=False):
        with Image.open(CONTROLLED / row.file) as image:
            images[row.name] = np.asarray(image.convert("L"))
    return images


def extract_raw_values(method, assignment, attacked):
    coordinates = {(location.x, location.y) for location in assignment.locations}
    payloads = _block_payloads(
        attacked, coordinates, assignment.block_size, method.descriptor
    )
    return [
        int(payloads[(loc.x, loc.y)][0][loc.arrangement]) + int(displacement)
        for loc, displacement in zip(
            assignment.locations, assignment.displacements
        )
    ]


def summarize_values(raw_values, target_values, repeat):
    low = sum(value < 0 for value in raw_values)
    high = sum(value > 255 for value in raw_values)
    clipped = [min(255, max(0, value)) for value in raw_values]
    if repeat == 1:
        raw_decoded = raw_values
        clipped_decoded = clipped
    else:
        # The production repetition factors in this archive are odd, so no
        # tie rule is needed. Match the decoder's smallest-value tie policy
        # anyway, to keep this helper valid if the archive changes.
        def vote(values):
            decoded = []
            for i in range(len(target_values)):
                group = values[i * repeat : (i + 1) * repeat]
                counts = {value: group.count(value) for value in set(group)}
                decoded.append(min(counts, key=lambda value: (-counts[value], value)))
            return decoded

        raw_decoded = vote(raw_values)
        clipped_decoded = vote(clipped)
    correct_without_clip = sum(
        value == target for value, target in zip(raw_decoded, target_values)
    )
    correct_with_clip = sum(
        value == target for value, target in zip(clipped_decoded, target_values)
    )
    return {
        "decoded_symbols": len(raw_values),
        "clipped_low": low,
        "clipped_high": high,
        "clipped_total": low + high,
        "source_correct_without_clip": correct_without_clip,
        "source_correct_with_clip": correct_with_clip,
        "clip_changed_correctness": correct_without_clip != correct_with_clip,
        "clip_correctness_delta": correct_with_clip - correct_without_clip,
    }


def audit_table(name, archive, images, is_extended, use_ecc=False):
    rows = []
    keyed = {}
    for _, row in archive.iterrows():
        repeat = int(row["repeat"]) if "repeat" in archive.columns else 1
        keyed[(row["image"], int(row["trial"]), row["transform"], repeat)] = row
    repeats = sorted({key[3] for key in keyed})
    for image_name, image in images.items():
        method = (
            BoundedAssignmentMethod(2)
            if is_extended
            else OptimalAssignmentMethod()
        )
        method.build_lookup_table(image)
        trials = sorted({key[1] for key in keyed if key[0] == image_name})
        for trial in trials:
            source_message = _message(40 if use_ecc else 100, image_name, trial)
            for repeat in (repeats if use_ecc else [1]):
                message = (
                    repetition_encode(source_message, repeat)
                    if use_ecc
                    else source_message
                )
                assignment = method.embed(message, image)
                if assignment is None:
                    continue
                for key in [k for k in keyed if k[0] == image_name and k[1] == trial and k[3] == repeat]:
                    _, _, transform, _ = key
                    archived = keyed[key]
                    if transform == "identity":
                        attacked = image
                    elif is_extended:
                        seed_label = (
                            f"{image_name}:{transform}:ecc{repeat}"
                            if use_ecc
                            else f"{image_name}:{transform}"
                        )
                        seed = 42 + trial + zlib.crc32(seed_label.encode())
                        attacked = _extended_attack(image, transform, seed)
                    else:
                        attacked = _attack(
                            image,
                            transform,
                            42 + trial + zlib.crc32(image_name.encode()),
                        )
                    raw_values = extract_raw_values(method, assignment, attacked)
                    target_values = [ord(character) for character in source_message]
                    value_summary = summarize_values(raw_values, target_values, repeat)
                    clipped_text = method.extract(assignment, attacked)
                    if use_ecc:
                        decoded = repetition_decode(clipped_text, len(source_message), repeat)
                    else:
                        decoded = clipped_text
                    archived_accuracy = float(archived["character_accuracy"])
                    replay_accuracy = sum(a == b for a, b in zip(decoded, source_message)) / len(source_message)
                    rows.append(
                        {
                            "archive": name,
                            "image": image_name,
                            "trial": trial,
                            "transform": transform,
                            "repeat": repeat,
                            "input_shape": str(tuple(image.shape)),
                            "attack_shape": str(tuple(attacked.shape)),
                            "extractor_resize_used": tuple(attacked.shape) != assignment.image_shape,
                            "archived_exact": int(archived["exact_recovery"]),
                            "replayed_exact": int(decoded == source_message),
                            "archived_accuracy": archived_accuracy,
                            "replayed_accuracy": replay_accuracy,
                            "archive_accuracy_match": abs(archived_accuracy - replay_accuracy) < 1e-12,
                            **value_summary,
                        }
                    )
    return pd.DataFrame(rows)


def audit_lambda_sweep(images):
    archive = pd.read_csv(ROOT / "results" / "stability_lambda_sweep_raw.csv")
    rows = []
    for image_name, image in images.items():
        lookup = OptimalAssignmentMethod()
        lookup.build_lookup_table(image)
        stabilities = _location_stabilities(
            lookup, image, ("jpeg90", "resize90", "noise1"), image_name
        )
        for lam in sorted(archive["lambda"].unique()):
            method = StabilityAwareAssignmentMethod(8, float(lam))
            method.lookup_table = lookup.lookup_table
            method.image_shape = lookup.image_shape
            method.stabilities = stabilities
            for trial in sorted(archive.loc[archive.image == image_name, "trial"].unique()):
                message = _message(100, image_name, int(trial))
                assignment = method.embed(message, image)
                if assignment is None:
                    continue
                transform_rows = []
                clip_summary = []
                for attack_index, transform in enumerate(("jpeg75", "rotate1", "noise2")):
                    seed = 42 + 1000 + attack_index + int(trial) + zlib.crc32(image_name.encode())
                    attacked = _attack(image, transform, seed)
                    raw_values = extract_raw_values(method, assignment, attacked)
                    clip_summary.append(summarize_values(
                        raw_values, [ord(char) for char in message], 1
                    ))
                    decoded = method.extract(assignment, attacked)
                    transform_rows.append({
                        "accuracy": sum(a == b for a, b in zip(decoded, message)) / len(message),
                        "exact": int(decoded == message),
                        "shape_mismatch": tuple(attacked.shape) != assignment.image_shape,
                    })
                archived = archive[
                    (archive.image == image_name)
                    & (archive["lambda"] == lam)
                    & (archive.trial == trial)
                ].iloc[0]
                rows.append({
                    "image": image_name,
                    "lambda": lam,
                    "trial": int(trial),
                    "archive_accuracy": float(archived.holdout_character_accuracy),
                    "replay_accuracy": float(np.mean([r["accuracy"] for r in transform_rows])),
                    "archive_exact": float(archived.holdout_exact_recovery),
                    "replay_exact": float(np.mean([r["exact"] for r in transform_rows])),
                    "metric_match": (
                        abs(float(archived.holdout_character_accuracy)
                            - float(np.mean([r["accuracy"] for r in transform_rows]))) < 1e-12
                        and abs(float(archived.holdout_exact_recovery)
                                - float(np.mean([r["exact"] for r in transform_rows]))) < 1e-12
                    ),
                    "shape_mismatches": sum(r["shape_mismatch"] for r in transform_rows),
                    "clipped_symbols": sum(r["clipped_total"] for r in clip_summary),
                    "clip_changed_source_accuracy": sum(
                        r["clip_changed_correctness"] for r in clip_summary
                    ),
                    "clip_correctness_delta": sum(
                        r["clip_correctness_delta"] for r in clip_summary
                    ),
                })
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "lambda_sweep_replay.csv", index=False)
    print(
        "lambda_sweep",
        f"rows={len(result)} exact_archive_matches={int(result.metric_match.sum())}",
        f"shape_mismatches={int(result.shape_mismatches.sum())}",
        f"clipped_symbols={int(result.clipped_symbols.sum())}",
        f"correctness_delta={int(result.clip_correctness_delta.sum())}",
    )
    return result


def audit_lambda_transfer():
    from fham.experiments import _location_stabilities

    manifest = pd.read_csv(ROOT / "dataset" / "stress" / "manifest.csv")
    controlled = set(pd.read_csv(ROOT / "dataset" / "controlled" / "manifest.csv")["name"])
    holdout = manifest[
        ~manifest["name"].isin(controlled)
        & ~manifest["content_type"].str.lower().str.contains("face")
    ]
    message_paths = sorted(
        (ROOT / "dataset" / "messages" / "natural_text").glob("natural_text_200_*.bin")
    )[:3]
    archive = pd.read_csv(
        ROOT / "results" / "revision_ablation" / "lambda_transfer_scene_holdout_raw.csv"
    )
    rows = []
    lambdas = sorted(archive["lambda"].unique())
    for image_index, item in enumerate(holdout.itertuples(index=False), start=1):
        with Image.open(ROOT / "dataset" / "stress" / item.file) as source:
            image = np.asarray(source.convert("L"))
        lookup = OptimalAssignmentMethod(block_size=12, descriptor="spectral")
        lookup.build_lookup_table(image)
        stability = _location_stabilities(
            lookup, image, ("jpeg90", "resize90", "noise1"), item.name
        )
        for trial, message_path in enumerate(message_paths):
            source_bytes = message_path.read_bytes()
            coded = zlib.compress(source_bytes, level=9)
            coded_text = coded.decode("latin-1")
            for lam in lambdas:
                method = StabilityAwareAssignmentMethod(
                    2, float(lam), block_size=12, descriptor="spectral"
                )
                method.lookup_table = lookup.lookup_table
                method.image_shape = lookup.image_shape
                method.stabilities = stability
                assignment = method.embed(coded_text, image)
                if assignment is None:
                    continue
                archived_group = archive[
                    (archive.image == item.name)
                    & (archive.trial == trial)
                    & (archive["lambda"] == lam)
                ]
                for attack_index, transform in enumerate(("jpeg75", "rotate1", "noise2")):
                    archived = archived_group[
                        archived_group["transform"] == transform
                    ].iloc[0]
                    seed = 20261114 + attack_index + trial + image_index * 37
                    attacked = _attack(image, transform, seed)
                    raw_values = extract_raw_values(method, assignment, attacked)
                    clipped_stats = summarize_values(
                        raw_values, list(coded), repeat=1
                    )
                    recovered = method.extract(assignment, attacked).encode("latin-1")
                    try:
                        source_exact = int(zlib.decompress(recovered) == source_bytes)
                    except zlib.error:
                        source_exact = 0
                    byte_accuracy = sum(a == b for a, b in zip(recovered, coded)) / len(coded)
                    rows.append({
                        "image": item.name,
                        "trial": trial,
                        "lambda": lam,
                        "transform": transform,
                        "archived_byte_accuracy": float(archived.byte_accuracy),
                        "replayed_byte_accuracy": byte_accuracy,
                        "archived_exact_coded_recovery": int(archived.exact_coded_recovery),
                        "replayed_exact_coded_recovery": int(recovered == coded),
                        "archived_source_recovery": int(archived.source_recovery),
                        "replayed_source_recovery": source_exact,
                        "metric_match": (
                            abs(float(archived.byte_accuracy) - byte_accuracy) < 1e-12
                            and int(archived.exact_coded_recovery) == int(recovered == coded)
                            and int(archived.source_recovery) == source_exact
                        ),
                        "shape_mismatch": tuple(attacked.shape) != assignment.image_shape,
                        **clipped_stats,
                    })
        print(f"lambda transfer replay: {image_index}/{len(holdout)} {item.name}", flush=True)
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "lambda_transfer_replay.csv", index=False)
    print(
        "lambda_transfer",
        f"rows={len(result)} exact_archive_matches={int(result.metric_match.sum())}",
        f"shape_mismatches={int(result.shape_mismatch.sum())}",
        f"clipped_symbols={int(result.clipped_total.sum())}",
        f"changed_trials={int(result.clip_changed_correctness.sum())}",
        f"correctness_delta={int(result.clip_correctness_delta.sum())}",
    )


def audit_stratified_archives():
    raw_path = ROOT / "results" / "raw" / "stratified_robustness" / "stratified_robustness_raw.csv"
    if not raw_path.exists():
        raw_path = ROOT / "results" / "revision_ablation" / "stratified_robustness_raw.csv"
    archive = pd.read_csv(raw_path)
    manifest_dir = ROOT / "dataset" / "manifests"
    rows = []
    missing = []
    datasets = ("bossbase", "bows2", "coco2017_val")
    for dataset in datasets:
        subset = archive[archive.dataset == dataset]
        manifest_path = manifest_dir / f"{dataset}.csv"
        if subset.empty or not manifest_path.exists():
            continue
        manifest = pd.read_csv(manifest_path)
        selected = sorted(manifest.to_dict("records"), key=lambda row: row["relative_path"])
        if len(selected) > 2000:
            indices = sorted(set(np.linspace(0, len(selected) - 1, 2000).round().astype(int)))
            selected = [selected[index] for index in indices]
        by_path = {str(row["relative_path"]): row for row in selected}
        for image_index, relative_path in enumerate(sorted(subset.image.unique()), start=1):
            manifest_row = by_path.get(str(relative_path))
            if manifest_row is None:
                missing.append((dataset, relative_path, "not in frozen sample"))
                continue
            path = Path(str(manifest_row["source_root"])) / str(relative_path)
            if not path.is_file():
                missing.append((dataset, relative_path, "image file unavailable"))
                continue
            with Image.open(path) as source:
                image = np.asarray(
                    source.convert("L").resize((512, 512), Image.Resampling.LANCZOS)
                )
            method = BoundedAssignmentMethod(2)
            method.build_lookup_table(image)
            message = _message(100, str(relative_path), 0)
            assignment = method.embed(message, image)
            if assignment is None:
                missing.append((dataset, relative_path, "assignment not reproduced"))
                continue
            archived_group = subset[subset.image == relative_path]
            for _, archived in archived_group.iterrows():
                transform = archived["transform"]
                if transform == "identity":
                    attacked = image
                else:
                    seed = 42 + zlib.crc32(
                        f"{relative_path}:{transform}".encode()
                    )
                    attacked = _extended_attack(image, transform, seed)
                raw_values = extract_raw_values(method, assignment, attacked)
                clipping = summarize_values(
                    raw_values, [ord(char) for char in message], repeat=1
                )
                decoded = method.extract(assignment, attacked)
                replay_accuracy = sum(a == b for a, b in zip(decoded, message)) / len(message)
                rows.append({
                    "dataset": dataset,
                    "image": relative_path,
                    "transform": transform,
                    "archived_accuracy": float(archived["character_accuracy"]),
                    "replayed_accuracy": replay_accuracy,
                    "archived_exact": int(archived["exact_recovery"]),
                    "replayed_exact": int(decoded == message),
                    "metric_match": (
                        abs(float(archived["character_accuracy"]) - replay_accuracy) < 1e-12
                        and int(archived["exact_recovery"]) == int(decoded == message)
                    ),
                    "shape_mismatch": tuple(attacked.shape) != assignment.image_shape,
                    **clipping,
                })
            if image_index % 100 == 0:
                print(f"{dataset}: replayed {image_index}/{subset.image.nunique()} images", flush=True)
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "stratified_replay.csv", index=False)
    pd.DataFrame(missing, columns=("dataset", "image", "reason")).to_csv(
        OUT / "stratified_missing.csv", index=False
    )
    print(
        "stratified",
        f"rows={len(result)} exact_archive_matches={int(result.metric_match.sum())}",
        f"shape_mismatches={int(result.shape_mismatch.sum())}",
        f"clipped_symbols={int(result.clipped_total.sum())}",
        f"clip_changed_trials={int(result.clip_changed_correctness.sum())}",
        f"correctness_delta={int(result.clip_correctness_delta.sum())}",
        f"missing_images={len(missing)}",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lambda-only", action="store_true")
    parser.add_argument("--lambda-transfer-only", action="store_true")
    parser.add_argument("--stratified-only", action="store_true")
    args = parser.parse_args()
    if args.stratified_only:
        OUT.mkdir(parents=True, exist_ok=True)
        audit_stratified_archives()
        return
    images = load_images()
    if args.lambda_transfer_only:
        OUT.mkdir(parents=True, exist_ok=True)
        audit_lambda_transfer()
        return
    cases = (
        ("robustness", ROOT / "results" / "robustness_raw.csv", False, False),
        ("extended", ROOT / "results" / "extended_robustness_raw.csv", True, False),
        ("ecc", ROOT / "results" / "ecc_repetition_raw.csv", True, True),
    )
    OUT.mkdir(parents=True, exist_ok=True)
    if args.lambda_only:
        audit_lambda_sweep(images)
        return
    parts = []
    for name, path, extended, use_ecc in cases:
        archived = pd.read_csv(path)
        if "transform" not in archived.columns and "attack" in archived.columns:
            archived = archived.rename(columns={"attack": "transform"})
        result = audit_table(name, archived, images, extended, use_ecc)
        result.to_csv(OUT / f"{name}_replay.csv", index=False)
        parts.append(result)
    audit_lambda_sweep(images)
    rows = pd.concat(parts, ignore_index=True)
    rows.to_csv(OUT / "all_replayed_trials.csv", index=False)
    summary = rows.groupby("archive", as_index=False).agg(
        archived_trials=("archive_accuracy_match", "size"),
        exact_metric_matches=("archive_accuracy_match", "sum"),
        dimension_mismatches=("extractor_resize_used", "sum"),
        decoded_symbols=("decoded_symbols", "sum"),
        clipped_low=("clipped_low", "sum"),
        clipped_high=("clipped_high", "sum"),
        clipping_changed_trials=("clip_changed_correctness", "sum"),
        net_correctness_change=("clip_correctness_delta", "sum"),
    )
    summary["metric_replay_fraction"] = (
        summary.exact_metric_matches / summary.archived_trials
    )
    summary.to_csv(OUT / "summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
