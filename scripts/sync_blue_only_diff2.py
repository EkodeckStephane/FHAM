"""Copy the canonical blue-only diff source into the mirrored SPIC package."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "submission" / "SPIC_revision_2026-11" / "revised" / "source" / "FHAM_SPIC_article_diff2.tex"
DESTINATION = ROOT / "FHAM_Elsevier_SPIC" / "01_MAIN_MANUSCRIPT" / "02_REVISION_SOURCE" / "FHAM_SPIC_article_diff2.tex"


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(SOURCE)
    shutil.copy2(SOURCE, DESTINATION)
    print(f"Synchronized canonical blue-only diff source: {DESTINATION}")


if __name__ == "__main__":
    main()
