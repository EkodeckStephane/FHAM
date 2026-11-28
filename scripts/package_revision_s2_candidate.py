"""Build a local, unpublished S2 evidence candidate for the SPIC revision."""

from __future__ import annotations

import fnmatch
import hashlib
from pathlib import Path
import os
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
MATERIALS = ROOT / "FHAM_Elsevier_SPIC" / "05_SUPPLEMENTARY_MATERIAL"
BASE = MATERIALS / "FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_revision_candidate_2026-11-14.zip"
DEST = MATERIALS / "FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_2026-11-28.zip"

overlay: dict[str, bytes] = {}


def add_file(path: str | Path, archive_path: str | None = None) -> None:
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    if not path.is_file():
        raise FileNotFoundError(path)
    if archive_path is None:
        archive_path = path.relative_to(ROOT).as_posix()
    archive_path = archive_path.replace("\\", "/")
    overlay[archive_path] = path.read_bytes()


def add_tree(source: str, archive_root: str, exclude=None) -> None:
    directory = ROOT / source
    for path in directory.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(directory).as_posix()
        archive_path = f"{archive_root}/{relative}"
        if exclude and exclude(archive_path):
            continue
        add_file(path, archive_path)


def main() -> None:
    add_tree("results/stability_step1", "results/stability_step1", exclude=lambda name: name.lower().endswith(".md") or "audit_diagnostics" in name.lower() or "reproduction_gate" in name.lower())

    geometry = ROOT / "results" / "step2" / "geometry"
    for path in geometry.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(geometry).as_posix()
        if relative.startswith(("p4_C_geo", "p4_F_geo")):
            continue
        if relative.startswith(("p4_E_geo", "p4_D_b_posthoc", "manifests/")) or relative in {
            "posthoc_manifest.csv",
            "posthoc_manifest_metadata.json",
        }:
            add_file(path, f"results/step2/geometry/{relative}")

    current_results = [
        "results/auxiliary_channel.csv",
        "results/auxiliary_channel_raw.csv",
        "results/auxiliary_channel_b2_200.csv",
        "results/auxiliary_channel_b2_200_raw.csv",
        "results/revision_step0/direct_baseline_provenance.json",
        "results/revision_step0/tab_preprocessed_metadata_direct29.tex",
        "results/revision_ablation/lambda_transfer_scene_holdout.csv",
        "results/revision_ablation/lambda_transfer_scene_holdout_raw.csv",
        "results/revision_ablation/lambda_transfer_scene_holdout_provenance.json",
        "results/nonvpn_marker_occurrences.csv",
        "results/nonvpn_trace_baseline.csv",
        "results/nonvpn_tcp_capture_flows.csv",
        "results/traffic_transport_protocol_checks.csv",
        "results/traffic_transport_positive_flows.csv",
        "results/matched_tls_control_pilot.csv",
        "results/nonvpn_tls_detectability_cv.csv",
        "results/nonvpn_tls_flow_features.csv",
        "results/nonvpn_tls_flow_features_eval.csv",
        "results/nonvpn_tls_shape_template_groups.txt",
        "results/schannel_tls12_detectability_cv.csv",
        "results/schannel_tls12_eval60_cv.csv",
        "results/shaped_tls12_detectability_cv.csv",
    ]
    for path in current_results:
        add_file(path)
    for pattern in ("socket_tls_detectability_summary_rep*.csv", "schannel_tls_flows_rep*.csv", "schannel_shaped_tls_flows_rep*.csv"):
        for path in (ROOT / "results").glob(pattern):
            add_file(path)


    patterns = (
        "stability_step1_*.py", "run_step1*.py", "summarize_step1*.py", "prepare_step1*.py",
        "analyze_step1*.py", "audit_step1*.py", "freeze_step1*.py", "finalize_step1*.py",
        "bootstrap_step1*.py", "select_step1*.py", "manifest_step1*.py", "verify_step1*.py",
        "archive_step1*.py", "amend_step1*.py", "diagnose_step1*.py", "consolidate_step1*.py",
        "run_step2_p4_posthoc.py", "prepare_step2_geometry_posthoc_manifests.py",
        "summarize_step2_p4_metrics.py", "run_step2_geometry_development.py",
        "analyze_nonvpn_traces.py", "traffic_transport_pilot.py", "matched_tls_control_pilot.py",
        "evaluate_nonvpn_tls_detectability.py", "socket_schannel_detectability_pilot.py",
        "lambda_transfer_ablation.py", "parameter_ablation_revision.py", "generate_tables.py",
        "generate_messages.py",
        "audit_phase6_archived_results.py", "run_phase6_A7_exact_substitution.py",
        "summarize_phase6_A7_uncertainty.py",
    )
    for path in (ROOT / "scripts").glob("*.py"):
        if any(fnmatch.fnmatch(path.name, pattern) for pattern in patterns):
            add_file(path)

    for path in (
        ROOT / "protocols" / "phase6_A7_exact_substitution_posthoc_2026-11-28.md",
        ROOT / "reports" / "phase6_experimental_audit_2026-11-28_FR.md",
    ):
        if path.is_file():
            add_file(path)
    phase6_outputs = ROOT / "results" / "phase6_existing_evidence"
    for path in sorted(phase6_outputs.glob("*.csv")):
        add_file(path)
    for path in sorted(phase6_outputs.glob("*.json")):
        add_file(path)

    revision = ROOT / "FHAM_Elsevier_SPIC" / "01_MAIN_MANUSCRIPT" / "02_REVISION_SOURCE"
    for path in sorted(revision.glob("tab_*.tex")):
        add_file(path, f"evidence/tables/{path.name}")
    generated_tables = ROOT / "paper" / "tables" / "generated"
    for pattern in ("tab_*.tex", "tab_*.provenance.json", "tab_*.audit_provenance.json", "tab_*.revision_audit.json"):
        for path in sorted(generated_tables.glob(pattern)):
            # Canonical generated files are overlaid so the archive uses current
            # channel inputs and manifests; revision copies are separately kept
            # above with their exact output hashes.
            add_file(path)
            if path.name.endswith((".provenance.json", ".audit_provenance.json", ".revision_audit.json")):
                add_file(path, f"evidence/provenance/{path.name}")
            if path.name.endswith((".audit_provenance.json", ".revision_audit.json")):
                import json

                audit = json.loads(path.read_text(encoding="utf-8-sig"))
                table_name = audit["table"]
                if "table_path" in audit:
                    audit["table_path"] = f"evidence/tables/{table_name}"
                overlay[path.relative_to(ROOT).as_posix()] = (
                    json.dumps(audit, indent=2, ensure_ascii=False) + "\n"
                ).encode("utf-8")
                referenced = audit.get("input_files", []) + audit.get("supporting_files", [])
                for reference in referenced:
                    source = ROOT / reference
                    if source.is_file():
                        add_file(source, reference)

    reader_readme = """# FHAM reproducibility package

This archive accompanies the manuscript, "Bounded Intra-Cover Hash Assignment for Coverless Image Steganography." It provides source code, dataset manifests, derived results, trial-level data, table sources, and provenance records.

## Study overview

FHAM assigns message symbols to distinct hash-indexed locations in an unchanged reference image. The archive supports the reported assignment-feasibility experiments, message-family comparisons, record-cost analysis, robustness measurements, cross-corpus recovery evaluation, and transport analysis.

## Reproducing reported results

Use the configuration, source manifest, trial data, and provenance record associated with each result. External image and packet-capture datasets are not bundled; their source locations, file hashes, and preprocessing requirements are documented in the manifests.

The manuscript tables and their TeX sources are under `evidence/tables/`. Supporting trial data and provenance records are stored under `results/` and `evidence/provenance/`.

The Phase 6 archived-results reanalysis is in `results/phase6_existing_evidence/`, with its audit scripts and report under `scripts/` and `reports/`. The A7 exact-matching substitution is retrospective and exploratory; its frozen scope and interpretation limits are stated in `protocols/phase6_A7_exact_substitution_posthoc_2026-11-28.md`.

## Data availability

BOSSBase, BOWS2, COCO, and ISCXVPN2016 source data remain with their original distributors. This archive contains derived results and acquisition metadata, not those source images or packet payloads.
"""
    overlay["README.md"] = reader_readme.encode("utf-8")

    index = """# Supplementary evidence index

This index organizes the evidence records for findings reported in the manuscript.

## Contents
- Source manifests, trial-level results, and provenance for the reported assignment, message-family, descriptor, record-cost, geometric-recovery, and transport analyses.
- Current table sources and their supporting data under `evidence/`.
- Data acquisition information and hashes for third-party datasets.
- Phase 6 archived reanalysis, including unconditional repetition-code denominators and the exploratory A7 paired substitution.

## Interpreting the evidence

Read every estimate with its corpus, image dimensions, message family, displacement bound, preprocessing, and recovery method. The raw-byte assignment results and the separate multi-corpus recovery configuration answer different questions and use different parameters. Geometric results are reported for two distinct cohorts, each with its own trial data.

## Data boundaries

BOSSBase, BOWS2, COCO, and ISCXVPN2016 source data are not included. Their manifests and acquisition instructions support access to the original datasets.

The A7 comparison is exploratory and limited to its fixed D-b catalogue and D-msg candidate cohort. It is an assignment-feasibility comparison, not a transformed-channel recovery estimate.
"""

    overlay["EVIDENCE_INDEX.md"] = index.encode("utf-8")

    if not BASE.is_file():
        raise FileNotFoundError(BASE)
    temporary = DEST.with_name(DEST.stem + ".tmp" + DEST.suffix)
    with ZipFile(BASE, "r") as source, ZipFile(temporary, "w", ZIP_DEFLATED, compresslevel=6, allowZip64=True) as target:
        old_names = set(source.namelist())
        reader_docs = {
            "README.md", "EVIDENCE_INDEX.md", "dataset/README.md",
            "protocols/phase6_A7_exact_substitution_posthoc_2026-11-28.md",
            "reports/phase6_experimental_audit_2026-11-28_FR.md",
        }
        internal_docs = {
            "reports/acceptance_gate.md",
            "reports/integrity_report.md",
            "reports/stability_step1_status.md",
        }
        for info in source.infolist():
            if info.filename in overlay or info.filename in internal_docs:
                continue
            if info.filename.lower().endswith(".md") and info.filename not in reader_docs:
                continue
            if info.filename.startswith("protocols/"):
                continue
            if info.filename.startswith("reports/") and info.filename.lower().endswith(".md"):
                continue
            if info.filename.startswith("results/stability_step1/") and info.filename.lower().endswith(".md"):
                continue
            if info.filename in {"results/acceptance/acceptance_gate.json", "scripts/acceptance_gate.py", "references/external_verification_2026-07-31.md"}:
                continue
            target.writestr(info, source.read(info.filename))
        for name, data in overlay.items():
            if name.lower().endswith(".md") and name not in reader_docs:
                continue
            target.writestr(name, data)

    os.replace(temporary, DEST)
    digest = hashlib.sha256(DEST.read_bytes()).hexdigest()
    DEST.with_suffix(DEST.suffix + ".sha256").write_text(f"{digest}  {DEST.name}\n", encoding="ascii")
    print(f"candidate={DEST}")
    print(f"base_entries={len(old_names)} added_or_replaced={len(overlay)} total_entries={len(old_names.union(overlay))}")
    print(f"bytes={DEST.stat().st_size} sha256={digest}")


if __name__ == "__main__":
    main()

