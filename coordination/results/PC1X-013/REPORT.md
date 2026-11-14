# PC1X-013 — codec read-only e vettori sintetici

Consegnati `docs/pc1x-codec-contract.md`, decoder Kotlin separato da UI/MIDI, generatore e fixture TSV sintetiche condivise da test Python e Kotlin. Corpo e forma SysEx osservata controllano dimensione, framing, header, form, checksum e padding; il decoder espone quattro offset raw candidati, senza interpretare byte ignoti. Nessun encoder nel prodotto, MIDI, modifica o connessione hardware.

Verifiche locali effettivamente eseguite: `python -m unittest discover -s tests` **153 test OK** con Capstone disponibile; `gradlew.bat --offline :app:testDebugUnitTest :app:assembleDebug` **BUILD SUCCESSFUL**, inclusi test dei vettori comuni. I vettori coprono 1/4 layer e vari errori; la parità è limitata a questi casi, non è prova di compatibilità PC1X. Il Kotlin impone un limite input di 1500 byte non presente nel viewer Python; è documentato nel contratto. La CI Android include ora anche il test Python dei vettori.

Nessun file proprietario, test hardware, OS 2.02, lettura backup reale o roundtrip di un Program reale. La parte di formato e i byte non mappati rimangono opachi. I test di GUI/tablet non rientrano in questa consegna.
