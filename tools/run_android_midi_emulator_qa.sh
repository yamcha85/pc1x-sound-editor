#!/usr/bin/env bash
set -euo pipefail
mkdir -p android/emulator-qa
trap 'adb logcat -d -s TestRunner:I AndroidRuntime:E > "$GITHUB_WORKSPACE/android/emulator-qa/instrumentation-logcat.txt" || true' EXIT
cd android
bash ./gradlew :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=it.giuseppe.pc1xcontrol.ui.MidiLifecycleEmulatorTest,it.giuseppe.pc1xcontrol.midi.AndroidMidiApiIsolationTest --no-daemon 2>&1 | tee emulator-qa/gradle-instrumentation.txt
