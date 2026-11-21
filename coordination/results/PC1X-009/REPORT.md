# PC1X-009 — Algorithm 1 / 2 / 3 in PC2 Manager

PC2 Manager 1.1, Wine in network-isolated container, no `/dev/snd`, simulated MIDI. Solar Lead layer 1, Single Layer Edit, Natural ON, baseline A1 copied from the previously normalized file; baseline SHA-256 `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d`, 82752 bytes. Both alternatives were produced independently from copies of this baseline, saved and reopened in the editor. No PC1X or firmware was touched.

- Algorithm 1 displayed `PITCH → 2POLE LOWPASS → AMP`; the combined block exposed Frequency DSP1 and Resonance DSP2 pages.
- Algorithm 2 reopened as `PITCH → LOPASS → SHAPER → AMP`. DSP1 page: Frequency (LOPASS); DSP2 page: Amount (SHAPER). Full-file A1→2 changes: file 50748 `01→02` (layer +180), 50751 `02→0F` (+183), 50795 `05→07` (+227); no other byte changed. SHA-256 `8c71fbd2cdb92cdacfe844857989dbb2063e44d873a20641eb91020fb0837f9b`.
- Algorithm 3 exists and reopened with `PITCH`, `LOPASS`, `AMP L*`, `AMP` and the visible branching in the screenshot. DSP1 page: Frequency (LOPASS); DSP2 page: Amplification (AMP L*). Full-file A1→3 changes: 50748 `01→03` (+180), 50751 `02→0F` (+183), 50767 `13→20` (+199), 50795 `05→07` (+227); no other byte changed. SHA-256 `dd5950ec216bfd7b29ea059f15acb2771cfdeb49748071e921cc1c78a5f7e29a`.

Returning either variant to Algorithm 1 via GUI restored 2POLE LOWPASS but reset Clipping to None; after manually returning Clipping to Medium both saved files had identical SHA-256 `f31deed07ca9b0c73453c03d97ac904b3843b198f8e280d0ed7ab0452e33abcf`, **not baseline-identical**. Full diff vs A1: 50767 `13→3C` (+199) and 50795 `05→01` (+227). No raw byte was patched to force identity; the remaining difference and any further GUI restoration path remain unresolved.

These are contextual PC2 observations, not universal algorithm IDs, byte masks, PC1X sound engine proof, or write authorization. Binary variants and baseline remain local only; screenshots, hashes and complete diffs are provided. Offsets: PC2 body `file−50374`, layer relative `body−194`; PC1X projection, where applicable, is merely a previously observed Solar Lead candidate, not proven here.
