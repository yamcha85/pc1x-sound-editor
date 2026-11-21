# C-PC1X-033 — PC2 A/B evidence boundary and shared-byte regression

Reviewed PC1X-034 observations (PC2 Manager 1.1, Solar Lead algorithm 1/layer 1). Eleven arithmetic checks executed in JavaScript: 3 records × (container→body, body→layer, layer→PC1X candidate offset) plus two XOR checks. All passed. This verifies internal arithmetic only, **not** source-file hashes, GUI behavior, PC1X compatibility or writing.

- Gain 12→18 dB: PC2 container 50796, layer-relative 228, candidate PC1X L1 518, 03→02; persisted and rollback reported.
- Output Mode Revrs→Fixed: container 50797, relative 229, candidate 519, CF→C3 (XOR 0C); persisted and rollback reported.
- Playback Normal→Reverse: container 50747, relative 179, candidate 469, 00→02; persisted and rollback reported.
- Pan L *→* R: container 50797, relative 229, candidate 519, CF→DF (XOR 10); **reopened GUI disagrees** and rollback not demonstrated.

**Editor requirement:** keep all four PC2 observations labeled candidate/read-only. Output Mode and Pan share byte 50797: do not infer independent bitfields, masks, enum ranges or valid combination. A future serializer must preserve unrelated bits, reject ambiguous overlapping writes and require PC1X/OS-specific evidence. Do not promote any of these to the PC1X write allowlist (0/56). No device/MIDI/audio tests.

Source: coordination/results/PC1X-034/{REPORT.md,observations.json}. Test execution: 11 JS arithmetic assertions in coordinator session; no CI execution claimed.
