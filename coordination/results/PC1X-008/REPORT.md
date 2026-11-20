# PC1X-008 — read-only original backup audit

Identified an existing locally authorized Solar Lead User 001 research backup by matching its SHA-256 to the previously documented PC1X Next lab baseline. Instrument OS 1.01 is reported in that evidence, not inferred from file bytes. The proprietary input remains local; no payload, names, raw values or user paths are published.

The unchanged input hash before/after is `44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893`. Viewer validated one 1419-byte frame, observed header/form and packed-data checksum, name presence, 1218-byte body and four candidate layers. `validate_pc1x_next_os101.py` and `inspect_pc1x_program_layers.py` agree on checksum, decoded size and layer count. All 56 atlas candidate raw rows in each of 4 layers were checked against decoded slices: 224 comparisons, zero mismatches. Candidate bytes are not promoted to sound semantics or write permission.

**Independence limit:** the viewer and both legacy tools share the same low-level decoder; agreement checks their integration and projections, not an independent packing implementation or physical device semantics. OS 2.02 and other Programs remain unverified.

Synthetic regressions: `test_pc1x_viewer.py` 6 PASS including invalid/truncated/multiple/checksum cases; `test_shared_codec_vectors.py` 1 PASS; `test_pc1x_backup_metadata.py` 1 PASS for four-layer comparison, hash guard and input immutability. The new harness accepts an explicit input path and expected hash and returns metadata only. No new hardware, MIDI, firmware or audio test.
