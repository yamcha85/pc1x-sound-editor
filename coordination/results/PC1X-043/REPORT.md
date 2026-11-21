# PC1X-043 — Tablet UI polish

## Pre-change audit

The existing tablet UI used a dark teal/amber palette, but the Program browser wasted width on an extra `PAGE` label, fixed its sound grid at four columns in landscape, and disabled every factory Program tile when MIDI OUT was unavailable. That prevented offline catalogue browsing. The full-width `CREATE SOUND BRIEF` button duplicated navigation already available in Advanced and reduced space for the sound browser. In the parameter catalogue, read-only and evidence caveats appeared as plain text, and selecting a field replaced the results list rather than keeping context on a wide display.

## Changes

- Removed the duplicate full-width Sound Design Brief button from the Program home screen.
- Removed the narrow `PAGE` gutter; page buttons now use the full row and retain their descriptions.
- Changed the Program grid to four wide, 72 dp touch tiles so names remain readable in landscape and portrait.
- Kept populated Programs browsable while MIDI OUT is offline. An explicit offline banner says selection is local and cannot change the keyboard. Empty My Library slots remain disabled. The selection callback now exits before any MIDI operation when OUT is unavailable.
- Restyled the parameter catalogue with a prominent read-only/evidence card, clear layer chips, larger candidate cards, and a wide-screen side-by-side candidate/detail view. The detail continues to label offsets and values as candidates/unknown; no edit capability was added.
- Kept the existing dark surface palette, using stronger section hierarchy, larger touch targets and explicit state labels. No TalkBack-specific gate or change was added.

## Verification

- Gradle: `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` — **BUILD SUCCESSFUL** (21 Nov 2026). JVM tests report 85 passed, 32 skipped, 0 failed; the debug APK and Android test APK assemble. Android instrumentation was not run.
- Python full repository suite: 289 tests, 288 passed, one unrelated failure in `tests/test_coordinator_queue.py::test_coordinator_tasks_belong_here_and_files_exist`: coordinator-owned `C-PC1X-050` has priority 0, while that test requires priority >=1. The coordinator queue is outside this task’s ownership and was not modified.
- Python suite excluding only the coordinator-owned queue test module: **285 passed**.
- Installed and opened the debug APK on the Lenovo TB370FU (Android 15) using ADB over Wi-Fi. Visually checked Program browser in portrait (1840×2944) and landscape (2944×1840), opened Advanced → PARAMS, and confirmed local Program selection while offline. Screenshots are in `screenshots/`.
- Tablet MIDI status was OFFLINE during UI QA. No MIDI messages were sent and no keyboard test was performed. TalkBack was not enabled or used.

## Evidence

| Screenshot | Purpose |
|---|---|
| `screenshots/before-landscape.png` | Existing browser before changes; the source capture had been mistakenly named `before-portrait.png`, corrected here after checking dimensions. |
| `screenshots/after-landscape.png` | Browser after changes, landscape. |
| `screenshots/after-portrait.png` | Browser after changes, portrait. |
| `screenshots/offline-selection-landscape.png` | Selected Classic Grand locally while MIDI OUT was unavailable. |
| `screenshots/advanced-landscape.png` | Advanced navigation and zones page open. |
| `screenshots/parameters-landscape.png` | PARAMS catalogue and read-only status in landscape. |
| `screenshots/parameter-detail-landscape.png` | Selected candidate with results and read-only field evidence side by side. |

No proprietary Program, dump, SysEx, audio or firmware data is included.

## Limits

QA covered the real tablet UI and offline navigation. It did not validate MIDI, PC1X audio, SysEx, Program writes, or editable parameter behavior. All 56 parameter fields remain read-only; the generic write allowlist remains zero.


## Riesecuzione dopo il consolidamento — 2026-11-21

Dopo il merge del main aggiornato nel branch PC1X-043, ho rieseguito la suite Python completa (**289/289** passati) e la build Android completa: \`:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest\` — **BUILD SUCCESSFUL**, 117 test JVM (85 passati, 32 skip), zero errori/fallimenti. La build ha completato 73 task, tutti up-to-date. I log aggiornati sono \`integrated-python-suite.log\` e \`integrated-gradle-build.log\`. La QA visiva sul Lenovo TB370FU già descritta sopra resta la verifica tablet di questo task; non ho reinstallato né eseguito nuove prove MIDI.
