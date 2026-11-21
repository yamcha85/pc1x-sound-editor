# PC1X-052 — release APK con Sound Test A/B

## Consegna

Pubblicata la nuova release privata [pc1x-next-v0.1.0-debug-r3-20261121](https://github.com/yamcha85/kurzweil-pc1x-research/releases/tag/pc1x-next-v0.1.0-debug-r3-20261121), con asset `pc1x-next-v0.1.0-debug-r3-20261121.apk`. La release r2 resta invariata e il testo della r3 chiarisce che la schermata A/B è preparatoria, non trasferisce Program e non invia MIDI/SysEx.

L'asset è stato riscaricato tramite l'API GitHub Release e verificato contro l'APK di build: **9.761.199 byte** e SHA-256 `29C1C9A641FA4CA4F30147EFB01001EB15F2792587764494ED8FBEF95D0737C3` corrispondono esattamente. Copia di distribuzione locale: `C:\Users\Giuseppe\Downloads\PC1X-Next\pc1x-next-v0.1.0-debug-r3-20261121.apk`.

## Provenienza e verifiche

- Branch `main`; HEAD/source commit al momento della build: `49ad34fd930bcd952d4db3c4045b6868b5a4a693` (`SOURCE_COMMIT=49ad34fd930b`). Il commit della schermata PC1X-051 è suo antenato.
- Application ID `it.giuseppe.pc1xcontrol`; versionName `0.1.0`, versionCode `1`, minSdk `23`, targetSdk `35`.
- Firma debug, SHA-256 certificato `d94a2513fbdd9f48165b613a3ebb827c8bc27af3cbf1aaf85bf3f0129989d8fe`.
- `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest`: **BUILD SUCCESSFUL**; 128 test JVM, 0 failure, 0 error, 32 skipped.
- Per la stessa versione del codice app PC1X-051 aveva superato 30/30 test strumentali diretti sul Lenovo TB370FU. Al momento della build r3 il tablet non era raggiungibile da ADB (`adb devices -l` senza dispositivi), quindi non ho ripetuto né dichiarato un test sul tablet per questo esatto APK. La schermata e i pulsanti A/B erano già stati verificati sul tablet nella prova PC1X-051.

Rispetto a r2, r3 include la nuova scheda **Advanced → SOUND TEST** con Sound A (Solar Lead · User 001) e Sound B (Aurora Lead). I pulsanti restano disabilitati; nessun payload Program è incorporato. Il comparatore SysEx resta separato nella diagnostica. PC1X-044 non ha ancora fornito payload verificati, serializer o slot di destinazione e non ha campi scrivibili nell'allowlist (0/56).

Per installazione e hash usare [USER-INSTALL.md](USER-INSTALL.md). Non è stata collegata la PC1X e non è stato trasmesso alcun dato MIDI/SysEx.
