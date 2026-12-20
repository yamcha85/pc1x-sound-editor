# Registro delle funzionalità

Questo documento è il registro sintetico delle funzioni disponibili in **PC1X Next**. Ogni nuova
funzione deve essere aggiunta qui nello stesso intervento che la introduce, indicando stato,
limiti e prova richiesta. I dettagli operativi restano nel manuale d'uso e nella guida di collaudo.

## Funzioni disponibili

| Area | Funzione | Stato | Limiti o note di collaudo |
|---|---|---|---|
| MIDI | Rilevamento, hot-plug e riapertura USB-MIDI | Implementazione storica verificata su hardware | Ora richiede opt-in receive-only; nuovo gate non testato su tablet/USB reale |
| MIDI | Cold-start offline e opt-in esplicito sola ricezione | Implementato, CI/test fake in verifica | Nessun open device/port o richiesta permessi prima del tap; apertura TX disabilitata dal nuovo gate; nessun test hardware |
| MIDI | Inventario diagnostico passivo Android | Implementato, test fake; hardware non verificato | Il pannello non apre porte né invia dati; la connessione MIDI esistente dell'app opera separatamente |
| MIDI | Diagnostica osservativa della sessione RX autorizzata | Implementata, test sintetici; tablet e hardware da verificare | Contatori limitati e reset locale; nessun payload nel nuovo contatore o logcat RX; non abilita connessioni né invii |
| MIDI | RX/TX con log raw e decodificato | Verificata su hardware | SysEx mostrato raw, non interpretato |
| SysEx Vault | Cattura SysEx in file `.syx` con metadati e SHA-256 | Verificata con dump PC1X reali tramite CME | Archiviazione privata locale ed export SAF; nessun restore generale |
| SysEx Vault | Confronto fra due dump | Verificato su catture PC1X reali | Verifica byte per byte, lunghezza, primo offset e hash |
| SysEx Vault | Simulazione offline di cronologia e undo/redo | Implementata con dati inventati; tablet da verificare | Massimo 12 revisioni sintetiche; salvataggio esplicito privato, nessun MIDI o parametro PC1X reale |
| SysEx Vault | Confronto locale raw per layer di due Program | Implementato con test JVM e test Compose compilati; UI tablet da verificare | Sola lettura in memoria, max 1500 byte per file, offset strutturali candidati; nessun significato sonoro validato |
| SysEx Vault | Inspector sperimentale dei controller Program | Implementato in sola lettura | Limitato ai dump osservati Solar Lead e Piano & Strings; non valida checksum né abilita restore |
| SysEx Vault | Vista di ricerca raw per layer | Integrata; selezione layer e contrasto verificati sul tablet con dati sintetici | Frame osservati: checksum packed e offset candidati 183/199/226/227; nessun significato sonoro dedotto, OS 2.02 non verificato; flusso completo Vault con cattura reale da verificare |
| SysEx Vault | Apertura locale di un Program in sola lettura | Implementata e coperta da test JVM; build Android riuscita, interfaccia su tablet da verificare | Selettore Android, limite 1500 byte e validazione della forma osservata; non importa automaticamente via MIDI né modifica il file o la tastiera |
| SysEx Vault | Anteprima sperimentale originale / draft | Implementata in memoria, test JVM sintetici; UI su tablet non verificata | Nessuna modifica abilitata, nessun export o invio; checksum e layer restano candidati di ricerca |
| SysEx Vault | Inspector sperimentale FX del Program | Implementato e visualizzato sul tablet | ID FX-A/FX-B, routing e soli valori FX misurati; valori ignoti mostrati raw; sola lettura |
| SysEx Vault | Inspector sperimentale delle keymap | Implementato e verificato visivamente sul tablet | Quattro ID candidati nei dump Solar Lead e Piano & Strings; nomi da tabella PC2 storica, nessun editing |
| SysEx Vault | Inspector sperimentale DSP per layer | Implementato e verificato visivamente sul tablet | ID algoritmo e tre ID raw per layer; interpretazione dipendente dall’algoritmo, nessun editing generale |
| SysEx Vault | Prove FX e keymap generate con rollback User 001 | Verificate con dump di ritorno l'11 novembre | Solo build debug, due modifiche isolate vincolate da hash; effetto timbrico della keymap non chiaro; nessun editor generale |
| Parametri | Ispezione SAF dei profili factory OS 1.01 e 2.02 | Implementata in sola lettura nell'ispettore esistente | 18 campi/layer; identità formato/OS/hash fail-closed; su 1.01 factory soli riferimenti raw e UNKNOWN, nessun lookup PC2/modellato, capability o editing; hardware non provato |
| Programs | Browser touch delle bank PC1X | Disponibile | Nomi limitati alle mappe Kurzweil documentate |
| Programs | Bank Select, Program Change e Control Change | Verificata su hardware | Canale MIDI selezionabile 1–16 |
| Library | Rudess Lead e Sherinian Monster | Disponibile | Ricette lato app; non scrivono la memoria PC1X |
| Library | Modifica e salvataggio locale delle ricette My Library | Implementata | Nome, descrizione, bank/Program sorgente e CC; archivio app Android, nessun SysEx |
| Library | TUNE per suoni basati su Solar Lead | Implementata, da verificare sul tablet e PC1X | Filtro, risonanza, mix FX-A/FX-B; richiede assegnazioni MIDI PC1X predefinite e ricetta con tutti i quattro CC |
| Demo | Rudess Lead Showcase | Disponibile | Frase MIDI originale, separata dalle bank dei suoni |
| Zones | Fino a quattro split/layer | Disponibile, da collaudare musicalmente | Test preliminare: lieve ritardo percepibile nel routing app con CH345; ripetere con CME. Local Control Off evita doppie note |
| Zones + Arp | Modalità per zona Direct o Arpeggiator | Disponibile, routing coperto da test | Zx ON/OFF sostituisce la modalità Muted ridondante; è consentita una sola zona Arpeggiator attiva |
| Zones + Arp | Preset Arp Left + Lead Right | Disponibile, da collaudare sulla PC1X | A0–B2: Groove Bass/ARP ch.1; C3–C8: Solar Lead/Direct ch.2 |
| Zones | MIDI Learn dei limiti Low/High | Disponibile, cattura coperta da test | Premere due tasti fisici; il range viene ordinato automaticamente |
| Zones | Keyboard Map grafica a 88 tasti | Disponibile | Mostra zone attive, modalità e sovrapposizioni senza aggiungere scroll |
| Zones | Browser suono per zona | Pianificata | Dal campo PROGRAM aprirà i suoni Kurzweil e My Library, mantenendo Program/bank/canale |
| Help | Istruzioni rapide contestuali per Programs, MIDI, zone, arpeggiatore, Demo e SysEx | Implementate, da provare sul tablet | Guide operative temporanee visibili nelle schermate, lingua inglese come il resto dell'app |
| Arpeggiator | Up, Down, Up-Down e Random | Disponibile | Lavora sulle Note On/Off ricevute e rimanda note alla PC1X |
| Arpeggiator | BPM 30–300 e divisioni 1/4, 1/8, 1/16, 1/8T | Corretto e coperto da test | Non è ancora sincronizzato a MIDI Clock esterno |
| Arpeggiator | 1–3 ottave, Gate e Latch | Corretto e coperto da test | Con Latch attivo l'ultimo accordo continua dopo il rilascio; un nuovo accordo lo sostituisce |
| Arpeggiator | Quattro stili ispirati ai Muse | Disponibile | Sono configurazioni ritmiche, non trascrizioni dei brani |

## Registro modifiche funzionali

### 10 novembre 2026 — Inspector FX in sola lettura

- `INSPECT FRAME` mostra gli ID candidati FX-A/FX-B, il routing e i valori misurati per
  FX-A 200 `Basic Chorus Delay` e FX-B 18 `Sax Chamber`. Per gli altri valori mostra il byte raw
  senza attribuire un'impostazione non verificata;
- la lettura richiede un dump Program riconosciuto, corpo di 1218 byte, impacchettamento coerente
  e somma candidata corrispondente. Questa somma non è un checksum proprietario validato;
- coperto da test su fixture reali; build `testDebugUnitTest assembleDebug` riuscita e Inspector
  aperto sul tablet via ADB Wi-Fi su un dump del 10 novembre. Nessun SysEx inviato da questa funzione.

### 10 novembre 2026 — Quattro keymap candidate nei Program

- individuati quattro ID a distanza di 232 byte nei due dump PC1X e nei dieci Program PC2
  ufficiali; la tabella storica PC2 Manager associa gli ID Solar Lead a due Sawtooth Wave e
  due Saw Wave Dullest, e quelli di Piano & Strings a tre campioni di piano e Stereo Strings;
- `INSPECT FRAME` mostra ID e nomi come candidati in sola lettura. I nomi non sono una specifica
  Kurzweil e nessuna modifica o scrittura SysEx viene abilitata;
- decoder condiviso con l'Inspector FX, tre test unitari su dump reali e build Android riuscita;
  installata via ADB Wi-Fi e verificata sul tablet la visualizzazione dei quattro ID Solar Lead.

### 10 novembre 2026 — Funzioni DSP candidate nei layer

- individuati tre offset ripetuti per layer: due coincidono con gli ID della tabella DSP
  storica in 290/293 e 288/293 layer del GM ufficiale PC2; il terzo è ID 1 `Amp` in tutti;
- Inizialmente erano mostrati nomi dalla tabella di conversione PC2. Questa lettura è
  stata ritirata il 12 novembre: il contesto dell’algoritmo cambia il significato
  del secondo descrittore. L’Inspector mostra ora soltanto ID raw;
- confermata stabilità degli ID nelle 93 catture PC1X valide; l'Inspector DSP è in sola
  lettura. Tre test Android su fixture reali, build riuscita, installazione via ADB Wi-Fi
  e verifica della schermata sul tablet. Nessun SysEx modificato o dato PC2 inviato.

### 8 novembre 2026 — Verifica mappatura MIDI effetti

- il manuale PC1X p. 3-12 documenta MIDI CC91=FX-B, CC92=A→B, CC93=FX-A e CC94=routing;
- corretti in TUNE i nomi dei controlli FX-A/FX-B secondo tale tabella, senza cambiare i valori CC
  delle ricette; la sezione del manuale sui knob fisici presenta un'apparente incongruenza;
- resta necessaria verifica sulla tastiera osservando FX Wet/Dry durante l'invio di CC91 e CC93;
  non è stato inviato CC94 né selezionato alcun effetto.

### 8 novembre 2026 — Ricerca documentata per il sound design

- raccolte in `SOUND_DESIGN_RESEARCH.md` le funzioni effettivamente documentate per Solar Lead,
  le assegnazioni MIDI, il ruolo di FX-A/FX-B, routing e modalità degli effetti;
- identificati esempi documentati di delay, distorsione e compressione da valutare; non è stato
  affermato che il mix MIDI selezioni tali effetti o che siano già stati applicati;
- corretta la descrizione di SW4: il manuale dice `Layer Switch`, senza confermare qui quale
  posizione abiliti uno specifico layer; risultato ancora da verificare all'ascolto.

### 8 novembre 2026 — Regolazione musicale di Solar Lead

- aggiunto `TUNE` alla gestione My Library per le ricette Primary 080 Solar Lead con i quattro CC
  necessari presenti una sola volta; altre ricette restano modificabili normalmente;
- cursori nominati `Brightness · filter`, `Filter resonance`, `Effect A mix` ed `Effect B mix`,
  relativi ai CC predefiniti 6, 13, 91 e 93 descritti dal manuale della PC1X;
- `SAVE` aggiorna soltanto la ricetta locale e conserva gli altri controlli; selezionare di nuovo
  il suono nel browser per inviare le modifiche, non si tratta di un'anteprima in tempo reale;
- coperti da test limiti dei valori, compatibilità ricetta e conservazione dei controlli non modificati;
- build e test riusciti offline; il tablet era disconnesso e la verifica grafica e sonora resta da fare.

### 8 novembre 2026 — Analisi offline del controllo candidato

- verificata una somma modulo 128 relativa al termine del nome su cinque dump reali dei due Program;
- l'inspector sperimentale segnala se questa particolare somma coincide con il penultimo byte;
- la verifica resta una mera ipotesi di ricerca, non valida il checksum proprietario, non dimostra
  l'integrità e non abilita scrittura o restore; testata anche con variazione singola di un byte.

### 8 novembre 2026 — Rudess Focus, variante di ascolto

- aggiunta alla My Library del tablet la ricetta locale `004 Rudess Focus`, preservando gli altri suoni;
- richiamo di Primary 080 Solar Lead, con CC 1=0, 29=127, 6=92, 13=50, 11=127, 91=55 e 93=20;
- rispetto a Rudess Lead usa filtro, risonanza e livelli FX più contenuti, come punto di partenza
  per un lead prog focalizzato; risultato timbrico e risposta dei controlli da verificare all'ascolto;
- richiamato sul canale 1 tramite CME C2MIDI Pro; log TX conferma Program Change e CC, ma non
  conferma da solo il suono effettivamente prodotto né le assegnazioni MIDI correnti della PC1X;
- ricetta nell'app, non modifica oscillatori e non scrive la memoria interna della tastiera.

### 8 novembre 2026 — Inspector sperimentale dei Program

- `INSPECT FRAME` mostra anche Mod Wheel, Knob C, Knob D, SW2 e SW4 per le due forme di
  dump osservate (`Solar Lead` e `Piano & Strings`), oltre a framing, dati 7-bit e anteprima HEX;
- riconoscimento volutamente limitato a firma, lunghezza, nome e blocco osservati: i messaggi non
  compatibili o non validi sono indicati come non supportati, senza tentare l'interpretazione;
- valori marcati come ipotesi di sola lettura: i byte originali restano invariati e nessun checksum
  proprietario è dichiarato valido; non sono disponibili modifica o restore;
- cinque fixture reali dei due Program coprono valori dei controller, campi condivisi, lunghezze
  differenti e rifiuto di dati corrotti o non riconosciuti.

### 8 novembre 2026 — Primo confronto controllato di Program

- Program User 127 `Piano & Strings`: dopo lettura `Mod Wheel: 0`, impostato `64` e salvato;
- dump 1.424 byte acquisito con CME, F0/F7 valido e dati a 7 bit;
- rispetto al riferimento precedente differiscono soltanto due byte, agli offset zero-based 45 e 1422;
- osservazione preliminare, da verificare con più valori: nessun campo o checksum proprietario è ancora confermato.
- dopo il ritorno dichiarato a `Mod Wheel: 0`, un nuovo dump coincide byte per byte con i due riferimenti iniziali.
- con `Mod Wheel: 32` variano soltanto gli stessi due offset: 45 `00 → 20` e 1422 `18 → 38` (hex).
- con `Mod Wheel: 127`: offset 45 `00 → 7F`, offset 1422 `18 → 17` (hex); compatibile con modulo 128, non prova del checksum.
- mantenendo Mod Wheel 127 e impostando `Knob C` da 0 visualizzato a 32, differiscono solo gli offset 39 (`00 → 08`) e 1422 (`17 → 1F`): probabile codifica diversa dal byte diretto, da verificare.
- con Knob C 64 differiscono offset 39 (`00 → 10`) e 1422 (`17 → 27`), hex, rispetto al riferimento precedente a Knob C 0 visualizzato.
- con Knob C 1 differiscono invece offset 40 (`08 → 28`) e 1422 (`17 → 37`), hex: possibile distribuzione su più byte, ancora da verificare.
- con Knob C 2 differiscono offset 40 (`08 → 48`) e 1422 (`17 → 57`), hex; ipotesi di bit meno significativi nell'offset 40.
- con Knob C 35 cambiano offset 39 (`00 → 08`), 40 (`08 → 68`) e 1422 (`17 → 7F`), hex: il valore misto conferma la coerenza dell'ipotesi, da validare su altri Program.
- Knob D da 64 visualizzato a 32, con Mod Wheel 127 e Knob C 35: variano offset 40 (`68 → 64`) e 1422 (`7F → 7B`), hex; verifica inversa ancora necessaria.
- Knob D riportato a 64: dump identico al riferimento precedente, a conferma della prova inversa per questo Program.
- lotto Knob D 1, 2 e 35: identificata una distribuzione candidata tra offset 40–41; dump completi e differenze annotate nel piano, checksum ancora ipotetico.
- Knob D 0 e 127 acquisiti: estremi coerenti con la distribuzione candidata, con framing e dati 7-bit validi; nessuna scrittura SysEx implementata.
- SW2 0 → 127 → 0: cambiano solo offset 41, 42 e 1422; il ritorno a 0 riproduce esattamente il dump di riferimento.
- SW4 0 → 127 → 0: cambiano solo offset 43, 44 e 1422; il ritorno a 0 riproduce esattamente il dump di riferimento.
- SW4 1 → 64 → 0: valori intermedi coerenti con una codifica candidata su offset 43–44; ritorno a 0 identico.
- SW2 dichiarato 1 → 64 → 0: il terzo dump coincide col primo e non col precedente riferimento 0; causa non determinata, ripetere il controllo prima di usarlo come fixture 0.
- Ripetuto SW2 0: dump identico al riferimento precedente; conservata la precedente acquisizione ambigua senza attribuirle con certezza un valore.
- Ripetuto SW2 1: dump identico al primo dichiarato 1; la cattura precedentemente dichiarata 0 resta ambigua.
- Analisi offline dei 31 dump CME da 1.424 byte dello stesso Program: relazione di somma modulo 128 coerente; checksum generale non ancora dimostrato.
- Solar Lead User 000: due dump da 1.419 byte identici, framing e dati 7-bit validi; la costante della relazione osservata sull'altro Program non si generalizza.
- Solar Lead Mod Wheel 0 → 32 → 64 → 0: offset 40 segue i valori; il ritorno a 0 è identico al riferimento. Posizione diversa dal Program precedente, ipotesi di blocco variabile non ancora verificata.
- Solar Lead Knob C 0 → 32 → 35 → 0: offset 34–35 coerenti con i bit osservati sul primo Program, spostati di cinque byte; ritorno identico.
- Solar Lead Knob D 0 → 1 → 35 → 0: offset 35–36 coerenti con l'ipotesi precedente, spostati di cinque byte; ritorno identico.
- Solar Lead SW2 0 → 127 → 0: offset 36–37 coerenti con il primo Program, anticipati di cinque byte; ritorno identico.
- Solar Lead SW4 0 → 127 → 0: offset 38–39 coerenti con il primo Program, anticipati di cinque byte; ritorno identico.

### 8 novembre 2026 — Collaudo CME C2MIDI Pro

- Lenovo TB370FU: interfaccia rilevata tramite Android MIDI con IN e OUT disponibili;
- ricevuti Note On/Off e Pitch Bend dalla PC1X; Program Change inviato e cambio suono confermato dall'utente;
- salvata sulla PC1X una copia di `Piano & Strings` nello slot User 127, prima segnalato come vuoto;
- acquisiti due dump SysEx consecutivi dello stesso Program invariato: 1.424 byte ciascuno,
  identici byte per byte, SHA-256 `c12a0494991cd3d9c4ca6ad2644f9728d1f9e02ac999c3f70353d01159538521`;
- inspector: framing valido, dati interni a 7 bit, manufacturer ID Kurzweil 07;
- risultato limitato a questi due dump ricevuti: trasmissione SysEx lunga, restore, verifica checksum
  proprietario e latenza con CME restano da collaudare.

### 3 novembre 2026 — Review di affidabilità Arpeggiator

- corretto `LATCH ON`: un nuovo accordo sostituisce quello precedente invece di accumulare tutte le note suonate;
- il clock parte ora dal primo Note On, eliminando un secondo step anticipato dovuto a un timer già in corso;
- le trasposizioni oltre nota MIDI 127 vengono escluse invece di essere forzate e ripetute sulla nota 127;
- timer di step e Gate vengono sostituiti e cancellati in modo atomico per evitare callback obsolete;
- ogni voce conserva il proprio canale per ricevere il Note Off corretto anche durante cambi di configurazione;
- `STOP ARP` invia Note Off e All Notes Off e cancella note latched e callback pendenti;
- i parametri vengono bloccati durante l'esecuzione: fermare l'arp prima di cambiare stile o valori;
- lo stato UI torna fermo quando l'app lascia il foreground;
- aggiunti test per direzioni, espansione in ottave, Latch con sostituzione accordo e Latch disattivato.

### 3 novembre 2026 — Comandi Zones semplificati

- rimossa dalla UI la modalità `MUTED`, perché duplicava esattamente il comando `Zx OFF`;
- sostituiti i due pulsanti START/STOP con un solo comando contestuale a tutta larghezza;
- eliminata la dicitura ambigua `APPLY CHANGES`: si configura a zone ferme e si avvia con `START ZONES`;
- durante il routing attivo gli editor vengono bloccati, evitando modifiche visibili ma non ancora operative;
- nascosto il canale generale nella pagina Zones, dove ogni parte possiede già il proprio canale;
- il pannello Zones ora occupa tutta l'altezza disponibile e distribuisce i controlli senza scroll.

### 3 novembre 2026 — Layout Advanced adattato al tablet

- verificata direttamente la schermata Zones sulla Lenovo TB370FU a 2944×1840 pixel;
- ridotti margini e spazi verticali della sola modalità Advanced;
- compattati testata, mappa della tastiera e selettori delle quattro zone;
- corretta l'altezza dei campi LOW/HIGH/PROGRAM/TRANSPOSE per evitare cifre tagliate con il font del tablet;
- mantenuti grandi i comandi principali touch;
- verificato sul display reale che START ZONES e STOP ZONES restano completamente visibili senza scorrimento.

### 2 novembre 2026 — Guide operative contestuali

- aggiunte istruzioni brevi `HOW TO` per MIDI Setup, Program Browser, My Library, Demo Mode,
  Keyboard Zones, Arpeggiator e SysEx Capture Vault;
- la sezione Zones spiega il percorso sullo strumento: `GLOBAL → Local Control → Off`, perché
  impedisce il raddoppio delle note e come riattivare `On` per suonare direttamente;
- documentato anche il metodo alternativo della Setup MIDI-only secondo il manuale Kurzweil;
- aggiunti passi d'uso per template, zone ON/OFF, canali, Program, Direct/Arp e Learn;
- prova richiesta: seguire le istruzioni a schermo, configurare due zone, suonare e controllare che
  non si sentano note doppie; poi riportare Local Control su On.

### 2 novembre 2026 — Diagnostica avvio Arpeggiator

- `START ARP` richiede ora sia MIDI IN sia MIDI OUT disponibili;
- la schermata mostra il motivo quando l'avvio viene impedito da Zone attive senza una zona ARP;
- la guida chiarisce di fermare le Zone prima dell'arpeggiatore standalone, oppure di usare il
  layout `ARP LEFT`;
- i messaggi di errore e conferma non restano più nascosti nello stato interno della UI;
- prova hardware richiesta: con Zone ferme, premere START ARP, verificare il messaggio
  `Arpeggiator running`, quindi tenere un accordo sulla PC1X.

### 2 novembre 2026 — My Library editabile e persistente

- aggiunta la gestione touch dei suoni personali con aggiunta, modifica ed eliminazione;
- ogni ricetta conserva nome, descrizione, bank/Program base e lista di Control Change;
- i dati vengono salvati localmente nelle preferenze private dell'app e ripristinati al riavvio;
- il formato locale è versionato e validato; un archivio non valido ricade sui preset iniziali;
- My Library si può consultare e modificare offline; il richiamo MIDI resta disponibile quando la tastiera è collegata;
- le ricette restano lato app e non scrivono nella memoria Program della PC1X;
- test pratico richiesto: aggiungere un preset, chiudere e riaprire l'app, verificare che sia presente e richiamarlo sulla tastiera.

### 2 novembre 2026 — SysEx Capture Vault v1

- aggiunta la scheda `SYSEX` in Advanced;
- la cattura armata salva ogni messaggio SysEx completo ricevuto come file `.syx` originale;
- ogni dump riceve un sidecar `.properties` con timestamp, nota operazione, periferica, trasporto,
  porta RX, lunghezza, nome file e SHA-256;
- i file restano nell'archivio privato dell'app e possono essere esportati con Android Storage Access
  Framework, senza permessi storage generali;
- confronto byte per byte fra due acquisizioni con dimensioni, primo offset e anteprima differenze;
- verifica SHA-256 all'apertura dell'archivio;
- scrittura su thread dedicato per non bloccare la ricezione MIDI;
- limite di 4 MB applicato anche durante la ricomposizione, con recupero del parser dopo `F7`;
- riapertura automatica del trasporto dopo un errore di scrittura MIDI e stato OUT aggiornato;
- inspector SysEx generico read-only con framing, lunghezza, identificativo manufacturer, offset
  payload e anteprima HEX; nessun campo Kurzweil viene interpretato;
- validazione dei data byte SysEx a 7 bit e segnalazione dell'offset della prima corruzione;
- restore non disponibile finché il round-trip con un dump reale non è validato.

### 2 novembre 2026 — Keyboard Map grafica delle zone

- aggiunta una tastiera visuale A0–C8 con disposizione dei tasti bianchi e neri;
- ciascuna zona attiva è rappresentata da una banda colorata Z1–Z4;
- le bande riportano la modalità Direct o Arp;
- split, estensione e layer sovrapposti sono visibili mentre si modificano LOW/HIGH o si usa Learn;
- la mappa è inserita nella testata e non introduce scroll nella pagina live.

### 2 novembre 2026 — MIDI Learn del range di zona

- aggiunto `LEARN` su ciascuna zona;
- la prima pressione acquisisce il primo estremo e la seconda completa il range;
- LOW/HIGH vengono ordinati automaticamente anche se i tasti sono premuti al contrario;
- durante l'apprendimento Note On/Off non vengono inoltrati alle zone o all'arpeggiatore;
- prompt touch aggiornato dopo ogni passaggio e possibilità di annullare con `CANCEL`;
- dopo la cattura `START ZONES` rende operativo il nuovo intervallo;
- aggiunti test per cattura, ordinamento, consumo delle note e ignorare i Control Change.

### 2 novembre 2026 — Performance split Arp Left + Lead Right

- aggiunte le modalità `Direct` e `Arpeggiator` a ogni zona;
- il router invia all'arpeggiatore soltanto le Note On/Off comprese nella sua zona;
- le note delle zone Direct restano indipendenti e non entrano nel pattern;
- aggiunto il preset rapido `ARP LEFT`: A0–B2 usa Primary 084 Groove Bass sul canale 1,
  C3–C8 usa Primary 080 Solar Lead sul canale 2;
- `START ZONES` configura e avvia automaticamente l'arpeggiatore quando trova una zona ARP;
- Stop e cambio configurazione chiudono le note instradate e inviano All Notes Off;
- aggiunti test per separazione delle mani, canali, Note On e Note Off;
- prova hardware richiesta con PC1X in ricezione multitimbrica e Local Control Off.

### 2 novembre 2026 — Correzione timing e preset iniziale Arpeggiator

- corretto il periodo delle note: il valore in millisecondi non viene più moltiplicato per 1000;
- aggiunti test per quarti, ottavi, sedicesimi e terzine;
- il preset iniziale `Muse · New Born Pulse` carica ora anche i propri valori reali: 136 BPM,
  divisione 1/16, pattern Up, 2 ottave, Gate 55 e Latch attivo;
- prova hardware richiesta: suonare un accordo, verificare una pulsazione regolare a 136 BPM e
  controllare che Stop interrompa le note.

### 9 novembre 2026 — Preparazione test di ripristino User 001

- Nella sola build debug, `Advanced → SYSEX → USER 001 TEST` prepara un trasferimento di
  laboratorio; non è un restore generale e non è disponibile nelle build release.
- La prova ammette esclusivamente il dump originale Solar Lead User 001 di 1419 byte con
  SHA-256 `44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893` dal Vault,
  senza modificarne i byte; rifiuta altri dump o contenuti alterati.
- Richiede cattura attiva e la CME C2MIDI Pro su Android MIDI con porte IN/OUT 0; un cambio di
  connessione prima dell'invio annulla la prova. La schermata specifica che lo slot User 001
  collegato viene sovrascritto e che si tratta di un test.
- La conferma di consegna è attesa dall'API Android: non dimostra l'accettazione dalla PC1X.
  Un errore può indicare trasmissione parziale; occorre ricontrollare la tastiera. Se l'invio
  termina senza eccezioni, la prova richiede comunque la riselezione del Program e un dump
  di ritorno. Un primo ciclo hardware sul solo User 001 ha ripristinato il valore visibile e
  prodotto un dump identico all'originale; un secondo ciclo ha avuto inizialmente una risposta
  coerente con un rifiuto e poi, dopo un nuovo invio richiesto dall'utente, una lettura di ritorno
  identica. Causa del rifiuto e validazione generale restano aperte.
- Il test debug riconosce ora, durante una finestra di attesa, le due forme di risposta osservate
  sullo stesso oggetto User 001: una simile ad accettazione e una simile a rifiuto con codice.
  Mostra anche timeout o errore di trasporto; non fa nuovi invii automatici. La semantica PC1X
  rimane sperimentale: anche dopo una risposta positiva sono necessari riselezione e dump identico.
- La gestione sperimentale distingue accodamento, invio e attesa della risposta. Il timeout parte
  dopo il completamento dell'invio Android; una risposta arrivata durante l'invio è conservata fino
  al suo completamento e un errore di trasporto prevale. Un secondo invio è disabilitato finché
  il primo è accodato, in corso o in attesa. I test automatici coprono questi casi e i timeout di
  tentativi precedenti. Questa revisione è stata compilata e testata offline, non ancora sulla PC1X.
- Se durante l'invio arrivano risposte osservate discordanti, il test le segnala come ambigue,
  senza interpretarle come accettazione. I test includono risposte anticipate e contrastanti.

### 10 novembre 2026 — Terzo ciclo User 001

- Installata sul tablet via ADB Wi-Fi la build debug aggiornata; CME C2MIDI Pro con IN/OUT OK.
- Acquisiti dump iniziale, variante dichiarata Rvrb Time 3.0s, risposta di 16 byte e dump di
  ritorno. Il dump finale è identico all'originale User 001; file e hash sono conservati in
  `research/captures/2026-11-10-restore-proof`.
- Tre letture di ritorno riuscite sul solo dump originale User 001. Una precedente risposta
  simile a rifiuto resta inspiegata. Dopo un riavvio della PC1X dichiarato dall'utente, un
  ulteriore dump di User 001 è ancora identico all'originale. Riconnessione e controlli
  collaterali non sono ancora verificati. Nessuna scrittura SysEx modificata è abilitata.
- Aggiunta verifica offline, senza file generati né invio MIDI: 20 varianti FX osservate di
  User 001 sono ricostruite in memoria e coincidono byte per byte con i dump reali. Il manuale
  PC1X delimita l'editing dal pannello a cinque valori iniziali dei controller e agli effetti;
  la maggiore profondità documentata per PC2 resta una pista di ricerca separata.
- Aggiunto confronto offline di due corpi Program decodificati: le copie Solar Lead User 000/001
  coincidono nei 1218 byte; Solar Lead e Piano & Strings differiscono in 288 byte, di cui 268
  dall'offset 289. Il report non attribuisce significati ai campi sconosciuti.
- Confrontati offline i due Program PC1X con dieci Electric Piano ufficiali PC2. La correlazione
  degli offset decodificati e gli ID degli effetti descritti dal pacchetto corroborano la pista
  di un formato di famiglia; la diversa dimensione del corpo e il diverso impacchettamento
  impediscono di trattare i Program PC2 come compatibili. Nessun dato PC2 è stato inviato.
- Analizzati in sola lettura due Program factory dal file storico `Internal.pc2` di PC2 Manager:
  Solar Lead e Piano & Strings condividono rispettivamente 759/760 e 675/676 byte in ordine con
  i dump PC1X, con una differenza nell'offset candidato del routing FX. Il riferimento è di terza
  parte, i byte aggiuntivi PC1X non sono ancora decodificati e non viene abilitato editing profondo.
- Analizzato offline l'archivio ufficiale PC2 GMRAM: 128 Program con uno–quattro blocchi da
  232 byte dopo 290 byte iniziali; 293 layer complessivi. L'offset relativo 180 è un candidato
  per l'ID algoritmo (valori osservati 1/2/3), non ancora una funzione di editing PC1X.
- Verificati gli ID candidati su 93 dump Program PC1X (52 frame distinti) dell'8–10 novembre:
  keymap e algoritmo restano stabili nelle varianti di controller ed effetti; quattro risposte
  SysEx brevi sono state escluse. Nessuna nuova scrittura MIDI o funzione di editing.

### 11 novembre 2026 — Prova breve di scrittura osservata, verificata

- La sola build debug consente di scegliere fra due dump User 001 Solar Lead già
  catturati sulla PC1X: originale Rvrb Time 1.9s e variante 3.0s. Entrambi sono
  vincolati da hash SHA-256; la UI richiede conferma, cattura SysEx attiva e CME
  con IN/OUT pronti. Non è un editor SysEx e non accetta valori arbitrari.
- La variante 3.0s coincide byte per byte in due sessioni di cattura; la ricostruzione
  offline dall'originale è identica alla cattura. Il test automatico verifica che
  il guard rifiuti il dump sbagliato e una modifica di byte.
- **Prova hardware riuscita sul solo User 001:** dump iniziale identico all'originale,
  invio della variante 3.0s, dump di ritorno identico alla variante, invio
  dell'originale 1.9s, dump finale identico al backup iniziale. Due risposte brevi
  coincidono con quelle viste in precedenza. I cinque file e i metadati sono in
  `research/captures/2026-11-11-write-proof`.
- La lettura numerica del parametro sul display e gli altri slot User non sono stati
  controllati in questa prova. Nessun valore nuovo o parametro DSP è stato scritto;
  il restore generale rimane bloccato.

### 11 novembre 2026 — Primo valore SysEx generato e verificato

- Aggiunto un solo comando debug `USER 001 → FX PROBE`: richiede il backup originale
  nel Vault e genera in memoria un frame User 001 con byte decodificato 60 `0E → 10`.
  Cambiano soltanto il dato impacchettato e il controllo finale candidato; l'app
  verifica l'hash fisso del frame risultante prima di inviarlo. Il test Android
  copre le due differenze, la decodifica e il rifiuto di baseline alterati.
- Prova hardware riuscita: il dump di ritorno della PC1X è identico byte per byte
  al messaggio generato; dopo l'invio del backup originale, il dump finale è
  identico byte per byte al backup iniziale. Evidenze e limiti in
  `research/captures/2026-11-11-generated-fx-proof`.
- Il tempo numerico mostrato dalla PC1X per `0x10` e la differenza sonora non sono
  stati misurati. Non sono stati scritti campi keymap o DSP e non è disponibile
  un serializer generale per Program.

### 11 novembre 2026 — Primo campo di layer scritto e ripristinato

- La build debug contiene `USER 001 → KEYMAP PROBE`, limitato al backup originale
  User 001 Solar Lead. Genera in memoria la sola variazione dell'ID keymap del
  layer 1 da 174 a 177, già presente nel layer 3 dello stesso Program. Il frame
  atteso è vincolato da hash; il test automatico conferma che nel corpo cambia
  un solo byte e nel SysEx soltanto il dato impacchettato e il controllo finale.
- **Prova hardware riuscita:** il dump di ritorno è identico al frame generato
  e mostra ID `177/174/177/177`; dopo ripristino dell'originale, il dump finale
  coincide con il backup e mostra `174/174/177/177`. L'utente ha riferito che
  la differenza timbrica all'ascolto non era chiara. Evidenze e limiti sono in
  `research/captures/2026-11-11-keymap-proof`.

## Regola di manutenzione


Una funzione non è considerata completata finché non sono aggiornati:

1. questo registro;
2. il manuale d'uso, se cambia ciò che vede o fa l'utente;
3. la guida di collaudo, se richiede una nuova prova;
4. stato e limiti noti, quando la funzione è ancora parziale.

### 11 novembre 2026 — Prova Amp di ricerca, debug

- Preparato un comando di laboratorio per il solo Solar Lead User 001: valore
  candidato layer 1 `06 → 05` nel corpo decodificato, a partire dal backup
  originale vincolato per hash. L'uso richiede che l'ultimo SysEx completo nella sessione di cattura attiva sia un nuovo dump originale User 001, oltre al successivo
  confronto del dump di ritorno, seguito da ripristino e verifica del backup.
- L'associazione ad Amp proviene da salvataggi controllati PC2 Manager e dal
  descrittore identico nel dump PC1X; la modifica non è ancora stata provata
  sulla PC1X. Non abilita un editor DSP generale.

### 11 novembre 2026 — verifica hardware del candidato Amp

- User 001 Solar Lead: il byte candidato Amp del layer 1 `06 → 05` è stato
  ricevuto e restituito dalla PC1X; il backup originale è stato reinviato e
  verificato identico con un nuovo dump. La prova è limitata a questo caso.
- Il significato in dB proviene dall'editor PC2 e resta da verificare sulla
  PC1X. Il comando resta limitato alla build debug; non è un editor generale.

### 11 novembre 2026 — Prova filtro di ricerca, debug

- Preparato un comando debug per Solar Lead User 001: modifica isolata del byte
  candidato filtro layer 1 `F4 → F5`, con backup originale vincolato per hash
  e nuovo dump originale richiesto nella sessione corrente. Richiede successivi
  dump di verifica e ripristino; non è un editor generale.
- Il significato del campo è dedotto da tre salvataggi controllati nell'editor
  PC2 e da un descrittore originale identico nella PC1X. L'invio della variante
  alla PC1X e l'interpretazione in Hz non sono ancora verificati.

### 12 novembre 2026 — verifica hardware del candidato filtro

- Solar Lead User 001: la PC1X ha memorizzato e restituito il byte candidato
  filtro `F4 → F5`; il dump dopo ripristino coincide con il backup originale.
- La corrispondenza con la frequenza del filtro deriva dall'editor PC2 e non è
  ancora verificata acusticamente sulla PC1X. La funzione resta una prova debug
  limitata, non un editor generale del filtro.

### 12 novembre 2026 — correzione Inspector DSP

- L'Inspector ora mostra gli ID raw senza associare indiscriminatamente nomi
  della tabella PC2: in Solar Lead, l'editor PC2 mostra risonanza del filtro
  per due descrittori che portano ID 19 e 60. La nuova evidenza riguarda PC2;
  i parametri PC1X restano sperimentali.
- Identificato offline il candidato risonanza layer 1 a offset corpo PC1X 490,
  mediante quattro salvataggi PC2 che differiscono soltanto in un byte e un
  descrittore originale identico. Nessuna nuova scrittura sulla tastiera.

La build debug aggiornata è stata installata sul tablet il 12 novembre: verifica
tramite Inspector del dump Solar Lead acquisito e screenshot. In questa sessione
la CME riportava IN OK e OUT OK. Build e 56 test Android superati; 25 test degli
strumenti offline superati. Nessun dump o scrittura MIDI nuovo per questa analisi.

### 12 novembre 2026 — Prova risonanza di ricerca, debug

- Preparato un comando debug per Solar Lead User 001: variazione isolata del
  byte candidato risonanza layer 1 `EC → ED`, offset corpo `490`, da backup
  originale vincolato per hash. Richiede un nuovo dump originale nella sessione
  attiva, verifica del dump successivo e rollback. La prova non è ancora stata
  inviata alla PC1X e non costituisce un editor generale.
- Estesi i confronti offline PC2 a filtro, sorgenti e inviluppo; gli offset PC1X
  sono candidati e le unità provengono dall'editor PC2. L'esperimento combinato
  di tre parametri è rimasto offline.

Build debug della prova risonanza installata sul tablet via ADB Wi-Fi. La CME è
stata rilevata con IN OK e OUT OK; la cattura è stata avviata. Build e 57 test
Android superati, insieme ai 31 test degli strumenti offline. Nessuna variante
risonanza è stata inviata alla PC1X durante la preparazione.

### 12 novembre 2026 — verifica hardware del candidato risonanza

- Solar Lead User 001: la PC1X ha memorizzato e restituito il byte candidato
  risonanza `EC → ED`; il dump dopo ripristino coincide con il backup originale.
- La corrispondenza con la risonanza in dB deriva dall'editor PC2. Non è ancora
  verificata acusticamente sulla PC1X. Il comando resta una prova debug limitata.

### 12 novembre 2026 — prova combinata di ricerca, debug

La variante Solar Lead User 001 con tre byte candidati è stata restituita integralmente dalla PC1X; il backup è stato ripristinato e verificato byte per byte. La prova non stabilisce il significato sonoro. La build debug include la funzione limitata a questo esperimento; evidenze in `research/captures/2026-11-12-multifield-proof/README.md`.

### 12 novembre 2026 — prova di sei campi, debug

La build debug prepara per Solar Lead User 001 un'unica variante con sei byte distinti. L'invio è vincolato al backup originale esatto, a un dump originale nella sessione di cattura attiva e all'hash della variante; la funzione non è un editor generale. Le associazioni ai controlli derivano da confronti PC2 e non sono confermate sulla PC1X. La variante non è stata inviata. Build e test Android superati; installata sul tablet via ADB Wi-Fi.

### Prossima prova con confronto sonoro, debug

Preparato un nuovo candidato vincolato per hash che aggiunge ai sei campi due modifiche più marcate a candidati filtro e risonanza del layer 1. La build debug include il comando `AUDIBLE BATCH`; non è stata installata sul tablet né inviata alla PC1X. Il confronto audio previsto è soggettivo, il risultato non è garantito e non identifica il contributo di singoli campi. Piano ed evidenze in `research/captures/2026-11-12-multifield-proof/AUDIBLE_NEXT_TEST.md`.

La build debug con `AUDIBLE BATCH` è stata successivamente installata sul tablet: CME IN/OUT OK e cattura avviata. Non è ancora stata inviata alcuna variante.

La prova debug `AUDIBLE BATCH` è stata eseguita sulla PC1X: otto byte restituiti con frame identico, differenza sonora riferita dall’utente e rollback identico al backup. Le attribuzioni dei singoli parametri rimangono ipotesi.

Preparata nella build debug la prova `ISOLATED FILTER`, limitata a User 001 e al solo byte candidato 474 (`F4 → 00`), con backup e frame verificati per hash e guard della cattura. La build non è stata installata né la variante inviata; la mappatura sulla PC1X rimane da verificare.

La prova debug `ISOLATED FILTER` è stata eseguita sulla PC1X: un byte modificato, frame restituito integralmente e ripristino verificato. L’utente ha riferito di avere notato la differenza al ritorno all’originale; semantica esatta e unità restano da verificare.

### Riconoscimento delle varianti Solar Lead osservate

L'Inspector del SysEx Vault riconosce tramite SHA-256 completo il backup Solar Lead User 001 e cinque varianti effettivamente restituite dalla PC1X: prove isolate del filtro e della risonanza, gruppo di tre e gruppo di otto. Mostra descrizioni e limiti, incluse le osservazioni di ascolto riferite dall'utente dove presenti. I file non riconosciuti non ricevono queste etichette. Funzione in sola lettura, senza invio o modifica dei dump; non prova identità della tastiera, stato corrente o semantica degli offset. Build e test Android superati; build non installata durante questa fase.

### Motore offline di bozze Solar Lead di ricerca

Aggiunto un generatore interno, non collegato a UI, export o MIDI, per combinare solo valori già restituiti dalla PC1X nel Solar Lead User 001. Include la keymap candidata del layer 1, filtro, risonanza e campi candidati ENV2, con selezione di valori discreti; accetta solo il backup originale vincolato per hash, rifiuta scelte contraddittorie e controlla il round trip dei dati mantenendo invariati gli altri byte. Le combinazioni nuove non sono state provate sulla tastiera e il motore non è un editor universale. Build debug e test Android superati; non installata né inviata.
# Parameter catalog (PC1X-036)

Advanced → PARAMS opens a generated, read-only catalog of the 56 candidate layer fields, with search, category, pagination, layer projection and evidence details. All field values remain UNKNOWN until a separately verified read-only data source is connected; no editing, raw patch or MIDI operation is provided. PC2 samples are not device validation. Documentary controls are shown separately, and factory assignments require exact numeric bank and three-digit Program. Generate or check the bundled catalog from the repository root with `python tools/generate_android_parameter_catalog.py` / `--check`.


### Offline typed edit scaffold (TEST ONLY)
A separate, non-user-facing fixture exercises typed values, dependencies, preview, revisions, diff and undo/redo. It never accepts PC1X descriptors or Program bytes; it does not unlock any real parameter.

### External JSON proposal preview
The catalog can load local JSON or pasted text and inspect blocked dry-run proposals. An optional local research frame is checked read-only and compared by SHA-256; its OS, Program identity and parameter values remain unverified. Registry and optional snapshot metadata can be copied or saved locally; no raw Program bytes are shared or edits applied. Tablet and file-picker UI verification remains pending.
