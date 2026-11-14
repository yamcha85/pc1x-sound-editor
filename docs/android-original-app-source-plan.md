# PC1X Next: provenienza e sorgente unica

L'utente ha chiesto esplicitamente di portare nel repository l'app Android già sviluppata e installata sul tablet. La sorgente canonica è ora `android/`, package `it.giuseppe.pc1xcontrol`; il prototipo separato `it.pc1x.offline` è rimosso dall'albero corrente e rimane nella cronologia Git. La ricerca Python, le evidenze e la coda restano nello stesso repository. La vecchia cartella locale `Kurz` rimane una copia separata e non viene sincronizzata automaticamente: le successive modifiche vanno fatte nel checkout Git, sotto `android/`.

## Inventario e provenienza

- Copiati sorgenti `app/src/main` e test Kotlin/Android, risorse XML e vettori sintetici TSV, build Gradle, wrapper e documentazione dell'app. I 42 file main sono stati confrontati con la cartella originale: nessuna differenza sostanziale, salvo normalizzazione delle righe finali. Nessuna reinstallazione sul tablet durante la migrazione. Il workspace originale conteneva anche modifiche più recenti dell'ultima installazione; non si afferma che ogni riga fosse già sul tablet.
- Esclusi dump `.syx`, ROM, firmware, archivi, catture, immagini, directory di build, SDK, configurazione locale e credenziali. Gli indirizzi di rete locali nella documentazione copiata sono stati sostituiti da segnaposto. Il wrapper Gradle è incluso per la build.
- I test che richiedono catture private usano una condizione JUnit esplicita: senza fixture sono **saltati**, non conteggiati come verificati. Collocare solo localmente le proprie fixture autorizzate in `android/app/src/test/resources/pc1x-fixtures/`; il `.gitignore` le esclude. Non forzarne l'aggiunta. I test sintetici restano riproducibili in CI.

## Riproduzione e verifiche

Da `android/`: `gradlew.bat testDebugUnitTest assembleDebug assembleDebugAndroidTest` su Windows, oppure `bash ./gradlew ...` su Linux, con JDK 17, SDK 35 e dipendenze Gradle disponibili. La CI `.github/workflows/android.yml` verifica il progetto canonico, testa i vettori sintetici condivisi e produce un APK debug come artifact. L'APK della CI è firmato con chiave debug del runner e non va presunto installabile sopra quello dell'utente: non disinstallare l'app né cancellarne i dati per forzare una sostituzione.

La verifica locale nella copia di repository ha compilato app e test strumentali: 73 test JVM totali, 32 saltati per fixture private assenti, 0 errori. Le 10 fixture sono state poi copiate esclusivamente nel checkout locale ignorato da Git: con esse sono passati tutti i 73 test, senza salti. Il repository Python ha superato 153 test. L'esecuzione UI sul tablet non è stata ripetuta durante questa migrazione.

Per riprendere PC1X-016, eseguire CI sulla nuova fonte e verificare il selettore SAF su un tablet in una sessione adatta. Per PC1X-014/015 servono prove touch su dispositivo reale o emulatore, senza dichiarare validata la PC1X in base alla sola UI. Per PC1X-008 è stata individuata nella vecchia cartella locale una fixture il cui hash corrisponde al backup registrato: la revisione e l'audit restano compiti separati, senza pubblicare il file. Nessun MIDI o SysEx in uscita senza autorizzazione specifica.
