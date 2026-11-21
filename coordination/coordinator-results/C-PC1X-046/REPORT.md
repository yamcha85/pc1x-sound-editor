# C-PC1X-046 — audit machine-readable semantic coverage

UTC: 2026-11-21T14:40:12.609Z. Independent read-only JavaScript audit of `schemas/pc1x-layer-field-atlas-v0.14.json` on main, 56 entries. No hardware, MIDI, Android build or PC2 GUI tests.

## Exact field-presence results

| Field | Present of 56 |
|---|---:|
| id / relative_offset / width_bytes / number_type | 56 each |
| field_role | 55 |
| semantics_pc2 / semantics_pc1x_os101 / semantics_pc1x_os202 / evidence_levels | 56 each |
| endian | 2 |
| bit_width | 1 |
| unit / range / default / algorithm / dependencies / valid_write_range | 0 each |

Presence is **not** semantic validation. In particular 56/56 PC1X OS2.02 descriptions contain unknown/candidate/unverified terminology, while 21/56 OS1.01 descriptions contain one of those qualifiers; these are text-based indicators, not an exhaustive evidence classification. There are numerous nonstandard field-specific evidence keys and observations; the absence of a canonical key **does not prove the information is unavailable** elsewhere.

## Engineering consequence

Structural parity with Android (C-PC1X-045) is not sufficient for a generic typed editor or external AI recipe: machine-readable unit, domain/range/enum, algorithm applicability, dependency and per-OS capability remain unspecified at the common atlas level. The app must not infer values or expose editable sliders from raw byte widths, PC2 samples or narrative prose. Keep 56 read-only, 0 write-allowlist.

## Proposed coordinator-only next step

Define a **non-destructive, additive, versioned semantic-contract schema** that supports `unknown` and per-OS/per-algorithm applicability, evidence references, unit/domain and dependency metadata without pretending to know their values. Validate synthetic positive and negative JSON examples independently. Do not edit Codex Android branch or synthesize a real-PC1X range. Only after review propose Android adoption to Codex.

Method: parsed atlas JSON, counted key presence per field and tested narrative uncertainty markers. No unpublished raw material accessed.
