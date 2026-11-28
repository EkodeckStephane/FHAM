#!/usr/bin/env python3
"""Refresh blue-only abstract and opening paragraph in the submitted diff source."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "submission/SPIC_revision_2026-11"
ARTICLE = BASE / "revised/source/FHAM_SPIC_article.tex"
DIFF = BASE / "revised/source/FHAM_SPIC_article_diff2.tex"


def content_between(text: str, begin: str, end: str) -> str:
    i = text.index(begin) + len(begin)
    j = text.index(end, i)
    return text[i:j].strip()


def main() -> None:
    article = ARTICLE.read_text(encoding="utf-8")
    diff = DIFF.read_text(encoding="utf-8")
    abstract = content_between(article, "\\begin{abstract}", "\\end{abstract}")
    a0 = diff.index("\\begin{abstract}") + len("\\begin{abstract}")
    a1 = diff.index("\\end{abstract}", a0)
    diff = diff[:a0] + "\n{\\color{blue}\n" + abstract + "\n}\n" + diff[a1:]

    intro_marker = "\\section{Introduction}"
    source_i = article.index(intro_marker) + len(intro_marker)
    source_end = article.index("\n\n", source_i)
    intro_paragraph = article[source_i:source_end].strip()
    diff_i = diff.index(intro_marker) + len(intro_marker)
    diff_end = diff.index("\n\n", diff_i)
    diff = diff[:diff_i] + "\n{\\color{blue}\n" + intro_paragraph + "\n}" + diff[diff_end:]
    diff = diff.replace("\n}\n\n}\\DIFaddend \n\n", "\n}\n\n", 1)
    DIFF.write_text(diff, encoding="utf-8", newline="")
    print(f"updated blue abstract and opening paragraph in {DIFF}")


if __name__ == "__main__": main()
