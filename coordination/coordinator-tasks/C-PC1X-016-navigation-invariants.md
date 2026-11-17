# C-PC1X-016 — Navigation coverage invariants (coordinator only)

Mission v3. Validate the C-PC1X-015 navigation contract against the live 56-field atlas using Python stdlib, without assuming PC2 fields are PC1X writable.

## Acceptance
- A repeatable offline test checks atlas ID uniqueness, count agreement, all-candidate read-only policy, primary navigation fallback and non-assertion of unsupported families.
- Negative mutations (count mismatch, missing unclassified fallback, write enablement, duplicate IDs) must fail.
- Record exact test command and limitations; do not touch Codex queue or Android sources, hardware, MIDI, or SysEx.
