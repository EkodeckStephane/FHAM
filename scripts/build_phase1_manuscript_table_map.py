#!/usr/bin/env python3
"""Build a table-by-table evidence map for the published SPIC source package."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "submission/SPIC_revision_2026-11/revised/source/"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def macro_argument(block: str, macro: str) -> str:
    match = re.search(re.escape(macro) + r"(?:\[[^\]]*\])?\s*\{", block)
    if not match:
        return ""
    start = match.end()
    depth = 1
    for index in range(start, len(block)):
        if block[index] == "{":
            depth += 1
        elif block[index] == "}":
            depth -= 1
            if depth == 0:
                return " ".join(block[start:index].split())
    return ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    article = ROOT / (PACKAGE + "FHAM_SPIC_article.tex")
    source = article.read_text(encoding="utf-8")
    table_blocks = re.findall(r"\\begin\{table\*?\}.*?\\end\{table\*?\}", source, re.S)

    table_rows = read_csv(ROOT / "reports/phase1_table_provenance_419a6a6.csv")
    by_table: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in table_rows:
        by_table[row["table"] + ".tex"].append(row)

    integrity = {r["path"]: r for r in read_csv(ROOT / "reports/phase1_package_integrity_2b5071f.csv")}
    package_inventory = {r["path"]: r for r in read_csv(ROOT / "reports/phase1_package_inventory_2b5071f.csv")}
    crosswalks: dict[str, dict] = {}
    for path in (ROOT / "paper/tables/generated").glob("*.audit_provenance.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        name = Path(data.get("table", path.name)).name
        crosswalks[name] = data
    crosswalks["tab_multi_corpus_recovery.tex"] = crosswalks["tab_step1quater_results.tex"]

    endpoint_data = [
        "results/step2/detection/endpoint_detectability_summary.csv",
        "results/step2/detection/endpoint_detectability_test_predictions.csv",
        "results/step2/detection/endpoint_detectability_metadata.json",
    ]
    endpoint_support = [
        "scripts/analyze_step2_endpoint_detectability.py",
        "scripts/run_step2_security.py",
        "scripts/run_step2_network_capture.py",
        "reports/step2_execution_report_fr.md",
    ]
    endpoint_protocol = ["protocols/FHAM_etape_2_source_2026-11-21.md"]
    output_rows = []

    for block in table_blocks:
        label = macro_argument(block, r"\label")
        caption = macro_argument(block, r"\caption")
        input_match = re.search(r"\\input\{(tab_[^}]+\.tex)\}", block)
        table_file = input_match.group(1) if input_match else ""
        table = label.removeprefix("tab:") if label else table_file.removesuffix(".tex")
        package_path = PACKAGE + table_file if table_file else PACKAGE + "FHAM_SPIC_article.tex"
        package_row = package_inventory.get(package_path, {})
        pkg_integrity = integrity.get(package_path, {})
        inputs: list[str] = []
        supporting: list[str] = []
        protocols: list[str] = []
        table_source = ""
        generation_script = ""
        config_source = ""
        execution_commit = "not recorded per experiment; rendering commit is not run commit"
        mapping_status = ""

        if table_file and by_table.get(table_file):
            vals = by_table[table_file]
            inputs = sorted({r["input_path"] for r in vals if r["input_path"]})
            generation_script = "scripts/generate_tables.py"
            table_source = "results CSV(s), matched to table provenance manifest"
            config_source = (
                "config/experiments.yaml; results/acceptance/experiment_registry.csv; "
                "results/acceptance/parameter_coverage.csv; per-trial fields in *_raw.csv"
            )
            mapping_status = "table and input hashes verified at reference commit; saved result inspected, not independently reproduced"
        elif table_file and table_file in crosswalks:
            data = crosswalks[table_file]
            inputs = [p.replace("\\", "/") for p in data.get("input_files", [])]
            supporting = [p.replace("\\", "/") for p in data.get("supporting_files", [])]
            protocols = [p.replace("\\", "/") for p in data.get("protocol_files", [])]
            generation_script = data.get("generator", "manual table crosswalk; no numeric rerun")
            table_source = data.get("audit_status", "crosswalked to listed saved outputs")
            config_source = "; ".join(protocols + supporting) or "conceptual table; no numeric experiment"
            execution_commit = "see source experiment metadata; not inferred from table-render commit"
            if table_file == "tab_multi_corpus_recovery.tex":
                mapping_status = "mapped by one-to-one table rename from tab_step1quater_results; values visually match; old table file absent, so byte identity is unavailable"
            else:
                mapping_status = "crosswalk inputs and supporting paths inventoried; see separate crosswalk hash audit; saved result not independently reproduced"
        elif table_file == "tab_step2_endpoint_detection.tex":
            inputs, supporting, protocols = endpoint_data, endpoint_support, endpoint_protocol
            generation_script = "scripts/analyze_step2_endpoint_detectability.py"
            table_source = "endpoint_detectability_summary.csv; held-out test predictions retained"
            config_source = "endpoint_detectability_metadata.json: grouped split, 400/200/1000 sessions per class, test pair-cluster bootstrap 10,000 replicates, seed 20261121"
            execution_commit = "not recorded in endpoint_detectability_metadata.json"
            mapping_status = "table values match saved summary; underlying test predictions are present; no independent recomputation of AUC in phase 1"
        elif label == "tab:positioning":
            table_source = "conceptual taxonomy; bibliographic evidence in cited references"
            config_source = "not applicable: no numerical experiment"
            mapping_status = "conceptual table inventoried; DOI/text verification belongs to phase 3"
        elif label == "tab:notation_valid":
            table_source = "formal definitions and notation in Sections 3–4"
            config_source = "not applicable: no numerical experiment"
            mapping_status = "conceptual table inventoried; mathematical consistency belongs to phase 4"
        elif label == "tab:mapping_comparison":
            inputs = [
                "results/mapping_comparison_controlled.csv",
                "results/mapping_comparison_controlled_raw.csv",
                "results/mapping_comparison_stress.csv",
                "results/mapping_comparison_stress_raw.csv",
            ]
            table_source = "manually curated comparison; includes structural and hand-derived nominal-capacity constants"
            generation_script = "run_pipeline.py; src/fham/experiments.py; manually curated in article source"
            config_source = "config/experiments.yaml; results/acceptance/experiment_registry.csv; results/acceptance/parameter_coverage.csv"
            mapping_status = "input files inventoried; manual constants require cell-level check in phase 2; saved result not independently reproduced"
        elif label == "tab:codebook_geometry":
            inputs = ["results/codebook_geometry.csv"]
            table_source = "manually curated geometry summary; display names are not part of raw output"
            generation_script = "run_pipeline.py; src/fham/experiments.py::codebook_geometry; manually curated in article source"
            config_source = "config/experiments.yaml; results/acceptance/experiment_registry.csv"
            mapping_status = "source CSV identified; display-name and cell mapping require cell-level check in phase 2; saved result not independently reproduced"
        else:
            mapping_status = "UNMAPPED: no table provenance manifest or audit crosswalk found"

        all_paths = inputs + supporting + protocols
        output_rows.append({
            "table": table_file,
            "article_label": label,
            "article_caption": caption,
            "revision_tex_path": package_path,
            "revision_git_blob_sha256": package_row.get("stored_blob_sha256", ""),
            "revision_local_sha256": pkg_integrity.get("local_sha256", ""),
            "revision_commit_integrity": pkg_integrity.get("status", "missing"),
            "result_data_and_protocol_paths": ";".join(sorted(set(all_paths))),
            "table_generation_script": generation_script,
            "experiment_configuration_source": config_source,
            "result_scope": table_source,
            "result_artifact_commit": "419a6a637c98233029875abb28bc83c7364a0c1b",
            "experiment_execution_commit": execution_commit,
            "verification_status": mapping_status,
        })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]))
        writer.writeheader()
        writer.writerows(output_rows)
    print(f"article_table_floats={len(table_blocks)} mapped={sum('UNMAPPED' not in r['verification_status'] for r in output_rows)} output={args.output}")
    print(f"unmapped={sum('UNMAPPED' in r['verification_status'] for r in output_rows)}")
    print(f"package_integrity_not_exact={sum(r['revision_commit_integrity'] not in {'match','match_newline_normalized'} for r in output_rows)}")


if __name__ == "__main__":
    main()
