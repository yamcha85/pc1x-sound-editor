# Stato, limiti e roadmap

## Risultato raggiunto

La prima condizione fondamentale è dimostrata:

```text
PC1X ⇄ USB-MIDI ⇄ Android
```

funziona in entrambe le direzioni senza usare il PC come ponte. Il tablet riceve dati affidabili
dalla tastiera e può cambiarne i Program. Questo consente di costruire funzioni superiori su una
base già collaudata.

Le schermate Advanced includono ora brevi guide operative. Per le zone e l'arpeggiatore indicano
anche il percorso PC1X `GLOBAL → Local Control → Off` e spiegano come evitare il raddoppio delle
note. Le guide sono temporanee e verranno riviste dopo il collaudo d'uso.

## Funzioni complete per l'attuale iterazione

- progetto Android nativo compilabile;
- lifecycle MIDI e gestione hot-plug;
- Android MIDI API per periferiche standard;
- fallback diretto CH345 provato sul tablet;
- parsing streaming e running status;
- monitor HEX e decodifica dei messaggi principali;
- logcat diagnostico coerente;
- Bank Select + Program Change;
- browser Program touch senza scroll;
- cataloghi Primary, Orchestra, General MIDI e parte Secondary;
- My Library con preset personali Rudess Lead e Sherinian Monster;
- demo MIDI per collaudare espressività e trasmissione.
- indicazione del suono realmente attivo nel Program Browser;
- Demo Mode con stato Playing/Restart/Stop;
- slot vuoti di My Library disabilitati e pagine identificate per intervallo.
- arpeggiatore con BPM, quattro divisioni, quattro direzioni, Gate, Latch e 1–3 ottave;
- quattro punti di partenza ispirati ai Muse, con parametri iniziali coerenti con lo stile mostrato;
- fino a quattro zone per split e layer, con range, Program, canale e trasposizione.
- modalità Direct e Arpeggiator per zona, con attivazione ON/OFF separata;
- performance Arp Left + Lead Right con due Program e canali indipendenti.
- apprendimento touch/MIDI dei limiti di zona premendo due tasti fisici sulla PC1X.
- mappa grafica a 88 tasti per visualizzare split, layer e modalità delle zone.

## Limiti conosciuti

### Protocollo SysEx PC1X non ancora interpretato

Senza una specifica verificata non è disponibile un editor profondo, una richiesta automatica
dei dump Program/Setup o un restore generale. La cattura manuale dei messaggi SysEx che la PC1X
trasmette è disponibile. La sola build debug può reinviare due dump User 001 già osservati e
vincolati da hash. L'11 novembre la sequenza 1.9s → 3.0s → 1.9s su User 001 è
stata verificata con due dump di ritorno identici ai file inviati. Una prova
successiva sullo stesso User 001 ha inviato un solo valore FX nuovo (`0x10`)
generato dall'app: il dump di ritorno è identico al frame generato e il rollback
è identico all'originale. Questa prova FX non scriveva parametri DSP; una successiva prova isolata sul campo candidato Amp è descritta sotto.
Una seconda prova generata ha cambiato solo l'ID keymap candidato del layer 1
di User 001 da 174 a 177: dump di ritorno identico al frame generato e rollback
identico all'originale. L'effetto sonoro non è stato riconosciuto con chiarezza;
la scrivibilità di questo campo non dimostra ancora il comportamento acustico
o la modificabilità degli algoritmi DSP.

Una prova ulteriore sullo stesso User 001 ha cambiato da 6 a 5 il byte
candidato Amp del layer 1. Il dump di ritorno coincide con la variante e quello
successivo al ripristino coincide con il backup originale. L'associazione in
dB deriva dal confronto PC2 e non è ancora confermata sulla PC1X; la prova non
abilita un editor DSP generale.

È stato aggiunto SysEx Capture Vault v1: acquisisce i messaggi completi ricevuti, li salva come
`.syx` con sidecar metadati e SHA-256, permette export e confronto. Il flusso di dump resta manuale
dalla tastiera. L'inspector generico read-only mostra framing, manufacturer ID e offset del payload,
e propone una lettura sperimentale dei cinque controller per i soli dump Solar Lead e Piano & Strings
osservati. Gli altri dump non vengono interpretati. Decodifica generale degli object e restore
generale restano disabilitati; tre letture di ritorno dell'originale User 001 sono riuscite,
ma un tentativo con risposta simile a rifiuto rimane non spiegato.

Tre precedenti catture associate al Program User 127 hanno esposto una limitazione dell'interfaccia
CH345: lunghezze 183, 210 e 184 byte e byte di status `90` inseriti nel payload SysEx. I pacchetti
USB grezzi confermano la corruzione da running status nota per questo chip. Queste acquisizioni sono
conservate come evidenza diagnostica, ma Gate A2 non è superato e il restore resta bloccato.

L'8 novembre 2026, con CME C2MIDI Pro e Android MIDI, sono stati ricevuti due dump consecutivi
identici di 1.424 byte del Program User 127 `Piano & Strings`, creato per la prova in uno slot
precedentemente indicato come vuoto. L'inspector conferma framing e dati 7-bit validi; questo
verifica la ripetibilità di questa ricezione, ma non il checksum proprietario né il restore. Il
precedente riferimento a User 127 non dimostra che lo slot contenesse già un Program valido.

### My Library è locale all'app

My Library ora permette aggiunta, modifica ed eliminazione delle ricette, salvate nelle preferenze
private Android e ripristinate al riavvio. Ogni ricetta conserva bank/Program sorgente e CC
aggiuntivi. Non esistono ancora importazione/esportazione o sincronizzazione. Il richiamo applica i
valori in tempo reale ma non scrive la memoria della PC1X.

### Rudess Lead è un'approssimazione

È costruito partendo da Solar Lead e da CC standard/assegnazioni PC1X disponibili. La precisione
timbrica è limitata da ciò che la PC1X espone via MIDI standard. Riverbero e chorus inviati come
CC possono dipendere dalla configurazione del Program.

### Catalogo e ricerca

Il browser contiene i nomi principali estratti dalla documentazione, ma la UI di ricerca/categoria
non è ancora esposta come flusso completo. Alcuni slot Secondary non documentati nella mappa locale
usano un nome di fallback.

### Arpeggiatore ancora senza clock esterno

Il timing interno segue BPM e divisione musicale, ma non riceve ancora MIDI Clock, Start/Stop,
swing, accenti o sequenze per-step. Gli stili Muse sono punti di partenza esecutivi e non
trascrizioni complete dei brani.

### Latenza del routing zone via tablet

Nel confronto manuale sulla Lenovo TB370FU, suonando direttamente con PC1X Global Local Control On
la risposta è immediata; con Local Control Off e Keyboard Zones Direct attive si percepisce un lieve
ritardo. È coerente con il percorso MIDI completo PC1X → Android → PC1X. Il test è stato eseguito con
l'interfaccia CH345 e non quantifica la latenza; ripeterlo con la CME C2MIDI Pro prima di concludere
quanto sia dovuto all'interfaccia. Per la risposta più immediata usare le Setup/split interni PC1X e
Local Control On. Le zone via app restano utili quando il ritardo percepito è accettabile.

### Vecchie schermate nel sorgente

Alcuni composable dell'esperimento Set List/cinematico restano nel file UI ma non sono raggiungibili
dal flusso iniziale. Non influenzano l'uso, ma potranno essere rimossi quando la nuova navigazione
sarà stabilizzata, evitando ora un refactoring non necessario.

## Prossime iterazioni consigliate

### 1. Completare la gestione delle performance programmate

Demo Mode dispone ora di Stop, cancellazione della sequenza precedente, reset Pitch Bend e All
Notes Off. Restano da aggiungere un indicatore visivo di riproduzione e l'eventuale avanzamento
temporale della frase.

### 2. Evolvere My Library

- duplicazione rapida di una ricetta;
- macro CC nominative con range e valore iniziale;
- ordinamento e pagine personalizzate;
- export/import senza dipendere dal SysEx PC1X.

### 3. Performance view

- Favorites/Set List realmente integrata nel nuovo browser;
- grandi slot richiamabili durante l'esecuzione;
- scene con Program e CC;
- transizioni prevedibili;
- blocco modifica per evitare tocchi accidentali.

### 4. Evoluzione di zone e arpeggiatore

Le zone applicative gestiscono già canale, Program, key range, transpose, split e layer. Restano da
collaudare musicalmente sulla PC1X e da estendere con selezione suono tramite browser grafico,
assegnazione diretta dei nomi Kurzweil e richiamo dei preset da My Library. In seguito sono previsti
volume, mute, split point grafico e bilanciamento touch. Per l'arpeggiatore sono previsti MIDI Clock
esterno, swing, accenti e pattern per-step. Le funzioni continuano a usare MIDI standard; le Setup
interne PC1X saranno gestite soltanto dopo averne documentato il protocollo reale.

#### Selezione suono per zona — pianificata

- aprire il Program Browser direttamente dal campo `PROGRAM` di una zona;
- mostrare bank, pagina, numero e nome del Program Kurzweil;
- permettere la scelta di un preset da `My Library` come sorgente della zona;
- conservare per ogni zona Program, bank e canale e inviarli al successivo `START ZONES`;
- mantenere un fallback numerico per i Program non ancora presenti nel catalogo.

### 5. Acquisizione SysEx controllata

- catturare messaggi prodotti dalla PC1X;
- archiviare raw HEX con contesto e operazione eseguita;
- confrontare dump ripetuti;
- identificare header, device ID, command, payload e checksum;
- creare test con fixture reali;
- implementare prima richieste read-only;
- aggiungere scrittura/restore soltanto con protezioni e backup.

### 6. Librarian completo

Dopo la comprensione SysEx: inventario Program/Setup, dump e backup versionati, confronto, tagging,
ricerca, restore selettivo e verifica checksum.

## Criteri di qualità per ogni nuova funzione

1. Nessun byte proprietario inventato.
2. UI usabile senza scroll nel flusso live principale.
3. Nessun crash su detach.
4. Log raw sufficiente per diagnosi.
5. Test unitario per parsing/framing quando applicabile.
6. Build pulita.
7. Test fisico PC1X → Android e/o Android → PC1X.
8. Documentazione aggiornata con risultato e limite osservato.
9. Voce aggiunta al registro `FEATURES.md` nello stesso intervento.

## Visione a lungo termine

PC1X Next può avvicinarsi all'esperienza operativa di una workstation moderna: browser visuale,
set list, scene, controllo performance, split/layer e librarian. Non può trasformare la PC1X in un
Kronos 3 né aggiungerne fisicamente il motore sonoro. Il valore del progetto è offrire alla PC1X
un'interfaccia touch contemporanea e sfruttare in modo rigoroso tutte le funzioni realmente
accessibili via MIDI.

La strategia dettagliata per raggiungere la massima profondità di sound design è definita in
`DEEP_SYNTH_PLAN.md`. La prima milestone è SysEx Capture Vault con backup/restore verificato;
nessuna scrittura profonda viene avviata prima del superamento dei relativi gate di sicurezza.


Il 12 novembre una prova User 001 ha cambiato un solo byte candidato filtro
(`F4 → F5` a offset corpo 474). Il dump di ritorno coincide con la variante
e il dump dopo ripristino con il backup. L'associazione alla frequenza deriva
dall'editor PC2 e non è ancora verificata come resa sonora sulla PC1X.

Il 12 novembre è stata verificata anche la memorizzazione isolata del byte
candidato risonanza `EC → ED` nel Solar Lead User 001, con dump modificato
identico e rollback identico al backup. Il significato sonoro e in dB sulla PC1X
resta da verificare.

Il 12 novembre è riuscita anche una prova con tre byte modificati insieme in User 001: variante restituita integralmente e ripristino identico al backup. Le prossime prove possono raggruppare campi distinti e riutilizzare il dump finale come baseline nella stessa sessione, quando tutte le condizioni di sicurezza rimangono valide. È pronto un candidato offline di sei campi, non ancora inviato né semanticamente verificato sulla PC1X.

La variante di sei campi è ora disponibile come prova debug vincolata per hash, con test e build superati; è installata sul tablet, ma non è stata inviata. Dopo il riavvio dell'app serve un nuovo dump originale nella sessione attiva prima della prova.

È stata preparata una variante alternativa a otto campi, con due valori PC2 di filtro e risonanza più distanti per facilitare un futuro confronto sonoro. La build è verificata offline ma non ancora installata sul tablet; non è garantito che il cambiamento sia udibile, e nessun invio PC1X è stato eseguito.

La build debug con `AUDIBLE BATCH` è stata successivamente installata sul tablet: CME IN/OUT OK e cattura avviata. Non è ancora stata inviata alcuna variante.

La PC1X ha memorizzato e restituito la variante a otto campi; l’utente ha riferito una differenza sonora riconoscibile e il ripristino è identico al backup. La prova non identifica il contributo individuale dei campi.

È stata predisposta una prova debug con il solo candidato filtro del layer 1, per distinguere il suo contributo dal gruppo a otto. Build e test superati, nessuna installazione o scrittura sulla tastiera.

La prova isolata sul candidato filtro è riuscita sul piano dei dati e il rollback è verificato. L’utente ha percepito una differenza al ritorno all’originale; rimangono da verificare funzione esatta e unità.

L’inventario delle cinque prove del 12 novembre consolida 11 offset e 13 coppie offset/valore restituite dalla PC1X; solo il candidato filtro ha un indizio sonoro isolato. Dettagli e limiti in `research/verified-fields-2026-11-12.md`.

È disponibile nel codice un motore interno di bozze offline, limitato al backup Solar Lead User 001 e a valori discreti già osservati, inclusa una variazione candidata di keymap. La ricostruzione di tre frame reali passa i test; il motore non è collegato a UI o trasmissione e non verifica combinazioni nuove sulla PC1X.

Ricerca offline: una seconda posizione candidata di sorgente per layer segue le coppie Right/Left in due Program PC2 stereo. Non ne è dimostrato il ruolo o l’attivazione sulla PC1X; nessun dump o invio nuovo.

Un esperimento offline nell’editor PC2 ha isolato due byte distinti per i due selettori di keymap stereo. Il campo corrispondente candidato sulla PC1X non è ancora verificato; nessuna modifica alla tastiera.

Nel Solar Lead dell’editor PC2 l’attivazione Stereo cambia un byte isolato; il secondo valore sorgente differisce però dalla PC1X, quindi il comportamento non è trasferibile senza altre verifiche. Nessuna nuova scrittura sulla tastiera.

Un confronto PC2 layer 3 chiarisce che il valore 124 è visualizzato come seconda keymap solo dopo l’attivazione Stereo nell’editor PC2. La corrispondenza PC1X resta da verificare; nessuna modifica alla tastiera.

Confrontata la ricerca firmware indipendente su GitHub con le catture locali, distinguendo OS 2.02 da PC1X OS 1.01. Un ulteriore campo PC2 candidato Switched Alt è stato osservato offline; nessuna nuova prova o scrittura sulla PC1X.

Effettuata ricerca offline PC2 su Filter Coarse C2–C5 e consolidata l’evidenza stereo. Nessuna nuova prova PC1X: tablet non visibile via ADB.

Analizzati offline Attack e Release dell’ampiezza nel PC2 sia come moltiplicatori sia come segmenti Ampenv, con 12 varianti e confronto dei riferimenti Natural ON/OFF. Nessuna modifica o test PC1X.

Ricerca Ampenv: disponibili [39 prove isolate nell'editor PC2](../research/pc2-ampenv-segments-2026-11-13/README.md), senza test o scrittura sulla PC1X; i relativi offset PC1X rimangono candidati.

Ricerca offline [Ampenv Loop e byte sconosciuto](../research/pc2-ampenv-loop-2026-11-13/README.md): selettore e contatore mappati parzialmente su un byte PC2; nessuna prova PC1X.

Disponibili [30 prove isolate sui due LFO nell'editor PC2](../research/pc2-lfo-2026-11-13/README.md), con candidati PC1X non ancora verificati.

[Modulazione PC2](../research/pc2-modulation-2026-11-13/README.md): 27 confronti isolati su Pitch, Filter, Amp e FUN 1; candidati PC1X non verificati.

Ricerca [Source 2 PC2](../research/pc2-source2-2026-11-13/README.md): 36 varianti isolate e 12 ritorni su Pitch, Filter e Amp; candidati PC1X non verificati.
