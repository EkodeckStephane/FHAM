# Phase 6 A7 — Exact-matching substitution on the frozen D-msg candidate cohort

**Status:** analysis plan frozen before its output is calculated. This is a retrospective, exploratory paired analysis, not a preregistered confirmatory experiment.  
**Date frozen:** 2026-11-28  
**Purpose:** estimate the assignment-layer contribution within the existing two-cover, compression, Reed–Solomon, stable-position and V1-record pipeline by replacing only the bounded displacement allowance with exact matching.

## Frozen inputs and scope

- Candidate messages: all 10,000 rows in `results/step2/detection/dmsg_candidates.csv` (2,500 in each frozen message family), not only the 8,000 messages retained for network trials.
- Candidate manifest SHA-256: `fe8c9482aea7f786a4b1f638c0d0a4421e7441a96cac929bfa0c9dc8dbbf7a73`.
- Ordered D-b cover manifest: `results/stability_step1/step1quater/manifest/D_b_images_sha256.csv`; frozen manifest SHA-256: `73d14ff3b9ce16c6668224215491b72a8995b72e4e555c9d1925078b5097ad9f`.
- Codebooks: archived D-b position tables under `results/stability_step1/step1quater/run/robustness_positions/`.
- Message bytes and pair of candidate covers are fixed by the existing candidate manifest. The ordered pair is tried in that order for each 50-byte source segment.
- The analysis is bounded to these 10,000 messages, four family constructions, D-b covers, the declared descriptor/profile, and this archived data. It does not generalize to other corpora or lengths.

## Matched configurations

Both configurations apply zlib level 9 separately to the two 50-byte source segments, Reed–Solomon with the archived `p=10`, `q=5` configuration, the same robustness mask, and the same fallback allowance of at most `floor(0.05 × codeword length)` highest-stability non-robust positions. For each segment, both try the same two preassigned covers in the same order and accept only when the per-block RS erasure allowance is met.

- **A6 proxy (existing):** bounded assignment with `B=4`; outcome is taken from `dmsg_feasibility_all.csv`, which was produced by the frozen D-msg runner.
- **A7:** exact matching with `B=0`; all other assignment parameters and selection rules are unchanged. No threshold, cover pair, descriptor, or candidate is selected from the A7 outcomes.

An instance is feasible only if both segments pass their RS erasure constraints. Every one of the 10,000 candidates remains in the denominator; failure in either segment counts as an end-to-end assignment failure. The primary comparison is candidate-level paired feasibility by family and overall. Secondary outputs give segment feasibility and the exact-selected cover IDs. No image channel transformation is evaluated in this A7 analysis.

## Analysis and stopping rules

The script verifies both manifest hashes and each candidate message SHA-256 before calculation. It emits one row per candidate and family summaries with exact numerator/denominator. It does not tune a parameter, inspect an external test set, open C-geo/F-geo, or alter the frozen protocol or previous outputs. The output is labeled exploratory because this comparison was specified after the D-msg feasibility results existed.

## Clustered uncertainty summary (frozen after exploratory A7 output)

Because repeated candidate IDs may contain the same source message, the raw candidate rate and a distinct-content rate are reported separately. Before calculating uncertainty intervals, the analysis was fixed to collapse by source-message SHA-256, assert that duplicate contents have identical outcomes, and calculate percentile cluster-bootstrap intervals from 10,000 resamples of distinct message hashes within each family (seed `20261128`). These intervals estimate a family-specific, equally weighted distinct-content rate on the fixed D-b catalogue. They do not estimate uncertainty over covers or generalize beyond this catalogue. The candidate-weighted rate remains the point estimate for the frozen generated candidate stream. Script: `scripts/summarize_phase6_A7_uncertainty.py`.

The script is `scripts/run_phase6_A7_exact_substitution.py`. Results are written only under `results/phase6_existing_evidence/`. Any implementation exception, missing input, or hash mismatch stops the run before a summary is accepted.
