"""Refresh substantive phase-3 revisions in the blue-only comparison source."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "submission" / "SPIC_revision_2026-11" / "revised" / "source"
ARTICLE = BASE / "FHAM_SPIC_article.tex"
DIFF = BASE / "FHAM_SPIC_article_diff2.tex"


def section(text: str, start: str, end: str) -> str:
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[i:j]


def replace_section(text: str, start: str, end: str, replacement: str) -> str:
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[:i] + "{\\color{blue}\n" + replacement + "\n}\n\n" + text[j:]


def replace_inserted_block(text: str, start: str, end: str, replacement: str) -> str:
    """Keep a substantive new block visibly blue, including on repeat runs."""
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[:i] + "{\\color{blue}\n" + replacement + "\n}\n\n" + text[j:]


def main() -> None:
    article = ARTICLE.read_text(encoding="utf-8")
    diff = DIFF.read_text(encoding="utf-8-sig")
    abstract_start = "\\begin{abstract}"
    abstract_end = "\\end{abstract}"
    abstract = section(article, abstract_start, abstract_end)
    i = diff.index(abstract_start) + len(abstract_start)
    j = diff.index(abstract_end, i)
    diff = diff[:i] + "\n{\\color{blue}\n" + abstract[len(abstract_start):].strip() + "\n}\n" + diff[j:]
    start = "\\section{Introduction}"
    end = "\\section{Formal Assignment Model}"
    diff = replace_section(diff, start, end, section(article, start, end))
    start = "\\subsection{Threat Model and Scope}"
    end = "\\subsection{Capacity-Aware Assignment Model}"
    diff = replace_section(diff, start, end, section(article, start, end))
    # Keep the new, restricted image-only selection audit visible in blue.
    selection_start = "\\subsubsection{Image-only Detectability under Message-conditioned Cover Selection}"
    selection_end = "\\subsubsection{Empirical TLS Padding and Record Fragmentation}"
    selection = section(article, selection_start, selection_end).rstrip()
    if selection_start in diff:
        diff = replace_inserted_block(diff, selection_start, selection_end, selection)
    else:
        i = diff.index(selection_end)
        diff = diff[:i] + "{\\color{blue}\n" + selection + "\n}\n\n" + diff[i:]
    security_start = "\\subsubsection{Authenticated Record Protocol and Session Evaluation}"
    security = section(article, security_start, "\\subsubsection{Transformation Stress Test}").rstrip()
    if security_start in diff:
        diff = replace_section(diff, security_start, "\\subsubsection{Transformation Stress Test}", security)
    else:
        raise RuntimeError("security section anchor is missing from the revision diff")
    start = "\\section{Conclusion}"
    end = "\\section*{Acknowledgements}"
    diff = replace_section(diff, start, end, section(article, start, end))

    # Keep newly added formal results visible in the blue-only comparison.
    interval_start = "Because each demand value has an interval of eligible hash values"
    interval_end = "The minimum feasible radius"
    article_interval = section(article, interval_start, interval_end).rstrip()
    interval_anchor = "construction and transmission remain separate costs."
    if interval_start in diff:
        diff = replace_inserted_block(diff, interval_start, interval_end, article_interval)
    else:
        i = diff.index(interval_anchor) + len(interval_anchor)
        diff = diff[:i] + "\n\n{\\color{blue}\n" + article_interval + "\n}\n" + diff[i:]

    old_budget = "For a displacement budget $B\\geq0$"
    new_budget = "{\\color{blue}For an integer displacement budget $B\\in\\{0,\\ldots,255\\}$}"
    malformed_budget = "{\\color{blue}For an integer displacement budget $B\\in\\{0,\\ldots,255\\}}"
    diff = diff.replace(malformed_budget, new_budget)
    diff = diff.replace(old_budget, new_budget)

    recovery_start = "If independence is not justified but each required location"
    recovery_end = "An exploratory registration and reference-retrieval pilot"
    article_recovery = section(article, recovery_start, recovery_end).rstrip()
    if recovery_start in diff:
        diff = replace_inserted_block(diff, recovery_start, recovery_end, article_recovery)
    else:
        recovery_anchor = "change, or error correction is applied."
        i = diff.index(recovery_anchor) + len(recovery_anchor)
        diff = diff[:i] + "\n\n{\\color{blue}\n" + article_recovery + "\n}\n" + diff[i:]

    bibliography_end = "\\end{thebibliography}"
    citations = ["cao2018", "aggarwal1995", "coullard1998", "iwata1998", "kanzariya2025", "weiss2016", "elshoush2021ascii"]
    entries = []
    for key in citations:
        if f"\\bibitem{{{key}}}" in diff:
            continue
        begin = f"\\bibitem{{{key}}}"
        i = article.index(begin)
        candidates = [article.find("\\bibitem{", i + len(begin)), article.find(bibliography_end, i)]
        j = min(x for x in candidates if x >= 0)
        entries.append(article[i:j].strip())
    if entries:
        insertion = "\n{\\color{blue}\n" + "\n\n".join(entries) + "\n}\n\n"
        diff = diff.replace(bibliography_end, insertion + bibliography_end, 1)

    # Preserve the newly corrected extraction, normalization, and serialized
    # record-size descriptions in the reviewer-facing blue-only comparison.
    heldout_start = "\\subsubsection{Held-Out Cross-Corpus Transformation Evaluation}"
    heldout_end = "\\subsubsection{Message-Layer Error Correction}"
    article_heldout = section(article, heldout_start, heldout_end).rstrip()
    old_heldout_start = "\\DIFaddbegin \\subsection{\\DIFadd{Held-Out Cross-Corpus Transformation Evaluation}}"
    if old_heldout_start in diff:
        i = diff.index(old_heldout_start)
        j = diff.index("\\DIFaddend", i) + len("\\DIFaddend")
        diff = diff[:i] + "{\\color{blue}\n" + article_heldout + "\n}" + diff[j:]
    elif heldout_start in diff:
        diff = replace_section(diff, heldout_start, heldout_end, article_heldout)
    else:
        raise RuntimeError("held-out cross-corpus section anchor is missing from revision diff")

    for start, end in (
        ("\\subsubsection{Message-Layer Error Correction}",
         "\\subsubsection{Location Detection Errors and Synchronization}"),
        ("\\subsection{Extraction}", "\\section{Experimental Results}"),
        ("\\subsubsection{Stability-Aware Cost and Lambda Selection}",
         "\\subsubsection{Causal Codebook Ablation}"),
        ("\\subsubsection{Protected Assignment-Record Representation}",
         "\\subsubsection{Message-Length Leakage Through Envelope Size}"),
    ):
        diff = replace_section(diff, start, end, section(article, start, end))

    ai_start = "\\section*{Declaration of generative AI and AI-assisted technologies in the manuscript preparation process}"
    ai_end = "\\begin{thebibliography}"
    if ai_start in article and ai_start in diff:
        diff = replace_section(diff, ai_start, ai_end, section(article, ai_start, ai_end).rstrip())

    if "\\renewcommand{\\DIFdeltex}[1]{}" not in diff:
        diff = diff.replace(
            "\\renewcommand{\\DIFdel}[1]{}",
            "\\renewcommand{\\DIFdel}[1]{}\n\\renewcommand{\\DIFdeltex}[1]{}",
            1,
        )
    DIFF.write_text(diff, encoding="utf-8", newline="")
    print(f"Updated blue-only revision source: {DIFF}")


if __name__ == "__main__":
    main()
