# PC1X-057 — Accettazione del controllo versione JSON su Android

Integrato solo PC1X-057 da `0efa8bb` nel commit `0a53654f8825307d650dcc04508e6826ab6151f1`. La PR #5 includeva PC1X-056 già presente su main e generava conflitti add/add nei due artefatti di quel task. Sono stati conservati gli artefatti di PC1X-056 su main.

La preview richiede la stringa `"0.1"`. Un numero, un booleano, null, un array, un oggetto, una stringa non supportata o una versione omessa restituiscono zero cambiamenti proposti. La versione valida continua a produrre una preview in sola lettura. Una dichiarazione OS 2.02 resta da verificare.

Verifica indipendente sui sorgenti Android identici a quelli integrati: Gradle `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --no-daemon` riuscito, 97 passati, 32 saltati, zero fallimenti o errori. Le 9 prove di ExternalPatchPreviewTest sono passate. APK di verifica SHA-256 `40b63a78089aaaaf113915271d619a66c17cd12f444cf3610e28322baee1772f3`. La suite Python consolidata passa 316 test e il catalogo generato coincide con la fonte.

Gli hash dei due sorgenti della consegna corrispondono al checkout Windows CRLF. Il vecchio manifest presenta due hash APK; per la decisione è usato l'APK compilato localmente. Le Actions della PR #5 risultano fallite senza passi per il job Android e il log non è recuperabile. I test strumentali sono stati compilati; nessun test sull'app installata, touchscreen, tastiera o MIDI.
