# PC1X-065 — Targeted hardware evidence for parameter tracing (P0)
Owner PC1X Next. Depends on PC1X-063. Coordinate with PC1X-064 without editing its branch. Pin 93d0e79a5bde2353a41406fd99541edbabefedcb.
## Goal and strict scope
Resolve only hardware uncertainties that block tracing Program data to parameter consumers. No comprehensive board study, virtual board, emulator, generic hardware inventory or unrelated peripherals. Stop when relevant evidence is exhausted.
## Source leads (verify revision, availability and pages)
https://www.kevinchant.com/kurzweil.html
https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf
https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1_block_diagram_and_cable_connection.pdf
https://www.nxp.com/docs/en/data-sheet/MC68331UM.pdf
https://www.nxp.com/docs/en/data-sheet/MC68331TS.pdf
## Work
1. Identify the specific unresolved address/pointer edges from 063 and latest available 064 findings. Consult only relevant schematic pages and CPU manual sections for CPU, Program ROM/RAM address decoding and sound-engine interface if directly relevant.
2. Cross-check chip-select wiring and firmware initialization only where they can constrain those edges. Distinguish documented wiring, programmed addresses and runtime unknowns; do not infer PC1X from PC1/PC2 or OS1.01 from OS2.02.
3. Test candidate mappings against independent firmware references and negative controls. Prioritize Filter Coarse descriptor-to-consumer provenance. If a small resolver or script is needed for a concrete check, implement only that; otherwise no new framework.
4. Deliver concise evidence table with source pages/revisions, verified constraints, rejected hypotheses, exact remaining blocker and at most two actionable offline follow-ups. Include reproducible checks and tests for any new code; report actual results. No broad research for its own sake.
No proprietary manuals, dumps or disassembly in Git. No physical work, MIDI/SysEx, Program writes, firmware modification, flash or allowlist changes. No unreviewed merge.
