"""Package reproducible V1 security and endpoint-observation evidence."""
from __future__ import annotations

import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "FHAM_Elsevier_SPIC" / "05_SUPPLEMENTARY_MATERIAL" / "FHAM_SPIC_Supplementary_Material_S2_V1_Security_and_Endpoint_Evidence_2026-11-28.zip"
FILES = [
    "src/fham/v1.py",
    "scripts/run_step2_security.py",
    "scripts/run_step2_network_capture.py",
    "scripts/analyze_step2_endpoint_detectability.py",
    "scripts/analyze_step2_tls_reference_detectability.py",
    "scripts/audit_step2_nonvpn_reference.py",
    "tests/test_v1_protocol.py",
    "results/step2/security/security_summary.json",
    "results/step2/security/v1_mutation_summary.csv",
    "results/step2/security/v1_mutation_trials.csv",
    "results/step2/security/v1_exhaustive_bit_sweep.csv",
    "results/step2/security/v1_message_integrity_summary.csv",
    "results/step2/security/v1_message_integrity_trials.csv",
    "results/step2/security/v1_replay_restart_rollback.csv",
    "results/step2/security/v1_record_manifest.csv",
    "results/step2/security/v1_i0_i1_size_comparison.csv",
    "results/step2/security/v1_i0_i1_size_summary.csv",
    "results/step2/detection/endpoint_detectability_metadata.json",
    "results/step2/detection/endpoint_detectability_summary.csv",
    "results/step2/detection/endpoint_detectability_test_predictions.csv",
    "results/step2/detection/tls_reference_detectability_metadata.json",
    "results/step2/detection/tls_reference_detectability_summary.csv",
    "results/step2/detection/tls_reference_detectability_test_predictions.csv",
    "results/step2/detection/d1_length_metadata.json",
    "results/step2/detection/d1_length_summary.csv",
    "results/step2/detection/nonvpn_reference_capture_manifest.csv",
    "results/step2/detection/nonvpn_reference_provenance.json",
    "results/step2/detection/full_capture_endpoint_logs.zip",
    "protocols/phase7_cover_selection_leakage_2026-11-28.md",
    "protocols/phase7_cover_selection_leakage_amendment_2026-11-28.md",
    "protocols/phase7_catalogue_identity_classifier_2026-11-28.md",
    "scripts/audit_phase7_cover_selection_leakage.py",
    "scripts/audit_phase7_catalogue_identity_classifier.py",
    "reports/phase7_security_audit_2026-11-28_FR.md",
    "results/phase7_security/cover_selection_leakage_by_family.csv",
    "results/phase7_security/cover_selection_leakage_summary.json",
    "results/phase7_security/cover_selection_input_manifest.json",
    "results/phase7_security/catalogue_identity_classifier.csv",
    "results/phase7_security/catalogue_identity_classifier_summary.json",
    "results/phase7_security/catalogue_identity_classifier_manifest.json",
    "results/step2/detection/dmsg_candidates.csv",
    "results/step2/detection/dmsg_feasibility_all.csv",
    "results/step2/detection/dmsg_selected_2000_per_family.csv.gz",
    "results/stability_step1/step1quater/manifest/D_b_images_sha256.csv",
]
README = """# V1 security, endpoint-observation, and cover-selection evidence

This companion archive provides implementation, analysis scripts, and trial-level evidence for the V1 authenticated-record and network-observation results reported in the revised manuscript and Supplementary Material S1.

Security outputs cover protocol mutations, altered record bits, message-integrity attempts, replay/restart/rollback trials, and record-size comparisons. Transport outputs cover four local TCP/TLS endpoint profiles and a grouped comparison with the available TLS reference corpus. Endpoint measurements are socket/TLS observations, not packet-capture results.

The held-out AUC of 1.00 applies to the specified local endpoint profiles. A separate classifier against captured NonVPN TLS traffic reached mean AUC 0.976 for the strongest tested size-sequence features; this is specific to the 2016 corpus and measured FHAM transport profile. The exploratory catalogue-ID classifier reached pooled AUC 0.562 on the fixed D-b/D-msg cohort against fair choices from the same pairs. This detects selection bias in that restricted setting; it is not general pixel-based image steganalysis. Replay and rollback findings assume an external monotonic epoch. The sender's nonce uniqueness tracking is process-local; production session/key lifecycle, physical key zeroization, and identity provisioning are not established by the prototype.

Reproduction entry points: `scripts/run_step2_security.py`, `scripts/analyze_step2_endpoint_detectability.py`, `scripts/analyze_step2_tls_reference_detectability.py`, `scripts/audit_phase7_cover_selection_leakage.py`, and `scripts/audit_phase7_catalogue_identity_classifier.py`. The frozen selector audit inputs are included. The protocol regression suite is `tests/test_v1_protocol.py`. Third-party raw capture payloads and catalogue images are not redistributed.
"""

def main() -> None:
    missing = [name for name in FILES if not (ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing evidence files: " + ", ".join(missing))
    DEST.parent.mkdir(parents=True, exist_ok=True)
    temp = DEST.with_name(DEST.stem + ".tmp.zip")
    with ZipFile(temp, "w", ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zf:
        zf.writestr("README.md", README)
        for name in FILES:
            zf.write(ROOT / name, f"evidence/{name}")
    temp.replace(DEST)
    digest = hashlib.sha256(DEST.read_bytes()).hexdigest()
    DEST.with_suffix(DEST.suffix + ".sha256").write_text(f"{digest}  {DEST.name}\n", encoding="ascii")
    print(f"archive={DEST}\nentries={len(FILES)+1}\nbytes={DEST.stat().st_size}\nsha256={digest}")

if __name__ == "__main__":
    main()
