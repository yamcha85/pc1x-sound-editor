# PC1X-015 — synthetic codec-to-UI validation on tablet

Canonical Android package `it.giuseppe.pc1xcontrol`: a test constructs a wholly synthetic 522-byte Program body and frame in memory, passes the frame through `ResearchProgramImport.parse` → `OfflineEditSession` → `ResearchProgramCodec` and displays its `Decoded` state via `ResearchLayerView`. The tablet sees the expected raw candidate offset/value. Corrupt checksum is rejected by the importer. The original older standalone `it.pc1x.offline` implementation described in the earlier review is no longer the canonical app; no claim is made that it was tested.

Tests `ResearchLayerViewTest`: 3/3 PASS in portrait and 3/3 PASS in landscape on Lenovo TB370FU Android 15. They include one-layer and four-layer views, layer selection, and frame-to-UI flow; detailed logs included. Codec/import JVM tests passed in `testDebugUnitTest`; build APK and instrumented test APK passed. Screenshots of the related four-layer view are in PC1X-014.

The UI error rendering itself was not instrumented in this pass; the importer error was checked in the same test and its UI error branch exists in the app. No real Program, PC1X, MIDI transmission or firmware used. This evidence is on a branch depending on PC1X-014 and PC1X-036/038 review branches; coordinator must review integration.
