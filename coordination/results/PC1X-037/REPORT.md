# PC1X-037 — typed offline fixture editor

Branch `codex/pc1x-037-typed-editor` builds on the unmerged PC1X-036 review branch. The internal TEST ONLY model adds typed fixture descriptors, numeric/enum validation, layer/dependency checks, revision conflict detection, preview/diff, savepoints, undo/redo and rollback by reusing SyntheticDraftHistory. The existing real OfflineEditSession remains read-only and unchanged: the synthetic session cannot accept Program bytes, registry-provided capabilities, MIDI or export. No real parameter is writable; future proof-gated PC1X serialization is not implemented.

`testDebugUnitTest assembleDebug`: PASS, including synthetic rejection, validation, preview, dependencies, layers, conflict, history and rollback tests. The previously identified unrelated repository Python test failure and lack of Android emulator are documented under PC1X-036. No hardware, installation, firmware or outbound MIDI.
