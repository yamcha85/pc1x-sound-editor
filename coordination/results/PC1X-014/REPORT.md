# PC1X-014 — tablet UI QA

User-authorized physical tablet test: Lenovo TB370FU Android 15, 1840×2944, density 372 dpi. Synthetic fixtures only; no MIDI interface connected. The user's automatic rotation setting was restored.

`ResearchLayerViewTest` ran in portrait and landscape (2 tests each, all PASS): synthetic one-layer and four-layer decode via `ResearchProgramCodec`, raw candidate offsets and L1→L4 navigation. Captured screenshots are the Compose research panel, not full-screen application captures. `ParameterCatalogPanelTabletTest` ran in portrait and landscape (2 tests each, all PASS): candidate read-only state, invalid JSON preview, clearing, zero search results, scrolling to documentation. Build `testDebugUnitTest assembleDebug assembleDebugAndroidTest` PASS.

Actual screenshots and instrumentation logs are included. Automated assertions establish visibility and navigation at this device configuration; no full accessibility audit, font-size sweep, actual Program or keyboard, MIDI, firmware, audio, physical sound, or full-app portrait interaction was tested. Catalog still needs scrolling; usability concern separately reported in PC1X-038. The test APK and app were installed with matching signatures under explicit authorization; no application uninstall.
