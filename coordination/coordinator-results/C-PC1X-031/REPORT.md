# C-PC1X-031 — Preflight trust boundary for external-AI JSON

## Acceptance contract (normative proposal for Android PC1X-038)

External JSON is **untrusted input**, not evidence. Its claimed OS, program identity, parameter types, writable flags, confidence, provenance and compatibility must never override the installed, versioned local registry and evidence allowlist. The local parser must reject malformed JSON, unknown schema versions, duplicate JSON object keys (including nested keys), non-finite numeric values and oversized inputs before interpreting patches. A user-provided snapshot may supply *observed values* only after provenance and context validation, never capabilities.

Stages are distinct:
1. **Parse**: JSON syntax and resource limits only; zero state mutation.
2. **Inspect**: render proposed changes, errors and unsupported IDs, with explicit source='external proposal'; zero state mutation.
3. **Preflight**: validate schema, target Program/layer, OS identity, expected baseline hash/value, typed range/enum, dependencies, duplicate targets and locally verified capability. Reject the *entire patch atomically* if any operation fails. A candidate-only field must be visible but non-editable.
4. **Stage**: create a reversible offline draft only for operations passing the complete local preflight. Never interpret import as user authorization for device operations.
5. **Apply to PC1X**: **not implemented/authorized**; no MIDI TX, SysEx or serialization based on external JSON.

### Negative acceptance matrix

| Case | Required behavior |
|---|---|
| JSON claims `writable: true`, `verified: true` or self-supplied allowlist | Ignore as authority; fail closed against local evidence |
| OS2.02 proposal targeting OS1.01 | Reject as context mismatch; no silent fallback |
| PC2 field reused as PC1X field | Keep read-only until PC1X-specific verification |
| Correct field ID, wrong layer or algorithm | Reject, no coercion to another layer |
| Missing expected value/hash when required by contract | Reject, never blind overwrite |
| Two operations target same field with different values | Reject entire patch |
| Unknown enum, out-of-range value or string instead of number | Reject without conversion |
| One valid operation + one invalid operation | No partial staging or partial apply |
| Duplicate JSON keys, NaN/Infinity, excessive nesting or size | Reject parser input |
| Raw value 0 versus absent/null | Preserve distinction; never infer default |
| Patch requests MIDI/device write | Reject; no transport side effects |
| Unknown field ID | Show as unsupported; do not dynamically create editable controls |

**Current outcome:** allowlist 0/56 means every candidate edit is preview-only and non-stageable as a verified PC1X write. A synthetic editor draft must be explicitly marked synthetic, not proof of hardware editability.

### Integration review gates

PC1X-038 should expose parse/preflight diagnostics without network access; verify atomic rejection, unchanged local state, absence of MIDI TX, no hidden capability promotion, and clean cancel/undo behavior in Android tests. JSON schema validation alone is insufficient because it cannot establish device evidence or the runtime baseline.

**Verification performed:** documentary consistency with mission V3, PC1X-038 task, and C-PC1X-030 evidence boundaries. **Not performed:** Android execution, JSON validator runtime tests, hardware tests, or independent OS binary verification. This document adds no write permission.
