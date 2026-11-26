# PC1X-060 — code review, 2026-11-26

Reviewed pinned e4aafefbd2465f27cd2d4fab9a5b1da87158f356, task, report, manifest, semantic.py and depth_followup.py diff. Decision: corrections required before integration; retain PC2 findings as contextual read-only hypotheses. PC1X-067 already owns consolidation; do not duplicate its work or merge this branch separately.

## Findings for PC1X-067

1. `depth_followup.verify` constructs output filenames from ledger sample IDs and reads archive/screenshot paths without containment checks. Absolute paths, traversal, symlinks and duplicate IDs can escape scratch or overwrite input. Validate all paths and IDs before any writes, reject collisions, and use a separate temporary output directory. Apply the same guard to baseline and restores. CLI's check on the ledger parent alone is insufficient. Add synthetic traversal, symlink, duplicate ID and input-preservation regressions.
2. `depth_followup.verify` builds dictionaries keyed by signed code; repeated codes with inconsistent labels silently overwrite earlier values in the reflected/sign summary. Reject conflicting labels or report explicit contradictions before computing agreement. Add a synthetic duplicate-code conflict test; ensure a contradictory case cannot yield a perfect reflected score.
3. `semantic.independent_points` deduplicates by body hash and label, but distinct bodies with identical code/label count repeatedly toward support. Preserve capture counts separately from distinct semantic observations; report unique code/value support and independent group count so repeated captures do not inflate semantic confidence. Add repeated-code regression. The existing group/body leakage guard is useful and must be retained.
4. The reported 28 isolated pairs and 12/12 reflections are PC2 Manager 1.1, one Program and context; two cross-field sweeps are not independent PC1X validation. Keep fit_only and zero writable fields. No promotion of OS1.01 or OS2.02 semantics.

## Verification scope

Static source review only. Manifest reports 26 focused tests passed and 320/321 full tests, not independently rerun. No PR-triggered workflow runs returned for pinned commit. Private ledger not accessed. Re-run focused/full suites on current consolidated base (including PC1X-056 fix), verify manifest hashes and report exact outcomes before acceptance. No hardware, MIDI, or Android changes performed.
