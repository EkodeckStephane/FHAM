"""Build a claim-to-source audit for every reference in the revised manuscript."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "reports/phase3_bibliography_inventory_2026-11-26.csv"
OUT = ROOT / "reports/phase3_claim_source_crosswalk_2026-11-27.csv"

# Assessments are deliberately conservative: bibliographic identity is not
# treated as proof that a source supports a manuscript claim.
ASSESSMENTS = {
    "elshoush2021ascii": ("Unmodified image reference, exact ASCII byte matching, and separate position-array transmission", "FULL_TEXT_SUPPORTS_DIRECT_ARCHITECTURAL_PRECEDENT", "Matches raw RGB bytes exactly and permits location reuse; it does not use descriptor-derived hashes or bounded injective minimum-residual assignment."),
    "johnson1998exploring": ("Foundational definition/background of steganography", "SUPPORTS_GENERAL_CONTEXT", "Not cited in body; remove from reference list or cite where needed."),
    "rublee2011orb": ("ORB keypoint and binary descriptor method", "SUPPORTS_METHOD_DESCRIPTION", "Does not validate the synchronization success rate; that requires experiment data."),
    "chan2004hiding": ("LSB substitution as a conventional pixel-modification example", "SUPPORTS_GENERAL_CONTEXT", "The citation supports the example, not every broad detectability statement."),
    "fridrich2012rich": ("Rich-model image steganalysis", "SUPPORTS_GENERAL_CONTEXT", "Does not substantiate FHAM image-only detectability results."),
    "xu2016structural": ("CNN steganalysis", "SUPPORTS_GENERAL_CONTEXT", "Does not substantiate FHAM image-only detectability results."),
    "zhou2015coverless": ("Early retrieval-based CIS and hash-segment selection", "SUPPORTS_TAXONOMY", "Publisher abstract/metadata only in this pass; use exact claims sparingly."),
    "zheng2018coverless": ("SIFT robust-hash mapping and image-database retrieval", "SUPPORTS_TAXONOMY", "Bibliographic publication year is 2017, not 2018; correct displayed year if any."),
    "wysawis2024": ("Block-level category/rank CIS and cloud location transfer", "FULL_TEXT_SUPPORTS_COMPARISON", "Full text read; keep published system configuration distinct from reimplemented core."),
    "abdulsattar2021": ("Single-cover hash-to-ASCII block lookup and unique locations", "SUPPORTS_DIRECT_PRECEDENT_AT_ABSTRACT_LEVEL", "Full text not verified; current detailed numerical/algorithmic assertions remain unsupported here."),
    "cao2018": ("Multi-block visual-word mapping with semantic approximate replacement", "FULL_TEXT_SUPPORTS_ADJACENT_APPROXIMATION_PRIOR_ART", "Synonym/homonym substitution is not numeric bounded residual matching, but broad approximation claims are precluded."),
    "aggarwal1995": ("Minimum-cost matching for bitonic-Monge arrays", "FULL_TEXT_SUPPORTS_SPECIALIZED_ALGORITHMIC_PRIOR_ART", "Its algorithm is applied to the tolerance-graph maximum-cardinality convex-loss problem in Iwata et al.; FHAM does not implement or benchmark this family."),
    "coullard1998": ("Tolerance-constrained selective assembly with weighted convex-loss matching", "SUPPORTS_DIRECT_MATHEMATICAL_PRIOR_ART_VIA_IWATA_DESCRIPTION", "Springer full text inaccessible in this pass; detailed convex-loss model and O(sigma*tau) DP reported by Iwata et al."),
    "iwata1998": ("Scalar tolerance matching with convex deviation loss; specialized Monge algorithm", "FULL_PUBLISHER_PREVIEW_SUPPORTS_DIRECT_MODEL_PRIOR_ART", "Publisher preview exposes detailed introduction but not full PDF; linear-time result is only a narrower monotone-Monge case."),
    "kanzariya2025": ("Single-cover overlapping hash-to-ASCII mapping and position records", "SUPPORTS_DIRECT_CIS_PRECEDENT_FROM_SECONDARY_FULLTEXT", "Publisher metadata verified and secondary-host full text read; publisher full text inaccessible. Mapping described is exact, not bounded numeric residual."),
    "weiss2016": ("Nearly-Monge assignment with incompatible partner indices", "INSTITUTIONAL_FULL_TEXT_SUPPORTS_RELATED_ALGORITHMIC_CONTEXT", "Forbidden-edge pattern and assumptions differ from FHAM's band-complement graph."),
    "qin2020gan": ("GAN-based secret-conditioned image synthesis", "SUPPORTS_GENERATIVE_CIS_TAXONOMY", "Full text read; does not support a mapping/retrieval description."),
    "tan2024review": ("CIS survey taxonomy and evaluation dimensions", "SUPPORTS_REVIEW_CONTEXT", "Abstract/metadata scope only; avoid attributing detailed taxonomy absent full-text check."),
    "li2024surf": ("SURF image retrieval and catalogue-based coverless hiding", "FULL_TEXT_SUPPORTS_RETRIEVAL_TAXONOMY", "Not a fixed-cover intra-cover assignment comparator."),
    "guo2024diverse": ("Hash diversity and passive/active steganalysis in CIS", "PARTIAL_ABSTRACT_SUPPORT", "Secondary abstract only; reported results are not independently verified; prefer publisher source/full text."),
    "ren2024joint": ("Joint semantic mapping and transform-domain hiding", "SUPPORTS_HYBRID_CIS_TAXONOMY", "Supports the described architecture only; not a FHAM baseline."),
    "guo2026capacity": ("Stability-aware quantization and catalogue clustering", "PARTIAL_PUBLISHER_ABSTRACT_SUPPORT", "Publisher metadata/abstract only; performance claims need full text and conditions."),
    "xiang2025survey": ("Recent CIS survey and field-level evaluation themes", "PARTIAL_PUBLISHER_ABSTRACT_SUPPORT", "Metadata/abstract only in this pass; no detailed claim attribution."),
    "zhang2026diffusion": ("Review of diffusion-based generative CIS", "SUPPORTS_GENERATIVE_TAXONOMY", "Metadata only; manuscript should limit claim to review scope."),
    "li2026mllm": ("MLLM-assisted semantic mapping with image generators", "SUPPORTS_RECENT_GENERATIVE_TAXONOMY", "Official proceedings abstract; no performance comparison with FHAM."),
    "liao2022adaptivepayload": ("Payload distribution among multiple images using texture features", "SUPPORTS_ADJACENT_ALLOCATION_CONTEXT", "Not a direct one-cover assignment baseline; full paper still needed for detailed comparison."),
    "rfc7748": ("X25519 key agreement standard", "SUPPORTS_PROTOCOL_PRIMITIVE", "Standards source; not peer-reviewed CIS literature."),
    "rfc8032": ("EdDSA signature standard", "SUPPORTS_PROTOCOL_PRIMITIVE", "Standards source; not peer-reviewed CIS literature."),
    "rfc5869": ("HKDF specification", "SUPPORTS_PROTOCOL_PRIMITIVE", "Standards source; not peer-reviewed CIS literature."),
    "nist80038d": ("GCM/GMAC specification", "SUPPORTS_PROTOCOL_PRIMITIVE", "NIST standard; does not itself validate this implementation."),
    "drapergil2016iscx": ("Encrypted/VPN traffic feature methodology", "SUPPORTS_TRAFFIC_METHOD_CONTEXT", "Does not validate FHAM transport detectability experiments."),
    "unbiscx2016": ("ISCXVPN2016 dataset provenance", "SUPPORTS_DATASET_PROVENANCE", "Dataset source, not a research paper; cite for dataset provenance only."),
}

def main() -> None:
    with INVENTORY.open(encoding="utf-8-sig", newline="") as f:
        refs = list(csv.DictReader(f))
    rows = []
    for ref in refs:
        claim, fit, caveat = ASSESSMENTS[ref["key"]]
        rows.append({
            "key": ref["key"], "doi": ref["doi"], "manuscript_claim_or_use": claim,
            "source_fit": fit, "verification_source": ref["verification_source"],
            "evidence_level": ref["current_audit_status"], "residual_issue": caveat,
        })
    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    # Keep the main bibliography inventory synchronized with this review.
    by_key = {r["key"]: r["source_fit"] for r in rows}
    for ref in refs:
        ref["claim_level_status"] = by_key[ref["key"]]
    with INVENTORY.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(refs[0]))
        w.writeheader(); w.writerows(refs)
    print(f"rows={len(rows)} output={OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
