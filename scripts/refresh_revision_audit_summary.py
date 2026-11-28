"""Refresh dated build/evidence status in the internal revision matrix."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "FHAM_Elsevier_SPIC" / "REVISION_RESPONSE_MATRIX.md"
lines = path.read_text(encoding="utf-8-sig").splitlines()
updates = {
    "This matrix supersedes": "This matrix supersedes the earlier planning checklist. It audits the 19 reviewer comments against the current response, compiled manuscript, supplementary material, and reproducibility evidence. The current revision source is `01_MAIN_MANUSCRIPT/02_REVISION_SOURCE/FHAM_SPIC_article.tex` (57-page PDF, compiled 24 November 2026 at 22:13). The response source is `Response_to_Reviewers_Revision.tex` (9-page PDF, compiled after page references were updated in the requested `Review concern / Response and changes / Locations / Evidence` format); the blue-only comparison is `FHAM_SPIC_article_diff2_review.pdf` (57 pages, current compiled source `FHAM_SPIC_article_diff2.pdf`). The separate five-item `Highlights.txt` file is retained. The cover letter is one page, and Supplementary Material S1 is six pages. The base archive is `05_SUPPLEMENTARY_MATERIAL/FHAM_SPIC_Supplementary_Material_S2_Reproducibility_Artifact_revision_candidate_2026-11-24.zip`. V1 security and endpoint evidence is supplied separately in `FHAM_SPIC_Supplementary_Material_S2_V1_Security_and_Endpoint_Evidence_2026-11-24.zip`; its SHA-256 is recorded in the adjacent `.sha256` file.",
    "| R2.2 Complete-chain security": "| R2.2 Complete-chain security | Addressed with scope limitation | Threat model covers the unchanged image, external authenticated record, cover binding, replay, size/traffic leakage, key provisioning, and synchronization. V1 testing rejects 18,000 protocol mutations, 58,880 altered record bits, and 20,000 altered-message integrity attempts; rollback resistance assumes an external monotonic epoch. Four local endpoint profiles and the grouped reference-TLS comparison achieve held-out AUC 1.00. Image-only classification under message-conditioned cover selection, physical key erasure, and deployment lifecycle remain unmeasured (response pp. 4–5; manuscript §3.3, §5.25, conclusion; companion S2 evidence archive). |",
    "| R3.4 Image-only steganalysis": "| R3.4 Image-only steganalysis | Addressed with scope limitation | Pixel values are invariant for a fixed cover across assignments; message-conditioned cover selection can still change the transmitted-cover distribution. No image-only classifier is reported. Network AUC findings are explicitly separated from image-only detectability (response p. 6; manuscript §3.3, §5.25, and conclusion). |",
    "- Main manuscript:": "- Main manuscript: 57 pages; compiled twice from the current source. The V1 record/session section, table references, and availability statements are present. Build exits successfully; remaining layout warnings do not stop compilation.",
    "- Diff2:": "- Diff2: 57 pages; compiled after synchronizing the abstract, threat model, V1 security/session results, conclusion, and availability statements. Removed text is suppressed; additions are blue. The requested `FHAM_SPIC_article.diff` path contains the PDF; its former raw Git patch is preserved as `FHAM_SPIC_article_source.patch`.",
    "- Supplement S1 and cover letter:": "- Supplement S1 (6 pages), response (9 pages), and cover letter (1 page): source/PDF pairs compiled twice; the response now cites the final manuscript pages and companion evidence archive.",
    "- Supplement S2:": "- Supplement S2: the existing base archive remains intact. A separate 29-entry V1 security-and-endpoint evidence companion is built by `scripts/package_step2_security_update.py`; its SHA-256 sidecar matches the archive. It includes implementation, analysis scripts, manifests, held-out predictions, and trial outputs.",
    "- Cover letter:": "- Cover letter and manuscript availability statements distinguish the base S2 archive from its V1 evidence companion.",
    "1. Image-only steganalysis": "1. Image-only steganalysis under message-conditioned cover selection remains an acknowledged empirical limitation; the paper avoids claiming cover-image security from fixed-cover pixel invariance alone.",
}
for i, line in enumerate(lines):
    for prefix, replacement in updates.items():
        if line.startswith(prefix):
            lines[i] = replacement
            break
for i, line in enumerate(lines):
    if line.startswith("This matrix supersedes"):
        lines[i] = line.replace("compiled 24 November 2026 at 22:13", "compiled on 24 November 2026")
    if line.startswith("- Figures, tables, and algorithms:"):
        lines[i] = line.replace("35 tables", "36 tables").replace("all 56 manuscript pages", "all 57 manuscript pages")
path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(path)
