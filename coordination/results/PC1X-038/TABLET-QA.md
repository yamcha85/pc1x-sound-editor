# Tablet QA — PC1X-038

User explicitly authorized installation and UI tests. Lenovo TB370FU, Android 15, physical 1840×2944, density override 372 dpi; active orientation landscape (2944×1840). No MIDI device was present. App upgraded with matching signing certificate; existing data retained.

- Android build `testDebugUnitTest assembleDebug assembleDebugAndroidTest`: PASS.
- `ResearchLayerViewTest`, `OfflineEditPreviewTest`, `ResearchDiffPanelTest`: 3/3 PASS on tablet with synthetic data.
- `ParameterCatalogPanelTabletTest`: 1/1 PASS on tablet: all 56 read-only, malformed JSON preview blocked, clear removes preview.
- Manual navigation: Programs → Advanced → Params → External JSON proposal; Android JSON file picker opened and BACK returned to proposal screen.
- Landscape screenshot visually inspected. Catalog uses scrolling: first four candidate rows visible, remaining rows and navigation require vertical scrolling. This is a usability concern, especially given the user's earlier preference for no scrolling. No claim of tablet UX acceptance.
- Portrait, actual Program frame import and valid-file save/open roundtrip were not tested. No hardware keyboard, MIDI transmit, proprietary dump or audio used.

Screenshots retained locally only (not published): `pc1x-parameters-qa.png` SHA-256 `14b142badf87af259912f745f784e03c14b23960e3f3e3bb5a74ad3488e27326`; `pc1x-json-qa.png` SHA-256 `03b335cbe176d2f9396ccffbb3f7309e1d4d95b25b83c7fb4daceec17b09605`.
