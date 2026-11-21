# C-PC1X-041 — Dependency graph integrity (2026-11-21)

Implemented a standalone, read-only graph gate with seven synthetic regression cases for missing edges, duplicate IDs/edges and cycles. Seven equivalent tests were executed locally and passed; the committed test file was not rerun from GitHub.

Read both queues (Codex: 39 tasks; coordinator: 40 tasks). Found **one real cycle** in Codex:
`PC1X-018 -> PC1X-039 -> PC1X-033 -> PC1X-019 -> PC1X-018`.
No missing dependencies or duplicate edges in either queue. The coordinator queue has no cycle.

Root cause: PC1X-019 is an already accepted **static/negative allowlist audit**, not the completed Android editor; requiring PC1X-018 (still pending) for that static deliverable is logically inverted. Corrective planning action: remove only the dependency PC1X-019 -> PC1X-018 while retaining PC1X-019 -> PC1X-013. Do not change statuses or infer real editability. This makes PC1X-018 structurally schedulable but does not resolve its actual hardware evidence blocker.

Use: `python coordination/coordinator-results/C-PC1X-041/graph_gate.py coordination/queue.json` (exit 1 on structural errors); `python -m unittest discover -s coordination/coordinator-results/C-PC1X-041 -p 'test_*.py'`.

CI: combined commit statuses returned no checks, so no CI outcome asserted. No Android, device, MIDI, SysEx or audio tests; allowlist remains 0/56.
