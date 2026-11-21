# C-PC1X-045 — independent atlas/matrix/Android catalog parity audit

UTC: 2026-11-21T13:37:14.762Z. Scope: read-only structural comparison of three GitHub JSON files via JS; **not** an Android build or real PC1X test.

Sources: `schemas/pc1x-layer-field-atlas-v0.14.json` (main), `evidence/pc1x-edit-allowlist-matrix-v0.14.json` (main), `android/app/src/main/assets/parameter_catalog.json` (`codex/pc1x-android-integrated-review`).

Verified:
- 56 entries in each; all three ID sets unique and equal; 0 missing or duplicated IDs.
- For all 56 IDs, catalog layer-relative offset, decoded width and **four per-layer decoded-body byte ranges** match matrix; relative offset and width also match atlas. 0 mismatches across 56 fields × 5 comparisons. Matrix `projected_offsets[].decoded_body_bytes` is the comparable representation; packed 7-bit transport offsets are **not** interchangeable with decoded-body positions.
- Catalog registry `candidate_count=56`, `writable_count=0`, all 56 `access.mode=candidate_read_only` and `access.can_stage_edit=false`; matrix `general_android_write_allowlist=[]` and `edit_allowed_in_android_general=false` for all 56. Catalog has 27 documentary controls.

**Decision:** independent *structural consistency* PASS for this branch snapshot. This is not approval of physical write, semantic parameter meaning, roundtrip serializer, OS compatibility or UI QA. PC1X-041 is in_progress and owns CI/Android fixes; no edits to its branch. Keep PR #1 draft pending tests and review.

Test method: fetched three JSON blobs with GitHub connector, parsed JSON, compared IDs, candidate offsets and widths, decoded per-layer positions, access flags and counts. No raw dumps, hardware, MIDI or proprietary binary data used.
