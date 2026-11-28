#!/usr/bin/env python3
"""Build a reviewer-response audit matrix from the frozen revision package."""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "submission/SPIC_revision_2026-11"
RESP = REV / "review/Response_to_Reviewers_Revision.tex"

ASSESSMENTS = {
"R1.1": ("RESOLVED", "Article reports source, protected-record, AES-GCM baseline and shaped-record sizes for stated profiles. Confirm serializers and denominators in later evidence audit."),
"R1.2": ("PARTIALLY RESOLVED", "Message-family multiplicity and record-size ratios are reported, but no explicit effective-communication-efficiency metric combining source payload and all transmitted overhead is identified; verify whether existing tables suffice or add a clearly defined ratio."),
"R1.3": ("RESOLVED", "Conclusion and geometric sections state the shared canonical-cover assumption and report two cohorts. Preserve transformation-specific failure rates and do not generalize synchronization."),
"R1.4": ("RESOLVED", "The manuscript cites the multi-image payload-allocation paper as adjacent work; the response explicitly excludes the two screen-shooting watermark papers and FAMM because their tasks do not address FHAM. DOI/title accuracy remains for phase 3."),
"R2.1": ("PARTIALLY RESOLVED", "The introduction and related work now explain the exact-match bottleneck and research gap. Whether the gap is original against prior assignment/matching work remains unverified until phase 3."),
"R2.2": ("PARTIALLY RESOLVED", "The manuscript distinguishes record, session, endpoint transport, and image-only concerns, and states trust assumptions. Image-only detectability under message-conditioned cover selection remains unmeasured; security counts require evidence-level audit in later phases."),
"R2.3": ("RESOLVED", "The abstract and opening paragraph disclose the unchanged reference image and external protected record. Phase-2 correction moved the architecture statement to the first sentence of both."),
"R2.4": ("RESOLVED", "The manuscript defines assignment feasibility separately from exact-message recovery and gives a held-out cross-corpus example. Reconcile the 735/57,888 denominator with raw evidence later."),
"R3.1": ("RESOLVED", "Layer responsibilities are now stated at the beginning of the abstract and Introduction and in the Contributions section; the response location wording was aligned."),
"R3.2": ("RESOLVED", "The paper gives a value-aggregated flow graph size, edge bound, max-flow feasibility option, solver complexity and timing comparison. The specialized interval algorithm requested in the director prompt is a later mathematical/SOTA task, not a blocker to this reviewer comment."),
"R3.3": ("RESOLVED", "Both suggested feature-learning papers are cited as contextual, task-specific work; the manuscript explicitly says transfer to FHAM is unmeasured. Verify citation metadata and retain this scope caveat."),
"R3.4": ("PARTIALLY RESOLVED", "The text separates fixed-image pixel invariance from message-conditioned cover-selection bias and labels image-only detectability unmeasured. This is transparent discussion, but the requested empirical security assessment is still absent."),
"R3.5": ("NOT APPLICABLE — SCIENTIFICALLY JUSTIFIED", "The response declines the proactive watermark/deepfake paper as evidence for FHAM image-only steganalysis and states the remaining unmeasured question. Remove a redundant repeated sentence in this response."),
"R3.6": ("PARTIALLY RESOLVED", "The paper derives per-location thresholds under independence and reports a closed-gallery 8/8 cover-retrieval pilot plus message recovery. It does not measure per-location keypoint recall/correspondence success over a representative independent set; state the distinction explicitly."),
"R3.7": ("RESOLVED", "The abstract and conclusion state all four message-family outcomes at length 200. The duplicated sentence in the response was removed."),
"R3.8": ("PARTIALLY RESOLVED", "Three chaotic multimedia-encryption references and a short contextual paragraph were added, with AES-GCM still identified as the evaluated record protection. No record-specific comparison is performed; verify the references and keep the claim limited to context."),
"R3.9": ("RESOLVED", "The manuscript reports the sampled lambda grid, development/validation separation, transfer results and fixed-lambda distribution-shift limitation. Statistical and parameter-selection validity remain for later audit."),
"R3.10": ("RESOLVED", "The manuscript defines the detected-location graph, explains how omissions and false detections alter it, and distinguishes graph feasibility from original-record decoding and correspondence."),
"R3.11": ("RESOLVED", "Related work distinguishes retrieval, multi-cover allocation, single-cover mapping, and generated carriers, then states FHAM's single-fixed-cover scope."),
}


def macro_arg(text: str, macro: str) -> str:
    m = re.search(re.escape(macro) + r"\s*\{", text)
    if not m: return ""
    start, depth = m.end(), 1
    for i in range(start, len(text)):
        if text[i] == "{": depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0: return " ".join(text[start:i].split())
    return ""


def main() -> None:
    response = RESP.read_text(encoding="utf-8")
    chunks = re.split(r"(?=\\subsection\*\{R[123]\.\d+)", response)
    rows = []
    for chunk in chunks:
        head = re.match(r"\\subsection\*\{(R[123]\.\d+)[^}]*\}", chunk)
        if not head: continue
        rid = head.group(1)
        comment = macro_arg(chunk, r"\revcomment")
        answer = macro_arg(chunk, r"\responsechanges")
        location = macro_arg(chunk, r"\locations")
        evidence = macro_arg(chunk, r"\evidence")
        status, finding = ASSESSMENTS[rid]
        rows.append({
            "id": rid,
            "reviewer_comment_verbatim": comment,
            "current_response": answer,
            "claimed_manuscript_location": location,
            "claimed_evidence": evidence,
            "phase2_independent_status": status,
            "phase2_audit_finding_and_required_action": finding,
        })
    assert len(rows) == 19, f"Expected 19 reviewer points, found {len(rows)}"
    out = ROOT / "reports/phase2_reviewer_response_audit_2026-11-26.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    print(f"reviewer_points={len(rows)} output={out}")
    for status in sorted({r["phase2_independent_status"] for r in rows}):
        print(f"{status}={sum(r['phase2_independent_status']==status for r in rows)}")


if __name__ == "__main__": main()
