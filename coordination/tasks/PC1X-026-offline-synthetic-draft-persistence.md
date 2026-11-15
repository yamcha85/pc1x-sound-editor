# PC1X-026 — Android: persistenza locale sicura delle revisioni sintetiche e recupero offline

**Priorità 1 · pending · dipendenze PC1X-025, PC1X-017.**

## Scopo
Proseguire sul prodotto tablet Android canonico, evolvendo il solo modello sintetico di PC1X-025 (quattro valori inventati, non Program PC1X) dalla memoria volatile a un archivio **locale privato e offline**. Non sbloccare PC1X-018 e non abilitare modifica, import/export o trasmissione di Program reali.

## Deliverable
1. Integrare nell'app canonica `android/` un repository persistente per snapshot **solo sintetici**; usare storage privato Android e formato versionato, documentato e con limiti rigidi. Non scrivere in storage pubblico o file SysEx.
2. Ripristinare correttamente cronologia, cursor undo/redo, ID monotoni, origine synthetic e digest dopo ricreazione schermata/processo; distinguere sessione nuova, archivio assente e archivio danneggiato.
3. Scrittura atomica o strategia equivalente con backup e rollback locale; validare prima di leggere (schema, lunghezza, numero revisioni, range 0..9, hash, limiti) e rifiutare dati corrotti senza crash o scrittura verso MIDI/USB.
4. UI touch con comandi espliciti per salvare, caricare, eliminare **solo** la simulazione e messaggi chiari sul carattere non-PC1X. Non alterare flussi esistenti del Vault o SAF.
5. Test JVM su serializzazione/deserializzazione, roundtrip, corruzione, migrazione/versione non supportata, reset, undo/redo, limiti, scritture interrotte e isolamento; test Compose strumentale compilabile. CI Android verde, APK artifact e report/manifest.
6. Documentare che nessun dump reale, hardware, USB o trasmissione MIDI è stato toccato; QA tablet/emulatore va dichiarata solo se realmente eseguita.

## Criteri di accettazione
Prove riproducibili di roundtrip persistente sintetico, ripristino sicuro e gestione dati corrotti, UI chiaramente marcata simulazione, build Android CI verde e nessuna dipendenza da PC1X o materiale proprietario. Nessuna promessa di editor Program reale, compatibilità OS o connessione hardware.
