# PC1X Next — first-run checklist

Use APK **PC1X Next 0.1.0 debug** from the private GitHub prerelease named in PC1X-045. Verify the SHA-256 shown in that report before install. Package: `it.giuseppe.pc1xcontrol`, minimum Android API 23. Do not attach the MIDI interface during this offline check.

## 7-step smoke check

1. Install or upgrade the APK from the repository release, preserving the existing app. If Android asks, allow installs for the source used to open the APK. Confirm the app opens; no MIDI or USB permission should be requested on cold start.
2. Confirm the home screen says `OFFLINE` and `No MIDI interface`; browse Programs and verify the default `Stereo Grand` appears. Browsing only changes local UI selection.
3. Open **Advanced → Parameters**. Confirm `READ ONLY · 56 CANDIDATE FIELDS · 0 EDITABLE`. Change layer, search one ID, open its detail and verify current value/range remain UNKNOWN.
4. Try OS/evidence filters. `Access: writable` should return zero records. `Read-only only` shows the catalog; evidence labels describe sources and do not unlock controls.
5. Open **External JSON proposal**, load the repository's synthetic `sample-patch.synthetic.json` (or paste it), then tap **Preview**. Expect `NOT APPLICABLE`, unknown/unverified source/value context and no staged changes. Tap **Clear** to discard the preview. Do not import a real SysEx file for this test.
6. Rotate between portrait/landscape, navigate to **Advanced → About**, and verify version, source commit, Android API and offline session status. The diagnostics panel does not request permission or scan devices.
7. Reopen the app and confirm it starts offline again. No USB/MIDI connection, capture, Program Change, note, SysEx or firmware action is part of this checklist.

## Expected error messages

- Invalid/unsupported local Program frame: `Unsupported or invalid Program frame. Check the file, checksum and format.`
- Oversized research frame: `File exceeds the 1500-byte research limit.`
- SAF read denied: `Read access to the selected file was denied.`
- Invalid JSON: `Invalid JSON object` or the proposal findings explain wrong schema, unknown ID, duplicate target, invalid value type, and unknown range.
- Unsupported proposal version/context: `Wrong schema, instrument or mode`; the preview remains blocked. A local frame hash alone cannot verify OS or Program identity.
- Android MIDI permission denied after an explicit receive-only request: `MIDI connection denied by Android. No port remains enabled.` No stack trace or telemetry is shown.
- Local backup destination failure: `Could not save a verified local backup. Original file was not changed.` This action writes only the original frame to the SAF location selected by the user; it never restores to hardware.

## QA evidence and limits

The app was installed/upgraded via ADB Wi-Fi on the Lenovo TB370FU (Android 15/API 35) and launched with the MIDI interface absent from the Android MIDI inventory. Screenshot and commands are in PC1X-045. The diagnostics navigation is covered by `aboutDiagnosticsAreLocalAndDoNotOpenMidi`; full instrumentation results are in the PC1X-045 log. SAF return/cancel was exercised during the earlier PC1X-038 QA, but this turn did not measure preservation of an existing user-created library entry across uninstall/reinstall. Tests never send MIDI. No telemetry is implemented or added.
