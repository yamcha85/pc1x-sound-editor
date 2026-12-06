#!/usr/bin/env bash
set -euo pipefail
mkdir -p android/tablet-qa
adb devices -l | tee android/tablet-qa/adb-inventory.txt
[ "$(adb -s emulator-5554 get-state)" = "device" ]
[ "$(adb devices | awk 'NR>1 && $2=="device" {print $1}' | wc -l)" -eq 1 ]
adb -s emulator-5554 shell wm size | tee android/tablet-qa/display.txt
adb -s emulator-5554 shell wm density | tee -a android/tablet-qa/display.txt
capture() {
  adb -s emulator-5554 logcat -d -s TABLET_QA:I TestRunner:I AndroidRuntime:E > "$GITHUB_WORKSPACE/android/tablet-qa/logcat.txt" || true
  for name in tablet-browser-landscape.png tablet-diff-landscape.png tablet-browser-portrait.png tablet-diff-portrait.png tablet-history-portrait.png tablet-sound-brief-landscape.png tablet-sound-brief-preview-landscape.png; do
    out="$GITHUB_WORKSPACE/android/tablet-qa/$name"
    if adb -s emulator-5554 pull "/data/local/tmp/$name" "$out" && [ "$(od -An -tx1 -N8 "$out" | tr -d '[:space:]')" = "89504e470d0a1a0a" ]; then :; else rm -f -- "$out"; fi
  done
  adb -s emulator-5554 pull /sdcard/Android/data/it.giuseppe.pc1xcontrol/files/research-layer-ui-test.png "$GITHUB_WORKSPACE/android/tablet-qa/" || true
}
trap capture EXIT
cd android
bash ./gradlew :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=it.giuseppe.pc1xcontrol.ui.TabletMainActivityTest,it.giuseppe.pc1xcontrol.ui.SoundDesignBriefPanelTest,it.giuseppe.pc1xcontrol.ui.ResearchDiffPanelTest,it.giuseppe.pc1xcontrol.ui.ResearchLayerViewTest,it.giuseppe.pc1xcontrol.ui.OfflineEditPreviewTest,it.giuseppe.pc1xcontrol.ui.SoundInspectionPanelTest,it.giuseppe.pc1xcontrol.ui.SoundInspectionNavigationTest,it.giuseppe.pc1xcontrol.pc1x.AndroidSyntheticArchiveStoreTest --no-daemon 2>&1 | tee tablet-qa/gradle-instrumentation.txt
