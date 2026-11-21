# C-PC1X-034 — Packed-byte conflict policy for future PC1X editor

## Decision (2026-11-21)
PC1X-034 observed Output Mode and Output Pan changing the same PC2 container byte (50797, layer-relative 229). The PC2 GUI disagreed with reopened Pan state; neither observation proves PC1X editing. Keep both read-only; do not assign masks from isolated XOR differences.

## Fail-closed preflight rules
1. Resolve each patch target against exact device model, OS, Program, layer and algorithm; missing or mismatched context rejects the entire patch.
2. Resolve the target to an evidence-approved writable field **and** a verified bit mask/offset for that exact context. Candidate-only fields reject the patch.
3. Before staging, group all writes by physical byte (not merely parameter ID). If two targets share a byte, reject unless an explicitly documented, context-specific joint codec proves independent masks and the exact combined encoding.
4. For a single masked write, preserve unrelated bits: `newByte = (oldByte & ~mask) | (encodedValue & mask)`. This formula is NOT permission to write; the mask, encoding, byte location, and source value must each be verified.
5. Check all preconditions and every target before modifying any staged data. Reject all on any failure; preserve original snapshot and undo stack.
6. Roundtrip a future codec against independent baseline and modified samples; test reopen/persistence and rollback on PC1X only with specific user permission. PC2 A/B cannot promote allowlist.

## Synthetic conflict vectors (contract, not device evidence)
| Case | Targets | Expected |
| --- | --- | --- |
| A | Output Mode candidate only | reject: unverified capability |
| B | Output Pan candidate only | reject: unverified capability |
| C | Output Mode + Pan, same byte | reject: packed-byte collision |
| D | two different parameter IDs with identical physical byte and unknown masks | reject: packed-byte collision |
| E | two verified disjoint masks but no joint-codec proof | reject: missing joint evidence |
| F | malformed OS or absent algorithm | reject: context mismatch |
| G | one valid operation plus one rejected operation | reject entire patch, no partial staging |
| H | repeated exact target | reject: duplicate target |

## Evidence boundary
This is a **documentary safety contract**; vectors are specified, not executed against Android, PC2 or PC1X. No serializer, allowlist, hardware, MIDI, SysEx or audio change. Keep 0/56 write-enabled until independent evidence is approved.

Source: `coordination/results/PC1X-034/` and `coordination/coordinator-results/C-PC1X-033/REPORT.md`. Android implementation/testing belongs to Codex queue; do not duplicate PC1X-037/038.
