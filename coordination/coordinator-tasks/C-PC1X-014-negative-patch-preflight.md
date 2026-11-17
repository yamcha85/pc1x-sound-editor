# C-PC1X-014 — Negative capability gate for external AI patch preview

Mission v3; coordinator-only. Scope: offline, synthetic, no Android implementation and no MIDI.

## Deliverable
Create a reusable machine-readable set of adversarial patch validation cases for PC1X-037/038. Every proposed mutation of the current 56 candidate parameters must be rejected before any draft/history/serialized bytes change. Unknown IDs, missing OS/algorithm context, claimed PC2 proof, forged capability flags, and mixed valid/invalid batches must fail closed. A read-only snapshot remains importable; a patch requesting write is not.

## Acceptance
1. Cases distinguish JSON parsing/schema validation from capability authorization.
2. Atomic rejection of mixed batches; no partial staged changes.
3. Stable error codes and JSON paths, with no fabricated PC1X range/value.
4. A minimal Python standard-library test checks case uniqueness, nonempty reasons and expected deny outcomes.
5. Publish report and limitations; no device claims.

Codex PC1X-037/038 own Android integration; do not duplicate.
