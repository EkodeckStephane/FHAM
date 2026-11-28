"""Fixed image-catalogue-ID classifier for the exploratory Phase 7 audit."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/step2/detection"
SELECTED = DATA / "dmsg_selected_2000_per_family.csv.gz"
CANDIDATES = DATA / "dmsg_candidates.csv"
COVERS = ROOT / "results/stability_step1/step1quater/manifest/D_b_images_sha256.csv"
OUT = ROOT / "results/phase7_security"
FAMILIES = ("adversarial_repeated", "natural_text", "printable_ascii", "uniform_bytes")
BOOTSTRAPS = 10_000
SEED = 20261128
ALPHA = 0.5


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def split_is_train(message_hash: str) -> bool:
    key = hashlib.sha256(
        b"FHAM-PHASE7-ID-SPLIT-v1" + bytes.fromhex(message_hash)
    ).digest()
    return int.from_bytes(key, "big") < int(0.8 * 2**256)


def random_control(message_hash: str, segment: int, cover0: str, cover1: str) -> str:
    seed = int.from_bytes(hashlib.sha256(
        b"FHAM-PHASE7-PAIR-CONTROL-v1" + bytes.fromhex(message_hash)
        + segment.to_bytes(1, "big")
    ).digest()[:8], "big")
    return cover0 if np.random.default_rng(seed).integers(0, 2) == 0 else cover1


def load_unique():
    selected = pd.read_csv(SELECTED, compression="gzip", keep_default_na=False)
    candidates = pd.read_csv(CANDIDATES, keep_default_na=False)
    covers = pd.read_csv(COVERS, keep_default_na=False)
    if len(selected) != 8000 or len(candidates) != 10000 or len(covers) != 100:
        raise RuntimeError("frozen D-msg/image cohort dimensions changed")
    check = selected.merge(
        candidates[["candidate_id", "sha256", "family", "cover0_id", "cover1_id"]],
        on="candidate_id", suffixes=("_selected", "_candidate"),
        validate="one_to_one",
    )
    for a, b in (
        ("sha256_selected", "sha256_candidate"),
        ("family_selected", "family_candidate"),
        ("cover0_id_selected", "cover0_id_candidate"),
        ("cover1_id_selected", "cover1_id_candidate"),
    ):
        if not check[a].eq(check[b]).all():
            raise RuntimeError(f"selected cohort mismatch: {a}")
    fields = ["cover0_id_selected", "cover1_id_selected",
              "selected_cover_segment0", "selected_cover_segment1"]
    unique = check.drop_duplicates(["family_selected", "sha256_selected"]).copy()
    for _, group in check.groupby(["family_selected", "sha256_selected"]):
        if len(group[fields].drop_duplicates()) != 1:
            raise RuntimeError("duplicate message contents have different selections")
    id_set = set(covers.source_id.astype(str))
    for field in fields:
        if not set(unique[field].astype(str)).issubset(id_set):
            raise RuntimeError(f"image ID in {field} is absent from D-b catalogue")
    unique = unique.rename(columns={
        "family_selected": "family", "sha256_selected": "message_sha256",
        "cover0_id_selected": "cover0_id", "cover1_id_selected": "cover1_id",
    })
    unique["split"] = unique.message_sha256.map(
        lambda h: "train" if split_is_train(str(h)) else "test"
    )
    return unique, covers


def make_observations(messages: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in messages.itertuples(index=False):
        h = str(row.message_sha256)
        pair = (str(row.cover0_id), str(row.cover1_id))
        chosen = (str(row.selected_cover_segment0), str(row.selected_cover_segment1))
        for segment in (0, 1):
            control = random_control(h, segment, *pair)
            rows.append({
                "family": str(row.family), "message_sha256": h,
                "split": str(row.split), "segment": segment,
                "cover_id": chosen[segment], "label": 1,
            })
            rows.append({
                "family": str(row.family), "message_sha256": h,
                "split": str(row.split), "segment": segment,
                "cover_id": control, "label": 0,
            })
    return pd.DataFrame(rows)


def fit_scores(train: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    ids = sorted(set(train.cover_id.astype(str)))
    positive = train[train.label.eq(1)].cover_id.astype(str).value_counts()
    negative = train[train.label.eq(0)].cover_id.astype(str).value_counts()
    npos = int(train.label.eq(1).sum())
    nneg = int(train.label.eq(0).sum())
    scores = {
        cover_id: float(np.log((positive.get(cover_id, 0) + ALPHA) / (npos + ALPHA * len(ids)))
                        - np.log((negative.get(cover_id, 0) + ALPHA) / (nneg + ALPHA * len(ids))))
        for cover_id in ids
    }
    result = test.copy()
    result["score"] = result.cover_id.astype(str).map(scores).fillna(0.0)
    return result


def bootstrap_auc(test: pd.DataFrame, rng: np.random.Generator) -> tuple[float, float]:
    score_values = np.sort(test.score.unique())
    grouped = []
    for _, group in test.groupby("message_sha256", sort=False):
        score_index = np.searchsorted(score_values, group.score.to_numpy())
        positive = np.bincount(score_index[group.label.to_numpy() == 1],
                               minlength=len(score_values))
        negative = np.bincount(score_index[group.label.to_numpy() == 0],
                               minlength=len(score_values))
        grouped.append((positive, negative))
    positive = np.stack([row[0] for row in grouped])
    negative = np.stack([row[1] for row in grouped])
    n = len(grouped)
    estimates = np.empty(BOOTSTRAPS, dtype=np.float64)
    for i in range(BOOTSTRAPS):
        picks = rng.integers(0, n, size=n)
        pos = positive[picks].sum(axis=0)
        neg = negative[picks].sum(axis=0)
        below = np.cumsum(neg) - neg
        estimates[i] = np.sum(pos * (below + 0.5 * neg)) / (pos.sum() * neg.sum())
    low, high = np.quantile(estimates, [0.025, 0.975])
    return float(low), float(high)


def evaluate(name: str, messages: pd.DataFrame, rng: np.random.Generator) -> dict:
    train_messages = messages[messages.split.eq("train")]
    test_messages = messages[messages.split.eq("test")]
    if train_messages.empty or test_messages.empty:
        raise RuntimeError(f"empty fixed train/test split for {name}")
    observations = make_observations(messages)
    train = observations[observations.split.eq("train")]
    test = observations[observations.split.eq("test")]
    scored = fit_scores(train, test)
    auc = float(roc_auc_score(scored.label, scored.score))
    balanced = float(0.5 * (
        np.mean(scored.loc[scored.label.eq(1), "score"] >= 0)
        + np.mean(scored.loc[scored.label.eq(0), "score"] < 0)
    ))
    low, high = bootstrap_auc(scored, rng)
    return {
        "family": name,
        "train_unique_contents": int(train_messages.message_sha256.nunique()),
        "test_unique_contents": int(test_messages.message_sha256.nunique()),
        "train_segment_pairs": int(train.label.sum()),
        "test_segment_pairs": int(scored.label.sum()),
        "test_auc": auc,
        "test_auc_cluster_bootstrap_95_low": low,
        "test_auc_cluster_bootstrap_95_high": high,
        "test_balanced_accuracy_threshold_logLR_0": balanced,
        "classifier": "smoothed catalogue-ID log-likelihood ratio; Laplace alpha=0.5",
        "split": "fixed SHA-256 domain split by unique message content, 80/20",
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    messages, _covers = load_unique()
    rng = np.random.default_rng(SEED)
    records = []
    for family in (*FAMILIES, "ALL"):
        group = messages if family == "ALL" else messages[messages.family.eq(family)]
        records.append(evaluate(family, group, rng))
    output = pd.DataFrame(records)
    csv_path = OUT / "catalogue_identity_classifier.csv"
    json_path = OUT / "catalogue_identity_classifier_summary.json"
    output.to_csv(csv_path, index=False)
    metadata = {
        "analysis": "exploratory fixed-catalogue identity-only classifier",
        "protocol": "protocols/phase7_catalogue_identity_classifier_2026-11-28.md",
        "seed": SEED, "bootstrap_replicates": BOOTSTRAPS,
        "candidate_manifest_sha256": sha256(CANDIDATES),
        "selected_assignments_sha256": sha256(SELECTED),
        "cover_manifest_sha256": sha256(COVERS),
        "results": records,
        "interpretation_limit": "fixed D-b gallery and D-msg messages; identity-based detection against paired fair-choice controls, not generic pixel steganalysis",
    }
    json_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = {
        "script_sha256": sha256(Path(__file__)),
        "protocol_sha256": sha256(ROOT / "protocols/phase7_catalogue_identity_classifier_2026-11-28.md"),
        "candidate_manifest_sha256": metadata["candidate_manifest_sha256"],
        "selected_assignments_sha256": metadata["selected_assignments_sha256"],
        "cover_manifest_sha256": metadata["cover_manifest_sha256"],
        "csv_sha256": sha256(csv_path), "summary_sha256": sha256(json_path),
    }
    (OUT / "catalogue_identity_classifier_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(output.to_string(index=False))


if __name__ == "__main__":
    main()
