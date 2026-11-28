"""Build a minimal, current LaTeX source bundle for the SPIC revision."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "submission/SPIC_revision_2026-11/revised/source"
DEST = ROOT / "FHAM_Elsevier_SPIC/01_MAIN_MANUSCRIPT/FHAM_SPIC_LaTeX_Source.zip"
ARTICLE = "FHAM_SPIC_article.tex"
DIFF = "FHAM_SPIC_article_diff2.tex"


def dependencies() -> list[str]:
    article = (SOURCE / ARTICLE).read_text(encoding="utf-8")
    names = {ARTICLE, DIFF, "elsarticle.cls"}
    names.update(re.findall(r"\\input\s*\{([^}]+)\}", article))
    names.update(re.findall(r"\\includegraphics(?:\[[^]]*\])?\s*\{([^}]+)\}", article))
    resolved = set()
    for name in names:
        candidates = [name] if Path(name).suffix else [name, name + ".tex", name + ".png", name + ".pdf"]
        found = next((candidate for candidate in candidates if (SOURCE / candidate).is_file()), None)
        if found is None:
            raise FileNotFoundError(f"LaTeX dependency is missing: {name}")
        resolved.add(found)
    return sorted(resolved)


def main() -> None:
    files = dependencies()
    readme = (
        "FHAM SPIC revision LaTeX source bundle\n"
        "\n"
        "Compile FHAM_SPIC_article.tex with pdfLaTeX twice. The archive contains "
        "the article, its direct table/figure dependencies, Elsevier class file, "
        "and the blue-only reviewer diff source.\n"
    )
    DEST.parent.mkdir(parents=True, exist_ok=True)
    temp = DEST.with_name(DEST.stem + ".tmp.zip")
    with ZipFile(temp, "w", ZIP_DEFLATED, compresslevel=6) as archive:
        archive.writestr("README.txt", readme)
        for name in files:
            archive.write(SOURCE / name, name)
    temp.replace(DEST)
    sha = hashlib.sha256(DEST.read_bytes()).hexdigest()
    DEST.with_suffix(DEST.suffix + ".sha256").write_text(
        f"{sha}  {DEST.name}\n", encoding="ascii"
    )
    print(f"archive={DEST}\nentries={len(files)+1}\nsha256={sha}")


if __name__ == "__main__":
    main()
