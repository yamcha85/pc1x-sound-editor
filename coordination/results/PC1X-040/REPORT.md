# PC1X-040 — Android integration candidate

Single branch `codex/pc1x-android-integrated-review`; main base `e9ff69d3f17eb9efddd83d7e2b768d8b3cb986ca`; source/test commit `2cfc5a2a4142e44a1ae9b1f91c83753c1e7b933d` (the delivery commit containing this report is recorded in queue.json). The existing 036 → 037 → 038 integration was updated by a normal merge of current main, without conflicts, force-push or changes to main's app; historical branches are retained. The final diff is available via GitHub compare against main. Prior 014/015 tablet QA commits are included; source changes preserve existing app functions. Coordinator review and acceptance remain pending; no merge performed.

## Checks

- `gradlew testDebugUnitTest assembleDebug assembleDebugAndroidTest`: PASS. Catalog parser 3 JVM tests, TEST_ONLY editor 2, external JSON preview 7; all pass.
- `python tools/generate_android_parameter_catalog.py --check`: PASS; catalog generation test PASS. Android negative JSON cases pass in JVM tests.
- Full Python repository suite: 272 tests, 269 pass, 3 fail. The affected tests and both queue JSON files are byte-identical to main (`git diff --quiet`):
  1. `test_coordination_queue...` rejects P0 because it requires priority >=1. PC1X-040 is explicitly P0; its priority has not been changed.
  2. `test_coordinator_queue...` requires `coordinator-tasks/` paths, while seven coordinator-owned records point to review/results paths; coordinator queue was not edited.
  3. `test_ext12_excessive_json_depth_cli_fails_closed` expects exit 2; Windows Python 3.12.14 `json.loads` accepts the 2000-level array and the Python CLI returns exit 0 with status invalid and can_apply false. Android parser rejects nesting >32.
- Fresh physical-tablet test on this revision was not performed: wireless ADB disconnected during test APK installation. Previous physical landscape/portrait and synthetic tests are documented under PC1X-014/015/038; new search/layer instrumentation remains unexecuted. No new hardware-PC1X or MIDI test. No unsupported UI completion claimed.

## Safety and provenance

56/56 candidate parameters remain read-only; 0 writable. `SyntheticTypedEditor` is used only by its own test fixtures, and no production caller or real Program session references it. Preview canApply is always false. Current frame import is read-only; source OS and parameter meaning are unverified. No MIDI TX, writable PC1X patch, external model, SysEx export or firmware functionality was added.

Prior installed debug APK retained locally before tablet QA: SHA-256 `5508d0e0eb1baf7687a76809c0d73b13631a2f2738b56975f6d9c5c7c4d24c1d`, size 9174494. Current local debug APK: SHA-256 `965b04771e2004919bfb48e85c1aa51df8fa2486fa2ef0a0b4cb60e6b1b01d5c`; neither APK is published. This records the previous installed artifact, not an independently certified stable release.

Remaining gates: coordinator acceptance of 036/037/038 in order; resolve the three main-baseline regression discrepancies with the relevant owner; run fresh tablet/emulator tests including accessibility, file chooser roundtrip, portrait/landscape and search; evaluate compact navigation; independently assess Python/Android JSON validator equivalence and reviewed CI. Historical manifests are commit-scoped; see `coordination/results/android-integration-review/REPORT.md`.
