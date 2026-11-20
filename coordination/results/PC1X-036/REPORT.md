# PC1X-036 — Android parameter catalog

Branch delivery: `codex/pc1x-036-parameter-catalog`, pending coordinator review.

The Advanced > PARAMETERS screen loads a reproducible generated asset: all 56 registry candidates, layer 1–4 projections, category/search, details, provenance and read-only state. No candidate is enabled for editing; raw data is UNKNOWN because no Program import is performed. The 27 documentary controls are separate: 5 generic, 22 factory-specific, selected by exact bank and three-digit Program, with no fallback. PC2 observations are not PC1X proof. No MIDI or hardware operation was added.

## Validation

- Android `testDebugUnitTest assembleDebug`: PASS, including 3 catalog tests.
- `python tools/generate_android_parameter_catalog.py --check`: PASS; Python generator coverage checks: PASS.
- Repository Python suite: 268 tests, one failure, `test_ext12_excessive_json_depth_cli_fails_closed` (expected exit 2, got 0). Confirmed identical failure on unmodified baseline commit `0b45c6f`; not introduced by this task. The other 267 tests passed.
- No emulator installed or tablet connected: layout, navigation restoration and accessibility need visual/instrumented verification. No hardware, installation, MIDI output, proprietary binaries or firmware touched.

The branch is not integrated into main due to the outstanding verification limitations.
