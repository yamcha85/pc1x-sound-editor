# PC1X-015 — integrazione codec/UI: verifica UI bloccata

Il repository `SyntheticRepository` crea corpi sintetici in memoria, li decodifica con `ReadOnlyCodec.body` e mappa risultati raw, offset e provenienza nello stato `ViewerState` mostrato dal browser Compose. Gli errori di decodifica producono stato esplicito senza risultati parziali. Nessuna etichetta sonora viene attribuita ai byte. Il modello e il codec sono separati da UI; non è implementato storage o accesso a file reali. Il README descrive un possibile futuro import SAF read-only senza dichiarare compatibilità con backup.

Su Windows con SDK 35: `gradlew.bat --offline :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` **BUILD SUCCESSFUL**. I test JVM verificano percorso fixture → codec → stato, errori e immutabilità; `python -m unittest discover -s tests` con Capstone ha prodotto **153 test OK**. I test Compose che esercitano browser, cambio layer e messaggio errore sono stati compilati, non eseguiti. CI configurata per compilare anche i test strumentali.

Nessun emulatore installato e nessun tablet rilevato: il percorso fino alla UI non è stato verificato realmente. Il criterio completo fixture → codec → stato → UI testato resta **bloccato** in attesa di emulatore/tablet. Nessun MIDI, encoder, file proprietario, connessione o scrittura hardware.
