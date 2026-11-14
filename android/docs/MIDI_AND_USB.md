# MIDI e trasporto USB

## Convenzioni

- I canali mostrati all'utente sono `1..16`.
- Nel byte di stato MIDI i canali sono codificati `0..15`.
- I Program inviati sul filo sono `0..127`.
- I valori Control Change sono `0..127`.
- Il Pitch Bend usa 14 bit: `0..16383`, con centro a `8192`.

## Messaggi decodificati

| Famiglia | Status | Dati | Visualizzazione |
|---|---:|---|---|
| Note Off | `8n` | nota, velocity | canale, nota, velocity |
| Note On | `9n` | nota, velocity | canale, nota, velocity |
| Control Change | `Bn` | controller, valore | canale, controller, valore |
| Program Change | `Cn` | Program | canale, Program |
| Channel Pressure | `Dn` | pressione | canale, pressione |
| Pitch Bend | `En` | LSB, MSB | valore assoluto e centrato |
| SysEx | `F0 ... F7` | payload arbitrario | HEX e lunghezza |

Un Note On con velocity zero viene presentato come Note Off, secondo la convenzione MIDI comune.
Messaggi non riconosciuti non vengono scartati: restano visibili in HEX.

## Selezione bank e Program PC1X

La modalità usata è quella documentata nel manuale PC1X basata su CC0/CC32:

```text
Bn 00 mm   Bank Select MSB
Bn 20 ll   Bank Select LSB
Cn pp      Program Change
```

Nell'implementazione corrente MSB è normalmente zero e LSB identifica la bank:

| UI | Bank LSB | Contenuto |
|---|---:|---|
| Primary | 0 | Program factory principali |
| Orchestra | 2 | Program orchestrali |
| Gen MIDI | 4 | mappa General MIDI |
| Secondary | 6 | Program factory secondari |
| My Library | 8 nella UI | preset applicativi, non una bank PC1X inviata direttamente |

My Library usa metadati propri. Ogni elemento decide quale vera bank e quale Program richiamare,
quindi il numero `8` serve alla navigazione della UI e non viene usato automaticamente come bank
Kurzweil.

Esempio, `Primary 080 Solar Lead` sul canale 1:

```text
B0 00 00
B0 20 00
C0 50
```

## Rudess Lead

Il preset applicativo **Rudess Lead** è un'approssimazione costruita con controlli documentati. Il
programma Kurzweil K2661 `Jordan's Lead` usa vibrato, filtro/risonanza, delay/EQ, flanger,
distorsione e un feedback layer espressivo. Sulla PC1X, `Solar Lead` offre il sottoinsieme più utile
via MIDI standard: Mod Wheel e aftertouch per il vibrato, low-pass, risonanza, layer switch e livelli
FX-A/FX-B. Non è un campionamento, una copia del preset K2661 o una modifica permanente del motore.

Base:

```text
Primary 080 — Solar Lead
```

Controlli inviati dopo Bank/Program:

| CC | Valore | Scopo attuale |
|---:|---:|---|
| 1 | 0 | nessun vibrato fisso; controllo lasciato a Mod Wheel e aftertouch |
| 29 | 127 | SW4: layer switch di Solar Lead; effetto specifico della posizione da verificare all'ascolto |
| 6 | 102 | Knob C: low-pass brillante ma non completamente aperto |
| 13 | 76 | Knob D: risonanza focalizzata senza eccesso |
| 11 | 127 | expression |
| 91 | 70 | mix FX-B secondo la tabella MIDI del manuale PC1X, p. 3-12 |
| 93 | 26 | mix FX-A secondo la tabella MIDI del manuale PC1X, p. 3-12 |

Questi CC dipendono anche dalle assegnazioni e dal comportamento del Program ricevente. Il preset
è volutamente modificabile dopo ulteriori ascolti sulla tastiera reale.

## Sherinian Monster

Il secondo preset personale usa `Secondary 085 Dinosaur's Lead`, la base PC1X più adatta a un lead
chitarristico aggressivo e stratificato. Il manuale assegna Mod Wheel al vibrato, Knob C a
cutoff/risonanza e release, Knob D al crossfade e SW4 alla disattivazione dei layer.

| CC | Valore | Scopo attuale |
|---:|---:|---|
| 1 | 0 | vibrato iniziale nullo, disponibile sulla Mod Wheel |
| 29 | 0 | mantiene abilitato lo stack completo di layer |
| 6 | 104 | filtro brillante/risonante con coda utile |
| 13 | 88 | crossfade verso il carattere più aggressivo |
| 11 | 127 | expression |
| 91 | 78 | mix FX-B secondo la tabella MIDI del manuale PC1X |
| 93 | 18 | mix FX-A secondo la tabella MIDI del manuale PC1X |

Il riferimento timbrico è il Monster Lead sviluppato da Sherinian e Jack Hotop sulla Korg Trinity,
successivamente arricchito con un layer MOSS e filter sweep. Sulla PC1X l'approssimazione è limitata
ai Program e ai controlli MIDI standard disponibili.

## Demo Mode e Rudess Lead Showcase

La demo è separata da My Library e vive nella schermata **Demo Mode**. My Library contiene solo
suoni. `Rudess Lead Showcase` richiama il preset e programma una frase MIDI originale di circa 5,9
secondi. La frase usa Note On/Off con velocity variabile, Channel Pressure e tre gesti di Pitch Bend. Alla fine, o
quando si preme Stop, centra il Pitch Bend e invia CC123 **All Notes Off** sul canale selezionato:

```text
B0 7B 00
```

## Android MIDI API

Per le periferiche standard, `AndroidMidiManager` usa `android.media.midi`:

- `MidiManager.DeviceCallback` per aggiunta/rimozione;
- `openDevice` per la periferica;
- `openOutputPort` per ricevere dal dispositivo;
- `openInputPort` per trasmettere al dispositivo.

La nomenclatura delle porte è dalla prospettiva della periferica: una porta Android `OUTPUT` è la
porta da cui l'app riceve; una porta `INPUT` è quella a cui l'app invia.

## Compatibilità CH345

Hardware verificato:

```text
Prodotto: USB2.0-MIDI
Vendor ID:  0x1A86
Product ID: 0x752D
Chip/famiglia: QinHeng CH345
Tablet: Lenovo TB370FU, Android 15
```

Su questa combinazione il servizio di sistema Android rimaneva bloccato in
`UsbAlsaMidiDevice.nativeOpen()` durante l'apertura delle porte. Il problema si verificava nel
percorso ALSA di sistema, prima che l'app potesse scambiare normalmente messaggi MIDI.

La soluzione implementata è circoscritta esattamente a quel VID/PID:

1. richiesta del permesso USB all'utente;
2. ricerca dell'interfaccia USB Audio subclass 3 (MIDI streaming);
3. claim dell'interfaccia;
4. individuazione degli endpoint bulk IN e OUT;
5. lettura su thread dedicato;
6. conversione USB-MIDI 1.0 ↔ MIDI;
7. rilascio su detach/lifecycle.

Sul dispositivo reale sono stati osservati:

```text
RX endpoint: 130 (0x82)
TX endpoint:   2 (0x02)
```

Il CH345 richiede l'invio di un solo evento USB-MIDI da quattro byte per ogni bulk transfer. Il
decoder contiene inoltre il workaround per il CIN ripetuto nei frammenti SysEx, analogo al quirk
conosciuto nel driver Linux. Questo corregge il framing USB, non interpreta il protocollo SysEx
Kurzweil.

## SysEx

Lo stato attuale è intenzionalmente conservativo:

- RX: ricomposizione e visualizzazione HEX;
- RX: la scheda SysEx Vault può acquisire messaggi completi `.syx`, registrarne i metadati e
  calcolare SHA-256;
- protezione RX: il parser limita a 4 MB il singolo messaggio e scarta in sicurezza un SysEx
  sovradimensionato fino al terminatore `F7`, continuando poi a ricevere i messaggi successivi;
- confronto: confronto byte per byte di due acquisizioni salvate;
- export: `.syx` originale e sidecar `.properties` tramite Storage Access Framework Android;
- TX: accettazione di byte solo se iniziano con `F0` e terminano con `F7`;
- nessun comando proprietario PC1X codificato;
- nessuna richiesta automatica di dump;
- restore e modifica Program/Setup non disponibili fino alla verifica del formato su fixture reali.

Eccezione di laboratorio nella build debug: un'azione limitata al dump originale Solar Lead
User 001 con hash fisso consente di preparare il test di replay. Non costituisce un restore
generale: la riuscita sulla PC1X e la compatibilità degli altri oggetti restano da verificare.
Android segnala il completamento della chiamata `MidiReceiver.send`, non la scrittura riuscita
dello strumento. In caso di eccezione, l'API non specifica quanti byte siano già stati trasmessi.
Fonte: [Android MidiReceiver.send](https://developer.android.com/reference/android/media/midi/MidiReceiver).

### Limite SysEx dell'interfaccia CH345 osservato sulla PC1X

Tre dump consecutivi dello stesso Program User hanno prodotto lunghezze diverse (183, 210 e 184
byte). La traccia USB mostra pacchetti con CIN 9 e byte `90` inseriti durante il SysEx: sono status
byte non validi nel payload a 7 bit. È la corruzione da running status documentata anche nel driver
Linux CH345 e non può essere ricostruita con sicurezza quando un byte originale viene sostituito.
MIDI standard Note/CC/Program Change resta utilizzabile; backup e restore SysEx richiedono una
interfaccia USB-MIDI diversa e verificata per SysEx lunghi.

L'utente avvia manualmente il dump dalla PC1X mentre il Vault è in modalità Capture. L'app conserva
ogni messaggio completo che riceve, senza alterarne i byte. Capture Vault v1 non ricostruisce ancora
un oggetto segmentato composto da più messaggi: salva ciascun messaggio SysEx completo come file
separato. Il restore verrà abilitato soltanto dopo aver verificato il replay di un Program User
sacrificabile e la lettura di ritorno.

## Fonti per il carattere del lead

- [Kurzweil K2661 Guide — programma 84 Jordan's Lead](https://kurzweil.com/wp-content/uploads/2019/10/K2661-G2.pdf)
- [Kurzweil PC1 Musician's Guide locale](../tmp/manual/PC1_Manual_Rev_B_Ver4.pdf)
- [Jordan Rudess: layering, portamento/legato ed effetti](https://www.jordanrudess.com/demoing-ikmultimedias-syntronik/)
- [Intervista a Derek Sherinian sul Monster Lead](https://www.bonedo.de/artikel/interview-und-gear-chat-mit-derek-sherinian/)

## Formato logcat

```text
I/PC1X-MIDI: RX RAW: B0 07 64
I/PC1X-MIDI: RX: ControlChange Channel=1 Controller=7 Value=100
I/PC1X-MIDI: TX RAW: C0 05
I/PC1X-MIDI: TX: ProgramChange Channel=1 Program=5
```

Il raw è la fonte primaria per l'analisi futura; la riga decodificata è una rappresentazione di
comodo.

## Riferimenti tecnici

- [Android MIDI package](https://developer.android.com/reference/android/media/midi/package-summary)
- [Android USB Host](https://developer.android.com/develop/connectivity/usb/host)
- [Android ALSA MIDI service](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android15-release/services/usb/java/com/android/server/usb/UsbAlsaMidiDevice.java)
- [Android native ALSA open](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android15-release/services/core/jni/com_android_server_UsbAlsaMidiDevice.cpp)
- [Linux USB-MIDI CH345 quirks](https://github.com/torvalds/linux/blob/master/sound/usb/midi.c)
