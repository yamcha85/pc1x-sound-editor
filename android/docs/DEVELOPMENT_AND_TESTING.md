# Sviluppo, ADB wireless e collaudo

## Ambiente

Il progetto usa Gradle Wrapper, Kotlin, Jetpack Compose e Java 17.

```text
compileSdk: 35
targetSdk:  35
minSdk:     23
JVM target: 17
```

Non sono richiesti framework MIDI esterni. Le dipendenze applicative sono limitate ad AndroidX,
Compose Material 3, Foundation, UI e lifecycle-runtime-compose.

## Build completa

Da PowerShell nella root del repository:

```powershell
$env:JAVA_HOME = 'C:\Program Files\Android\Android Studio\jbr'
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
.\gradlew.bat testDebugUnitTest assembleDebug
```

La build deve terminare con `BUILD SUCCESSFUL`. L'APK si trova in:

```text
app\build\outputs\apk\debug\app-debug.apk
```

Per il solo test unitario:

```powershell
.\gradlew.bat testDebugUnitTest
```

## Prima configurazione ADB wireless

Sul tablet Android 11+:

1. abilitare **Developer options**;
2. aprire **Wireless debugging**;
3. scegliere **Pair device with pairing code**;
4. annotare IP, porta di pairing e codice;
5. eseguire sul PC `adb pair TABLET_IP:PAIRING_PORT`;
6. inserire il codice mostrato dal tablet.

Poi usare l'endpoint di connessione principale, che può avere una porta diversa:

```powershell
adb connect TABLET_IP:DEBUG_PORT
adb devices
```

L'ultima sessione documentata ha usato `TABLET_IP:DEBUG_PORT`. La porta può cambiare dopo riavvio o
disattivazione del debug wireless. Per riscoprirla:

```powershell
adb mdns services
```

Cercare il servizio `_adb-tls-connect._tcp` relativo al tablet.

## Ciclo rapido di sviluppo

```powershell
.\gradlew.bat testDebugUnitTest assembleDebug
adb -s TABLET_IP:DEBUG_PORT install -r .\app\build\outputs\apk\debug\app-debug.apk
adb -s TABLET_IP:DEBUG_PORT shell am force-stop it.giuseppe.pc1xcontrol
adb -s TABLET_IP:DEBUG_PORT shell am start -n it.giuseppe.pc1xcontrol/.MainActivity
adb -s TABLET_IP:DEBUG_PORT logcat -s "PC1X-MIDI:I" "*:S"
```

Questo lascia libera la porta USB-C per l'interfaccia MIDI OTG.

Per ripartire da log puliti:

```powershell
adb -s TABLET_IP:DEBUG_PORT logcat -c
```

Per catturare la UI reale:

```powershell
adb -s TABLET_IP:DEBUG_PORT exec-out screencap -p > tablet-screen.png
```

## Cablaggio fisico

```text
PC1X MIDI OUT → connettore/interfaccia MIDI IN
PC1X MIDI IN  ← connettore/interfaccia MIDI OUT
interfaccia USB → adattatore OTG → tablet
```

Le etichette IN/OUT sulle interfacce economiche possono essere ambigue. Se una sola direzione
funziona, verificare le etichette e la direzione del segnale prima di modificare codice.

## Test minimo dopo ogni installazione

### 1. Connessione

1. Avviare l'app con interfaccia collegata.
2. Accettare la richiesta di accesso a `USB2.0-MIDI`, se compare.
3. Verificare `CONNECTED`.
4. Verificare nome periferica e indicazioni `IN OK` e `OUT OK`.

### 2. PC1X → Android

1. Suonare e rilasciare cinque tasti.
2. Muovere lentamente la pitch wheel in entrambe le direzioni.
3. Muovere un controller o un pedale che trasmetta CC.
4. Controllare in logcat la presenza di `RX RAW` e righe decodificate.
5. Verificare che Note On e Note Off siano bilanciati e sul canale previsto.

```text
RX RAW: 90 3C 64
RX: NoteOn Channel=1 Note=60 Velocity=100
RX RAW: E0 00 40
RX: PitchBend Channel=1 Value=8192 Centered=0
```

### 3. Android → PC1X

1. Selezionare nell'app il canale ricevuto dalla parte attiva della PC1X.
2. Toccare `Primary 000 Stereo Grand`.
3. Toccare un suono chiaramente diverso, per esempio `Primary 080 Solar Lead`.
4. Ascoltare il cambio e controllare le tre righe raw: CC0, CC32, Program Change.

### 4. My Library

1. Aprire `My Library`.
2. Toccare `000 Rudess Lead`.
3. Verificare che venga richiamato Solar Lead e poi siano inviati i sette CC del preset.
4. Toccare `001 Sherinian Monster` e verificare Bank 6, Program 85 e i sette CC del preset.
5. Verificare che gli slot successivi siano vuoti: My Library deve contenere soltanto suoni.
6. Selezionare `DEMO MODE` sopra il Program Browser.
7. Premere `PLAY` su `Rudess Lead Showcase` e ascoltare la frase di circa sei secondi.
8. Verificare Note On/Off, Channel Pressure, Pitch Bend e, alla fine, `B0 7B 00` sul canale 1 oppure lo status
   equivalente per il canale selezionato.
9. Avviare di nuovo la demo e premere `STOP`: verificare Pitch Bend centrato e All Notes Off.

### 5. Hot unplug/replug

1. Con app aperta, scollegare l'interfaccia USB.
2. Verificare che l'app non termini e mostri lo stato disconnesso.
3. Ricollegare l'interfaccia.
4. Accettare il permesso se richiesto.
5. Verificare il ritorno a `CONNECTED`, `IN OK` e `OUT OK`.

### 6. Arpeggiatore

1. Aprire `Advanced → ARPEGGIATOR`.
2. Verificare che `Muse · New Born Pulse` mostri 136 BPM, 1/16, Up, 2 ottave e Gate 55.
3. Sulla PC1X premere GLOBAL, usare il cursore destro fino a Local Control e ruotare Alpha Wheel su Off; in alternativa usare una Setup con destinazione MIDI.
4. Premere `START`, suonare e tenere Do–Mi–Sol.
5. Verificare una successione ascendente su due ottave con intervallo di circa 110 ms per step.
6. Rilasciare l'accordo: con Latch attivo il pattern deve continuare.
7. Suonare e rilasciare un secondo accordo: deve sostituire il primo, senza accumularne le note.
8. Premere `STOP` e verificare l'interruzione immediata e l'assenza di note ritardate o bloccate.
9. Ripetere con Latch disattivato: rilasciando tutte le note il pattern deve fermarsi.
10. Con due o tre ottave, suonare nella parte alta: non devono comparire ripetizioni innaturali della nota MIDI 127.

### 7. Arp Left + Lead Right

1. Configurare la PC1X per ricevere i canali 1 e 2, con Local Control Off o destinazione MIDI.
2. Aprire `Advanced → ZONES` e selezionare `ARP LEFT`.
3. Verificare `ARP LEFT A0–B2 / ARP / Ch 1 / Program 84` e
   `LEAD RIGHT C3–C8 / DIRECT / Ch 2 / Program 80`.
4. Premere `START ZONES` e controllare in logcat Bank Select e Program Change sui due canali.
5. Suonare soltanto sotto C3: devono uscire note arpeggiate sul canale 1.
6. Continuando a tenere il pattern, suonare sopra C3: devono uscire Note On/Off dirette sul
   canale 2 senza cambiare le note del pattern.
7. Premere `STOP ZONES` e verificare Note Off/CC123 senza note bloccate.
8. Disattivare una zona con `Zx OFF`: i tasti nel suo intervallo non devono generare Note On su quel canale.

### 8. MIDI Learn del range

1. In `Advanced → ZONES`, toccare `LEARN` su Z1.
2. Verificare il prompt `Press the lowest key`.
3. Premere C2 e verificare che il prompt chieda il limite alto mostrando `C2` acquisito.
4. Premere C4 e verificare LOW 36, HIGH 60 e l'etichetta `C2–C4`.
5. Premere `START ZONES` e verificare che le note esterne non vengano instradate da Z1.
6. Ripetere premendo prima C4 e poi C2: il risultato deve restare LOW 36, HIGH 60.
7. Avviare di nuovo e premere `CANCEL` dopo il primo tasto: il range precedente deve restare.

### 9. Keyboard Map

1. Aprire `Advanced → ZONES` e alternare FULL, 2 ZONES, 3 ZONES e ARP LEFT.
2. Verificare che le bande Z1–Z4 seguano i limiti mostrati nei campi numerici.
3. Abilitare due zone con lo stesso range e verificare due corsie sovrapposte sulla tastiera.
4. Cambiare una zona fra DIRECT e ARP e controllare etichetta e colore della banda.
5. Usare MIDI Learn: dopo il secondo tasto la banda deve aggiornarsi sul nuovo intervallo.
6. Controllare che mappa, quattro editor e pulsanti Start/Stop restino visibili senza scroll.

### Test limitato di replay User 001 (debug)

La build debug contiene due azioni di laboratorio destinate esclusivamente alle catture
Solar Lead User 001: originale 1.9s con hash `44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893`
e variante osservata 3.0s con hash `96d002a5250a6969e7064c0b55d674f70c46a93190e93fc2641027b7de839376`.
Un terzo comando debug, `USER 001 → FX PROBE`, genera solo il codice FX `0x10`
dal backup originale e verifica l'hash atteso
`fb930b8bc852b6f21de2cd68c00d8cfa4f4e72d6a4af3ec940c396fce349a897`.
Un quarto comando debug, `USER 001 → KEYMAP PROBE`, genera solo la modifica
dell'ID candidato del layer 1 `174 → 177` e verifica l'hash atteso
`e0e5e021e428c035a88b80452d1b9d3b2172923d89e2c85a313db030800c1626`.
Richiedono il relativo dump nel Vault, cattura attiva e CME Android MIDI con porte IN e OUT 0. Sovrascrivono
lo slot User 001 dello strumento collegato; non identifica fisicamente la tastiera. Il mittente deve
assicurarsi che si tratti della copia di ricerca sulla PC1X prevista. Questi comandi non abilitano replay
arbitrario né modifiche SysEx fuori dal singolo esperimento vincolato da hash.

Prima della prova: accertare sulla PC1X in Global che il Device ID sia ancora 0, come nel dump;
annotare versione OS e ROM e acquisire un dump di controllo dello slot di ricerca; accertare che la
cattura sia attiva e che il collegamento sia stabile. Le prove 3.0s e `FX PROBE`
dell'11 novembre sono riuscite sul solo User 001: ciascun dump di ritorno coincide
con il file inviato, e il dump dopo rollback coincide con l'originale. Il valore
in secondi mostrato dal display per il codice generato `0x10` non è stato annotato.
Anche `KEYMAP PROBE` ha prodotto un dump di ritorno identico al frame generato
e un dump finale identico al backup. La differenza timbrica riferita dall'utente
non era chiara: non trattare la prova come conferma acustica della keymap.
Per ripetere una prova, usare `Advanced → SYSEX → USER 001 → FX PROBE`, acquisire
il dump di ritorno e confrontarlo con l'hash atteso. Solo se coincide, usare
`USER 001 → 1.9s` e fare un secondo dump. Non riutilizzare il comando come editor
di valori arbitrari o per altri Program. Dopo ogni invio, riselezionare User 001:
secondo il manuale PC1 il ricevimento di un dump non aggiorna automaticamente il buffer di editing.
Acquisire un nuovo dump e confrontarlo byte per byte con la cattura appena inviata, verificando anche il valore sul
display. Se il trasferimento fallisce può essere parziale: interrompere la prova e verificare lo
stato dello slot senza presumere che sia stato ripristinato. Ripetere il ciclo solo dopo analisi
del precedente; il gate di restore del piano richiede tre cicli verificati e controlli collaterali.
Durante il test debug l'app segnala una risposta corrispondente alle forme osservate per User 001,
oppure rifiuto, timeout o errore. Il riconoscimento è sperimentale: una risposta simile ad
accettazione non sostituisce il dump di ritorno; un rifiuto non avvia un nuovo tentativo.
Il conto dei 10 secondi parte solo dopo che Android ha terminato la chiamata di invio. Una risposta
arrivata nel frattempo viene conservata, ma non viene mostrata come esito finché l'invio non è
terminato; un errore di invio prevale. Non viene consentito un altro invio mentre il precedente è
accodato, in corso o in attesa. Se il trasferimento resta bloccato in corso, attendere o interrompere
la sessione e verificare lo strumento: l'interruzione non garantisce che tutti i byte siano stati
inviati o annullati, e il mancato timeout non è prova di successo. Risposte contrastanti durante
l'invio sono segnalate come ambigue. I messaggi non contengono un identificativo di transazione
verificato, perciò anche una risposta apparentemente positiva richiede il dump di ritorno.

### 10. SysEx Capture Vault v1

1. Collegare PC1X MIDI OUT all'ingresso dell'interfaccia e verificare `IN OK`.
2. In `Advanced → SYSEX`, inserire una nota identificativa e avviare `CAPTURE SYSEX`.
3. Dalla PC1X eseguire manualmente un dump di un singolo Program User; fermare la cattura quando
   l'operazione è terminata.
4. Verificare dimensione, timestamp e SHA-256; esportare sia `.syx` sia `.properties`.
5. Senza cambiare il Program, catturarlo una seconda volta e usare `COMPARE`.
6. Registrare se dimensioni e hash coincidono. In caso contrario conservare entrambe le fixture e
   annotare i byte variabili.
7. Non inviare il dump indietro alla tastiera in questa milestone.

## Collaudo già eseguito sull'hardware reale

Alla data del 2 novembre 2026 sono stati verificati:

- ADB wireless sul tablet `TABLET_IP`;
- installazione e avvio APK senza occupare USB-C;
- permesso USB Host;
- apertura diretta CH345 con RX endpoint 130 e TX endpoint 2;
- Note On/Off, Control Change e Pitch Bend PC1X → Android;
- Program Change Android → PC1X con cambio sonoro confermato all'ascolto;
- scollegamento e riconnessione senza crash;
- richiamo di `Rudess Lead`;
- esecuzione completa della demo Rudess con All Notes Off finale;
- build `testDebugUnitTest assembleDebug` riuscita dopo l'aggiunta della demo.

## Diagnostica rapida

### ADB non vede il tablet

- verificare che PC e tablet siano sulla stessa rete;
- controllare che Wireless debugging sia ancora attivo;
- usare `adb mdns services`;
- usare la nuova `DEBUG_PORT`, non la vecchia porta di pairing;
- ripetere `adb pair` soltanto se la relazione è stata rimossa.

### App vede la periferica ma non apre le porte

- verificare il permesso USB;
- cercare `Opening MIDI device`, `USB direct READY` o errori con il tag `PC1X-MIDI`;
- per CH345 controllare che VID/PID siano precisamente `1A86:752D`;
- scollegare e ricollegare dopo aver chiuso altre app MIDI.

### RX funziona ma TX no

- verificare `PC1X MIDI IN ← interface MIDI OUT`;
- scegliere il canale di ricezione corretto sulla PC1X;
- verificare `OUT OK`;
- controllare `TX RAW`: se presente, l'app ha consegnato i byte al trasporto.

### TX funziona ma RX no

- verificare `PC1X MIDI OUT → interface MIDI IN`;
- verificare le impostazioni di trasmissione PC1X;
- verificare `IN OK`;
- controllare se arrivano pacchetti USB prima del parsing usando un livello log più verboso.

### Nota bloccata

- attendere il CC123 finale della demo;
- in emergenza cambiare Program sulla PC1X o inviare All Notes Off;
- evitare di chiudere o interrompere l'app nel mezzo della demo finché non sarà implementata una
  cancellazione esplicita delle performance programmate.
