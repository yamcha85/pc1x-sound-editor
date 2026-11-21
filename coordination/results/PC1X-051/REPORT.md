# PC1X-051 — A/B sound test UI

## Result

Added a dedicated **SOUND TEST** tab with two fixed cards: **Sound A · Original** (Solar Lead · User 001) and **Sound B · New Design** (Aurora Lead). The SysEx file comparator remains in diagnostics and is not used by this screen.

The screen derives each card's state through `SoundTrialPreflight` from payload, frame, identity, OS, serializer, destination, review, confirmation, and readback evidence. Current evidence from PC1X-044 has no locally available verified payload for either sound, no serializer, 0/56 generally writable fields, and no confirmed destination slot. Both cards therefore show **NOT READY** and disabled actions. The screen has no MIDI TX or SysEx send path.

## Verification

- Commit: `c53e1f05201597d841c913983482c94c42d49c9c` on `main`; APK BuildConfig reports source commit `c53e1f052015`.
- `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest`: **BUILD SUCCESSFUL**. JVM tests: 128 total, 0 failures, 0 errors, 32 skipped.
- Installed the resulting APK over ADB Wi-Fi on Lenovo TB370FU (Android 15/API 35); launched the app afterward. Device showed `No MIDI interface · IN — · OUT —`.
- Direct Android instrumentation on the tablet: **OK (30 tests)**, including both the two-card UI test and activity navigation/screenshot test. The Android runner's final `INSTRUMENTATION_CODE: -1` is the standard `Activity.RESULT_OK` value; the result block reports all 30 tests passing.
- Screenshot inspected locally: [tablet-two-sound-test-landscape.png](screenshots/tablet-two-sound-test-landscape.png).
- An initial tablet run had one assertion failure caused by test capitalization not matching the displayed lowercase text; the assertion was corrected and the complete 30-test run passed.

## Limits

No keyboard was attached for this test. No Program, MIDI, SysEx, or firmware data was sent. A/B audition remains unavailable until PC1X-044's payload and serializer/write-safety gates are resolved.
