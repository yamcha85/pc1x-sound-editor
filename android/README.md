# PC1X Offline — prototipo Android

Visualizzatore tablet-first di due Program **interamente sintetici** (1 e 4 layer). Offre selezione Program/layer, offset, raw e livelli di evidenza. Le etichette campionate nell'editor PC2 non sono prove PC1X. Non apre file, non modifica Program e non contiene trasporto MIDI o rete. L'OS 2.02 non è verificato.

Requisiti di sviluppo: JDK 17, Android SDK con platform 35 e build tools compatibili; Gradle wrapper 8.9, Android Gradle Plugin 8.7.3, Kotlin/Compose plugin 2.0.21 e Compose BOM 2024.10.01. Configurare `ANDROID_HOME` o `local.properties` locale; al primo uso Gradle può scaricare dipendenze dai repository configurati.

Da questa cartella, su Windows:

```powershell
.\gradlew.bat :app:testDebugUnitTest :app:assembleDebug
```

L'APK debug viene generato in `app/build/outputs/apk/debug/`. Per una prova successiva, con tablet o emulatore configurato e autorizzato, usare `adb install -r app/build/outputs/apk/debug/app-debug.apk` dopo aver verificato il dispositivo con `adb devices`. In questa sessione non è stato installato né provato su tablet o emulatore; navigazione, orientamento, accessibilità e leggibilità richiedono QA reale. Nessuna compatibilità hardware PC1X è implicita.

Il repository sintetico genera corpi in memoria, li passa al `ReadOnlyCodec` e mappa i byte in stato UI: non vengono attribuiti significati sonori. Il codec e i suoi vettori sintetici condivisi sono documentati in `../docs/pc1x-codec-contract.md`. Non è previsto import di file in questa milestone.

Un futuro import tramite Storage Access Framework dovrebbe usare un selettore di documenti esplicito e stream di sola lettura, limite di dimensione prima dell'allocazione, copia immutabile/hash e validazione separata per formato e versione; nessun URI o contenuto va trasmesso in rete. È solo un progetto: non è implementato né dimostra compatibilità con backup reali. Editing e trasporto MIDI restano fasi future distinte.
