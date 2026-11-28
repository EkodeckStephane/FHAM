#!/usr/bin/env python3
"""Apply verified phase-2 wording corrections to the local revision sources."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTICLE = ROOT / "submission/SPIC_revision_2026-11/revised/source/FHAM_SPIC_article.tex"
RESPONSE = ROOT / "submission/SPIC_revision_2026-11/review/Response_to_Reviewers_Revision.tex"

changes = [
    (ARTICLE, "Coverless steganography maps message symbols to image-derived locations without modifying the image.",
     "Coverless image steganography can use an unchanged shared image as a hash-location reference while an external protected record carries message-reconstruction data."),
    (ARTICLE, "FHAM is an assignment layer; an external AES-256-GCM record carries reconstruction data.",
     "FHAM is the assignment layer within this architecture."),
    (ARTICLE, "Steganography conceals secret communication within an innocuous carrier \\cite{johnson1998exploring}. In the architecture studied here, sender and receiver share an unchanged image as a hash-location reference, while an external AES-GCM-protected record carries the message-reconstruction information.",
     "Coverless image steganography uses an unchanged shared image as a hash-location reference, while an external AES-GCM-protected record carries message-reconstruction information."),
    (RESPONSE, "The first sentences of the abstract and introduction state that the shared image remains unchanged and serves as a hash-location reference, while reconstruction data are carried in an external protected record. The abstract defines FHAM as an assignment layer.",
     "The abstract now opens by stating that an unchanged shared image serves as a hash-location reference while an external protected record carries reconstruction data. The opening paragraph of the Introduction states the same architecture, and the abstract defines FHAM as an assignment layer."),
    (RESPONSE, "The abstract and introduction identify the shared unchanged image as a hash-location reference and the external AES-256-GCM record as the carrier of reconstruction data. The manuscript defines FHAM's assignment-layer role and distinguishes it from descriptor generation and the surrounding communication protocol.",
     "The opening of the abstract and the Introduction identify the unchanged shared image as a hash-location reference and the external AES-256-GCM record as the carrier of reconstruction data. The Contributions section distinguishes the assignment layer from descriptor generation and the surrounding communication protocol."),
    (RESPONSE, " We clarify the distinction between pixel invariance and image-only detectability in our threat model. The threat model distinguishes pixel invariance from image-only steganalysis and identifies the latter as an unevaluated security question.",
     " We clarify the distinction between pixel invariance and image-only detectability in our threat model."),
    (RESPONSE, ". The abstract and conclusion report the B=2 message-family results: at length 200, feasibility is 100\\% for uniform-byte and printable-ASCII messages, 12.5\\% for templated text, and 0\\% for repeated-byte messages.", ""),
]

for path, old, new in changes:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count == 1:
        path.write_text(text.replace(old, new), encoding="utf-8", newline="")
        print(f"updated {path.relative_to(ROOT)}")
    elif count == 0 and new in text:
        print(f"already updated {path.relative_to(ROOT)}")
    else:
        raise SystemExit(f"Expected one original or an already-applied correction in {path.name}, found {count}: {old[:100]}")
