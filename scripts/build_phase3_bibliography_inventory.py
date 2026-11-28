"""Build a traceable inventory of citations in the current revised manuscript."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "submission/SPIC_revision_2026-11/revised/source/FHAM_SPIC_article.tex"
HISTORICAL_AUDIT = ROOT / "references/reference_audit_submission.csv"
OUTPUT = ROOT / "reports/phase3_bibliography_inventory_2026-11-26.csv"

CURRENT_SOURCES: dict[str, tuple[str, str, str]] = {
    "elshoush2021ascii": (
        "CURRENT_PUBLISHER_FULL_TEXT_VERIFIED",
        "https://bit.nkust.edu.tw/~jihmsp/2021/vol12/n2/3.JIHMSP1573.pdf",
        "Journal-hosted full text confirms exact ASCII matching against RGB cover bytes, coordinate/channel position records sent separately, and explicit reuse of a position for repeated characters; direct unchanged-reference architecture precedent, with a different matching and reuse model.",
    ),
    "johnson1998exploring": (
        "CURRENT_PUBLISHER_METADATA_AND_ABSTRACT_VERIFIED",
        "https://ieeexplore.ieee.org/abstract/document/4655281",
        "IEEE Xplore record confirms title, authors, venue, DOI, year, and general steganography scope; contextual background only.",
    ),
    "chan2004hiding": (
        "CURRENT_PUBLISHER_METADATA_AND_ABSTRACT_VERIFIED",
        "https://www.sciencedirect.com/science/article/pii/S003132030300284X",
        "ScienceDirect record confirms title, authors, journal, volume, pages, DOI, and LSB substitution/OPAP scope; supports the conventional-modification example.",
    ),
    "fridrich2012rich": (
        "CURRENT_AUTHOR_FULL_TEXT_AND_INSTITUTIONAL_METADATA_VERIFIED",
        "https://researchconnect.suny.edu/en/publications/rich-models-for-steganalysis-of-digital-images/",
        "Institutional record and author-hosted full text confirm metadata and rich-model image steganalysis scope; supports steganalysis context, not a FHAM detector result.",
    ),
    "xu2016structural": (
        "CURRENT_INSTITUTIONAL_METADATA_AND_ABSTRACT_VERIFIED",
        "https://researchwith.njit.edu/en/publications/structural-design-of-convolutional-neural-networks-for-steganalys/",
        "Institutional record confirms metadata and CNN steganalysis scope; supports general steganalysis context only.",
    ),
    "zhou2015coverless": (
        "CURRENT_PUBLISHER_METADATA_VERIFIED",
        "https://link.springer.com/book/10.1007/978-3-319-27051-7",
        "Springer proceedings record confirms chapter identity and bibliographic metadata; original mapping-based CIS context. Chapter full text was not audited in this pass.",
    ),
    "zheng2018coverless": (
        "CURRENT_PUBLISHER_METADATA_VERIFIED",
        "https://link.springer.com/book/10.1007/978-3-319-63315-2",
        "Springer proceedings record confirms chapter identity and metadata; robust-hash coverless hiding context. Manuscript key says 2018 while cited chapter year is 2017 and requires correction/audit.",
    ),
    "qin2020gan": (
        "CURRENT_PUBLISHER_FULL_TEXT_VERIFIED",
        "https://www.mdpi.com/2227-7390/8/9/1394",
        "MDPI full text confirms GAN-based secret-conditioned image synthesis and its reported capacity/detection experiments; it is generative CIS and not a fixed-cover assignment baseline.",
    ),
    "li2024surf": (
        "CURRENT_PUBLISHER_FULL_TEXT_VERIFIED",
        "https://onlinelibrary.wiley.com/doi/10.1155/2024/5034640",
        "Publisher full text confirms SURF-based image retrieval and dataset/index mapping; relevant to retrieval-based CIS taxonomy, not intra-cover assignment.",
    ),
    "abdulsattar2021": (
        "CURRENT_PUBLISHER_METADATA_AND_ABSTRACT_VERIFIED",
        "https://link.springer.com/article/10.1007/s11042-021-10608-6",
        "Springer record confirms title, authors, year, journal, and DOI; abstract confirms a single-cover hash-to-block location method. Full article not read.",
    ),
    "cao2018": (
        "CURRENT_PUBLISHER_HOST_FULL_TEXT_VERIFIED",
        "https://jit.ndhu.edu.tw/article/download/1735/1743",
        "Journal-hosted full text read; describes multi-block visual-word mapping and synonym/homonym approximate replacement. This is semantic approximation, not numeric tolerance matching.",
    ),
    "aggarwal1995": (
        "CURRENT_INSTITUTIONAL_FULLTEXT_AND_PUBLISHER_METADATA_VERIFIED",
        "https://api.drum.lib.umd.edu/server/api/core/bitstreams/484a5106-286a-481b-a670-ee66d20353ac/content",
        "Full text read from the University of Maryland repository; establishes O(n log m) minimum-cost matching for bitonic-Monge arrays. Iwata et al. describe the tolerance-graph maximum-cardinality application used as the direct antecedent.",
    ),
    "coullard1998": (
        "CURRENT_PUBLISHER_METADATA_AND_SECONDARY_FULLTEXT_DESCRIPTION",
        "https://link.springer.com/article/10.1023/A:1018960924601",
        "Springer metadata/abstract verified. Full text was not accessible; Iwata et al. (1998) explicitly describe Coullard et al.'s convex-loss maximum-cardinality matching and O(sigma*tau) dynamic program.",
    ),
    "iwata1998": (
        "CURRENT_PUBLISHER_FULLTEXT_PREVIEW_VERIFIED",
        "https://www.sciencedirect.com/science/article/abs/pii/S0167637798000170",
        "Publisher article page exposes the model and detailed introduction: scalar tolerance interval, convex deviation loss, Coullard O(sigma*tau) dynamic program, and a narrower linear-time monotone-Monge case; full PDF unavailable.",
    ),
    "kanzariya2025": (
        "CURRENT_PUBLISHER_METADATA_AND_SECONDARY_FULLTEXT_VERIFIED",
        "https://link.springer.com/article/10.1007/s42044-025-00315-y",
        "Springer verifies identity/date/abstract; full PDF read from a secondary host. It describes single-cover overlapping blocks, hash-to-ASCII lookup, location records and exact matching; publisher full-text access unavailable.",
    ),
    "weiss2016": (
        "CURRENT_INSTITUTIONAL_FULLTEXT_VERIFIED",
        "https://eprints.whiterose.ac.uk/id/eprint/98702/15/1-s2.0-S0166218X16301780-main.pdf",
        "Full text read from the University of Leeds repository; nearly-Monge assignment with incompatible partner indices, a related but not identical forbidden-edge pattern.",
    ),
    "rublee2011orb": (
        "CURRENT_PUBLISHER_METADATA_VERIFIED",
        "https://ieeexplore.ieee.org/abstract/document/6126544",
        "IEEE Xplore record confirms title, authors, conference, DOI, year, and abstract; supports the ORB method description.",
    ),
    "liao2022adaptivepayload": (
        "CURRENT_METADATA_CORROBORATED",
        "https://msf-hnu.github.io/publications/",
        "Author-group publication page confirms title/authors/venue; DOI and issue pagination corroborated by indexed records. Full paper not read.",
    ),
    "guo2024diverse": (
        "CURRENT_SECONDARY_METADATA_AND_ABSTRACT_CORROBORATED",
        "https://www.researchgate.net/publication/387357615_Highly_Robust_and_Diverse_Coverless_Image_Steganography_Against_Passive_and_Active_Steganalysis",
        "Metadata and abstract corroborated from an indexed record. It describes SHA-256 hash diversity and retrieval robustness, not the FHAM assignment model; IEEE full text not accessed.",
    ),
    "guo2026capacity": (
        "CURRENT_PUBLISHER_METADATA_AND_ABSTRACT_VERIFIED",
        "https://www.sciencedirect.com/science/article/pii/S0950705126002157",
        "ScienceDirect confirms article metadata and abstract: PZM, stability-aware quantization, and clustering-based index database; publisher full text is access-restricted.",
    ),
    "xiang2025survey": (
        "CURRENT_PUBLISHER_METADATA_AND_ABSTRACT_VERIFIED",
        "https://www.sciencedirect.com/science/article/pii/S0165168424003815",
        "ScienceDirect confirms authors, title, DOI, date, volume, and survey scope; full text not read during this phase.",
    ),
    "li2026mllm": (
        "CURRENT_PROCEEDINGS_METADATA_AND_ABSTRACT_VERIFIED",
        "https://openaccess.thecvf.com/content/CVPR2026F/html/Li_Towards_Universal_and_Lightweight_Coverless_Image_Steganography_with_Multimodal_Large_CVPRF_2026_paper.html",
        "Official CVF page confirms authors, title, proceedings, year, pages, and abstract; paper is a semantic MLLM/generator-based method, not fixed-cover assignment.",
    ),
    "ren2024joint": (
        "CURRENT_PUBLISHER_METADATA_AND_ABSTRACT_VERIFIED",
        "https://link.springer.com/article/10.1186/s42400-024-00299-5",
        "SpringerOpen record confirms title, authors, DOI, and abstract; the method combines StyleGAN semantic mapping with VQGAN transform-domain hiding.",
    ),
    "tan2024review": (
        "CURRENT_PUBLISHER_METADATA_AND_ABSTRACT_VERIFIED",
        "https://www.sciencedirect.com/science/article/abs/pii/S0925231223010688",
        "ScienceDirect confirms review metadata and scope; it covers CIS security, carrier selection, effective capacity, and video robustness.",
    ),
    "zhang2026diffusion": (
        "CURRENT_PUBLISHER_METADATA_VERIFIED",
        "https://www.sciencedirect.com/science/article/pii/S0925231226004674",
        "ScienceDirect confirms review identity and diffusion-based CIS scope; full text not read in this phase.",
    ),
    "rfc7748": (
        "CURRENT_OFFICIAL_STANDARD_METADATA_VERIFIED",
        "https://www.rfc-editor.org/rfc/rfc7748",
        "RFC Editor confirms title, authors, date, and X25519/X448 scope.",
    ),
    "rfc8032": (
        "CURRENT_OFFICIAL_STANDARD_METADATA_VERIFIED",
        "https://www.rfc-editor.org/rfc/rfc8032",
        "RFC Editor confirms title, authors, date, and EdDSA scope.",
    ),
    "rfc5869": (
        "CURRENT_OFFICIAL_STANDARD_METADATA_VERIFIED",
        "https://www.rfc-editor.org/rfc/rfc5869",
        "RFC Editor confirms title, authors, date, and HKDF scope.",
    ),
    "nist80038d": (
        "CURRENT_OFFICIAL_STANDARD_METADATA_VERIFIED",
        "https://csrc.nist.gov/pubs/sp/800/38/d/final",
        "NIST confirms authorship, title, publication date, and GCM/GMAC scope; page notes a revision decision in 2024.",
    ),
    "drapergil2016iscx": (
        "CURRENT_PUBLISHER_METADATA_VERIFIED",
        "https://www.scitepress.org/PublicationsDetail.aspx?ID=cazNsYLjzhw%3D&t=1",
        "SciTePress record confirms authors, title, venue, year, pages, and DOI.",
    ),
    "unbiscx2016": (
        "CURRENT_DATASET_HOST_METADATA_VERIFIED",
        "https://www.unb.ca/cic/datasets/vpn.html",
        "UNB/CIC page confirms dataset name, content, provenance, and the related Draper-Gil citation; cite as a dataset source, not a paper.",
    ),
}


def main() -> None:
    historical: dict[str, dict[str, str]] = {}
    with HISTORICAL_AUDIT.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            historical[row["key"]] = row

    source = MANUSCRIPT.read_text(encoding="utf-8")
    entries = re.findall(
        r"\\bibitem\{([^}]+)\}\s*(.*?)(?=\\bibitem\{|\\end\{thebibliography\})",
        source,
        flags=re.S,
    )

    rows: list[dict[str, str]] = []
    for key, body in entries:
        citation = " ".join(body.split())
        doi_match = re.search(r"https?://doi\.org/([^\s}]+)", citation, flags=re.I)
        doi = doi_match.group(1).rstrip(".,") if doi_match else ""
        year_match = re.search(r"\((19|20)\d{2}\)\.", citation)
        year = year_match.group(0)[1:5] if year_match else ""
        prior = historical.get(key)
        if key == "wysawis2024":
            status = "FULL_TEXT_READ_2026-11-26"
            source_url = "https://link.springer.com/article/10.1007/s11042-025-21128-y"
            note = "Publisher PDF supplied by authors; all 26 pages extracted; relevant model, cloud, experiments, discussion, and security sections inspected."
        elif key in CURRENT_SOURCES:
            status, source_url, note = CURRENT_SOURCES[key]
        elif prior:
            status = "HISTORICAL_AUDIT_ONLY"
            source_url = ""
            note = (
                "Prior metadata check exists in references/reference_audit_submission.csv; "
                "not a current claim-level or full-text audit."
            )
        elif not doi:
            status = "CURRENT_VERIFICATION_REQUIRED_NO_DOI"
            source_url = ""
            note = "Verify proceedings/distributor record and claim relevance from an authoritative source."
        else:
            status = "CURRENT_VERIFICATION_REQUIRED"
            source_url = ""
            note = "No current source-by-source and claim-level verification recorded in this audit."
        rows.append(
            {
                "key": key,
                "year": year,
                "doi": doi,
                "historical_metadata_audit": prior.get("verification_status", "") if prior else "",
                "current_audit_status": status,
                "claim_level_status": "PENDING",
                "verification_source": source_url,
                "citation_text": citation,
                "audit_note": note,
            }
        )

    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"entries={len(rows)} output={OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
