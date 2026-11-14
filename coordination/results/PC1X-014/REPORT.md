# PC1X-014 — test UI Android: bloccato

Preparati test Compose strumentali per scelta Program/layer, visualizzazione raw e tier, stato vuoto e scroll verso testo lungo. La UI accetta un elenco sintetico iniettato per i casi di test, visualizza uno stato vuoto e attribuisce un tag al pannello scorrevole. Nessun MIDI, file proprietario o hardware.

`gradlew.bat :app:assembleDebugAndroidTest :app:testDebugUnitTest --no-daemon` su Windows con SDK 35 e JDK 17: **BUILD SUCCESSFUL**; test strumentali compilati, unit test JVM superati. Il primo tentativo `--offline` non trovava le dipendenze Compose test nella cache; la build successiva ha scaricato le dipendenze e compilato.

`adb devices` non elenca dispositivi; emulator Android non installato. I test UI **non sono stati eseguiti**: nessuna verifica effettiva touch, scroll, testo, accessibilità, rotazione, dimensioni tablet o screenshot. È necessario un emulatore/tablet autorizzato con due orientamenti e dimensioni richieste; compilare non soddisfa l'accettazione. I test potrebbero richiedere adeguamenti dopo la prima esecuzione reale.
