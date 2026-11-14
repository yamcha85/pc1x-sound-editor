# PC1X-024 — avvio MIDI offline per default, connessione RX opt-in

## Analisi prima della modifica

La catena `MainActivity.onStart() → Pc1xController.start() → AndroidMidiManager.start() → refreshDevices() → scheduleOpenSelectedDevice()` chiamava `MidiManager.openDevice` o `DirectUsbMidi.open` e, in `openSelectedDevice`, apriva automaticamente le porte `MidiDevice.openInputPort` (app TX) e `MidiDevice.openOutputPort` (app RX). Su CH345, `DirectUsbMidi.open` poteva inviare una richiesta di autorizzazione USB prima di un consenso esplicito per la connessione. Callback di hot-plug e reconnect potevano riavviare il collegamento. `Pc1xController.stop` e `AndroidMidiManager.stop` chiudevano le porte al background; `MidiInputPort.send` rimaneva raggiungibile dai precedenti comandi di performance.

## Nuovo comportamento

- `MainActivity.onStart` resta uguale ma `Pc1xController.start()` **non avvia più `AndroidMidiManager`**: chiama solo `MidiStartupGate.onForeground()`. Il gate è predefinito OFF; il provider di inventario `AndroidPassiveMidiInventory` funziona indipendentemente e non chiama `openDevice`.
- `ADVANCED → MIDI SETUP` ospita il pulsante `ENABLE MIDI RECEIVE ONLY`, che richiede una azione esplicita mentre la schermata è foreground. Solo allora `Pc1xController.requestReceiveOnlyMidi` chiama `AndroidMidiManager.start(receiveOnly=true)`. Il pulsante `DISCONNECT MIDI` annulla il permesso e chiude le risorse.
- Le callback hot-plug sono registrate **solo dopo il tap** e possono riconnettere **solo in RX** durante la stessa sessione. Dopo `onStop` il gate azzera il permesso e una successiva `onStart` resta offline finché l'utente non riabilita la ricezione.
- Il ramo Android MIDI apre solo `MidiOutputPort` (app riceve); quello `MidiInputPort` (app trasmette) viene bloccato sia alla programmazione che in `openTransmitPort()` e in `selectTransmitPort()`. Il fallback diretto USB/CH345 può aprire un'interfaccia USB e un endpoint di uscita tecnico ma `transmitReady=false`, e `AndroidMidiManager.send` / `sendResearchSysEx` rifiutano la trasmissione in mode receive-only. **L'apertura dell'endpoint fisico USB non è una richiesta di Program o invio musicale.**
- Le funzionalità MIDI e di performance precedenti non sono state cancellate dal codice, ma non sono attivabili come trasmissione in questa nuova modalità. Prima di reintrodurre TX serve uno specifico controllo e revisione separati, non implicitamente il pulsante RX.

## Test e limiti

`MidiStartupGateTest.kt` usa un trasporto fake per verificare avvio, simulazione hot-plug prima del consenso, opt-in esplicito, doppio tap, background/foreground, disconnessione e permesso negato. Il test Compose `MidiReceiveOnlyOptInPanelTest.kt` è incluso per **compilazione**, ma nessun emulatore/tablet disponibile per esecuzione; nessuna prova reale di `openDevice`, `openInputPort`, `openOutputPort` su hardware effettuata.

**Vincolo:** CI/Gradle valida codice e regressioni, non misura alcuna apertura USB fisica; la garanzia prima dell'opt-in deriva dal percorso esecutivo revisionato. Nessun MIDI è stato trasmesso in questo lavoro. Connessione RX e MIDI TX NON equivalgono a test PC1X o OS1.01/2.02.

## Sicurezza addizionale CH345 (15 novembre)

Il costruttore `DirectUsbMidi` accetta ora `receiveOnly` (default `true`) e non conserva l'endpoint USB di uscita quando si richiede RX. Anche una chiamata diretta `send()` viene rifiutata localmente, oltre alle guardie di `AndroidMidiManager`. Il manager non programma più aperture in assenza di `started`, anche se restano selezioni precedenti o callback accodate. Il fatto che l'interfaccia USB sia reclamata per ricevere **non indica un invio di byte**. Questo resta verificato a livello di codice, non su CH345/PC1X fisici.
