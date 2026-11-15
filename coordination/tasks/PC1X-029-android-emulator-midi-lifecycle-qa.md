# PC1X-029 — Android emulator QA: MIDI opt-in e lifecycle senza hardware

**Priorità 1 · dipendenze: PC1X-024 (submitted), PC1X-027 (accepted), PC1X-028 (accepted).**

## Obiettivo
Ottenere evidenze **eseguite**, non soltanto compilate, sul percorso Android tablet cold-start e lifecycle MIDI in modalità receive-only, senza tastiera o interfaccia USB fisica. Riutilizzare l'app Android canonica `android/`, test e documentazione esistenti. Non duplicare PC1X-014: questa attività è limitata al comportamento del consenso MIDI e della gestione sessioni, non alla QA visiva generale.

## Attività
1. Valutare un Android emulator headless in GitHub Actions o un ambiente CI equivalente; se l'ambiente non permette l'avvio, documentare il blocco e conservare i log. Nessuna installazione su dispositivi dell'utente.
2. Eseguire un test Android instrumented che verifichi cold-start senza apertura MIDI, pannello opt-in e lifecycle background/foreground con fake/mock del trasporto; nessuna trasmissione. Separare chiaramente l'evidenza fake dalla prova reale di Android MidiManager/USB.
3. Aggiungere un test di concorrenza controllata per callback RX obsolete dopo stop/restart e per chiusura durante l'apertura DirectUsbMidi, preferendo un transport fake deterministico. Non richiedere hardware, permessi reali o payload MIDI.
4. Pubblicare run CI, log/test report e, se possibile, screenshot dell'emulatore privi di dati personali. Non chiamare `passed` un test non eseguito; documentare skip e limiti.
5. Non modificare il firmware, non aprire connessioni fisiche e non abilitare MIDI TX. Qualsiasi refactoring deve mantenere il default receive-only e preservare l'app esistente.

## Accettazione
Almeno un run Android instrumented eseguito e verificabile, con asserzioni su cold-start, consenso e stop/restart, oppure report `blocked` con errore riproducibile e log CI. Test JVM/fake e compilazione non sostituiscono i test instrumented. Nessuna affermazione di compatibilità PC1X/OS o USB fisico. Report, manifest e aggiornamento queue secondo PROTOCOL.md.
