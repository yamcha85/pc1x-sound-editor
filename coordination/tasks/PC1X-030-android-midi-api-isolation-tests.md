# PC1X-030 — Android MIDI API isolation tests (senza hardware)

**Priorità 1 · dipendenze: PC1X-024 (submitted), PC1X-027 (accepted), PC1X-029 (accepted).**

## Obiettivo
Estendere la QA strumentale dell'app tablet Android oltre il trasporto fake del gate, osservando realmente le invocazioni di `AndroidMidiManager` e la logica `DirectUsbMidi` con seam/adattatori testabili e USB/MIDI simulati. Non modificare il comportamento produttivo né aprire connessioni reali.

## Attività
1. Proporre una minima astrazione iniettabile per `MidiManager`/`UsbManager` o un test harness equivalente che preservi il percorso Android reale. Se Android SDK non consente fake robusti, documentare la limitazione prima di introdurre un refactoring rischioso.
2. Testare in modo deterministico: cold-start senza `registerDeviceCallback`/`openDevice`; opt-in RX una sola volta; nessuna `openInputPort`/USB OUT/send; stop e riavvio con callback della vecchia generazione; chiusura concorrente all'apertura USB. Verificare anche che le risorse siano rilasciate una sola volta.
3. Eseguire test Android instrumented su emulatore CI e test JVM pertinenti. Non considerare sufficiente un modello fake indipendente dal codice reale. Allegare XML, log e URL run; se non fattibile, segnare blocked con log riproducibili.
4. Conservare i test PC1X-029 e l'app `it.giuseppe.pc1xcontrol`, senza alterare funzionalità e senza introdurre MIDI outbound.

## Accettazione
Evidenza eseguita e riproducibile di chiamate al percorso produttivo del manager/USB isolate da hardware, oppure report blocked documentato; distinzione esplicita tra fake, API Android reali e PC1X fisica. Build Android e regressioni verdi. Nessuna connessione, trasmissione MIDI/SysEx o scrittura sulla tastiera. REPORT, manifest, commit e stato queue secondo protocollo.
