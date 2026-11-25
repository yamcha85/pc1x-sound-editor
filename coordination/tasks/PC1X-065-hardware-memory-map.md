# PC1X-065 — Hardware-backed Memory Map & Virtual Board (P0)
Owner PC1X Next. Depends on PC1X-063; coordinate with PC1X-064 without editing its in-progress branch. Pin 93d0e79a5bde2353a41406fd99541edbabefedcb.
## Goal
Use hardware documentation to resolve firmware address mapping, object provenance and CPU-to-sound-engine interfaces. Deliver a reusable offline board model, not a speculative full emulator.
## Sources to verify
https://www.kevinchant.com/kurzweil.html
https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf
https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1_block_diagram_and_cable_connection.pdf
https://www.nxp.com/docs/en/data-sheet/MC68331UM.pdf
https://www.nxp.com/docs/en/data-sheet/MC68331TS.pdf
Find exact PC1X schematic and CPU32 reference via these indexes or manufacturer sources. Verify availability, document revision, board revision and page references; links are leads, not verified contents. PC1/PC2 references are comparative only. Do not upload manuals or proprietary diagrams.
## Work
1. Build evidence-backed board inventory: CPU, RAM, flash/ROM, sample memory, DSP/custom chips, bus widths, address lines, chip-select wiring, reset/boot configuration, interrupts and peripheral interfaces. Record unknowns and board revision.
2. Decode MC68331 SIM chip-select configuration, reset defaults, base/mask, bus width and address decoding from manuals and local OS2.02 initialization code. Distinguish schematic connectivity from firmware-programmed addresses and runtime state; never assume reset path is present in update.
3. Reconcile the map with PC1X-063 code blocks, absolute references and A5-relative objects. Identify candidate RAM regions, loader/copy destinations and sound-engine interface; test independent references and alternative mappings, not just matches used to fit.
4. Implement original machine-readable board-map schema and offline resolver (address ranges, access width, aliases, evidence, conflicts, unknown regions). Add synthetic tests for overlaps, wrong revision, unmapped access, chip-select masks and unsupported runtime configuration. Fail closed on uncertainty.
5. If evidence permits, implement a minimal offline synthetic CPU32 bus model for memory-map validation, with unmapped/MMIO accesses trapped, no real device interaction. Do not invent DSP behavior or claim full emulation. Use it to propose concrete next provenance checks for Filter Coarse and algorithm dispatch.
6. Publish a handoff to PC1X-064 with verified regions and constraints; if 064 already submitted, compare its findings without rewriting its branch. Rank at most two next offline checks.
## Acceptance
Executable resolver, schema, original synthetic fixtures, focused/full test results, source citations with pages/revisions, aggregate report and manifest. Distinguish documented, firmware-corroborated and hypothetical mappings; zero new verified regions acceptable if sources insufficient. No proprietary binaries, dumps, diagrams or disassembly in Git. No hardware opening, physical tests, MIDI/SysEx, firmware modification, flash, Program writes or allowlist changes. No unreviewed merge.
