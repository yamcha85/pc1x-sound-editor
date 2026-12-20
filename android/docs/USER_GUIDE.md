# Manuale d'uso

## Diagnostica della ricezione MIDI

In **Advanced → MIDI Setup**, il pannello **Receive-only session diagnostics**
mostra lo stato della sessione già autorizzata, dispositivo, trasporto, porta RX e
contatori di messaggi completi. **Reset diagnostics** azzera solo i contatori in
memoria. La richiesta di permesso USB è indicata quando segnalata dal trasporto
diretto. Il pannello non apre porte né invia dati e non prova la compatibilità PC1X.

## Simulazione offline delle bozze

In **Advanced → SysEx → Open simulation** puoi provare una cronologia di valori
inventati: modifica gli slot, usa **Undo**, **Redo** o **Reset** e scegli due
versioni A/B per confrontarle. Reset crea una versione annullabile; una nuova
modifica dopo Undo elimina il ramo Redo. **Save** salva esplicitamente fino a 12
versioni in archivio privato locale escluso dal backup Android; **Load** le carica
e **Delete** elimina solo l'archivio salvato, mantenendo la sessione corrente.
All'apertura viene cercata una versione salvata; gli errori sono segnalati e un
archivio danneggiato non viene sovrascritto automaticamente. Le modifiche non
salvate si perdono uscendo. I valori non sono parametri PC1X.

## Inventario MIDI passivo

In **Advanced → MIDI Setup**, il pannello **Passive MIDI Inventory** mostra i
dispositivi visibili ad Android e le loro porte; **Refresh** aggiorna la lista.
Il pannello non apre porte e non invia dati. L'app mantiene indipendentemente
la normale gestione MIDI, che può aprire automaticamente una connessione.
Una porta visibile non dimostra il collegamento o la compatibilità con PC1X.

## Confrontare due Program locali

In **Advanced → SysEx**, nella sezione **Compare local programs · read only**, usa
**Choose A** e **Choose B** per selezionare due file `.syx`, quindi **Compare**.
La lista mostra differenze raw e possibili posizioni dei layer, non parametri sonori
convalidati. **Clear** elimina le selezioni dalla memoria. L'annullamento del selettore
mantiene la selezione precedente. Il confronto legge al massimo 1500 byte per file e
non modifica i file né invia dati MIDI. Il selettore richiede sorgenti locali, ma
Android può consentire anche provider esterni che ignorano questa indicazione.

## Ispezionare i profili factory OS 1.01 e 2.02

In **Advanced → PARAMS → ISPEZIONE TIMBRO**, tocca **Apri rapporto JSON** e scegli un rapporto
`pc1x-sound-inspection/2` tramite il selettore Android. I profili factory OS 1.01 mostrano 18 campi
raw per layer; i layer disponibili sono quelli dichiarati dal documento. L'header distingue
**Primary compatto OS 1.01** da **Primary compatto OS 2.02** e riporta modello, OS e provenienza
dichiarata. I percorsi Form 1 e i rapporti v1 già supportati restano disponibili.

Per entrambi i factory pinned, formato, OS e SHA-256 dell'immagine dichiarata devono corrispondere
alla coppia 1.01 oppure 2.02; un'identità incoerente viene rifiutata prima di sostituire il rapporto
aperto. Anche un rifiuto o l'annullamento del selettore conserva l'ultimo rapporto valido. Nei profili
factory OS 1.01 i riferimenti sono soltanto raw e previsioni del compilatore e istruzione statica
restano **UNKNOWN**: non vengono ereditati lookup modellati, etichette PC2 o semantica da OS 2.02.
La consultazione non modifica il documento, non promuove capability e non abilita editing, MIDI o
trasferimenti. La provenienza resta una dichiarazione del rapporto, non una prova sul dispositivo.

## Avvio

1. Collegare PC1X, interfaccia USB-MIDI e tablet.
2. Aprire **PC1X Next**.
3. Se Android chiede l'accesso a `USB2.0-MIDI`, consentirlo.
4. Attendere l'indicazione **CONNECTED**.

La schermata iniziale apre il Program Browser su:

```text
Primary · pagina 1 PIANOS · 000 Stereo Grand
```

Il titolo, i comandi e le etichette dell'app sono in inglese per mantenere una terminologia breve e
coerente con workstation e manuali MIDI.

## Barra superiore

- **PC1X Next / Soundboard**: identità e modalità generale.
- **CONNECTED/OFFLINE**: disponibilità della trasmissione.
- nome dell'interfaccia: periferica MIDI selezionata.
- trasporto: `Android MIDI` oppure `Direct USB (CH345)`.
- **IN OK**: l'app può ricevere dalla PC1X.
- **OUT OK**: l'app può inviare alla PC1X.
- **Channel 1..16**: canale usato per i comandi inviati.

Se il cambio suono non produce effetto ma OUT è OK, il primo controllo da fare è il canale.

## Selezionare un suono

1. Toccare una bank: **Primary**, **Orchestra**, **Gen MIDI**, **Secondary** o **My Library**.
2. Toccare una delle otto pagine. Ogni pagina mostra un nome sintetico del suo contenuto.
3. Toccare uno dei sedici suoni nella griglia.

Il pulsante mostra sempre numero a tre cifre e nome. Un tap invia immediatamente Bank Select e
Program Change, senza un secondo pulsante di conferma.

Le pagine sono organizzate per accesso live rapido; per esempio Primary espone PIANOS, E-PIANOS,
KEYS/CLAV, ORG/BRASS, STRINGS, VOX/LEAD, GTR/BASS e DRUM/PERC.

## Significato delle bank

- **Primary**: bank factory principale della PC1X.
- **Orchestra**: strumenti e sezioni orchestrali.
- **Gen MIDI**: mappa General MIDI.
- **Secondary**: seconda bank factory PC1X.
- **My Library**: configurazioni personali definite nell'app.

I nomi mostrati sono quelli Kurzweil/General MIDI disponibili nella documentazione usata dal
progetto. Quando un nome non è ancora catalogato, l'app usa un'etichetta Kurzweil con bank e numero
anziché inventare il nome di un timbro.

## My Library

My Library è una raccolta locale sul tablet: le ricette richiamano un Program esistente e inviano
controlli aggiuntivi. Tocca **ADD / EDIT SOUNDS** per aggiungere, rinominare, modificare o rimuovere
una ricetta. Per ogni suono puoi impostare bank e Program sorgente e una lista di CC nel formato
`controller:value`, ad esempio `1:0, 91:70`. I dati restano salvati dopo la chiusura dell'app e la
libreria può essere modificata anche senza tastiera collegata. Il richiamo del suono richiede MIDI
OUT disponibile. Le ricette non modificano la memoria interna PC1X.

### 000 Rudess Lead

Richiama `Primary 080 Solar Lead`, abilita il layer supplementare e applica filtro/risonanza,
expression e livelli FX. Il vibrato iniziale resta a zero per essere introdotto musicalmente con
Mod Wheel o aftertouch, come nel programma Kurzweil Jordan's Lead preso a riferimento.

### 001 Sherinian Monster

Richiama `Secondary 085 Dinosaur's Lead`, mantiene attivi tutti i layer e imposta un filtro brillante,
crossfade aggressivo, FX-A pronunciato e riverbero corto. È un'approssimazione del carattere
chitarristico del Monster Lead usato da Derek Sherinian nel periodo Dream Theater.

Gli altri slot non configurati restano vuoti: le azioni dimostrative non sono
salvate come se fossero suoni.

## Demo Mode

Il pulsante **DEMO MODE**, sopra il browser, apre una libreria separata di esecuzioni dimostrative.
Questa schermata non fa parte delle bank Program.

### Rudess Lead Showcase

Richiama Rudess Lead e riproduce una breve frase originale con dinamica, aftertouch e pitch bend. Dura circa
sei secondi. Non è una registrazione audio e non riproduce una composizione protetta: sono eventi
MIDI generati dall'app e suonati dal motore della PC1X. **PLAY** avvia la frase; **STOP** cancella
gli eventi rimanenti, centra il Pitch Bend e invia All Notes Off.

## SysEx Capture Vault

Con **OPEN LOCAL PROGRAM** puoi scegliere un file tramite il selettore Android e vedere i layer riconosciuti; **CLEAR** chiude il risultato. Il selettore richiede documenti locali, ma un provider esterno potrebbe non rispettare questa richiesta. La lettura è sperimentale e non modifica il file. Vengono accettati soltanto i frame Program della forma osservata, entro 1500 byte; un file rifiutato mostra un errore. Il fatto che il checksum corrisponda non prova che il Program sia compatibile con la PC1X o con OS 2.02. Questa funzione non acquisisce dati MIDI e non invia nulla alla tastiera.

La sezione **OFFLINE EXPERIMENT · PREVIEW ONLY** confronta originale e copia in memoria. Al momento i controlli di modifica non sono disponibili: **UNDO** e **RESET** sono disabilitati e non viene prodotto alcun file da installare. È una fase di ricerca, non ancora un editor dei suoni.

Aprire **Advanced → SYSEX** e collegare PC1X MIDI OUT all'ingresso MIDI dell'interfaccia. Inserire
una nota operativa, per esempio `Program User 120 before edit`, quindi premere **CAPTURE SYSEX**.
Sulla PC1X eseguire manualmente il comando Save/Dump per un singolo Program e attendere che il dump
termini; poi premere **STOP CAPTURE**.

Ogni messaggio SysEx completo ricevuto viene conservato senza modificarne i byte in un file `.syx`.
La scheda registra anche data/ora, nota, dispositivo, trasporto, porta RX, lunghezza e SHA-256 in
un sidecar `.properties`. I file restano nell'area privata dell'app; usare **EXPORT .SYX** e
**EXPORT METADATA** per copiarli in una cartella scelta tramite il selettore Android.

Per confrontare due acquisizioni selezionarle come **DUMP A** e **DUMP B**, quindi premere
**COMPARE**. L'app mostra se sono identiche oppure la lunghezza, il primo offset differente e una
breve anteprima delle differenze. I payload vengono verificati con SHA-256 anche al riavvio.

Con **INSPECT FRAME** puoi esaminare un dump in sola lettura. Per i due Program osservati,
`Solar Lead` e `Piano & Strings`, mostra anche i valori sperimentali di Mod Wheel, Knob C, Knob D,
SW2 e SW4. Si riferiscono al dump salvato, non necessariamente allo stato corrente della PC1X.
Altri dump restano consultabili nei dettagli grezzi ma sono indicati come non supportati dalla
lettura dei controller. L'interpretazione è preliminare e non verifica un checksum proprietario.
Per i dump Program riconosciuti, l'Inspector mostra anche gli ID candidati di **FX-A** e **FX-B**,
il routing candidato e i parametri FX osservati: Mix Chorus e Mix Delay per FX-A 200
`Basic Chorus Delay`; Rvrb Time, HF Damping, Size Scale e Density per FX-B 18 `Sax Chamber`.
I valori non misurati sono indicati come `raw ... (unmapped)`: non sono interpolati né convertiti
arbitrariamente. Le etichette derivano da prove su un numero limitato di dump e non costituiscono
un editor degli effetti. L'Inspector non invia alcun MIDI.
La sezione **KEYMAP CANDIDATES** mostra inoltre quattro ID numerici, uno per probabile layer.
Per Solar Lead sono 174, 174, 177, 177 (due Sawtooth Wave e due Saw Wave Dullest secondo una
tabella storica PC2); per Piano & Strings sono 20, 18, 16, 110 (tre piano e Stereo Strings).
Questa è una lettura sperimentale del dump salvato, non la possibilità di cambiare la sorgente
sonora dal touch.
La sezione **DSP CANDIDATES** elenca per ciascun layer un ID algoritmo candidato e tre ID
raw dei descrittori, senza attribuire loro nomi di funzione. Un confronto con PC2 Manager
ha mostrato che il significato dipende dal contesto dell’algoritmo: per Solar Lead i
l’editor PC2 mostra la risonanza del filtro anche con descrittori con ID 19 o 60.
Questa è una pista PC2, non una mappatura generale provata sulla PC1X.
L'inspector controlla `F0 ... F7`,
mostra la lunghezza, il tipo di manufacturer ID secondo lo standard MIDI, l'offset teorico del
payload e una breve anteprima HEX. Non modifica i file acquisiti e non esegue restore.

Per verificare una cattura, acquisire due volte lo stesso Program User senza cambiarlo: i dump
devono avere stessa dimensione e stesso SHA-256. Nella sola build debug sono disponibili
`USER 001 → 3.0s` e `USER 001 → 1.9s` per due catture Solar Lead già osservate,
e `USER 001 → FX PROBE` per un unico valore intermedio generato e vincolato da hash.
`USER 001 → KEYMAP PROBE` è un'ulteriore prova debug: cambia soltanto l'ID keymap
candidato del primo layer di Solar Lead da 174 a 177. Il dump di ritorno e il
rollback sono riusciti; la differenza timbrica all'ascolto non era chiara.
Sono comandi di laboratorio, limitati allo slot User 001;
richiedono conferma e un nuovo dump dopo ogni invio. La prova 3.0s → 1.9s dell'11
novembre è riuscita con due dump di ritorno identici alle rispettive catture. Tre precedenti letture di ritorno
dell'originale sono risultate identiche, ma un tentativo intermedio ha prodotto una
risposta simile a rifiuto. Anche la prova FX generata è riuscita con dump di
ritorno e rollback identici. Non è disponibile un restore generale o l'invio di
valori SysEx arbitrari.

## Regolare un suono Solar Lead

In **Programs → My Library → ADD / EDIT SOUNDS**, le ricette Solar Lead che contengono i quattro
controller necessari mostrano **TUNE**. Qui puoi regolare luminosità del filtro, risonanza e mix dei
due effetti con cursori nominati. Premi **SAVE**, chiudi la gestione e seleziona di nuovo il suono
nel browser per inviare i valori alla PC1X: le modifiche non vengono ascoltate in tempo reale.

I cursori usano le assegnazioni MIDI predefinite della PC1X. Se la Setup interna è stata
personalizzata, i controlli possono avere un effetto diverso. La ricetta viene salvata nell'app,
non nella memoria Program della tastiera; non modifica oscillatori o dati SysEx.

## Arpeggiator

Aprire **Advanced → ARPEGGIATOR**. L'app riceve le Note On/Off suonate sulla PC1X e genera una
successione di note sulla porta MIDI OUT selezionata. Sono regolabili canale, BPM 30–300,
divisione 1/4, 1/8, 1/16 o 1/8T, direzione Up/Down/Up-Down/Random, estensione 1–3 ottave, Gate e
Latch. Con Latch attivo l'ultimo accordo continua dopo il rilascio; premendo un nuovo accordo quello
precedente viene sostituito. **STOP ARP** cancella sempre le note memorizzate.

All'avvio è selezionato `Muse · New Born Pulse` con 136 BPM, 1/16, Up, 2 ottave e Gate 55. Gli
altri stili Muse sono impostazioni ritmiche di partenza, non trascrizioni complete dei brani. Il
timing è interno: MIDI Clock esterno, swing, accenti e sequencer per-step non sono ancora presenti.

Per ascoltare soltanto le note arpeggiate è consigliato disattivare Local Control sulla PC1X o
usare una Setup con destinazione MIDI; altrimenti si può sentire anche la nota suonata localmente.

Per provarlo: scegli il canale in alto, imposta BPM e divisione, premi **START ARP**, poi tieni
premuto un accordo sulla PC1X. Senza Latch l'arpeggio segue i tasti tenuti; con **LATCH ON** continua
dopo il rilascio e il successivo accordo sostituisce il precedente. I parametri sono bloccati durante
l'esecuzione: premere **STOP ARP** prima di modificarli. Anche qui Local Control Off evita che il
suono locale si sommi alle note rimandate dall'app.

Per l'uso standalone, ferma prima le Keyboard Zones. Se le Zone sono attive senza una zona in
modalità ARP, la schermata mostra `Assign an ARP zone or stop Zones first`. Il pulsante START ARP è
disponibile solo quando in alto risultano sia **IN OK** sia **OUT OK**. Dopo l'avvio deve apparire
`Arpeggiator running`; a quel punto l'arpeggio comincia quando premi almeno un tasto sulla PC1X.

## Aiuti rapidi nelle schermate

Le sezioni Advanced mostrano una breve guida **HOW TO** con i passaggi principali. In **MIDI SETUP**
la porta **Receive / MIDI IN** riceve ciò che esce da PC1X MIDI OUT; **Transmit / MIDI OUT** invia
alla presa PC1X MIDI IN. In **SYSEX**, prima si avvia la cattura nell'app e poi si esegue il dump
manuale sulla tastiera. Questi messaggi sono suggerimenti operativi temporanei e potranno essere
compattati o rimossi quando il flusso sarà diventato familiare.

## Keyboard Zones

Aprire **Advanced → ZONES** per configurare fino a quattro zone. Ogni zona dispone di intervallo
Low/High, Program, canale MIDI e trasposizione. Gli intervalli possono sovrapporsi per creare
layer. Prima di premere **START ZONES**, disattivare Local Control sulla PC1X oppure usare una Setup
MIDI-only: altrimenti la PC1X suona la nota localmente e l'app la rimanda alla tastiera, producendo
due note.

### Disattivare Global Local Control sulla PC1X

Il metodo rapido indicato nel *PC1 Musician's Guide*:

1. Sulla PC1X premi **GLOBAL**.
2. Premi il cursore destro finché il display mostra **Local Control**.
3. Gira l'**Alpha Wheel** fino a **Off**.
4. Torna in modalità Program premendo **PROGRAM**.
5. Avvia PC1X Next e premi **START ZONES**.

Con Local Control Off i tasti fisici non suonano direttamente il generatore interno: i tasti arrivano
al tablet via MIDI OUT e le zone dell'app rimandano le note al generatore via MIDI IN. Per suonare
direttamente dalla PC1X senza usare l'app, riporta **Local Control** su **On**. Il manuale segnala
che Global Local Control torna On dopo un riavvio.

In alternativa puoi creare una Setup MIDI-only: seleziona **Setup 128 Default Setup**, premi
**EDIT**, poi **ENTER** per entrare in MIDI Xmit; scegli il canale, premi il cursore destro, imposta
**Destination = MIDI**, quindi dai un nome e salva la Setup. Questo instrada la tastiera verso la
porta MIDI senza mandare le note direttamente al motore sonoro. Per iniziare, il metodo Global è più
rapido.

### Come usare le zone

1. Tocca **FULL**, **2 ZONES**, **3 ZONES** oppure **ARP LEFT** per caricare una disposizione iniziale.
2. In ciascun riquadro usa **Z1 ON/OFF** per abilitarla, scegli il **Channel** e imposta **Program**.
3. Scegli **Direct** per suonare la zona normalmente oppure **Arp** per inviare quelle note
   all'arpeggiatore. Per escludere una zona usa **Zx OFF**.
4. Imposta **LOW/HIGH** numericamente, oppure tocca **LEARN** e premi sulla PC1X prima il tasto più
   basso e poi quello più alto.
5. Disattiva Local Control come sopra e premi **START ZONES**. Per fermare l'instradamento premi
   **STOP ZONES**.

Ogni zona può usare un canale diverso. Il Program selezionato per la zona viene inviato all'avvio;
controlla che la Setup PC1X riceva quei canali. **ARP LEFT** prepara una zona arpeggiata per la mano
sinistra e una zona Direct per la destra.

La testata della pagina contiene una **Keyboard Map** dell'intera PC1X, da A0 a C8. Ogni zona
attiva appare come una banda colorata con numero e modalità. Split adiacenti, parti sovrapposte e
layer possono quindi essere controllati visivamente senza interpretare soltanto i numeri MIDI.
La mappa si aggiorna immediatamente quando cambiano LOW/HIGH, stato o modalità della zona.

Ogni zona dispone ora di una modalità:

- **DIRECT**: le note vengono inoltrate normalmente al Program e al canale della zona;
- **ARP**: le note alimentano l'arpeggiatore senza essere inoltrate direttamente;

Per silenziare una parte non serve una modalità separata: usa il pulsante **Zx ON/OFF**.

È supportata una sola zona ARP attiva. Le altre zone possono restare Direct e usare suoni diversi.

### Impostare Low e High dalla tastiera

Non è necessario conoscere il numero MIDI delle note:

1. toccare **LEARN** nella zona da modificare;
2. quando compare `Press the lowest key`, premere sulla PC1X il primo limite desiderato;
3. controllare il nome della nota acquisita e premere il secondo limite;
4. verificare il nuovo intervallo mostrato nella zona;
5. premere **START ZONES**.

I due valori vengono ordinati automaticamente, quindi un eventuale ordine inverso non crea un
range non valido. Durante la cattura le due pressioni MIDI vengono consumate dall'app e non
inoltrate ai suoni. **CANCEL** interrompe l'apprendimento senza modificare il range.

### Arp Left + Lead Right

1. Aprire **Advanced → ZONES**.
2. Toccare **ARP LEFT**.
3. Verificare la configurazione iniziale:
   - `ARP LEFT`, A0–B2, ARP, Primary 084 Groove Bass, canale 1;
   - `LEAD RIGHT`, C3–C8, DIRECT, Primary 080 Solar Lead, canale 2.
4. Impostare in **ARPEGGIATOR** lo stile desiderato, se diverso da New Born Pulse.
5. Tornare in **ZONES** e premere **START ZONES**.

L'avvio richiama entrambi i Program e avvia automaticamente l'arpeggiatore. La mano sinistra crea
il pattern; la mano destra resta suonabile normalmente e non modifica le note dell'arpeggio.
**STOP ZONES** ferma anche l'arpeggiatore avviato dalla configurazione.

La PC1X deve ricevere contemporaneamente i canali 1 e 2. Se la Setup corrente ascolta un solo
canale, si sentirà soltanto una delle due parti anche se il tablet sta trasmettendo correttamente.

## Comportamento in caso di scollegamento

Se l'interfaccia viene scollegata:

- la UI passa allo stato offline;
- i pulsanti che richiedono MIDI OUT vengono disabilitati;
- l'app resta aperta;
- ricollegando l'interfaccia, la connessione viene riaperta automaticamente quando possibile.

## Uso sul palco o vicino alla tastiera

- Il tablet è bloccato in landscape.
- Le barre di sistema sono nascoste e riappaiono temporaneamente con uno swipe.
- Lo schermo resta acceso mentre l'app è attiva.
- Il browser è costruito per non richiedere scroll verticale durante la scelta dei Program.
- Prima di una performance verificare canale, IN/OUT e almeno un cambio suono.

## Cosa l'app non fa ancora

- non salva il preset Rudess nella memoria della PC1X;
- non modifica direttamente algoritmi DSP o VAST tramite SysEx;
- interpreta solo alcuni campi osservati dei dump PC1X; non offre editing profondo o restore generale;
- non modifica o salva direttamente le Setup interne della PC1X;
- non offre ancora un flusso generale di backup e restore per Program e Setup;
- non contiene ancora un editor/librarian;
- non replica il motore sonoro o i file proprietari di altre workstation.

### Riconoscimento dei dump di ricerca Solar Lead

Nel SysEx Capture Vault usare **INSPECT FRAME** su un dump salvato. Se il contenuto coincide esattamente con il backup originale User 001 o con una delle cinque varianti note, appare `OBSERVED USER 001` con la descrizione della prova. Il riconoscimento usa l'impronta completa del file: un dump diverso non riceve l'etichetta, anche se sembra simile. È una consultazione, non invia dati alla tastiera e non dimostra che il Program attuale sia quello mostrato.
