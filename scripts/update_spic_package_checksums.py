"""Refresh SHA-256 sidecars for the current SPIC revision deliverables."""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "submission/SPIC_revision_2026-11"
FILES = [
    REV / "graphical_abstract/FHAM_SPIC_Graphical_Abstract.png",
    REV / "graphical_abstract/FHAM_SPIC_Graphical_Abstract.pdf",
    REV / "graphical_abstract/FHAM_SPIC_Graphical_Abstract.provenance.json",
    REV / "revised/FHAM_SPIC_article.pdf",
    REV / "revised/FHAM_SPIC_LaTeX_Source.zip",
    REV / "review/FHAM_SPIC_article_diff2_blue_only.pdf",
    REV / "review/Response_to_Reviewers_Revision.pdf",
    REV / "review/Revision_Cover_Letter.pdf",
    REV / "supplementary/FHAM_SPIC_Supplementary_Material_S1.pdf",
    REV / "supplementary/FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_2026-11-28.zip",
    REV / "supplementary/FHAM_SPIC_Supplementary_Material_S2_V1_Security_and_Endpoint_Evidence_2026-11-28.zip",
]

PACKAGE_FILES = [
    Path("01_MAIN_MANUSCRIPT/FHAM_SPIC_article.pdf"),
    Path("01_MAIN_MANUSCRIPT/FHAM_SPIC_LaTeX_Source.zip"),
    Path("03_HIGHLIGHTS/FHAM_SPIC_Highlights.txt"),
    Path("04_GRAPHICAL_ABSTRACT/FHAM_SPIC_Graphical_Abstract.png"),
    Path("04_GRAPHICAL_ABSTRACT/FHAM_SPIC_Graphical_Abstract.pdf"),
    Path("04_GRAPHICAL_ABSTRACT/FHAM_SPIC_Graphical_Abstract_Caption.txt"),
    Path("04_GRAPHICAL_ABSTRACT/FHAM_SPIC_Graphical_Abstract.provenance.json"),
    Path("05_SUPPLEMENTARY_MATERIAL/FHAM_SPIC_Supplementary_Material_S1.pdf"),
    Path("05_SUPPLEMENTARY_MATERIAL/FHAM_SPIC_Supplementary_Material_S1.tex"),
    Path("05_SUPPLEMENTARY_MATERIAL/FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_2026-11-28.zip"),
    Path("05_SUPPLEMENTARY_MATERIAL/FHAM_SPIC_Supplementary_Material_S2_V1_Security_and_Endpoint_Evidence_2026-11-28.zip"),
]


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def main() -> None:
    missing = [str(path) for path in FILES if not path.is_file()]
    package_root = ROOT / "FHAM_Elsevier_SPIC"
    missing.extend(str(package_root / path) for path in PACKAGE_FILES if not (package_root / path).is_file())
    if missing:
        raise FileNotFoundError("Missing revision deliverables: " + ", ".join(missing))

    for path in FILES:
        hash_path = path.with_suffix(path.suffix + ".sha256")
        hash_path.write_text(f"{digest(path)}  {path.name}\n", encoding="ascii")

    sums = "".join(
        f"{digest(package_root / rel)}  ./{rel.as_posix()}\n"
        for rel in PACKAGE_FILES
    )
    (package_root / "06_SUBMISSION_NOTES/SHA256SUMS.txt").write_text(sums, encoding="utf-8")
    print(f"Updated {len(FILES)} revision sidecars and {len(PACKAGE_FILES)} package hashes.")


if __name__ == "__main__":
    main()



