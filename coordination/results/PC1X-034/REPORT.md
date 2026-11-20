# PC1X-034 — isolated PC2 timbre controls

PC2 Manager 1.1, Wine in Docker container `pc2-lab-isolated`: network none, no `/dev/snd`, MIDI simulated. Solar Lead, Algorithm 1, Layer 1, Single Layer Edit, Natural ON, DSP1 2POLE LOWPASS; normalized `abc-A1.pc2` baseline SHA-256 `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d`, 82752 bytes. Each change was isolated against the same baseline; byte offsets zero-based; full-container comparisons were performed.

| PC2 control | GUI before → after | Container | PC2 body | Layer rel | Candidate PC1X L1 | Byte | Reopen and rollback |
|---|---|---:|---:|---:|---:|---|---|
| Output Gain | 12 dB → 18 dB | 50796 | 422 | 228 | 518 | 03 → 02 | 18 dB after reopen; GUI restore 12 dB and full SHA identical |
| Output Mode | Revrs → Fixed | 50797 | 423 | 229 | 519 | CF → C3 | Fixed after reopen; GUI restore Revrs and full SHA identical |
| Playb Mode | Normal → Reverse | 50747 | 373 | 179 | 469 | 00 → 02 | Reverse after reopen; GUI restore Normal and full SHA identical |
| Output Pan | L * → * R | 50797 | 423 | 229 | 519 | CF → DF | Raw byte retained, but reopening displayed L *; behavior ambiguous, no rollback claim |

For every variant exactly the listed one byte changed across the entire container. `observations.json` records hashes and scope; retained PC2 files are local_only. Gain, Output Mode and Playb Mode each have a single isolated pair, persisted UI after reload and byte-identical rollback. Only two sampled values per control: neither complete range nor universal bit mask is established. Output Pan and Mode affect the same byte in these separate tests; XOR values are `10` and `0C`, respectively, not proof of complete masks, independence or stereo semantics. The Pan contradiction is explicitly unresolved.

The PC1X candidate offsets use the previously observed Solar Lead alignment, not a universal formula or PC1X device verification. No MIDI, hardware, firmware, SysEx, sound or PC1X compatibility was tested. Screenshots record the reopened PC2 editor; binaries remain local. No public claim of audio behavior.
