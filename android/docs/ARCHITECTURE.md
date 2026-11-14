# Architettura

## Obiettivi

L'architettura separa il trasporto MIDI dalla conoscenza della Kurzweil PC1X e dalla UI. Questo
permette di sostituire un'interfaccia USB, aggiungere messaggi PC1X documentati o ridisegnare la
schermata senza propagare byte MIDI in tutto il progetto.

```text
Jetpack Compose UI
        │ comandi ad alto livello / StateFlow
        ▼
Pc1xController + PresetBank
        │ messaggi MIDI standard
        ▼
AndroidMidiManager
        ├── Android MIDI API (periferiche standard)
        └── DirectUsbMidi (compatibilità CH345 1A86:752D)
                    │
                    ▼
             interfaccia USB-MIDI
                    │
                    ▼
                Kurzweil PC1X
```

## Struttura dei package

### `ui/`

`Pc1xApp.kt` contiene la UI Jetpack Compose e i cataloghi dei nomi Program attualmente esposti.
La schermata principale è **PROGRAM MODE / PROGRAM BROWSER**. È progettata per landscape e uso
touch vicino alla tastiera:

- nessuno scroll verticale per scegliere un suono;
- cinque pulsanti bank;
- otto pagine nominative;
- sedici Program per pagina in griglia 4×4;
- stato connessione, nome periferica, disponibilità IN/OUT e canale sempre visibili;
- selezione iniziale `Primary 000 Stereo Grand`.

La UI chiama metodi come `changeProgram`, `recallLibraryPreset` e `playRudessDemo`, oltre a
configurare i componenti di zone e arpeggiatore esposti dal controller. Non assembla direttamente
status byte e data byte.

### `pc1x/`

`Pc1xController.kt` è la facciata orientata alla tastiera. Espone:

- `changeProgram(channel, program)`;
- `changeProgram(channel, bankMsb, bankLsb, program)`;
- `setControl(channel, controller, value)`;
- `recallLibraryPreset(channel, preset)`;
- `playRudessDemo(channel, preset)`;
- `sendRaw(bytes)`;
- `sendSysEx(bytes)` con sola validazione dell'involucro `F0 ... F7`.

`ArpeggiatorEngine.kt` conserva le note MIDI ricevute e produce pattern Up, Down, Up-Down o Random
con BPM, divisione, ottave, Gate e Latch configurabili. Il timing usa millisecondi calcolati dalla
divisione musicale; non è ancora sincronizzato a MIDI Clock esterno.

`KeyboardZones.kt` descrive fino a quattro zone e instrada Note On/Off ricevute verso i canali di
destinazione, applicando range e trasposizione. Una zona visibile può essere Direct o Arpeggiator;
il comando ON/OFF abilita o esclude completamente la parte.
Le zone Arpeggiator consegnano gli eventi all'`ArpeggiatorEngine`; le zone Direct li inviano subito
al trasporto MIDI. Il router conserva l'associazione fra nota originale, modalità e nota inviata
per produrre Note Off coerenti e impedire che la mano destra entri nel pattern della mano sinistra.

Quando le zone sono attive, `Pc1xController` consegna il flusso RX esclusivamente al router. Senza
zone attive, lo stesso flusso può alimentare l'arpeggiatore standalone. Questa esclusività evita il
doppio consumo dello stesso Note On.

`KeyboardRangeLearner` intercetta temporaneamente Note On/Off prima del router. Espone lo stato
`Waiting Low → Waiting High → Complete` tramite `StateFlow`; la UI aggiorna il modello della zona
soltanto al completamento. Control Change, Pitch Bend e altri messaggi non vengono catturati.

`KeyboardZoneMap` è un componente Compose Canvas senza dipendenze grafiche esterne. Calcola la
posizione fisica dei 52 tasti bianchi e dei 36 tasti neri nell'intervallo MIDI 21–108, quindi
disegna quattro corsie colorate usando gli stessi limiti del router. È una vista dello stato UI e
non genera né modifica messaggi MIDI.

`PresetBank.kt` definisce preset nominativi e configurazioni di My Library. Un `LibraryPreset`
contiene bank MSB/LSB, Program e una lista ordinata di Control Change. Si tratta di stato applicato
in tempo reale: non è un nuovo Program scritto nella memoria della PC1X.

### `midi/`

`AndroidMidiManager.kt` coordina:

- enumerazione delle periferiche Android MIDI;
- selezione della periferica e delle porte;
- apertura indipendente di IN e OUT;
- hot-plug e hot-unplug;
- scelta automatica del trasporto diretto per CH345;
- invio asincrono;
- parsing del flusso ricevuto;
- stato osservabile con `StateFlow<MidiUiState>`;
- log UI e logcat.

`MidiStreamParser.kt` ricostruisce messaggi completi da callback che possono contenere frammenti o
più messaggi. Conserva lo stato tra chiamate, supporta running status, messaggi realtime inseriti
nel flusso e SysEx multi-pacchetto.

`MidiMessageDecoder.kt` trasforma i messaggi riconosciuti in titolo e dettagli leggibili, lasciando
sempre disponibile la rappresentazione HEX.

`DirectUsbMidi.kt` gestisce permessi USB, claim dell'interfaccia MIDI, endpoint bulk, thread RX e
rilascio sicuro delle risorse per il percorso CH345.

`UsbMidiPackets.kt` converte fra messaggi MIDI e pacchetti USB-MIDI 1.0 da quattro byte, compreso il
workaround di framing SysEx CH345.

### `model/`

`MidiModels.kt` definisce modelli immutabili: `MidiPort`, `MidiDeviceSummary`, `ConnectionStatus`,
`MidiLogEntry` e `MidiUiState`.

`MidiUiState` distingue `receiveReady` e `transmitReady`: una periferica con una sola direzione può
restare utilizzabile senza fingere che entrambe le porte siano aperte.

## Flusso di connessione

1. `MainActivity.onStart()` chiama `Pc1xController.start()`.
2. Il manager registra il callback Android MIDI ed enumera le periferiche.
3. Se possibile seleziona la prima periferica e la prima porta utile per direzione.
4. Per `VID 1A86 / PID 752D` avvia `DirectUsbMidi`; per le altre periferiche usa Android MIDI API.
5. Lo stato passa da `NO_DEVICE` a `OPENING`, quindi a `CONNECTED`.
6. Lo scollegamento invalida la generazione di apertura corrente, chiude risorse e aggiorna lo
   stato senza terminare l'app.
7. Alla riconnessione l'enumerazione riapre automaticamente il dispositivo selezionabile.

Il contatore di generazione impedisce che callback tardive appartenenti a una vecchia connessione
modifichino lo stato di una connessione più recente.

## Flusso RX

```text
USB/Android MidiReceiver
  → MidiStreamParser
  → MidiMessageDecoder
  → MidiLogEntry
  → StateFlow/UI
  → logcat PC1X-MIDI RX RAW e RX decodificato
```

Il log UI conserva al massimo 300 voci, con le più recenti per prime. SysEx viene ricomposto e
mostrato come raw HEX con lunghezza, ma non interpretato.

## Flusso TX

```text
tap su un suono
  → Pc1xController.changeProgram(...)
  → CC0 Bank Select MSB
  → CC32 Bank Select LSB
  → Program Change
  → Android MIDI oppure USB bulk diretto
  → PC1X
```

Il controller valida canale e valori nell'intervallo MIDI. L'invio viene accodato sul thread MIDI
e produce sia una voce nel log applicativo sia righe `TX RAW` e `TX` in logcat.

## Lifecycle

`MainActivity` crea manager/controller in `onCreate`, apre il MIDI in `onStart`, lo ferma in
`onStop` e rilascia thread e risorse in `onDestroy`. Abilita inoltre landscape immersivo e mantiene
acceso lo schermo. La connessione hardware non rimane attiva quando l'app non è visibile.

## Test automatici presenti

- `MidiStreamParserTest`: frammentazione, running status, messaggi e SysEx;
- `UsbMidiPacketsTest`: codifica/decodifica USB-MIDI e comportamento CH345.
- `PresetBankTest`: cataloghi Program e preset applicativi.
- `KeyboardZonesTest`: routing, range, layer, trasposizione e Note Off.
- `ArpeggiatorEngineTest`: intervalli temporali delle divisioni e valori del preset iniziale.

I test automatici proteggono il framing, ma non sostituiscono il collaudo sulla PC1X reale.
