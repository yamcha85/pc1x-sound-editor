# PRIORITÀ OPERATIVE v3 — 15 novembre 2026, dopo chiarimento del proprietario

**P0:** completare mappa tecnica dei parametri effettivamente leggibili/editabili della PC1X; scoprire limitazioni e risolvere il blocco PC2 Manager GUI se possibile. **P1:** registro parametri e contratto import/export JSON che una AI esterna possa compilare. **P2:** editor tablet dinamico per tutti i campi conosciuti, con valori read-only per i candidati non validati. **P3:** editing/roundtrip/backup/offline e solo dopo connessione e scrittura con prova PC1X. **P4 opzionale:** server MCP locale, da valutare **dopo**, non ora.

**NON siamo responsabili di scegliere o generare automaticamente il timbro musicale**: l'utente potrà chiedere a ChatGPT o a qualsiasi AI esterna una patch. Non imporre audio analysis, modello AI integrato o un unico artista di riferimento. Il prototipo PC1X-035 in lavorazione può concludersi senza ulteriori priorità sul generatore. [Missione v3](SOUND-DESIGN-MISSION.md).

---

# Priorità strategica — 15/11/2026: Sound Creator PC1X

Da riferimenti musicali **arbitrari** a ricette e Program riproducibili del motore sonoro interno PC1X. Percorso: capire risorse/parametri disponibili → prove effettive e mapping → ricette e progettazione timbrica → editor/serializer sicuro → confronto audio/iterazione → UX tablet. Non privilegiare polish dell'interfaccia rispetto alla comprensione dei suoni. 56 campi candidati, **0** generici autorizzati alla modifica. [Missione](SOUND-DESIGN-MISSION.md) · [Governance](../coordination/DUAL-QUEUE-RULES.md). Task di ricerca musicale PC1X-033/034/035; il già avviato PC1X-032 non va interrotto.

---

**14/11/2026 — revisione coordinatore:** PC1X-019, 020, 021 accettati **limitatamente ai deliverable offline**: matrice 56 campi con allowlist di scrittura vuota, parser Program osservato 1–4 layer con header completo, diff raw read-only in memoria Android. CI Android verde sul commit `cb87cf6` ([run 43646731103](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43646731103)); test UI strumentali e PC1X reale **non eseguiti**. PC1X-018 resta blocked. Prossima priorità: schermata tablet per confrontare due acquisizioni in sola lettura e gestione MIDI Android input-only con prove hardware autorizzate. Non esiste ancora un editor Program completo né un trasporto MIDI validato.

# Roadmap — missione: parametri sonori profondi

**14/11/2026, revisione Android:** PC1X-011 accettato limitatamente a sorgenti del primo visualizzatore Kotlin/Compose con Program sintetici; build/test dichiarati dall'esecutore, non rieseguiti dal coordinatore, nessun tablet/emulatore testato. Prossimi: [PC1X-012 QA Android/CI](../coordination/tasks/PC1X-012-android-qa.md) e [PC1X-013 codec read-only](../coordination/tasks/PC1X-013-android-codec.md). Nessuna capacità MIDI o editing reale ancora dimostrata.


**Destinazione finale decisa dall'utente: APP ANDROID PER TABLET.** Viewer Windows è prototipo tecnico temporaneo. L'app tablet avrà editor Program/layer e, dopo prove MIDI e backup, controllo della PC1X. Compatibilità OS e live control ancora da verificare. Vedi [requisiti Android](android-tablet-target.md) e [PC1X-010](../coordination/tasks/PC1X-010-android-tablet.md).


[Nuova milestone tecnica: 138 checksum e roundtrip PC2, integrità flash PC1X](sysex-checksum-and-flash-milestone-2026-11-13.md)

**Novità PC1X Next:** ricevuti metadata+hash di test hardware reali con OS 1.01: Program Solar Lead 1.419 byte SysEx, corpo 1.218 byte; modifiche byte 453 e 474 restituite senza alterazioni. Vedi [rapporto OS 1.01](pc1x-next-os101-direct-observations.md). I raw .syx non sono presenti qui; OS 2.02 non è provato compatibile.

**Stato 13/11/2026:** [ricerca offline](offline-research-2026-11-13.md) e [passaggio ad agente hardware](handoff-device-agent.md). Il README ufficiale conferma che OS v2.02 include *Preset Objects*, quindi la ricerca parte dai dati dei preset, non soltanto dal disassemblaggio della CPU.

[Metodo dettagliato](sound-engine-research.md) | [Program SysEx A/B](sysex-a-b-experiments.md) | [Schema per l'agente installatore](../schemas/sound-recipe-schema.json)

**Priorità:** firmware → routine/strutture di synth → definizione completa dei Program → possibilità di installare Program nuovi via SysEx.

## A. Baseline e acquisizione
- [x] Identificare firmware ufficiale OS v2.02
- [x] Identificare manuale e schema Engine Board
- [x] Creare analizzatore ZIP/MIDI/SysEx **solo lettura**
- [x] Testare l'analizzatore su MIDI sintetici
- [x] Scaricare il firmware ufficiale su runner GitHub Actions
- [x] Eseguire l'analizzatore sul file .MID ufficiale e pubblicare il report Actions
- [x] Catalogare struttura, lunghezza e SHA-256 dei segmenti nel report

## B. Decodifica
- [x] Identificare i tipi di frame PC1X (01/02/00), il campo a tre cifre base128 10–12 con incremento 32 e le quattro ripetizioni finali
- [x] Verificare che i 31 frame PC1X abbiano coda di 5 bit 0 oppure 16, e che la rigenerazione differisca al massimo nell'ultimo byte
- [ ] Interpretare l'unità del campo a tre cifre (indirizzo/indice/altro), e identificare gli altri byte di header e il controllo di integrità
- [ ] Ricostruire la codifica binario→7-bit della trasmissione SysEx
- [ ] Distinguere boot, engine e setup
- [ ] Identificare indirizzi di caricamento e dati rispetto al codice Motorola 68k

## PC1X-004/005/006 revisionati — v0.14 (14/11/2026)

- [x] PC1X-004: primo viewer Python/Tkinter **sola lettura**; test sintetici e parser SysEx con output JSON; **148 test superati in CI GitHub**, smoke GUI in finestra nascosta (non test visivo)
- [x] PC1X-005: Pad Amp in PC2 GUI, relativo **226** `00/01/02 = 0/6/12 dB` nel campione Solar Lead Natural ON, rollback esatto dichiarato
- [x] PC1X-006: DSP2 `SW+SHP=1B` in Algorithm2, relativo 199; GUI SHAPER/DIST cambi Clipping in uscita e ritorno, rel227 resta multiruolo ignoto
- [x] Atlante **v0.14 / 56 campi candidati**; convalidati metadati/offset e screenshot presenti, NON ricomputati SHA sui `.pc2` privati
- [ ] **PC1X-007:** interfaccia viewer v2 verificata su Windows visivamente, integrate etichette condizionali Pad e SW+SHP, avvio semplice
- [ ] PC1X-008: audit read-only di backup originale OS1.01 già disponibile, senza trasferimento dei dati grezzi né hardware
- [ ] PC1X-009: Algorithm1/2/3, prova GUI e differenze contestuali, nessun codec universale
- [ ] Nessuna scrittura su PC1X o firmware; OS2.02 e comportamento audio non provati

[Revisione](agent-review-004-006-2026-11-14.md) · [Coda](../coordination/queue.json).

## Handoff GitHub e nuova fase v0.13 — 14/11/2026

- [x] PC1X-001: consegna parziale revisionata; `0x04` del relativo 227 **non identificato**, reset automatico LOWPASS/BANDPASS/LOWPASS non byte-identico
- [x] PC1X-002: isolato in GUI PC2 DSP2 **SHAPER `13` / DIST `14`** al relativo 199 in Solar Lead Algorithm 2; manuale ripristino del Clipping necessario per rollback esatto
- [x] PC1X-003: quarta funzione DSP1 **PARA MID `33`** al relativo 183, con modifica collaterale al relativo 227; persistenza sì, rollback completo no
- [x] Atlante **v0.13: 55 campi candidati**; report e manifest revisionati, screenshot presenti, originali `.pc2` non verificati indipendentemente
- [ ] **PC1X-004 (priorità 1):** primo viewer desktop read-only per Program PC1X OS1.01, senza scrittura MIDI o SysEx e senza modifiche firmware
- [ ] PC1X-005: test isolato e reversibile Pad Amp 0→6 dB
- [ ] PC1X-006: capire i side effect di DSP2/Clipping e l'eventuale terza funzione
- [ ] Conservare separati EDITOR_PC2, STAT_PC2 e DEVICE_PC1X e non inferire la compatibilità OS2.02

[Review](agent-review-2026-11-14.md) · [Coda operativa](../coordination/queue.json).

## DSP1/Clipping: milestone v0.12 (14/11/2026)

- [x] Ricevuti README (10) e manifest JSON dal collaboratore; controllate struttura, stati e aritmetica degli offset (**non** ricalcolati gli SHA dai file PC2 assenti)
- [x] LOWPASS `02`: due cicli isolati di Clipping riferiti, `05 Medium→06 None→05 Medium` e `01 Medium→02 None→01 Medium`; ripristini dichiarati byte-identici
- [x] Le coppie differiscono per `0x04` senza cambiare quel bit durante l'edit Clipping: **ipotesi di informazione condivisa, significato ignoto**
- [x] BANDPASS `03` e NOTCH `04` non mostrano Clipping nella pagina DSP1 verificata; niente codifiche attribuite per quelle funzioni
- [x] Atlante v0.12 con **54 campi candidati**; validatore dei soli metadati e test anti-estrapolazione
- [ ] **Prossima priorità:** cercare un controllo editor che alteri isolatamente `0x04` partendo da riferimenti LOWPASS stabili, registrare screenshot, hash, diff completo e reset; nessun editing binario diretto
- [ ] In parallelo avviare un viewer read-only PC1X con raw, contesto e livello di prova per campo; NON creare invio SysEx/flash per DSP senza validazione PC1X
- [ ] Solo quando verificato: correlare bit 0x04 ad altro campo o stato; se non isolabile, mantenerlo sconosciuto

[Rapporto del nuovo test](pc2-manager-dsp1-clipping-dependency-2026-11-14.md).

## DSP1 e Clipping: nuova milestone v0.11 (14/11/2026)

- [x] PC1X Next ha isolato **Clipping Medium=`05`→None=`06`** nel relativo **227**, sotto DSP1 LOWPASS `02`, cambiando un solo byte PC2 Manager
- [x] Salvataggio D e rollback E dopo chiusura/riapertura: **E = A1 byte-identico** (82.752 byte), distinguendolo dal rollback precedente C non identico
- [x] Terza funzione **NOTCH FILTER** persistente: selettore DSP1 relativo **183 `02→04`**, ma modifica anche il 227 `05→01`; non dedurre che il cambio DSP sia sempre a un byte
- [x] Classificato il 227 come **campo associato al Clipping, non enum universale**: vecchio C mostrava Clipping Medium con `01`, F mostrava NOTCH con `01` ma nessun display Clipping riferito
- [x] Atlas v0.11 (**54 campi**) e decoder offline condizionato a DSP1=02; per i valori sconosciuti non emettere etichette
- [x] Profilate coppie relative **183+227** su **293 layer PC2 GM**, **79 coppie**; DSP1=`02` (103 layer) ha `227=01` in9, `05` in0, `06` in5
- [ ] **Prossima priorità:** con file F NOTCH salvato/riaperto, acquisire il valore visualizzato **Clipping per raw227=01**, testare una sola variazione Clipping e rollback nel contesto NOTCH
- [ ] Se sostenibile, confrontare analoghe variazioni nel contesto BANDPASS B e valutare se esistono campi algoritmo-dipendenti
- [ ] Non generalizzare un DSP decoder agli altri 16 codici GM senza interfaccia; non inviare dati al PC1X o modificare firmware

[Rapporto aggiornato](pc2-manager-dsp1-clipping-notch-2026-11-14.md).

## Nuova milestone DSP1: codice isolato e persistenza, rollback parziale (13/11/2026)

- [x] PC1X Next ha normalizzato `Internal.pc2`: `A0=A1` byte per byte (**82752 byte**), chiusura e riapertura corrette
- [x] Selezione GUI **2POLE LOWPASS `02` → BANDPASS FILT `03`**, con **un solo byte A1→B** al relativo DSP1 **183**, corpo PC2 **377**, offset file **50751**, e B riaperto con funzione persistente
- [x] L'atlante **v0.10** contiene ora **53 campi candidati**, incluso DSP1 Function (PC1X OS dichiarato 1.01, primo layer offset candidato **473**); nessuna verifica dispositivo
- [x] Verificata aritmetica offset: corpo Solar Lead parte nel file normalizzato da 50374, layer da 194, quindi offset file 50751 e 50795
- [x] Documentato il rollback **non byte-identico**: `B→C` cambia relativo **183** `03→02` e relativo **227** `05→01`; `A1→C` conserva un'unica differenza a 227
- [x] C ripristina nell'interfaccia **2POLE LOWPASS** e **Clipping Medium**, ma **227 resta senza nome** e non viene attribuito al controllo Clipping senza campione isolato
- [ ] **Prossima priorità:** da A1 stabile variare **solo Clipping Medium→None**, salvare/reopen e diff binario, poi provare ritorno esatto; se 227 cambia, verificare ripetibilità prima di assegnare campo
- [ ] **Poi:** isolare un terzo codice DSP1 dal menu con A/B e possibile effetto automatico su altri campi; ancora non assegnare i restanti 19 valori del corpus senza prove GUI
- [ ] Distinguere gli ulteriori record DSP e la possibile funzione al relativo 199, non ancora validata nell'editor
- [ ] Nessuna PC1X reale, nessun firmware flash o patch binaria arbitraria

[Rapporto DSP1 con hash e delta](pc2-manager-dsp1-ab-c-2026-11-13.md).

## PC2 Manager DSP: selezione possibile, A/B ancora non valido (13/11/2026)

- [x] Ricevuto il nuovo resoconto PC1X Next con **selettore DSP nell'interfaccia PC2 Manager 1.1**: Solar Lead, layer 1, **2POLE LOWPASS → BANDPASS FILT** modifica il nome funzione nella pagina dell'editor, **non ancora provato su file persistente né audio PC1X**
- [x] Registrato che la prima prova A/B DSP **non è valida**: copie iniziali identiche, variante successiva normalizzata, rollback distinto non verificato
- [x] Evidenziata dipendenza GUI: tornando a 2POLE LOWPASS **Clipping None invece di Medium**; va ripristinato esplicitamente nell'A/B prima di poter sostenere reversibilità
- [x] Documentato l'ostacolo del caricamento del banco GM: `Open` filtra solo `.pc2`, `Import` `.krz/.k25/.k26`, e l'attuale MIDI fittizio non riproduce frame in ingresso; **otto casi GM con hash sono già verificati**
- [ ] **Priorità immediata:** A/B/C da GUI su **copia** di Internal.pc2, con **A0/A1 normalizzati e riaperti**, cambiamento DSP persistente in B e rollback integrale **2POLE LOWPASS + Clipping Medium** in C, con hash/diff del Program e percorsi verificati
- [ ] **In seguito:** verificare caricamento/Receive MIDI con vero ingresso SysEx virtuale isolato o import nativo documentato, poi confrontare le etichette DSP dei sette Program GM; nessuna conversione inventata di `.mid` in `.pc2`
- [ ] Non attribuire a `183/199` un algoritmo senza un test di etichette e differenze coerenti; niente test hardware PC1X o firmware

[Protocollo A/B/C e limiti](pc2-manager-dsp-gui-ab-protocol-2026-11-13.md) · [Evidenza laboratorio GUI](../evidence/pc2-manager-dsp-gui-persistence-blocker-2026-11-13.json).

## Handoff DSP: controllo integrità dei casi GM PC2 (13/11/2026)

- [x] Ricevuti **otto** esempi Program/layer da PC1X Next, con finestra di **34 byte a relativi 182–215**, SHA-256 dell'intero frame e Program
- [x] Verificati **8/8** i campioni, **7** oggetti Program distinti, i relativi hash frame/corpo e **l'intero ZIP** originale del banco GM PC2 tramite [GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43513457497)
- [x] Corretto un errore di trascrizione nel registro del corpo `Bottle Blow` (rapporto originale corretto); evitare di chiedere ulteriori estrazioni/hashing al collaboratore
- [ ] **Rimane da acquisire:** verificare se PC2 Manager 1.1 offre un comando che sostituisce la funzione DSP e registrare con screenshot i nomi delle funzioni **DSP1/DSP2 e dei parametri** per gli otto Program/layer già identificati
- [ ] Correlare nomi verificati dell'editor con i byte **183 e 199** e verificare collisioni/ambiguità, senza assegnare ID a priori
- [ ] Non effettuare editing cieco dei raw, test sulla PC1X o modifica firmware; distinguere PC2 Manager da Editor sul pannello PC2

## Studio offline struttura DSP: 16 byte e confronto con nomi del PC2 (13/11/2026)

- [x] Profilato il corpus PC2 GM ufficiale (128 Program, **293 layer**) in finestre da 16 byte affiancate a Pitch, DSP1 e Amp
- [x] Scoperti tre byte **costanti** in tutti i 293 layer: relativi `182=50`, `198=51`, `214=52`, distanziati 16 byte; **non attribuito il significato**
- [x] I relativi **183** e **199** hanno rispettivamente **19 e 13 raw distinti** e sono candidati per una calibrazione con le etichette DSP di Program ufficiali
- [x] Relativo **204** compatibile con struttura periodicizzata, ma **non isolato nell'editor**: non chiamarlo automaticamente Source1 DSP2
- [x] Presa in considerazione la restrizione del manuale ufficiale PC2 (pp. 4-10, 5-2): il Program Editor del pannello **non sostituisce** le funzioni DSP factory; da verificare separatamente PC2 Manager
- [x] Generata una shortlist di Program/layer reali con diversi byte 183/199 per test di lettura dell'editor senza modifiche: [studio DSP](pc2-dsp-structural-records-2026-11-13.md)
- [ ] **Prossimo handoff PC1X Next:** verificare rapidamente se PC2 Manager permette davvero di scegliere un'altra funzione DSP; se non permette, **leggere** per 6–8 Program/layer factory le etichette delle due funzioni DSP e dei relativi parametri, assieme ai byte 183/199
- [ ] Con le etichette del collaboratore, verificare o smentire un mapping deterministico dei raw **183/199** a identità di funzione o parametro; non interpretare la sola correlazione statistica
- [ ] Nessun editing diretto di byte sconosciuti, né prove hardware PC1X/flash; OS 2.02 resta fuori dall'allineamento testato

## Source 2 Pitch / Filter / Amp — milestone (13/11/2026)

- [x] Ricevuto il resoconto PC2 Manager di **12 controlli Source2 × 3 varianti**, 36 isolamenti di singoli byte e 12 ripristini esatti riferiti verificati localmente
- [x] Identificati tre quartetti in ordine **Depth source selector → Min Depth → Max Depth → Source 2** a relativi Pitch **174–177**, Filter **190–193**, Amp **222–225**
- [x] Registrati i candidati PC1X layer1 **464–467, 480–483, 512–515**, e i corrispondenti layer 2–4 come proiezione stride232
- [x] Separata la Depth *selettore* di Source2 dalla Depth *numerica* di Source1; nessun riferimento intermedio necessario per questi test
- [x] Evidenziato il non allineamento di Pitch Max `2E→110 ct` rispetto alla formula lineare +5 ct/byte ricavata dai primi tre campioni
- [x] Profilati i 12 campi sui **293 layer PC2 GM**: Pitch Source2 raw`72` in 171; Filter Source2 `00` in 221; Amp Source2 `00` in 142; 1 Filter e 3 Amp mantengono altri campi nonzero anche con Source2 `00`
- [x] Pubblicati schema v0.9 (**52 voci**), inspector, corpus profiler, test e report CI
- [ ] **Priorità successiva:** ricostruire gli **algoritmi DSP**, i selettori dei blocchi e i campi che cambiano quando si passa fra algoritmi, tramite variazioni isolate nell'editor PC2
- [ ] Esplorare FUN2/FUN3 e Env Control Source/Depth, mantenendo un unico parametro variato per volta
- [ ] Estendere le codifiche Min/Max in cents/dB solo con nuovi punti campionati, soprattutto Pitch Max
- [ ] Qualsiasi validazione di risposta sonora/scrittura sul PC1X reale resta separata e da confermare; OS 1.01 non equiparato a OS 2.02

## Routing e modulazioni: milestone del 13/11/2026

- [x] Ricevere e registrare **27 varianti isolate, nove reset**, due baseline (originale e intermedia con LFO1 selezionato), verificate localmente da PC1X Next
- [x] Isolare FUN 1 Function/Input a/Input b ai relativi **39–41**; Pitch Source1/Depth **172–173**, Filter Source1/Depth **188–189**, Amp Source1/Depth **220–221**
- [x] Documentare la catena editor **LFO1=`72` → Filter Source1 (PC2 estratto 382) → Depth numerica (383) → Frequency / 2POLE LOWPASS DSP1**, senza inventare un ID di destinazione universale
- [x] Verificare la distinzione fra baseline Filter Depth con LFO1 e originale ENV2: una differenza rispetto alla prima, due rispetto al secondo
- [x] Rispettare i quattro campioni signed8 Amp dB e i quattro campioni Pitch ct, senza extrapolare formule di conversione
- [x] Profilare 293 layer ufficiali PC2: Filter Source1=LFO1 `72` compare **3 volte**, Depth `E9`/`30` non decodificabili coi campioni
- [x] Pubblicare atlante v0.8, inspector offline, profilazione e test GitHub Actions; nessuna scrittura PC1X
- [ ] **Prossima priorità:** mappare **Source 2** e i relativi **Depth source selector, Min Depth, Max Depth**, con baseline coerenti e un solo controllo variato alla volta
- [ ] Esplorare FUN 2/FUN 3 ed Env Control Source/Depth; verificare eventuali dipendenze con LFO e blocchi DSP
- [ ] Identificare altri blocchi DSP e distinguere routing tramite posizione nel record dal campo che seleziona un algoritmo
- [ ] Validare eventuale funzionamento audio su PC1X soltanto quando l'agente hardware dispone del dispositivo, senza trasferire direttamente semantica PC2 a OS 1.01 o 2.02

## Mappatura LFO1/LFO2 — milestone 13/11/2026

- [x] Ricevere e registrare 10 controlli LFO × 3 varianti isolate PC2 Manager (30 test), più 10 reset accettati
- [x] Conservare l'anomalia del primo reset LFO2 Phase `03` invece di `00` **esclusa dal campione validato**, poi superata con nuova prova
- [x] Mappare i dieci byte relativi **48–52** e **56–60**, candidati PC1X primo layer **338–342** e **346–350**; 8 byte di distanza fra gruppi omologhi
- [x] Verificare aritmeticamente i campioni Phase **0/90/180/270°** e i due segmenti locali della codifica Hz, **senza estenderli fuori campione**
- [x] Aggiornare atlas v0.7 e lettore Program read-only, con tabelle enum solo per i valori effettivamente osservati
- [x] Profilare i dieci campi nei 293 layer ufficiali PC2 GM; LFO2 Rate Control e Max Rate entrambi `00` in **245** casi, due eccezioni con Rate Control OFF e Max nonzero
- [ ] Ricostruire intervalli e breakpoint completi di LFO Rate, senza assumere una sola formula per tutti i codici
- [ ] Identificare **sorgenti, profondità, destinazioni e routing della modulazione** nell'editor, anziché presumere che Depth/Sync manchino ovunque
- [ ] Non chiedere nuovi dump hardware PC1X per ripetere le prove già effettuate; non equiparare OS 1.01 a OS 2.02

## Nuovo handoff Ampenv Loop/Count (13/11/2026)

- [x] Identificare in PC2 Manager un byte condiviso per **Loop selector e Loop Counter**, relativo **103**, candidato PC1X primo layer **393**
- [x] Registrare selettore `Off=00, Seg1F/2F/3F=01/02/03, Seg1B/2B/3B=05/06/07` (mask `07`) e contatore `Inf=00, 1x=08, 2x=10, 3x=18`; `04` e codici superiori restano non interpretati
- [x] Verificare la coerenza del test combinato editor `Seg3F+2x=13`, 13 campioni e 3 reset dichiarati verificati localmente (nessun raw disponibile qui)
- [x] Indipendentemente misurare il byte 103 su 293 layer PC2 GM: **00 in tutti**, pertanto il banco non valida i codici nonzero
- [x] Aggiornare atlante v0.6 e lettore offline, distinguendo valori esatti editor e combinazioni solo dedotte
- [x] Confermare che il byte relativo **116** (PC1X candidato **406**) resta non attribuito: invariato nei 13 campioni Loop e precedenti 39 Ampenv
- [ ] Analizzare LFO e sorgenti di modulazione con editor PC2 isolato; non richiedere ripetizioni dei dump PC1X già confermati
- [ ] Eventuale validazione su hardware PC1X solo quando l'agente hardware dispone di una sessione e backup, senza assumere OS 2.02

## Ampenv: nuovi segmenti e attività residue (13/11/2026)

- [x] Ricevere il resoconto editor PC2 Manager Natural OFF: **13 controlli**, tre varianti singole per ciascuno, 39 corpi e screenshot più nove reset riferiti validati localmente
- [x] Mappare 6 campi Attack (livelli/durate 1/2/3), 2 Decay 3, 4 Release 1/2 e Release 3 time nel layer: relative **104–115, 117**
- [x] Aggiornare atlante JSON v0.5 e lettore offline PC1X; nessuna conversione per byte non osservati
- [x] Confermare per i punti PC2 campionati la percentuale = byte e la relazione locale `0.02*(byte-3)` sulle durate positive, distinguendo `00` e codici `01–03` sconosciuti
- [x] Profilare separatamente Natural ON/OFF e tutti i 13 campi sui 293 layer GM PC2; relativo 116 costante 00 in tutti, Release 2 level 00 in 290/293 e Release 3 time 00 in 255/293. Non attribuire semantica al 116
- [ ] Indagare byte relativo **116** (candidato PC1X **406**): **non** attribuire etichetta Release 3 level senza prova
- [ ] Identificare controlli **Loop** e contatore, non variati nell'ultimo esperimento
- [ ] Nessun Sustain esplicito osservato: non rinominare *Decay 3 level*
- [ ] Proseguire con modulazioni e LFO tramite prove isolate editor PC2, senza nuovi dump PC1X ripetitivi
- [ ] Controllare comportamento dei nuovi campi sulla PC1X soltanto con sessioni hardware gestite da PC1X Next; l'OS 2.02 rimane non verificato

## Handoff nuovo: ampiezza e controllo inviluppi (13/11/2026)

- [x] Ricevere prove PC2 Manager con **12 modifiche isolate**, suddivise in Attack1/Release1 **Natural OFF** e Adjust **Natural ON**
- [x] Documentare le basi `natural-on.body` e `manual-off.body`, che differiscono soltanto all'offset PC2 estratto 266 (01→00)
- [x] Mappare i candidati PC1X OS 1.01 (primo layer) **362 Natural, 363 Attack Adjust, 372 Release Adjust, 395 Attack 1, 403 Release 1**
- [x] Verificare aritmeticamente otto punti di durata Attack1/Release1 rispetto alla formula locale PC2 `0.02*(byte-3)`
- [x] Registrare l'allineamento riferito di 232/232/232/206 byte (PC2 base 194 vs PC1X base 290), con sole differenze relative 158–159 nel primo layer
- [x] Pubblicare atlante v0.4 e lettore offline, senza inventare durate per byte non campionati
- [x] Profilare in modo indipendente 293 layer PC2 GM: Natural 00/01 in 238/55 casi; 33, 32, 27 e 56 valori distinti nei quattro campi restanti. I numerosi zero impediscono di estendere la formula dei secondi a tutti i byte
- [ ] Mappare gli altri segmenti dell'inviluppo e le modalità dipendenti da Natural; non assumere ADSR di quattro valori
- [ ] Mappare LFO e altre modulazioni con variazioni isolate nell'editor PC2
- [ ] Lasciare al progetto PC1X Next eventuali future prove DEVICE_PC1X, senza ripetere gli echo 453 e 474 già verificati
- [ ] Verificare differenze di layout e comportamento tra OS 1.01 e 2.02 soltanto con evidenze

## Handoff filtro/stereo: verifiche completate, senza nuovi dump PC1X

- [x] Ricevere codifica Filter Coarse di Solar Lead da editor PC2: C2 E8/−24, C3 F4/−12, C4 00/0, C5 0C/+12, C#3 F5/−11 (dato precedentemente osservato)
- [x] Documentare relazione a 12 semitoni/ottava sui valori PC2 provati, mantenendo separata la conversione e la risposta DSP su PC1X
- [x] Isolare il bit Stereo OFF→ON 0x20 nel PC2 Solar Lead ai byte estratti 201/665 (candidati PC1X 297/761)
- [x] Profilare il bit 0x20 in 293 layer PC2: ON=17, OFF=276; 17 ON con B non nulla/non Silence e 34 OFF con B diversa da 0/999
- [x] Ricevere test editor PC2 Stereo Grand: A ID5→6 cambia candidato 453, B ID6→7 cambia candidato 449
- [x] Ricevere lettura offline del backup PC1X OS 1.01: Keymap B primo layer 448–449=00 00
- [x] Pubblicare atlante machine-readable v0.3 e lettore offline aggiornato (nessun MIDI inviato)
- [ ] Identificare altri bit dello stesso byte di layer (0x02, 0x04, 0x10...) mediante confronti PC2 editor indipendenti
- [ ] Verificare effetto di Filter Coarse sul DSP PC1X e scala fisica con evidenze quando disponibili, senza chiedere di rifare i test di echo
- [ ] Validare bit 0x20 e keymap B sulla PC1X solo nel piano dell'agente hardware, se l'accesso diventa possibile; non assumere che editor PC2 implichi dispositivo PC1X
- [ ] Scoprire quali campi rappresentano inviluppi, LFO e modulazioni con editor PC2 e dati del firmware OS 2.02

## Evidenze trasferite dal collaboratore, novembre 2026

- [x] PC1X Next: validatore eseguito sui tre dump reali locali, con hash/checksum e differenze 453/474 confermati; raw non presenti nel repository
- [x] PC2 editor isolato: Filter Coarse Solar Lead C3→C4 modifica solo offset 474; descrittore originale da 16 byte riportato coincidente con PC1X
- [x] PC2 editor isolato: secondo selettore keymap corrisponde a 448–449 e primo a 452–453
- [x] Profilare i due campi su 293 layer PC2: B=999 in 186, B=0 in 56, coppie distinte in 284
- [x] Pubblicare atlante v0.2 con tre livelli di evidenza STAT_PC2/EDITOR_PC2/DEVICE_PC1X
- [ ] Individuare il flag stereo e assegnare sinistra/destra **solo con prova**, senza presumere equivalenza PC1X
- [ ] Identificare trasformazione numerica di Filter Coarse (scala, range, unità e DSP) sul PC1X
- [ ] Verificare separatamente eventuale layout Program OS 2.02; risultati PC1X Next sono OS 1.01

## C. Generazione dei suoni

- [x] Identificare nei Program PC2 un campo keymap a 16 bit big-endian (rel. 162–163) e riconciliare gli ID ufficiali 174, 177, 274, 280, 999
- [x] Verificare la distribuzione del byte alto su 293 layer (0:186, 1:106, 3:1) e lo zero del byte successivo rel. 164
- [x] Produrre atlante JSON con offset ipotizzati PC1X OS 1.01 per 4 layer e parser **read-only** su file .syx
- [ ] Confermare sui dump originali PC1X Next che byte 452 è la parte alta dell'ID keymap
- [x] Profilare i byte DSP adiacenti 178–190 su 293 layer PC2: 182 fisso 0x50; 183 ha 19 valori; 184 ha 88
- [ ] Identificare con prove indipendenti se 183 è un selettore DSP e se 184 è un parametro filtro, senza assumere Hz o semitoni
- [ ] Verificare eventuali differenze tra layout Program OS 1.01 e OS 2.02
- [x] Implementare un primo confronto offline di quattro ipotesi di packing 7→8 bit (non ancora verificato)
- [x] Scansionare staticamente tutti i 35 segmenti e verificare i candidati opcode 68k con Capstone (nessuna routine ancora confermata)
- [x] Esaminare Program SysEx ufficiali PC2 come confronto (NON dichiarati compatibili con PC1X)
- [x] Creare un diff binario per dump Program PC1X A/B (solo lettura)
- [x] Verificare nel README ufficiale che il file OS 2.02 contiene anche Preset Objects
- [x] Correlare 128 Program PC2 in quattro classi; delta campo oggetto 232 byte (ipotesi record layer)
- [x] Decodificare 138/138 Program PC2 ufficiali nelle forme 7-bit MSB e nibble, validando lunghezza dichiarata e framing
- [x] Verificare il modello dimensionale `290 + 232×N` su 128 Program GM, registrando 293 layer ipotizzati
- [x] Confrontare programmi PC2 simili e classificare offset dei parametri candidati, senza attribuirne semantica non provata
- [x] Cercare firme binarie PC2 in sei rappresentazioni candidate del firmware PC1X (28 × 24 byte, nessuna corrispondenza)
- [x] Ricercare periodicità 232-byte nei 31 frame PC1X, scartare i falsi positivi a due byte e comparare sette stride di controllo
- [ ] Investigare le regioni candidate nei frame 6 (offset 57.600), 27 (offset 61.376), 14 (offset 4.096) senza assumere struttura Program
- [ ] Localizzare le strutture dei Preset Objects nel contenuto PC1X dell'aggiornamento
- [x] Ricevere metadati, hash e valori A/B di un Program reale PC1X OS 1.01 (Solar Lead, offset 453 e 474)
- [x] Registrare come attestazioni esterne gli esperimenti e lo stato rollback, senza caricare i dump proprietari
- [x] Costruire un validatore offline per confrontare i tre .syx con hash, dimensioni, checksum e diff
- [ ] Verificare indipendentemente il validatore sui file .syx locali quando saranno accessibili, senza test hardware di questo agente
- [ ] Verificare l'eventuale equivalenza del formato Program su OS 2.02
- [ ] Individuare routine del firmware che scrivono registri MABEL-2/LISA e gestiscono le voci
- [ ] Mappare CPU/MABEL-2/LISA/ROM/DAC
- [ ] Confrontare preset, Program utente e oggetti SysEx
- [ ] Documentare capacità e limiti dell'editing senza modifiche firmware
- [ ] Valutare in seguito un'eventuale Sound ROM aggiuntiva

[Nuovo rapporto di protocollo PC2](pc2-object-codec-and-layer-analysis.md) · [Risultati precedenti e vincoli](deep-sound-findings-2026-11-13.md)
- [x] Identificare l'algoritmo `xsum` PC2 e verificare 138/138 checksum + 138/138 roundtrip esatti di Program invariati.
- [ ] Identificare il punto di inizio del record layer nel modello `290 + 232×N` e nominare campi solo con evidenza sperimentale.
- [ ] Proseguire l'analisi del contenitore PC1X e del packing/endianness dei suoi blocchi.

## D. Handoff agente 2
- [x] Creare lo schema JSON preliminare con stato research_only
- [x] Ricevere attestazioni di decode/encode e ritorni SysEx byte-identici da PC1X Next (OS 1.01)
- [ ] Confermare indipendentemente gli SHA-256 dei raw .syx locali attraverso il validatore
- [x] Allineare gli offset PC1X 453 e 474 alle posizioni di layer PC2 163 e 184 (struttura candidata)
- [ ] Correlare almeno un parametro sonoro del dump con l'implementazione nel firmware
- [ ] Verificare import di un Program di prova in uno slot dedicato con backup

Niente scrittura in flash finché non esisteranno una motivazione tecnica e un piano verificato di recupero.


### Prossima milestone — PC1X-018 (14/11/2026)

[Editor offline con anteprima e rollback](../coordination/tasks/PC1X-018-offline-edit-preview.md): app Android canonica, diff e reset in memoria, modifica solo di campi sperimentali ammessi con guard e test sintetici. **Nessuna esportazione, scrittura su file, invio MIDI o compatibilità hardware implicita.** I blocchi UI/emulatore, backup reale e Algorithm PC2 restano separati.


### 14/11/2026 — guardrail editing Android

La preview offline del task PC1X-018 è stata implementata e la CI è verde, ma il task resta **blocked**: nessuna allowlist generale PC1X verificata e nessuna modifica/serializzazione di Program reali. Il task [PC1X-019](../coordination/tasks/PC1X-019-verified-edit-allowlist.md) documenta una matrice di evidenze contestuali prima di autorizzare eventuali controlli editabili. L'app tablet rimane il prodotto finale; nessuna scrittura MIDI/SysEx è autorizzata.
