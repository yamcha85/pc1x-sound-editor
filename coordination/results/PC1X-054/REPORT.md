# PC1X-054 — avanzamento parziale

Il grafo C-PC1X-060 contiene soltanto ID sintetici. L'adattatore ne valida versione, target OS, scope, policy, tipi/domain, riferimenti, cicli e impatto degli scenari. La UI segnala se il grafo sintetico è leggibile e mostra Program, layer, algoritmo sconosciuto e famiglia nel breadcrumb. I 56 ID reali continuano a provenire esclusivamente dal catalogo e restano read-only. Il test verifica che la copia dell'asset sintetico coincida con la fonte C-PC1X-060.

Build `gradlew.bat :app:testDebugUnitTest :app:assembleDebug` riuscita. 131 test JVM, 0 failure/error, 32 skipped per fixture private. APK SHA256 836EB023087340A48614DFC95AB4A21E8517DCE442B0605930EF51887502BF55. AndroidTest compilati, dispositivo ADB assente, nessun test UI eseguito.

Restano da completare: mapping dei blocchi reali con evidenze, navigazione gerarchica completa e test Compose su tablet/emulatore. Il contratto C-PC1X-060 non collega gli ID sintetici a quelli reali e non dimostra l'applicabilità degli algoritmi, quindi tale mapping non può essere derivato da questo grafo. Il task resta in_progress e il codice su branch.

Aggiornamento: aggiunta la consultazione del grafo sintetico con dipendenze e motivi di incertezza. I valori numerici duplicati nei domini decimali sono rifiutati e le stringhe sono controllate nel tipo originale. Build debug e 133 test JVM riusciti, 32 skipped. AndroidTest assemblati ma non eseguiti: tablet non disponibile. La navigazione dei blocchi reali dipende ancora da evidenza non presente nel grafo.

Ulteriore aggiornamento: aggiunto test Compose per apertura e chiusura del grafo sintetico, indicazione editing disabilitato, selezione layer e breadcrumb algoritmo ignoto. Ripristinato il testo PROGRAM IDENTITY UNKNOWN richiesto dai test esistenti. :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest BUILD SUCCESSFUL; 133 test JVM, 0 failure, 32 skipped. Test Compose compilato, non eseguito: ADB non rileva dispositivi e non è presente alcuna system image di emulatore. APK SHA256 30681F98B1B5BDCA8A5C7A51FF6EC5FCCB27A1BA75D7F1B6B7BC25882F39B65B.
