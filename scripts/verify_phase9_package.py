"""Verify the assembled SPIC revision package and graphical-abstract provenance."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "submission/SPIC_revision_2026-11"
SPIC = ROOT / "FHAM_Elsevier_SPIC"
GA = REV / "graphical_abstract"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    errors: list[str] = []

    sums = SPIC / "06_SUBMISSION_NOTES/SHA256SUMS.txt"
    for line in sums.read_text(encoding="utf-8").splitlines():
        expected, rel = line.split(maxsplit=1)
        path = SPIC / rel.removeprefix("./")
        if digest(path) != expected:
            errors.append(f"Package SHA-256 mismatch: {path.relative_to(ROOT)}")

    for path in REV.rglob("*.sha256"):
        expected = path.read_text(encoding="ascii").split()[0]
        target = path.with_suffix("")
        if not target.is_file() or digest(target) != expected:
            errors.append(f"Delivery sidecar mismatch: {path.relative_to(ROOT)}")

    for name in (
        "FHAM_SPIC_Graphical_Abstract.png",
        "FHAM_SPIC_Graphical_Abstract.pdf",
        "FHAM_SPIC_Graphical_Abstract_Caption.txt",
        "FHAM_SPIC_Graphical_Abstract.provenance.json",
    ):
        canonical = SPIC / "04_GRAPHICAL_ABSTRACT" / name
        delivered = GA / name
        if not canonical.is_file() or not delivered.is_file():
            errors.append(f"Missing graphical-abstract file: {name}")
        elif digest(canonical) != digest(delivered):
            errors.append(f"Canonical/delivery copy differs: {name}")

    image = Image.open(GA / "FHAM_SPIC_Graphical_Abstract.png")
    if image.size != (1800, 720):
        errors.append(f"Unexpected graphical-abstract dimensions: {image.size}")
    dpi = image.info.get("dpi", (0, 0))
    if any(abs(value - 300) > 1 for value in dpi):
        errors.append(f"Unexpected graphical-abstract DPI: {dpi}")

    provenance = json.loads((GA / "FHAM_SPIC_Graphical_Abstract.provenance.json").read_text(encoding="utf-8"))
    for rel, expected in provenance["source_files"].items():
        path = ROOT / rel
        if not path.is_file() or digest(path) != expected:
            errors.append(f"Graphical-abstract source hash mismatch: {rel}")

    archives = [
        REV / "supplementary/FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_2026-11-28.zip",
        REV / "supplementary/FHAM_SPIC_Supplementary_Material_S2_V1_Security_and_Endpoint_Evidence_2026-11-28.zip",
    ]
    zip_counts = {}
    for archive in archives:
        with zipfile.ZipFile(archive) as bundle:
            issue = bundle.testzip()
            if issue:
                errors.append(f"ZIP integrity failure in {archive.name}: {issue}")
            zip_counts[archive.name] = len(bundle.infolist())

    if errors:
        raise SystemExit("FAIL\n" + "\n".join(errors))
    print(json.dumps({
        "status": "PASS",
        "package_hashes": len(sums.read_text(encoding="utf-8").splitlines()),
        "delivery_sidecars": len(list(REV.rglob("*.sha256"))),
        "graphical_abstract_px": image.size,
        "graphical_abstract_dpi": dpi,
        "zip_entries": zip_counts,
        "provenance_inputs": len(provenance["source_files"]),
    }, indent=2))


if __name__ == "__main__":
    main()
