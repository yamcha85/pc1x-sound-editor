# Piano Deep Synth per PC1X Next

## Obiettivo

Spingere la Kurzweil PC1X al massimo consentito dal suo motore, trasformando PC1X Next in un
ambiente moderno di sound design, performance e librarian. L'obiettivo non è simulare funzioni
inesistenti, ma rendere accessibile ogni parametro realmente presente nei Program, nelle Setup e
negli effetti, aggiungendo dal tablet modulazioni e strumenti operativi che non richiedano modifiche
al firmware della tastiera.

Il risultato ideale è un editor con questa profondità:

```text
Program
├── Layers 1..4
│   ├── Source / ROM Keymap
│   ├── Key Range / Velocity Range
│   ├── Pitch / Transpose / Tracking
│   ├── Amp / Pan / Gain
│   ├── Filter / DSP blocks
│   ├── Envelopes
│   ├── LFO / ASR / FUN / modulation sources
│   └── Controller assignments
├── Effects A / B and routing
├── Performance macros
└── User-memory storage and librarian metadata
```

La struttura finale dipenderà dai campi che la PC1X accetta realmente. `Oscillator` nella UI
significherà `Source / Keymap / waveform disponibile nel motore`: non promette campioni, wavetable
o algoritmi che non esistono nell'hardware.

## Principi non negoziabili

1. Nessun SysEx proprietario viene inventato.
2. Prima di ogni scrittura viene creato un backup verificato.
3. Si scrive soltanto in locazioni User sacrificabili finché il protocollo non è stabile.
4. I byte sconosciuti vengono conservati senza modificarli.
5. Ogni serializer deve superare un round-trip binario identico prima della scrittura.
6. Ogni nuovo parametro viene validato con una modifica alla volta e confronto dei dump.
7. Una funzione non è completata senza test automatico, prova PC1X e aggiornamento di
   `FEATURES.md`.
8. Se una fase dimostra un limite hardware, il limite viene documentato e non aggirato con dati
   non verificati.

## Traccia A - Fondazione SysEx sicura

### A1. Inventario hardware

Registrare per ogni tastiera di prova:

- versione del sistema operativo;
- Device ID SysEx;
- ROM opzionali installate;
- quantità di memoria User libera;
- modalità MIDI e canali di ricezione;
- checksum o identificativo del backup iniziale.

**Gate A1:** configurazione riproducibile e annotata prima di qualsiasi scrittura.

Stato del test User 001: il dump originale contiene Device ID `0` e l'utente ha riferito che il
parametro Global Device ID della sua PC1X è `0`. Le fotografie del menu Global mostrano
`OS Version: 1.01` ed `Expansion: No`; il secondo dato riguarda la scheda di espansione e non va
interpretato come assenza delle ROM di fabbrica incluse nella PC1X. La porta Android MIDI della CME risulta aperta in entrambe le direzioni;
il dump originale e le sue copie sono stati confrontati via SHA-256. Una corrispondenza di hash
non dimostra che un restore sia stato accettato dalla tastiera.

### A2. SysEx Capture Vault

Implementare nell'app:

- cattura completa dei messaggi SysEx;
- salvataggio `.syx` con data, dispositivo, operazione e note dell'utente;
- controllo `F0 ... F7`, dimensione e integrità del framing USB;
- visualizzazione HEX e confronto fra acquisizioni;
- esportazione dei file tramite storage Android;
- archivio locale immutabile dei dump originali.

**Gate A2:** acquisire due volte lo stesso Program e ottenere payload identici oppure spiegare ogni
campo variabile.

### A3. Restore controllato

- scegliere un Program User sacrificabile;
- acquisirne il dump;
- modificarlo dal pannello PC1X;
- riprodurre il dump originale;
- verificare nome, suono, controller ed effetti;
- verificare riavvio, riconnessione e assenza di corruzione degli altri oggetti.

**Gate A3:** dump e restore dello stesso oggetto riusciti almeno tre volte.

**Primo ciclo hardware, 9 novembre:** su User 001 Solar Lead, PC1X OS 1.01, Device ID 0,
Expansion No e CME C2MIDI Pro, l'utente ha salvato Rvrb Time a 3.0s e acquisito un dump;
l'app debug ha inviato il dump originale di 1419 byte con Rvrb Time 1.9s. Dopo aver riselezionato
User 001, l'utente ha letto 1.9s e il dump di ritorno è risultato identico byte per byte all'originale
(SHA-256 `44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893`). Subito dopo
l'invio è arrivato un messaggio di 16 byte con tipo `02`, coerente con DACK nella documentazione
K2600, ma non è stata stabilita una specifica PC1X generale. File e metadati sono conservati in
`research/captures/2026-11-09-restore-proof`. Risultato: **1 ciclo su 3**, solo questo Program e
questa configurazione; controlli di riavvio, riconnessione e altri oggetti ancora da eseguire.

**Secondo ciclo hardware:** la variante 5.0s è stata confermata con due dump identici. Un primo
invio ha ricevuto una risposta di 17 byte coerente con un `DNAK` codice 1 K2600; la semantica
PC1X non è dimostrata e la causa non è nota. Su richiesta dell'utente è stato eseguito un solo
nuovo invio, con risposta identica a quella osservata nel primo ciclo. L'utente ha letto 1.9s dopo
la riselezione e il nuovo dump è identico all'originale. Risultato: **2 letture di ritorno riuscite
su 3 previste, con un tentativo intermedio non riuscito/non spiegato**. Non trattare il flusso come
affidabile fino a quando la risposta e la condizione che l'ha causata non siano gestite e chiarite.

**Terzo ciclo hardware, 10 novembre:** la build debug aggiornata ha acquisito un dump iniziale
identico all'originale, poi un dump della variante Rvrb Time 3.0s identico alla precedente prova
3.0s. Dopo l'uscita dal menu EDIT/DUMP, il test ha inviato soltanto il dump originale User 001;
la risposta di 16 byte coincide con le due risposte positive osservate in precedenza. Dopo la
riselezione di User 001, il dump finale è identico byte per byte all'originale. Sono quindi **tre
letture di ritorno riuscite sullo stesso slot e sullo stesso dump originale**, con un tentativo
intermedio di risposta simile a rifiuto ancora inspiegato. L'utente ha riferito che Rvrb Time
**sembra** essere tornato a 1.9s; si conserva questa conferma visiva come indicativa, distinta
dal confronto binario esatto. Catture e hash sono in
`research/captures/2026-11-10-restore-proof`. Il solo numero di cicli non chiude A3: restano
riconnessione e controlli collaterali. La successiva prova mirata su un valore FX
generato è descritta sotto; non abilita una scrittura generale.
Un ulteriore dump di User 001, acquisito dopo il riavvio della PC1X dichiarato dall'utente,
è ancora identico all'originale: persistenza verificata per questo solo Program.

**Verifica hardware breve, 11 novembre:** la build debug ha inviato solo due catture
esatte già osservate di User 001 Solar Lead: variante Rvrb Time 3.0s (`96d002…`)
e originale 1.9s (`44ed6e…`). Prima dell'invio, un nuovo dump dello slot era identico
all'originale. Dopo l'invio 3.0s e la riselezione del Program, **il primo dump di
ritorno è identico byte per byte alla variante osservata**. Dopo l'invio originale,
**il secondo dump di ritorno è identico byte per byte al backup iniziale**.
Entrambi gli invii hanno prodotto la stessa risposta breve già vista nei cicli
riusciti, ma la verifica si basa sui dump di ritorno. Le cinque catture e i
metadati sono in `research/captures/2026-11-11-write-proof`. Questa prova dimostra
che una variante FX già osservata può essere scritta e poi ripristinata nello
slot User 001. Non verifica altri slot, valori SysEx generati ex novo, keymap,
algoritmi o parametri DSP; resta non spiegato il precedente rifiuto intermittente.
Per il primo test su un campo profondo serve un'ipotesi circoscritta e un rollback
già verificato, senza ripetere una lunga campagna di dump.

**Valore FX generato dall'app, 11 novembre:** partendo ancora dal backup originale
User 001, la build debug ha cambiato il solo byte decodificato 60 da `0E` a `10`,
un codice intermedio non presente nei dump precedenti. Il messaggio generato ha
hash atteso `fb930b8b…`, verificato nell'app prima dell'invio. Dopo la riselezione
del Program, **il dump PC1X di ritorno è identico byte per byte al messaggio
generato**. Dopo il ripristino originale 1.9s, il dump finale è identico byte per
byte al backup iniziale. La prova, i cinque file e i metadati sono in
`research/captures/2026-11-11-generated-fx-proof`. Questo valida per un solo
parametro FX la generazione, l'accettazione, la memorizzazione e il rollback.
Il valore in secondi sul display e il risultato all'ascolto non sono stati
annotati; nessun altro slot User è stato controllato. Non estendere la conclusione
a keymap, algoritmi, descrittori DSP o altri effetti. Il prossimo test deve
isolare un solo campo profondo candidato, con lo stesso confronto binario e
rollback immediato.

**Campo keymap candidato, 11 novembre:** il test successivo ha cambiato nel
solo User 001 Solar Lead l'ID keymap del layer 1 da 174 a 177, un ID già presente
nei layer 3 e 4 dello stesso Program. Il frame generato differisce dal backup
per un solo byte decodificato e il controllo finale ricalcolato. Dopo la
riselezione, **il dump di ritorno è identico byte per byte al frame generato**;
dopo rollback, **il dump finale è identico byte per byte al backup originale**.
L'utente ha suonato alcune note, ma la differenza timbrica non era chiara.
La prova conferma che questo campo può essere modificato e memorizzato nel
solo User 001, non ancora l'effetto udibile della keymap. Non estendere il
risultato ad algoritmi o parametri DSP. Evidenze e limiti sono in
`research/captures/2026-11-11-keymap-proof`. Il prossimo esperimento utile
resta **strutturale**: verificare uno schema alla volta con frame generato,
dump di ritorno identico e rollback. Su richiesta dell'utente, la valutazione
all'ascolto è rinviata e non è un requisito per i prossimi test di protocollo.
Nel corpus ufficiale PC2 GM nessuna delle combinazioni complete dei tre ID DSP
compare con più di un ID algoritmo: cambiare il solo algoritmo lasciando i tre
stadi invariati non ha un precedente valido nel riferimento. Non fare questa
scrittura sulla PC1X finché non si trova una combinazione coerente o una fonte
più precisa. Il prossimo lavoro offline è identificare un parametro interno
isolabile **all'interno di uno stadio DSP** mantenendo gli ID funzione invariati.

Un confronto successivo di 337 layer PC2 e PC1X ha trovato quattro coppie con
una sola differenza nei descrittori e ID candidati invariati. Due coppie PC2
differiscono al byte 216 del layer, nello slot candidato Amp; Solar Lead PC1X
layer 3 e 4 differisce al byte 229 dello stesso slot. In ogni coppia cambiano
anche byte esterni ai descrittori: non conosciamo ancora il significato dei campi
né se siano modificabili. La prossima evidenza utile è una variazione con
parametro noto, ad esempio due salvataggi PC2 creati da un editor con una sola
impostazione documentata modificata, da confrontare poi con i dati PC1X senza
trasferire Program tra strumenti. Dettagli in `SOUND_DESIGN_RESEARCH.md`.

## Traccia B - Decodifica degli oggetti

**Vincolo emerso il 10 novembre:** il manuale PC1X limita il Program Editor del pannello a
valori iniziali di cinque controller e agli effetti. La PC2 documenta editing di layer e
parametri DSP, ma il suo formato osservato differisce dai dump PC1X; il suo manuale non
autorizza a trasferire layout o Program. Per approfondire il motore PC1X servono quindi
evidenze indipendenti sul formato, oppure un editor storico validato in sola lettura contro i
nostri dump, prima di qualunque test di scrittura. La ricostruzione offline di 20 varianti FX
misurate coincide byte per byte con le catture; dimostra soltanto impacchettamento e somma
candidata per quei campioni. Vedere `docs/SOUND_DESIGN_RESEARCH.md`.

Il confronto offline con dieci Program PC2 ufficiali mostra regioni allineate e conferma
indipendentemente l'offset candidato dell'ID FX-A mediante i nomi degli effetti documentati.
I corpi PC2 hanno 1306 byte, quelli PC1X 1218, con impacchettamento diverso. È una pista per
riconoscere campi comuni e non autorizza Program PC2 sulla PC1X.

Un secondo riferimento offline, `Internal.pc2` dell'editor storico PC2 Manager, contiene
`Solar Lead` e `Piano & Strings`. Nei corpi compatti corrispondono in ordine 759/760 e
675/676 byte ai rispettivi dump PC1X; l'unico byte diverso in entrambi cade nell'offset
candidato del routing FX. La provenienza è terza parte e i blocchi aggiuntivi PC1X restano
sconosciuti. Il confronto è riproducibile con `tools/analyze_pc2_manager_alignment.py` e
descritto in `docs/SOUND_DESIGN_RESEARCH.md`.

Un incrocio successivo ha individuato quattro posizioni candidate per ID keymap a 16 bit:
offset decodificati 452, 684, 916 e 1148, distanziati di 232 byte. I due Program PC1X
producono ID coerenti con i loro timbri (Solar Lead: 174/174/177/177; Piano & Strings:
20/18/16/110), e dieci Program PC2 ufficiali riportano negli stessi punti ID di Electric
Piano coerenti con la tabella storica PC2 Manager. La ripetizione suggerisce quattro blocchi
da 232 byte dopo un'intestazione di 290 byte. L'app mostra ID e nomi come candidati
in `INSPECT FRAME`; la successiva prova User 001 ha scritto e ripristinato un solo
ID del primo layer con dump di ritorno identici. Non è ancora disponibile un
editor generale. Il prossimo lavoro è identificare altri campi dei blocchi con
confronti indipendenti, senza attribuire loro una funzione dai soli valori raw.

L'archivio ufficiale PC2 `GMRAM.zip`, analizzato offline, contiene 128 Program con corpi
di 290 + 232 × 1–4 byte: conferma la dimensione dei blocchi su 293 layer indipendenti.
L'offset relativo 180 assume solo ID 1, 2 o 3 e corrisponde plausibilmente al numero di
algoritmo della tabella PC2 Manager; restano da identificare le funzioni DSP interne.
Il risultato è in `docs/SOUND_DESIGN_RESEARCH.md` e riproducibile con
`tools/analyze_pc2_gm_structure.py`. Nessun file GM è stato inviato alla PC1X.
Un audit dei 93 dump Program PC1X dell'8–10 novembre conferma che i quattro ID keymap e
gli ID algoritmo candidati restano stabili in tutte le variazioni di controller ed FX
registrate. Sono 52 frame distinti; il controllo non sostituisce una prova con una
modifica isolata di keymap o algoritmo.
Tre offset relativi per layer (183, 199, 215) sono ora candidati per funzioni DSP.
I primi due coincidono con gli ID della tabella DSP storica nella grande maggioranza
dei 293 layer GM ufficiali; il terzo ha sempre ID 1. La vecchia interpretazione
`Lowpass → Shaper/None → Amp` viene ritirata: l’editor PC2 mostra il secondo
descrittore come risonanza del filtro anche quando il suo ID è 19 o 60. I tag
`50/51/52` esadecimali agli offset relativi 182/198/214 ricorrono in
tutti i 293 layer GM e nei 93 dump PC1X validi. Individuano tre descrittori da 16
byte per layer; i descrittori completi sono stabili nelle prove PC1X su controller
ed effetti. I 14 byte oltre a tag e ID in ciascun descrittore non sono ancora
interpretati. L’app mostra gli ID raw in sola lettura; le sole prove debug vincolate sono riportate negli aggiornamenti successivi.

**Campionamento minimo concordato:** proseguire prima con i dump già acquisiti e le fonti
verificabili. Chiedere una nuova acquisizione soltanto per una domanda binaria precisa che i
dati esistenti non risolvono, preferibilmente un dump alla volta. Prima di salvare una copia
di Program factory verificare che lo slot User scelto sia sacrificabile; preservare i riferimenti
User 000, 001 e 127. Un dump di un altro Program può mostrare nuove differenze strutturali, ma
non identifica da solo keymap o DSP perché cambia più di un parametro contemporaneamente.

### Secondo Program — Solar Lead User 000 (8 novembre 2026)

- Copia del factory Primary 080 salvata dall'utente in User 000; User 127 resta separato.
- Due dump invariati consecutivi con CME C2MIDI Pro e Android MIDI: 1.419 byte, identici
  byte per byte, F0/F7 valido, nessun byte interno maggiore di 7F; SHA-256
  `8f7626dd3bf0105aa45df40fc48c218830f7c6087cca858a566bfa86df4165b5`.
- Per questo messaggio `(penultimo - somma byte[1..lunghezza-3]) mod 128 = 8`, mentre i
  messaggi Piano & Strings User 127 davano 88: la costante osservata nel primo Program non è
  generale. Rimangono sconosciuti perimetro effettivo e semantica del controllo.
- La lunghezza è inferiore di 5 byte al Program precedente e il nome visibile nel messaggio è più
  corto di 5 caratteri; questa correlazione non prova ancora la struttura dei campi. Gli offset
  assoluti osservati sul primo Program non vanno riutilizzati senza verifiche indipendenti.
- Analisi offline successiva sui cinque campioni reali salvati nel progetto (due Program): la somma
  dei byte dall'offset `terminatore_nome + 2` fino al byte prima del penultimo, modulo 128, coincide
  con il penultimo byte in tutti e cinque i campioni. Anche altri intervalli iniziali danno relazioni
  costanti perché l'header osservato è comune; ciò non stabilisce dove inizi il checksum reale.
  L'inspector segnala solo se questa somma candidata coincide, come indicazione sperimentale e non
  come prova di integrità o autorizzazione al restore; è facilmente falsificabile da modifiche
  compensanti. Ulteriori Program, nomi e header sono necessari.
- Serie dichiarata Mod Wheel 0 → 32 → 64 → 0, con salvataggio a ogni acquisizione: quattro
  dump da 1.419 byte validi nel framing e dati a 7 bit. Rispetto al primo dump a 0, per valore 32
  cambiano offset zero-based 40 `00 → 20` e penultimo 1417 `76 → 16` (hex), SHA-256
  `b385c4e73803f5b2525e85183498f1a6a7b04466ce6a70b68474bf42a84f0518`; per valore 64,
  40 `00 → 40` e 1417 `76 → 36`, SHA-256
  `9ae0e442c72f8d9615fc7adeccd65912b183b0b78f6bd227ccd8bf6a052d252b`. L'ultimo 0 torna
  identico al primo e ai due dump originali (`8f7626dd3bf0105aa45df40fc48c218830f7c6087cca858a566bfa86df4165b5`).
  L'offset di Mod Wheel è 5 byte prima dell'offset 45 del primo Program, come la differenza nella
  lunghezza dei nomi; ciò è compatibile con un blocco a posizione variabile, non ne prova il parsing.
  La relazione empirica della somma ha costante 8 per tutti e quattro; ambito e algoritmo ignoti.
- Serie dichiarata Knob C 0 → 32 → 35 → 0, con Mod Wheel 0 e salvataggio a ogni dump:
  quattro messaggi da 1.419 byte con framing e dati a 7 bit validi. Rispetto a C 0, C 32 cambia
  offset 34 `00 → 08` e 1417 `76 → 7E`, SHA-256
  `d7d92aede5bfaaac321e7d5e148c3bbbf75440c763fc7f5ec2e0e87f7becb798`; C 35 cambia
  34 `00 → 08`, 35 `0F → 6F`, 1417 `76 → 5E`, SHA-256
  `016ebe151160cfcc7efcf02564af52b5bd0129fc8db945f6eeb75ae16038933f` (hex). Il ritorno a 0
  è identico al riferimento. L'andamento è coerente con i bit osservati su Piano & Strings agli
  offset 39–40, spostati di 5 byte, anche con dati adiacenti differenti. Rimane un'ipotesi
  limitata a questi due Program, non una specifica di scrittura.
- Serie dichiarata Solar Lead Knob D 0 → 1 → 35 → 0, con Mod Wheel e Knob C a 0 e altri
  controller invariati: quattro dump da 1.419 byte con framing e dati 7-bit validi. Riferimento D 0:
  SHA-256 `2eb11136fa4fb751256b9e62c0c3044af36709e7471f93f932e6bd5176a4215d`; valore 1:
  offset 36 `00 → 10`, penultimo 1417 `77 → 07`, SHA-256
  `d07c852fe83764d1b478f03e009c0884a9188efbbcf4fdeae7e4a962fff75bcb`; valore 35:
  offset 35 `00 → 04`, 36 `00 → 30`, 1417 `77 → 2B`, SHA-256
  `8e72bbf3e9a78d33cbec2d6e2a38c01c851bdf73319e8eda39390e070c6a6fce` (hex).
  Ritorno a 0 identico al primo. Coerente con l'ipotesi su Knob D del primo Program, con offset
  anticipati di 5 byte. Utente riferisce Knob D 127 durante la precedente serie Solar Lead.
- Serie dichiarata Solar Lead SW2 0 → 127 → 0, con Mod Wheel, Knob C e D a 0: tre dump
  da 1.419 byte, framing e dati 7-bit validi. A 127 cambiano offset zero-based 36 `00 → 07`,
  37 `00 → 78`, penultimo 1417 `77 → 76` (hex), SHA-256
  `624217795b7ad45c77342061a820c91ac0c83c52ac3acc3ad8afe642281fbe5c`. Il ritorno a 0
  coincide con il primo, SHA-256 `2eb11136fa4fb751256b9e62c0c3044af36709e7471f93f932e6bd5176a4215d`.
  Anche questa variazione corrisponde agli offset 41–42 del primo Program, anticipati di cinque.
- Serie dichiarata Solar Lead SW4 0 → 127 → 0, altri controller invariati: tre dump da
  1.419 byte con framing e dati 7-bit validi. A 127 cambiano offset zero-based 38 `00 → 01`,
  39 `00 → 7E`, penultimo 1417 `77 → 76` (hex), SHA-256
  `3f05a9f08b6e207d4e3a7119dd9a86d9b9262fec4dd01c37fde3548a9c935f2c`. Il ritorno a 0
  coincide con il primo, SHA-256 `2eb11136fa4fb751256b9e62c0c3044af36709e7471f93f932e6bd5176a4215d`.
  Coerente con la variazione SW4 del primo Program agli offset 43–44, anticipati di cinque.

### B1. Corpus di fixture reali

Creare coppie di dump cambiando un solo elemento per volta:

- nome del Program;
- uno dei cinque Controller Value;
- Program base o layer, se accessibile;
- un effetto e un singolo parametro FX;
- range, transpose e canale in una Setup;
- nome e destinazione di salvataggio.

Ogni coppia deve avere contesto, valore prima/dopo e firma SHA-256.

### B2. Struttura comune

Identificare senza ancora scrivere:

- manufacturer ID e product/device ID;
- tipo e numero dell'oggetto;
- lunghezza e segmentazione;
- nome;
- payload;
- checksum o terminatore;
- riferimenti ad altri oggetti.

Valutare anche il vecchio PC2 Manager esclusivamente come materiale di ricerca: file prodotti,
Program di esempio e differenze binarie possono accelerare l'analisi, ma non sono una specifica e
non autorizzano scritture sulla PC1X.

### B3. Inspector read-only

Costruire un decoder che mostri:

- campi compresi;
- blocchi ancora ignoti;
- offset e valore raw;
- differenze fra due versioni;
- riferimenti plausibili a Program, keymap, layer ed effetti.

Il modello dati deve conservare anche tutti i byte non compresi.

**Gate B:** decode → encode deve produrre lo stesso identico payload per tutte le fixture.

**Verifica parziale:** l'impacchettamento sperimentale a 7 bit è stato decodificato e ricodificato
in memoria senza differenze su 89 dump catturati (con duplicati), come documentato in
`docs/SOUND_DESIGN_RESEARCH.md`. Questo verifica il trasporto binario nei campioni, non il modello
completo di Program, le sue dipendenze o la sicurezza della scrittura: Gate B resta aperto.

### Esperimento User 127 — Mod Wheel (8 novembre 2026)

- CME C2MIDI Pro, Program User 127 `Piano & Strings`, dump di riferimento duplicato identico;
- dopo la lettura a display `Mod Wheel: 0`, impostato `64` e salvata la copia User 127;
- nuovo dump: 1.424 byte, framing F0/F7 valido e dati interni a 7 bit; SHA-256
  `e4758946b2c8d992e346442811669530901e3393bf260b952136c33488c42d1f`;
- confronto con SHA-256 di riferimento `c12a0494991cd3d9c4ca6ad2644f9728d1f9e02ac999c3f70353d01159538521`:
  offset zero-based 45: `00 → 40`; offset 1422 (penultimo byte): `18 → 58`;
- ipotesi, non ancora specifica verificata: il primo byte potrebbe rappresentare il valore controller
  e il secondo un dato di controllo; nessun algoritmo di checksum è ancora identificato;
- la prima lettura `0` è il valore corrente visualizzato e non prova da sola il valore salvato nel dump
  di riferimento: ripetere con valori controllati e più acquisizioni prima di attribuire significati.
- Successivo dump dopo ritorno dichiarato a `Mod Wheel: 0`: 1.424 byte identici byte per byte ai due
  dump iniziali (stesso SHA-256 `c12a0494991cd3d9c4ca6ad2644f9728d1f9e02ac999c3f70353d01159538521`).
  Questo rafforza l'associazione degli offset 45 e 1422 al cambiamento 0 → 64 → 0; restano da
  verificare altri valori, altri Program e la natura del byte finale prima di implementare scritture.
- Con `Mod Wheel: 32`, ulteriore dump valido di 1.424 byte, SHA-256
  `8ed0788dc0e3e5792867e37122c0bcd07e2a752275610c5883303cc0337a2f2d`: rispetto a 0,
  offset 45 `00 → 20` e offset 1422 `18 → 38` (hex); nessun altro byte differente.
  Per questo Program i valori 0, 32 e 64 sono associati direttamente al byte 45; il byte 1422
  varia in modo coerente con un possibile controllo, ma il suo algoritmo resta non verificato.
- Con `Mod Wheel: 127`, dump valido di 1.424 byte, SHA-256
  `121f64fd4f5ec07afbee9a9d4ddd187da36cb1a3ad8a66bde8192e84027379ed`: rispetto a 0,
  offset 45 `00 → 7F` e offset 1422 `18 → 17` (hex), senza altre differenze. I quattro
  valori osservati sono compatibili con incremento modulo 128 del byte 1422, ma non dimostrano
  il suo algoritmo né l'ambito del controllo. Necessari altri campi e altri Program.
- Esperimento successivo: Mod Wheel lasciata a 127; `Knob C` letto a 0 e impostato a 32, salvato
  e riacquisito User 127. Dump valido di 1.424 byte, SHA-256
  `4c07edb0a46191f8bed420739866ed7b1cfc7e3cbf25fb23c775a9f4fa936713`.
  Rispetto al dump Mod Wheel 127 precedente differiscono solo offset zero-based 39 (`00 → 08`)
  e 1422 (`17 → 1F`), in esadecimale. Il valore Knob C non appare quindi come byte MIDI diretto:
  possibile rappresentazione a bit impacchettati, ancora da verificare con altri valori. Il 0 iniziale
  era il valore corrente mostrato sullo strumento, non una lettura indipendente del valore salvato.
- Con `Knob C: 64`, Mod Wheel lasciata a 127, nuovo dump valido 1.424 byte, SHA-256
  `a3a77cdb090e821ed8c3e52568026589f22770114771cb8e2be45122478a2f4d`: rispetto al riferimento
  Knob C 0 visualizzato differiscono offset 39 (`00 → 10`) e 1422 (`17 → 27`), in hex.
  I valori 32 e 64 sono compatibili con porzioni del valore conservate a gruppi di bit; occorrono
  valori non divisibili per quattro per individuare gli eventuali bit rimanenti.
- Con `Knob C: 1`, Mod Wheel 127, dump valido 1.424 byte, SHA-256
  `a2b9cb329850c586d7ea530bea6d3dbdacc62774a04c56f999a2964f15bd72d5`: rispetto al
  riferimento Knob C 0 visualizzato variano offset zero-based 40 (`08 → 28`) e 1422 (`17 → 37`),
  in hex. I bit bassi sembrano coinvolgere un byte differente dall'offset 39. Si tratta ancora di
  un'ipotesi da verificare con altri valori e non di una specifica di scrittura.
- Con `Knob C: 2`, Mod Wheel 127, dump valido 1.424 byte, SHA-256
  `cc8b4aec2a2fbebfedd9c6e12c8d8fd16780e95784b0f064677938f2c5a0cd81`: rispetto al riferimento
  Knob C 0 visualizzato cambiano offset 40 (`08 → 48`) e 1422 (`17 → 57`), in hex. I valori 0,
  1, 2, 32 e 64 suggeriscono che i due bit meno significativi di Knob C occupino i bit 5–6
  dell'offset 40 e i successivi bit interessino l'offset 39. Da verificare valori misti e altri Program;
  non implementare scritture né dedurre un checksum definitivo da queste sole osservazioni.
- Con `Knob C: 35`, Mod Wheel 127, dump valido 1.424 byte, SHA-256
  `43a3fed9be1a661b12c018294ca1f09bf29e0fe8926242eaca81dccb33d0208c`: rispetto al riferimento
  Knob C 0 visualizzato variano offset 39 (`00 → 08`), 40 (`08 → 68`) e 1422 (`17 → 7F`), hex.
  Il valore misto è coerente con l'ipotesi della distribuzione su due byte e con l'incremento del
  presunto byte di controllo secondo la somma delle variazioni. Resta da verificare su altri dati.
- Esperimento `Knob D`: con Mod Wheel 127 e Knob C 35, il valore corrente visualizzato per D era 64;
  impostato a 32, salvato User 127 ed eseguito dump valido di 1.424 byte, SHA-256
  `2dd0a83afe498361e5721c174c2dff4c276da0f0059ad14283a621b5a70a3b82`. Rispetto al dump
  immediatamente precedente cambiano solo offset 40 (`68 → 64`) e 1422 (`7F → 7B`), in hex.
  L'offset 40 è già coinvolto nelle prove su Knob C, quindi contiene apparentemente campi condivisi;
  la modifica di D da sola va confermata tornando a 64, dato che il valore iniziale era corrente
  e non una lettura indipendente del valore salvato.
- Dopo ritorno di `Knob D` a 64, nuovo dump di 1.424 byte identico byte per byte al riferimento
  immediatamente prima della variazione a 32 (SHA-256
  `43a3fed9be1a661b12c018294ca1f09bf29e0fe8926242eaca81dccb33d0208c`). La sequenza
  64 → 32 → 64 rafforza l'associazione con gli offset 40 e 1422, senza definire ancora l'intero campo.
- Lotto successivo, nell'ordine indicato dall'utente, con Mod Wheel 127 e Knob C 35: Knob D 1, 2 e
  35 producono tutti dump di 1.424 byte con framing F0/F7 e dati interni a 7 bit validi. Rispetto
  al riferimento Knob D 64 (`offset 40=68`, `41=00`, `1422=7F`, hex):
  - D 1: offset 40 `60`, 41 `10`, 1422 `07`, SHA-256
    `266015493c14bf366646131e8be5bcef4be6cbb0ddc98810f3abf56fcac7c309`;
  - D 2: offset 40 `60`, 41 `20`, 1422 `17`, SHA-256
    `5cea3977148a9d54b260ef772e92d3bf6ccfd8ea410ec35880b4dbb968d8d73a`;
  - D 35: offset 40 `64`, 41 `30`, 1422 `2B`, SHA-256
    `01bf0c3d1a0a5c585fa4975f4fed15edb25cd3edc30eead95decbf7ca3eed246`.
  I dati suggeriscono un ulteriore campo distribuito tra offset 40–41; i bit degli altri controller
  nello stesso byte vanno preservati. Nei quattro dump il penultimo byte è coerente con la somma dei
  byte 1..1421 più una costante 88, modulo 128; ciò non individua ancora l'intervallo effettivo né
  prova un checksum generale. Servono altri Program e variazioni di header prima di usarlo in scrittura.
- Controllo successivo sull'intero corpus presente sul tablet: tutti i 31 messaggi di 1.424 byte
  esaminati rispettano `(penultimo - somma byte[1..1421]) mod 128 = 88`. I messaggi provengono
  dallo stesso Program User 127 e comprendono duplicati: l'accordo è utile ma non indipendente e
  non prova la costante o il perimetro di un checksum generale. L'analisi attuale considera solo
  catture dell'8 novembre 2026.
- Estremi Knob D, nello stesso contesto: D 0: offset 40 `60`, 41 `00`, 1422 `77`, SHA-256
  `8426dbab058ad1cb6aa8dcaa5c47f4a6df9f693ae46602a8caa185ca291b41cf`; D 127: offset 40
  `6F`, 41 `70`, 1422 `76`, SHA-256
  `1b0e6c3d8586537db2a620a7a4e1fe89188c52d247432645162a871a3c3d235a`. Entrambi 1.424 byte,
  framing e dati 7-bit validi. Ipotesi di sola lettura coerente con 0, 1, 2, 32, 35, 64 e 127:
  `D = ((byte[40] & 0x0F) << 3) | ((byte[41] >> 4) & 0x07)`. Vale solo per i dump esaminati;
  l'app non deve scrivere oggetti sulla base di questa ipotesi senza ulteriore verifica.
- SW Button 2: con Mod Wheel 127, Knob C 35 e Knob D 127, display iniziale SW2 0;
  impostato 127, salvato e acquisito, poi impostato 0, salvato e riacquisito. Tutti i messaggi
  sono lunghi 1.424 byte, framing e dati 7-bit validi. Il dump SW2 127, SHA-256
  `7444d781f90c8021f6c48f5f58d4f6a674ee13839ac74b0adec55d0c805b3b24`, differisce dal
  riferimento SW2 0 solo a offset zero-based 41 (`70 → 77`), 42 (`00 → 78`) e 1422
  (`76 → 75`), in hex. Il dump di ritorno a 0 è identico byte per byte al riferimento, SHA-256
  `1b0e6c3d8586537db2a620a7a4e1fe89188c52d247432645162a871a3c3d235a`. L'offset 41 è condiviso
  con il campo candidato di Knob D; non inferire ancora una specifica generale di scrittura.
- Lotto dichiarato SW2 1 → 64 → 0: tre messaggi validi da 1.424 byte. Rispetto al precedente
  riferimento SW2 0 (`1b0e6c3d8586537db2a620a7a4e1fe89188c52d247432645162a871a3c3d235a`):
  il primo cambia offset 42 `00 → 08`, 1422 `76 → 7E`, SHA-256
  `52d9c405f7ddeb6660be54092626eda77d3ce820ac6bb7d57ef840f7214af763`;
  il secondo cambia offset 41 `70 → 74`, 1422 `76 → 7A`, SHA-256
  `b5d4ea3677669a1624bd4288a58242aa433de19fc425f6319915cd1c70b1323f`.
  Il terzo, dichiarato 0, è invece identico al primo (SHA-256 `52d9...f763`), non al riferimento 0.
  Non assegnare con certezza valore 0 a quest'ultima acquisizione: chiarire valore mostrato e
  salvataggio, quindi ripetere. Possibili cause non determinate includono valore o salvataggio diverso.
- Ripetizione successiva dichiarata SW2 0: dump 1.424 byte identico byte per byte al riferimento
  `1b0e6c3d8586537db2a620a7a4e1fe89188c52d247432645162a871a3c3d235a`. Il valore prima
  dell'operazione non è noto; il precedente dump anomalo rimane marcato come ambiguo.
- Ulteriore dump dichiarato SW2 1 identico byte per byte alla prima acquisizione dichiarata SW2 1,
  SHA-256 `52d9c405f7ddeb6660be54092626eda77d3ce820ac6bb7d57ef840f7214af763`. Il precedente
  dump dichiarato 0 resta ambiguo: l'identità dei dati non prova quale valore fosse stato salvato allora.
- SW Button 4: con Mod Wheel 127, Knob C 35, Knob D 127 e SW2 0, acquisiti in ordine SW4
  0 → 127 → 0, salvando ogni volta User 127. Tutti i messaggi sono lunghi 1.424 byte, con
  framing e dati 7-bit validi. SW4 127, SHA-256
  `1ba38a0681bebacb1f2ced774bc417a87dcedad31f2f676c0770d22420697d5d`, differisce dal
  riferimento SW4 0 solo agli offset zero-based 43 (`00 → 01`), 44 (`00 → 7E`) e 1422
  (`76 → 75`), in hex. Il dump di ritorno a 0 è identico al primo (SHA-256
  `1b0e6c3d8586537db2a620a7a4e1fe89188c52d247432645162a871a3c3d235a`). Gli estremi
  non bastano a determinare la codifica per valori intermedi né una specifica di scrittura.
- SW4, valori aggiuntivi 1 → 64 → 0, nello stesso contesto: tre dump validi da 1.424 byte.
  Rispetto a SW4 0: valore 1 cambia offset 44 `00 → 02` e 1422 `76 → 78`, SHA-256
  `29d23bc78b04a571519f7cb694eb0f730551f06052e1094cf8ce010ec2c2334d`; valore 64 cambia
  offset 43 `00 → 01` e 1422 `76 → 77`, SHA-256
  `4e16ad9fedb8ecc0851363ba385ecb4b3024ae9865a9c3a6e48a5c0b3a4d36e7`.
  Il ritorno a 0 coincide col riferimento. Osservazioni coerenti con
  `SW4 = ((byte[43] & 0x01) << 6) | ((byte[44] >> 1) & 0x3F)` per questo corpus; maschere e
  validità generale richiedono ulteriori verifiche, in particolare su altri Program.

## Traccia C - Scrittura progressiva

### C1. Campi a basso rischio

Abilitare nell'ordine:

1. nome di un Program User;
2. valori iniziali dei controller documentati;
3. riferimenti e mix degli effetti;
4. range e controller delle Setup;
5. un singolo campo profondo già identificato con certezza.

Ogni scrittura utilizza:

- anteprima delle differenze;
- backup automatico;
- checksum/validazione;
- conferma della locazione User;
- lettura di verifica dopo il salvataggio;
- pulsante Restore Previous Version.

### C2. Scrittura atomica del Program

Poiché la PC1X potrebbe non supportare modifiche realtime dei singoli parametri, l'app deve poter
ricostruire e inviare l'intero object mantenendo intatti i campi sconosciuti. Durante la trasmissione
servono throttling, timeout, gestione detach e protezione dalle doppie operazioni.

**Gate C:** almeno dieci cicli edit/write/read/restore sullo stesso slot senza divergenze binarie o
note bloccate.

## Traccia D - Deep Program Editor

Le sezioni vengono abilitate solo quando il relativo schema è verificato.

### D1. Layer editor

- numero e stato dei layer supportati;
- solo/mute;
- key e velocity range;
- transpose e fine tuning;
- volume, pan e velocity response;
- crossfade fra layer.

### D2. Source / Oscillator

- elenco delle keymap realmente disponibili nelle ROM installate;
- selezione della source per layer;
- pitch tracking;
- eventuali modalità sample playback;
- eventuali sorgenti sintetiche supportate dagli algoritmi PC1/PC2.

Non verranno mostrate scelte che l'hardware non può caricare. Se i Program object non contengono
questi campi o il firmware rifiuta le modifiche, questa sezione rimarrà read-only.

### D3. DSP e filtri

- algoritmi ammessi dal motore;
- blocchi DSP disponibili;
- filter type, cutoff, resonance e drive quando realmente presenti;
- key tracking e velocity modulation;
- routing seriale/parallelo soltanto se codificato nell'object.

### D4. Modulation matrix

- envelope amp/filter;
- LFO rate, shape, phase e depth;
- ASR e FUN disponibili;
- sorgenti fisiche e MIDI;
- destinazioni e profondità;
- vista grafica sorgente → destinazione.

### D5. Effects editor

- scelta algoritmi A/B;
- parametri dell'algoritmo;
- wet/dry e send per canale;
- routing A→B;
- preset FX e copia fra Program;
- gain staging per evitare clipping e differenze di volume ingannevoli.

**Gate D:** un Program creato dall'app deve poter essere salvato, ricaricato dopo un riavvio e
riprodotto senza dipendere dallo stato temporaneo del tablet.

## Traccia E - Sintesi e modulazione realtime dal tablet

Questa traccia aggiunge comportamento moderno anche quando un parametro interno non è scrivibile.

- macro XY e macro multi-parametro;
- LFO MIDI sincronizzati al clock;
- envelope MIDI attivati da nota o pedale;
- step modulation e motion sequence;
- morph A/B fra due scene di CC;
- randomizzazione entro range musicali;
- smoothing e rate limit per evitare zipper noise e saturazione MIDI;
- mapping di aftertouch, wheel, pedali e controlli touch;
- snapshot e scene richiamabili senza cambiare Program.

I modulatori possono agire soltanto sui CC/RPN/NRPN o parametri SysEx verificati che la PC1X
riconosce. Non sostituiscono un DSP interno assente.

## Traccia F - Performance synth moderna

- editor visuale di split e layer già iniziato con Keyboard Zones;
- Program, volume, pan, transpose ed effetti per zona;
- arpeggiatore per zona e MIDI Clock;
- sequenze e pattern per performance;
- scene, favorites e set list;
- transizioni con All Notes Off e controller reset selettivo;
- modalità live bloccata contro tocchi accidentali;
- controlli grandi e senza scroll per le operazioni sul palco.

## Traccia G - Librarian e versionamento

- inventario Program, Setup ed Effects;
- backup completo e incrementale;
- cronologia delle versioni per ogni suono;
- Compare A/B e rollback;
- tag, categorie, rating e ricerca;
- dipendenze fra Program, keymap ed effetti;
- rilevamento di slot occupati e conflitti;
- import/export di pacchetti con manifest di compatibilità OS/ROM;
- nessuna eliminazione definitiva senza backup recuperabile.

## Traccia H - Qualità sonora

La profondità tecnica non basta: ogni preset deve essere musicalmente migliore.

- confronto a volume percepito equivalente;
- controllo di clipping e rumore;
- verifica della risposta dinamica su tutta la tastiera;
- bilanciamento fra layer e velocity switch;
- test di voice stealing e polifonia;
- controllo mono/stereo e compatibilità live;
- preset di riferimento per lead, pad, bass, piano ibrido, texture ed effetti;
- scheda sonora con obiettivo, Program sorgente, parametri e limiti hardware;
- test d'ascolto A/B, idealmente con registrazione audio esterna in una fase successiva.

## Architettura software prevista

```text
ui/soundeditor
    Program Overview, Layers, Source, DSP, Modulation, FX, Compare

pc1x/objects
    modelli immutabili Program/Setup/Effects
    campi noti + raw unknown blocks

pc1x/sysex
    capture, framing, parser, serializer, checksum, throttling

library
    dump vault, metadata, versions, dependencies, import/export

performance
    macro engine, MIDI LFO, envelopes, motion sequences, scenes
```

Il layer UI non manipola mai byte raw. Il serializer è l'unico componente autorizzato a produrre
SysEx proprietario e accetta soltanto schemi versionati e verificati.

## Strategia in caso di limite hardware

Se i test dimostrano che un Program PC1X contiene soltanto Controller Value ed effetti, il progetto
non si ferma. La massima profondità diventa:

- composizione multitimbrica di più Program ROM;
- layer, split, velocity mapping e crossfade dal router;
- macro, LFO, envelope e motion sequence MIDI;
- effetti e routing documentati;
- scene e morph;
- librarian completo e backup SysEx.

Questo non equivale a cambiare le keymap interne, ma può comunque produrre strumenti complessi e
molto più dinamici dei singoli preset originali.

## Prossima milestone consigliata

**Aggiornamento ricerca:** i cinque dump locali sono coerenti con l'involucro e l'impacchettamento
descritti per K2600; la decodifica sperimentale colloca due variazioni controllate SW2/SW4 in byte
distinti. Si tratta di una correlazione fra modelli, non di una specifica PC1X né di una conferma
che parametri DSP interni siano accessibili. Dettagli, limiti e test ripetibili sono in
`docs/SOUND_DESIGN_RESEARCH.md`. Il confronto e la decodifica sono esclusivamente in lettura.
Il corpus dell'8 novembre ora comprende 51 acquisizioni verificate e copiate dal tablet; i tre dump
del 2 novembre sono stati eliminati dal Vault su richiesta dell'utente.

**SysEx Capture Vault v1** è implementato nell'app come prima fase del piano:

1. cattura e salvataggio di ogni messaggio SysEx completo ricevuto;
2. metadati, hash e verifica all'apertura;
3. export del `.syx` e sidecar;
4. confronto byte per byte fra due dump.

È stato aggiunto anche un inspector generico read-only per preparare l'analisi offline: verifica il
framing, distingue gli identificativi manufacturer a uno o tre byte e conserva l'offset del payload
senza attribuire significati Kurzweil non verificati.

**Passo operativo successivo:** confrontare offline i campioni disponibili con il corpo decodificato
e mappare soltanto i campi sostenuti da variazioni controllate. Quando sarà possibile tornare sulla
tastiera, acquisire coppie di dump mirate per effetti e altri parametri, con backup verificabile.
Prima di qualunque test di restore controllato A3 restano da verificare comportamento di scrittura,
destinazione e integrità: la funzione di restore non è esposta.

### Aggiornamento: campo candidato Amp su User 001

Un confronto controllato PC2 Manager ha individuato nel descrittore Amp un byte
che cambia con Adjust; il descrittore originale è identico in PC1X Solar Lead.
Sulla PC1X è stata poi verificata la scrittura isolata `06 → 05` all'offset
corpo `506`, con dump di ritorno identico e ripristino originale identico. La
semantica in dB sulla PC1X resta da verificare. Dettagli nelle prove archiviate
in `research/captures/2026-11-11-amp-proof`.

### Aggiornamento: campo candidato filtro su User 001

Una prova controllata PC2 Manager ha individuato un byte del descrittore filtro
coerente con il controllo Coarse; il descrittore originale coincide con quello
PC1X Solar Lead. Il 12 novembre, la PC1X ha memorizzato e restituito il valore
isolato `F4 → F5` a offset corpo `474`; il rollback è stato verificato identico
al backup. Restano da dimostrare la semantica in Hz, la risposta sonora e la
validità degli altri valori. Evidenze in
`research/captures/2026-11-12-filter-proof`.

### Aggiornamento: risonanza e interpretazione dei descrittori

Il confronto controllato offline nell'editor PC2 ha individuato un candidato
per `Resonance / Adjust` del layer 1, a offset corpo PC1X `490`; il descrittore
originale PC2 è identico a quello del Solar Lead User 001. Quattro salvataggi
PC2 variano soltanto il byte corrispondente. La scrittura e la semantica di
questo campo sulla PC1X non sono ancora verificate. L'analisi ha inoltre
smentito la lettura degli ID raw 19 e 60 come nomi di funzione indipendenti
dal contesto; l'Inspector aggiornato mostra solo i numeri.

### Aggiornamento: parametri e prova risonanza preparata

Nel riferimento PC2 isolato, 24 varianti controllate identificano candidati
per regolazione fine del filtro, tracking, sorgenti, profondità e inviluppo.
Un esempio a tre controlli è stato composto correttamente nel solo PC2; la
scrittura multipla PC1X resta da verificare. Un test debug User 001 è preparato
per il byte candidato risonanza layer 1 `EC → ED`, con backup originale e nuovo
dump richiesti nella sessione corrente. Nessun invio PC1X di questa variante è
ancora avvenuto.

### Aggiornamento: prova risonanza sulla PC1X

Il campo candidato risonanza layer 1 di User 001 Solar Lead è stato cambiato
`EC → ED` all'offset corpo 490. La PC1X ha restituito il frame modificato e il
rollback è risultato identico al backup. La semantica in dB e l'effetto sonoro
restano da verificare; il risultato riguarda questo valore e questo Program.
Evidenze in `research/captures/2026-11-12-resonance-proof`.

### Aggiornamento: prova combinata riuscita e strategia a blocchi

La PC1X ha restituito esattamente tre byte modificati insieme su User 001; il dump dopo ripristino è identico al backup. Per ridurre i dump, riutilizzare il dump finale come baseline solo nella stessa sessione e con destinazione, connessione e stato certi; attenersi comunque al guard dell'app. Dopo riavvio o reinstallazione serve una nuova cattura originale. Combinare campi distinti sostenuti da confronti controllati, una modifica per campo; confrontare tutto il frame restituito e ripristinare il backup, verificando ancora tutto il frame. Il dump finale può essere la baseline del blocco seguente. Se il risultato differisce o viene normalizzato, interrompere e suddividere il blocco. Salvare baseline, variante attesa, hash e prove dei singoli campi. La persistenza congiunta non dimostra la semantica o l'effetto di ogni campo.

`tools/audit_multifield_proof.py` verifica la prova già effettuata e calcola solo in memoria un candidato di sei campi distinti basato su confronti PC2 verificati. È una proposta offline, non ancora un invio né una composizione verificata nel PC2 o sulla PC1X. Le etichette e le unità sono riferimenti PC2.

### Preparazione prova a sei campi

Il candidato offline è ora generabile nella build debug con controllo dell'hash originale, controllo dei sei soli byte corpo modificati e hash del frame `597cc51db095ef85e950f23aaa0b440bb44ed5513d562e07ec8cf0a668e12534`. Un dump originale nuovo è necessario perché l'installazione ha riavviato l'app e la sessione. L'invio richiede cattura attiva, connessione e conferma della destinazione; il ritorno e il ripristino richiedono confronti completi. Nessuna semantica sonora è stata verificata e la prova non è ancora stata inviata.

### Prova a blocchi con confronto sonoro

La prossima variante è stata estesa a otto byte distinti, includendo due cambiamenti filtro/risonanza più ampi osservati nel PC2. Richiede un confronto A/B sulle stesse note e, indipendentemente, dump integrale e rollback verificato. Il confronto non isola i singoli campi e la presenza degli altri layer può mascherare la differenza. Build debug e verifica offline pronti; variante non installata né inviata. Dettagli in `research/captures/2026-11-12-multifield-proof/AUDIBLE_NEXT_TEST.md`.

La build debug con `AUDIBLE BATCH` è stata successivamente installata sul tablet: CME IN/OUT OK e cattura avviata. Non è ancora stata inviata alcuna variante.

La prova a otto campi ha restituito il frame atteso, con differenza sonora riconoscibile riferita dall’utente e ripristino verificato. Per collegare un campo a un effetto concreto, la prossima ipotesi prioritaria è il candidato filtro 474 isolato, senza prometterne la resa; dettagli e alternative in `research/captures/2026-11-12-audible-batch-proof/README.md`.

La prova filtro isolato `474: F4 → 00` è ora implementata e testata nella build debug, vincolata al backup noto e al dump originale nella sessione; non è installata né inviata. Dopo una reinstallazione la cattura va riavviata e servirà una nuova baseline. Il successivo confronto A/B e il dump della variante saranno seguiti dal rollback verificato.

Strategia per il prossimo A/B: un unico dump della variante isolata può verificare la persistenza mentre la stessa coppia di Program viene ascoltata su note, dinamiche e durate diverse. Annotare condizioni e risposte, senza trattarle come mappature indipendenti di altri campi. Dopo il ripristino serve il dump finale; la baseline va rinnovata se la sessione viene riavviata. Verificatore offline e limiti: `research/captures/2026-11-12-audible-batch-proof/README.md`.

Il candidato filtro isolato `474 F4 → 00` è stato restituito esattamente dalla PC1X; al ritorno all’originale l’utente ha riferito una differenza sonora e il dump finale coincide col backup. Il risultato è circoscritto a questo Program e non misura né garantisce Hz o dB.

Per velocizzare, `research/verified-fields-2026-11-12.md` consolida solo le prove del 12 novembre: sviluppare a partire dai valori e frame già osservati, chiedendo prove nuove soltanto per incertezze necessarie. Le prove di gruppo confermano la persistenza congiunta; l’isolamento serve quando occorre attribuire il contributo di un parametro.

L'Inspector ora riconosce i frame Solar Lead User 001 esattamente osservati durante le prove, confrontando l'hash completo e mostrando solo le evidenze disponibili. È un primo passo di consultazione per il librarian, non un editor o un meccanismo di restore; i dati ignoti rimangono ignoti. Build debug verificata offline, non installata in questa fase.

### Base offline per il futuro editor

`ExperimentalSolarLeadDraft` compone in memoria scelte discrete già osservate su User 001, inclusa la keymap candidata del layer 1, controllando che il backup originale corrisponda esattamente, che non vi siano valori contrastanti sullo stesso offset e che decodificando si ottenga il corpo voluto. I test ricostruiscono byte per byte la variante keymap, quella filtro isolata e quella a otto campi già catturate. Nessuna UI, export o invio MIDI usa il generatore. Una nuova combinazione non è una prova di accettazione della PC1X; gli altri Program, valori arbitrari e la semantica completa rimangono fuori ambito.

Ricerca sorgenti: identificata una correlazione fra due campi ripetuti per layer e le coppie di keymap stereo dei pianoforti PC2 ufficiali. Il nuovo campo candidato resta in sola lettura e non è da scrivere sulla PC1X prima di variazioni controllate. Evidenze e percorso di verifica in `research/stereo-source-candidates-2026-11-12.md`.

Sorgenti: il confronto PC2 controllato ha isolato i due campi dei selettori Keymap e Keymap2 in un Program stereo; la posizione PC1X candidata per Keymap2 resta da verificare sullo strumento e il comportamento in mono non è stabilito. Nessuna scrittura PC1X nuova: `research/pc2-editor-stereo-keymaps-2026-11-12/README.md`.

Il confronto PC2 sul selettore Stereo nel Solar Lead suggerisce un bit candidato a offset corpo PC1X 297, ma il secondo campo sorgente differisce fra PC2 e PC1X (999 contro 0). Non scrivere o attivare questa impostazione in PC1X senza chiarire il contesto; vedere `research/pc2-editor-solar-stereo-mode-2026-11-12/README.md`.

La verifica PC2 su Solar Lead layer 3 mostra la stessa variazione di bit `20` già vista sul layer 1 e una seconda keymap 124 visualizzata come Take6 Ooh Loop solo a Stereo attivo. Il campo e il flag corrispondenti nella PC1X restano candidati read-only, non validati per scrittura.

Esaminati i risultati firmware dell’altro agente nel repository GitHub: il pacchetto OS 2.02 comprende Preset Objects secondo il suo README, ma il payload e la relazione con gli User Program sono incerti. Le nostre prove hardware PC1X non erano disponibili nel suo rapporto: confronto e limiti in `research/github-firmware-crosscheck-2026-11-13.md`.

Filter Coarse PC2 verificato su quattro ottave C, e prove stereo PC2 riesaminate. Riepilogo per l’altro agente e limiti in `research/agent-handoff-filter-stereo-2026-11-13.md`. La prova facoltativa sul secondo campo PC1X resta da eseguire.

Inviluppo ampiezza: individuati offline nel PC2 quattro campi distinti per Attack/Release Adjust e Attack 1/Release 1, ciascuno variato indipendentemente su tre valori, e una variazione Natural ON/OFF. L’allineamento PC1X è limitato al confronto Solar Lead; nessun valore è stato inviato alla PC1X. Dettagli in `research/pc2-amp-envelope-2026-11-13/README.md`.

Ricerca Ampenv PC2 offline: mappati sette tempi e sei livelli con 39 confronti isolati; Loop e interpretazione del tempo 00 restano aperti. Candidati PC1X non verificati: [risultati](../research/pc2-ampenv-segments-2026-11-13/README.md).

Ampenv Loop: ricostruiti i valori osservati del selettore e del contatore nell'editor PC2; condividono un byte. Il candidato PC1X 406 rimane senza attribuzione. [Dettagli](../research/pc2-ampenv-loop-2026-11-13/README.md).

Ricerca LFO PC2: mappati Rate Control, Min/Max Rate, Phase e Shape per LFO 1 e 2. Restano aperti intervalli completi, sincronizzazione, destinazioni e verifica PC1X. [Prove](../research/pc2-lfo-2026-11-13/README.md).

Prima mappa modulazione PC2: nove controlli con tre varianti isolate ciascuno; il percorso LFO1 → frequenza filtro è documentato strutturalmente. Restano aperti Source 2, altre FUN, destinazioni e compatibilità PC1X. [Dettagli](../research/pc2-modulation-2026-11-13/README.md).

Source 2 PC2: completata la mappatura isolata dei quattro controlli nelle tre pagine Solar Lead. Da studiare intervalli numerici completi, altri DSP e compatibilità PC1X. [Prove](../research/pc2-source2-2026-11-13/README.md).
