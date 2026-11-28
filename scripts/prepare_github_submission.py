"""Assemble a curated SPIC original/revision package for GitHub publication."""
from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPIC = ROOT / "FHAM_Elsevier_SPIC"
ORIGINAL = SPIC / "01_MAIN_MANUSCRIPT" / "source"
REVISION = SPIC / "01_MAIN_MANUSCRIPT" / "02_REVISION_SOURCE"
SUPP = SPIC / "05_SUPPLEMENTARY_MATERIAL"
NOTES = SPIC / "06_SUBMISSION_NOTES" / "README_SUBMISSION.md"
DEST = ROOT / "submission" / "SPIC_revision_2026-11"
BASE_S2 = "FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_2026-11-28.zip"
STEP2_S2 = "FHAM_SPIC_Supplementary_Material_S2_V1_Security_and_Endpoint_Evidence_2026-11-28.zip"

PACKAGE_README = """# SPIC manuscript and revision package

Current revision package for *Signal Processing: Image Communication*, manuscript IMAGE-D-26-01586.

## Editorial upload set

See `UPLOAD_MANIFEST.md` for the current files and upload roles. The `archive/` directory preserves historical evidence and QA outputs outside the reviewer upload set.

## Contents

- `original/`: original manuscript PDF and LaTeX source/dependencies.
- `revised/`: 62-page revised manuscript, editable LaTeX source, and source archive.
- `review/`: point-by-point response, revision cover letter, Highlights, and blue-only diff.
- `graphical_abstract/`: data-checked PNG, vector PDF, and caption; upload the PNG if requested by the portal.
- `supplementary/`: S1, the S2 reproducibility archive, and the current V1 security/endpoint companion.

The current S2 files are `FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_2026-11-28.zip` and `FHAM_SPIC_Supplementary_Material_S2_V1_Security_and_Endpoint_Evidence_2026-11-28.zip`. Third-party image datasets and packet captures remain with their original distributors.

The graphical abstract is generated from archived trial-level results by `scripts/create_spic_graphical_abstract.py`, which checks expected counts and records input hashes in a provenance JSON. The journal-specific mandatory status could not be confirmed during this audit; the PNG is ready if the submission portal requests it.

## Reproduction

Compile `revised/source/FHAM_SPIC_article.tex` with pdfLaTeX. S1 documents the protocols; S2 contains the source data, scripts, and evidence.

## Scope

The manuscript reports assignment, recovery, authenticated-record, cover-selection, and network-observation findings under their measured conditions. The image-only analysis is a restricted catalogue-identity audit, not a general pixel-based steganalysis benchmark. The network results distinguish local endpoint tests from the captured NonVPN TLS comparison. G7 and G-G2 remain open gates.
"""


def copy_source_tree(src: Path, dst: Path, tex_name: str, output_name: str) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    source = src / tex_name
    text = source.read_text(encoding="utf-8-sig")
    (dst / output_name).write_text(text, encoding="utf-8")
    dependencies = set(re.findall(r"\\(?:input|include)\s*\{([^}]+)\}", text))
    dependencies.update(re.findall(r"\\includegraphics(?:\[[^]]*\])?\s*\{([^}]+)\}", text))
    dependencies.add("elsarticle.cls")
    for dep in dependencies:
        dep_path = Path(dep)
        if dep_path.suffix == "":
            dep_path = dep_path.with_suffix(".tex")
        source_dep = src / dep_path
        if source_dep.is_file():
            target = dst / dep_path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_dep, target)
        elif dep_path.name != "elsarticle.cls":
            raise FileNotFoundError(source_dep)
    # Figures are named directly in the TeX source; the class is copied explicitly.
    shutil.copy2(src / "elsarticle.cls", dst / "elsarticle.cls")


def replace_section(text: str, start: str, end: str, replacement: str) -> str:
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[:i] + replacement + "\n\n" + text[j:]


def update_root_readme() -> None:
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8-sig")
    old = """**This repository contains the reproducible artefact only** (code, tests,
configuration, dataset manifests, generated figures, and raw/processed
results). The manuscript itself, is
maintained and submitted separately and is **not** included here."""
    new = """This repository contains the FHAM implementation, experimental evidence,
and the original and revised SPIC manuscript package under
[`submission/SPIC_revision_2026-11/`](submission/SPIC_revision_2026-11/).
The package includes the revised article, original article, point-by-point
response, cover letter, blue-only comparison, Highlights, and supplementary
materials. The large reproducibility archive is delivered through Git LFS."""
    text = text.replace(old, new)
    toc = """## Table of contents

1. [What FHAM is](#what-fham-is)
2. [SPIC manuscript and revision package](#spic-manuscript-and-revision-package)
3. [Key results](#key-results)
4. [Repository layout](#repository-layout)
5. [Installation](#installation)
6. [Quick start](#quick-start)
7. [Full reproduction and external datasets](#full-reproduction-and-external-datasets)
8. [Pipeline stages and scripts](#pipeline-stages-and-scripts)
9. [Tests](#tests)
10. [Reproducibility guarantees](#reproducibility-guarantees)
11. [Known limitations (by design)](#known-limitations-by-design)
12. [Authors](#authors)
13. [License](#license)
"""
    text = replace_section(text, "## Table of contents", "## What FHAM is", toc)
    marker = "## What FHAM is"
    text = text.replace(marker, """## SPIC manuscript and revision package

The original article and its revised version are available in
[`submission/SPIC_revision_2026-11/`](submission/SPIC_revision_2026-11/).
The revision package includes the manuscript PDF and LaTeX source, response
to reviewers, cover letter, blue-only diff, Highlights, Supplementary Material
S1, and S2 evidence archives. See the package README for file roles and
reproduction instructions.

## What FHAM is""", 1)
    text = re.sub(
        r"\| Authenticated session pilot \|[^\n]*\|",
        "| V1 authenticated-record and endpoint evaluation | 18,000 protocol mutations, 58,880 altered record bits, and 20,000 message-integrity alterations were rejected. Four local TCP/TLS profiles and the grouped TLS reference comparison achieved held-out AUC 1.00 under the reported conditions. |",
        text,
    )
    sec = """## Security scope

FHAM uses an unchanged reference image and an external authenticated record.
For a fixed image, assignment preserves pixel values. Image-only
classification under a cover-selection policy conditioned on message
feasibility remains unmeasured because such selection can change the
distribution of transmitted covers.

The V1 authenticated-record protocol binds the ordered catalogue digest and
protocol parameters to ephemeral X25519 key agreement authenticated with
Ed25519. Directional AES-GCM keys are derived with HKDF. Tests rejected
18,000 protocol mutations across 18 classes, 58,880 single-bit record
alterations, and 20,000 altered-message integrity attempts. Restart and
rollback trials rejected stale records when supplied with an external trusted
monotonic epoch. The prototype does not claim physical zeroization of
ephemeral key material; identity-key provisioning and durable monotonic state
remain deployment requirements.

Network observation was evaluated on 12,800 local TCP/TLS sessions and a
grouped comparison using 254 TLS NonVPN reference flows from 14 capture
groups. Held-out AUC was 1.00 in the four specified local profiles and the
reference comparison. These endpoint-observation results describe the tested
features, splits, and reference corpus; they do not measure image-only
steganalysis or establish transport concealment across other networks."""
    text = replace_section(text, "## Security scope", "## Repository layout", sec)
    text = text.replace("the manuscript itself is", "the manuscript package is")
    text = text.replace("excluded from this repository, see `.gitignore`", "included under `submission/`")
    text = re.sub(
        r"- The ISCXVPN2016 baseline checks packet-local marker collisions only\.[\s\S]*?lifecycle and\n  compromise study is included\.",
        "- Image-only classification under message-conditioned cover selection is not measured.\n- The network results cover the specified endpoint profiles and TLS reference corpus.\n- Rollback protection assumes an external monotonic epoch; key provisioning and physical zeroization remain deployment concerns.",
        text,
    )
    path.write_text(text, encoding="utf-8")


def main() -> None:
    original_dest = DEST / "original" / "source"
    revised_dest = DEST / "revised" / "source"
    review_dest = DEST / "review"
    supp_dest = DEST / "supplementary"
    ga_dest = DEST / "graphical_abstract"
    review_dest.mkdir(parents=True, exist_ok=True)

    copy_source_tree(ORIGINAL, original_dest, "FHAM_SPIC_article.tex", "FHAM_SPIC_article_original.tex")
    shutil.copy2(ORIGINAL / "FHAM_SPIC_article.pdf", DEST / "original" / "FHAM_SPIC_article_original.pdf")

    copy_source_tree(REVISION, revised_dest, "FHAM_SPIC_article.tex", "FHAM_SPIC_article.tex")
    # Include both the editable diff source and its rendered blue-only PDF.
    diff_source = REVISION / "FHAM_SPIC_article_diff2.tex"
    shutil.copy2(diff_source, revised_dest / diff_source.name)
    shutil.copy2(REVISION / "FHAM_SPIC_article.pdf", DEST / "revised" / "FHAM_SPIC_article.pdf")
    shutil.copy2(SPIC / "01_MAIN_MANUSCRIPT/FHAM_SPIC_LaTeX_Source.zip", DEST / "revised/FHAM_SPIC_LaTeX_Source.zip")
    shutil.copy2(REVISION / "FHAM_SPIC_article_diff2.pdf", review_dest / "FHAM_SPIC_article_diff2_blue_only.pdf")
    shutil.copy2(REVISION / "Response_to_Reviewers_Revision.tex", review_dest)
    shutil.copy2(REVISION / "Response_to_Reviewers_Revision.pdf", review_dest)
    shutil.copy2(REVISION / "Revision_Cover_Letter.tex", review_dest)
    shutil.copy2(REVISION / "Revision_Cover_Letter.pdf", review_dest)
    shutil.copy2(REVISION / "Highlights.txt", review_dest)

    supp_dest.mkdir(parents=True, exist_ok=True)
    for name in (
        "FHAM_SPIC_Supplementary_Material_S1.tex",
        "FHAM_SPIC_Supplementary_Material_S1.pdf",
    ):
        shutil.copy2(SUPP / name, supp_dest)
    for name in (BASE_S2, BASE_S2 + ".sha256", STEP2_S2, STEP2_S2 + ".sha256"):
        shutil.copy2(SUPP / name, supp_dest / name)

    ga_dest.mkdir(parents=True, exist_ok=True)
    ga_source = SPIC / "04_GRAPHICAL_ABSTRACT"
    for name in (
        "FHAM_SPIC_Graphical_Abstract.png",
        "FHAM_SPIC_Graphical_Abstract.pdf",
        "FHAM_SPIC_Graphical_Abstract_Caption.txt",
        "FHAM_SPIC_Graphical_Abstract.provenance.json",
    ):
        shutil.copy2(ga_source / name, ga_dest / name)

    (DEST / "README.md").write_text(PACKAGE_README, encoding="utf-8")
    manifest_source = ROOT / "submission" / "SPIC_revision_2026-11" / "UPLOAD_MANIFEST.md"
    if manifest_source.is_file():
        shutil.copy2(manifest_source, DEST / manifest_source.name)
    NOTES.write_text(PACKAGE_README, encoding="utf-8")
    update_root_readme()

    attrs = ROOT / ".gitattributes"
    rule = f"submission/SPIC_revision_2026-11/supplementary/{BASE_S2} filter=lfs diff=lfs merge=lfs -text"
    current = attrs.read_text(encoding="utf-8") if attrs.exists() else ""
    if rule not in current:
        attrs.write_text(current.rstrip() + "\n" + rule + "\n", encoding="utf-8")
    print(f"package={DEST}")
    print(f"base_s2_bytes={(supp_dest / BASE_S2).stat().st_size}")


if __name__ == "__main__":
    main()






