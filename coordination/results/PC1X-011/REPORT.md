# PC1X-011 — prototipo Android offline

Consegnato progetto `android/` Kotlin/Compose con modello separato e Program sintetici a 1 e 4 layer. UI adattiva mostra selezione Program/layer, raw, offset, provenienza e ignoti; nessun caricamento di file, editing, rete o trasporto MIDI. Le etichette PC2 sono esplicitamente campioni e non verifiche PC1X.

## Verifiche realmente eseguite

- Windows, JDK Android Studio, SDK platform 35: `gradlew.bat --offline :app:testDebugUnitTest :app:assembleDebug` — **BUILD SUCCESSFUL**, inclusi 4 test JVM. Il primo tentativo offline, prima di allineare la dipendenza lifecycle alla versione disponibile, non trovava librerie in cache; dopo l'allineamento la build è riuscita.
- `aapt dump permissions` sul debug APK: unica permission richiesta `it.pc1x.offline.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`; nessuna permission INTERNET o MIDI.
- `python -m unittest discover -s tests` con Capstone disponibile: **152 test OK**.
- `adb devices`: nessun dispositivo; emulatore Android non installato. Nessun test visivo, touch, rotazione, installazione o prova su tablet è stato eseguito. La UI è compilata ma la sua usabilità resta da verificare.
- Nessuna prova su PC1X o audio, nessun file proprietario incluso. APK build locale, non pubblicato nel repository.
