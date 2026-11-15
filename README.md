# Aggiornamento missione v3 — editor PC1X parametrico, AI esterna

**15/11/2026: L'OBIETTIVO PRIMARIO È L'EDITOR DI TUTTI I PARAMETRI MODIFICABILI PC1X.** La progettazione artistica dei suoni sarà fatta dall'utente con ChatGPT o un modello AI esterno: l'app deve fornire un'interfaccia completa e un contratto dati/patch strutturato per applicare impostazioni con validazione. MCP è un'opzione futura, non un requisito attuale. [Missione v3](docs/SOUND-DESIGN-MISSION.md) · [Code e ruoli](coordination/DUAL-QUEUE-RULES.md). Campi non verificati visibili solo come candidati/read-only; nessuna scrittura alla cieca.

---

# Kurzweil PC1X Research

**MISSIONE PRODOTTO (15/11/2026):** trasformare una descrizione o un riferimento musicale **qualsiasi** in un Program verificabile generato dal **motore interno della Kurzweil PC1X**. L'obiettivo include scoprire i veri parametri profondi (keymap, layer, DSP, inviluppi, LFO, FX) e progettare timbri espressivi; Rudess è soltanto un esempio. [Missione vincolante](docs/SOUND-DESIGN-MISSION.md) · [Governance due code](coordination/DUAL-QUEUE-RULES.md) · [Coda Codex](coordination/queue.json) · [Coda ChatGPT coordinatore](coordination/coordinator-queue.json).


**App reale PC1X Next:** il sorgente Android canonico, corrispondente all'app dell'utente sul tablet, è in [`android/`](android/README.md). Il precedente prototipo separato è stato rimosso dall'albero corrente e resta nella cronologia Git. I dump proprietari sono esclusi: alcuni test richiedono fixture locali e vengono segnalati come saltati in CI quando assenti. La ricerca e i suoi rapporti rimangono in questo repository.

**Prodotto finale: app per TABLET ANDROID**, touch-first, per leggere/modificare/gestire/controllare i Program della PC1X tramite collegamento MIDI da verificare. La PC1X genera il suono. Il viewer Windows Python è solo laboratorio temporaneo; non un editor desktop finale. [Requisiti Android tablet](docs/android-tablet-target.md).


Progetto indipendente di reverse engineering **non invasivo** del firmware e del motore sonoro Kurzweil PC1X. **Obiettivo primario: identificare e documentare i parametri profondi della sintesi (waveform, layer, filtri, inviluppi, modulazioni, algoritmi) anche quando non esposti sul pannello, e verificare se un nuovo Program possa trasportarli tramite SysEx.**

**Stato:** il firmware OS 2.02 ufficiale è stato analizzato automaticamente sul runner GitHub e i primi 35 blocchi di trasporto sono stati caratterizzati. La decodifica del payload in istruzioni/dati del motore sonoro è ancora in fase di ricerca. Il progetto non è affiliato a Kurzweil.

## Obiettivi

- Comprendere la catena tastiera/MIDI → CPU MC68331 → chip MABEL-2/LISA → Sound ROM → DAC.
- Analizzare il firmware ufficiale OS v2.02 fornito come archivio ZIP di file MIDI/SysEx.
- Ricostruire i messaggi SysEx logici (anche quando divisi in molti eventi F0/F7).
- Capire come vengono rappresentati Program, Setup e risorse timbriche.
- Verificare quali timbri aggiuntivi siano ottenibili con Program utente o espansioni ROM.
- Studiare i limiti tecnici di campioni nuovi o firmware modificati **senza fare flash dello strumento**.

## Nuovo risultato Clipping: due coppie LOWPASS, bit 0x04 ignoto (14/11/2026, v0.12)

PC1X Next ha completato il seguito in **PC2 Manager 1.1**: sotto **Solar Lead / DSP1=2POLE LOWPASS (02)** la transizione **Clipping Medium→None** modifica un solo byte relativo **227** in **due riferimenti distinti**, rispettivamente `05→06` (A1/D/E) e `01→02` (C0/C1/C2). Entrambi i ritorni sono **riferiti byte-identici sull'intero file**. Le coppie differiscono per bit `0x04`, invariato durante la modifica Clipping; **la funzione del bit non è stata determinata**.

Su `BANDPASS (03)` e `NOTCH (04)` il controllo **Clipping non compare nella pagina DSP1** mostrata da PC2 Manager: non è possibile attribuire un valore visivo di Clipping ai relativi byte 227. Non significa assenza di Clipping nel motore. I test sono **solo EDITOR_PC2**, non DEVICE_PC1X. L'atlante v0.12 mantiene **54 campi candidati** e il decodificatore non è ancora un editor di installazione. Ricevuti README e manifest con SHA/diff, **non** i `.pc2` o le immagini: gli hash non sono stati ricalcolati in questo repo.

**Prossima prova:** cercare in GUI, senza patch binarie, una modifica isolata capace di distinguere `0x04` nello stesso LOWPASS; se non disponibile, segnare il limite e avviare il viewer PC1X read-only.

[Rapporto e fonte](docs/pc2-manager-dsp1-clipping-dependency-2026-11-14.md) · [Manifest originale](evidence/pc2-manager-dsp1-clipping-dependency-2026-11-14.json) · [Atlante v0.12](schemas/pc1x-layer-field-atlas-v0.12.json).

## Nuovo: viewer desktop e Pad, DSP2 SW+SHP (14/11/2026, v0.14)

Revisionati i task PC1X-004/005/006 del collaboratore: il [viewer read-only](docs/pc1x-viewer-readonly.md) Python/Tkinter apre frame Program coerenti con formato osservato e corpi sintetici, elenca layer, offset e raw. **La suite completa da 148 test è passata in GitHub Actions** dopo aver installato la dipendenza Capstone nel runner; resta da effettuare la verifica visiva reale della finestra Windows. Non è un editor che scrive nuovi suoni.

Nuova evidenza **EDITOR_PC2** su Solar Lead: **Amplification Pad** al relativo **226** corrisponde nei tre campioni `00=0dB`, `01=6dB`, `02=12dB`, con rollback A1 byte-identico riferito. In **DSP2 Algorithm2** è stato osservato `1B=SW+SHP` oltre ai precedenti `13=SHAPER` e `14=DIST`, con variazione collaterale al relativo 227. **Il bit 0x04 di relativo 227 è ancora ignoto**. L'[atlante v0.14](schemas/pc1x-layer-field-atlas-v0.14.json) conta **56 campi candidati**. I binari PC2 originali restano `local_only`: nessuna verifica indipendente dei file grezzi e nessun nuovo test DSP sul dispositivo PC1X.

[Review](docs/agent-review-004-006-2026-11-14.md) · [Coda aggiornata](coordination/queue.json) · [Viewer CI](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43586185719).

## Handoff GitHub revisionato: DSP2 e quarta funzione DSP1 (14/11/2026, v0.13)

L'agente PC1X Next ha completato i primi tre task attraverso [la coda condivisa](coordination/queue.json), pubblicando manifest, report e screenshot senza passaggi manuali. Il coordinatore ha revisionato le **consegne** (non provato in modo indipendente i binari PC2 locali). Risultati **EDITOR_PC2**: bit `0x04` del relativo 227 ancora **sconosciuto**; su Solar Lead **Algorithm 2**, DSP2 `SHAPER=13` e `DIST=14` (hex) al **relativo 199**, con differenza isolata; nuova funzione DSP1 **PARA MID=33** (hex) al **relativo 183**, persistente ma con alterazioni automatiche di relativo 227. Nessuna prova DSP/audio sulla PC1X reale.

L'[atlante v0.13](schemas/pc1x-layer-field-atlas-v0.13.json) ora conta **55 campi candidati**; non è pronto per l'installazione di nuovi Program. [Revisione tecnica](docs/agent-review-2026-11-14.md). Prossima fase: viewer locale read-only con codici grezzi e incertezza esplicita, poi prove editor specifiche su Pad e DSP2.

## DSP1 Clipping e NOTCH FILTER: nuovo risultato 14/11/2026 (v0.11)

Il test di PC1X Next su **Solar Lead layer1, Natural ON** in PC2 Manager ha isolato la variazione **Clipping Medium→None**: un solo byte **relativo 227 `05→06`**, sotto funzione DSP1 **2POLE LOWPASS `02`**. Il ritorno None→Medium produce **E identico ad A1 sull'intero file normalizzato**. Una terza funzione **NOTCH FILTER** è stata salvata e riaperta: **relativo DSP1 183 `02→04`**, ma con essa cambia anche **relativo 227 `05→01`**. Si hanno così tre codici DSP1 osservati nell'editor: `02` LOWPASS, `03` BANDPASS, `04` NOTCH. **Il raw `01` al byte 227 resta senza etichetta univoca**, poiché già il precedente C mostrava Medium con tale codice.

L'analisi indipendente sui **293 layer GM** trova **79 coppie diverse** dei raw 183/227; sotto DSP1=`02` ci sono 103 layer ma **nessuno con 227=`05`** e 9 con 227=`01`. Le frequenze non danno il significato dei codici in tutti i Program: la mappatura Clipping `05/06` rimane **condizionata al test LOWPASS**. Gli offset candidati del primo layer PC1X OS dichiarato 1.01 sono **473** (DSP1) e **517** (Clipping-related); **nessuna prova sulla PC1X reale**. L'atlante v0.11 conta **54 campi candidati**.

[Rapporto DSP1/Clipping](docs/pc2-manager-dsp1-clipping-notch-2026-11-14.md) · [Atlante v0.11](schemas/pc1x-layer-field-atlas-v0.11.json) · [Evidenza A1/D/E/F](evidence/pc2-manager-dsp1-clipping-and-notch-2026-11-14.json) · [Inspector di contesto](tools/inspect_dsp1_clipping_v011.py).

## DSP1: salvataggio normalizzato confermato, codici 02/03 isolati (13/11/2026)

**Nuovo risultato EDITOR_PC2:** PC1X Next ha ottenuto nel Manager 1.1 su Solar Lead layer1 un riferimento **A0=A1** identico dopo salvataggio e riapertura. Cambiare l'algoritmo DSP1 **2POLE LOWPASS → BANDPASS FILT** e salvare B produce **una sola differenza**: relativo layer **183**, PC2 body 377, `02→03`; dopo riapertura B continua a mostrare BANDPASS. L'offset candidato nel PC1X OS dichiarato 1.01 è **473 per il primo layer** (altri 705/937/1169), non provato con DEVICE_PC1X. È una mappa di **due valori** nell'editor PC2, non un elenco completo di algoritmi.

**Rollback incompleto:** riaprendo C DSP1 torna a `02` e l'editor mostra anche Clipping Medium, ma rispetto ad A1 resta una differenza **relativo 227 `05→01`**. Il significato del byte 227 è **sconosciuto**: non attribuirlo automaticamente a Clipping. A1 e B sono file normalizzati da 82752 byte; l'originario Internal.pc2 era di 160492 byte e il primo Save As aveva riscritto il contenitore. Il nuovo A1 body SHA `4a72cf...` è distinto dal vecchio `manual-off.body` `397633...`, quindi non sono baseline intercambiabili. I file raw A/B/C non sono stati consegnati al nostro repository: i delta sono attestazioni dell'altro agente, mentre i test locali convalidano i metadati.

**Prossima verifica consigliata:** isolare **Clipping Medium→None** partendo da A1 stabilizzato, salvare/riaprire e confrontare il byte 227; in seguito provare una **terza funzione DSP** con salvataggio persistente, senza inventare codici. Non serve coinvolgere PC1X fisico.

[Rapporto DSP1 A/B/C](docs/pc2-manager-dsp1-ab-c-2026-11-13.md) · [Atlante v0.10](schemas/pc1x-layer-field-atlas-v0.10.json) · [Evidenza JSON A/B/C](evidence/pc2-manager-dsp1-ab-c-2026-11-13.json) · [Inspector read-only](tools/inspect_dsp1_function.py).

## DSP PC2 Manager: menu di scelta confermato, salvataggio ancora da validare (13/11/2026)

PC1X Next ha documentato che la pagina **Solar Lead / Internal.pc2** in **PC2 Manager 1.1** consente di scegliere **BANDPASS FILT** al posto di **2POLE LOWPASS**. È una capacità **GUI** dell'editor, diversa dall'editor del pannello PC2, ma **il tentativo A/B non ha prodotto una variante persistente e un rollback verificabili**: file iniziali identici, successiva normalizzazione e stato **Clipping None** al ritorno invece di **Medium**.

L'import diretto di `GMRAM.mid` è bloccato perché i comandi **Open** e **Import** filtrano altri formati e l'attuale dispositivo MIDI virtuale è solo un sink di output. Per i **7 Program e 8 layer GM** l'integrità binaria è già verificata; **mancano i nomi delle funzioni DSP associati ai loro byte 183/199**.

La prossima attività prioritaria è **stabilizzare un salvataggio A0/A1 da GUI su una copia di Internal.pc2**, poi un solo A/B/C reversibile con schermate dopo riapertura e differenze complete fra i Program. **Non dedurre ID DSP dalle prove attuali.** Nessuna nuova scrittura sulla PC1X.

[Protocollo esperimento DSP A/B/C](docs/pc2-manager-dsp-gui-ab-protocol-2026-11-13.md) · [Metadati e ostacoli](evidence/pc2-manager-dsp-gui-persistence-blocker-2026-11-13.json).

## Verifica otto Program/layer DSP ufficiali: 8/8 integrità confermata

Il nuovo handoff di PC1X Next contiene **otto finestre da 34 byte** (sette Program GM PC2 distinti) e gli hash completi di ogni frame/body. Il controllo [GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43513457497) ha **ricalcolato e confermato tutti gli 8/8 campioni**, gli SHA-256 di sette Program distinti e anche **lo SHA-256 dell'archivio ZIP ufficiale**, identico a quello del collaboratore. Un'iniziale discrepanza per Bottle Blow era un errore di trascrizione nel registro di ricerca, ora corretto; non nel dump dell'altro agente.

**Non sono però state fornite etichette delle funzioni DSP o prove di sostituzione delle funzioni con PC2 Manager.** I byte relativi `183/199` restano possibili discriminanti strutturali, non ID di algoritmi dimostrati. La prossima richiesta al collaboratore è **solo acquisire nell'editor i nomi DSP1/DSP2 dei medesimi otto Program/layer** e verificare se PC2 Manager esponga la sostituzione della funzione, senza alterare il PC1X.

[Rapporto sugli otto casi](docs/pc2-dsp-eight-window-handoff-2026-11-13.md) · [Dati e hash verificati](evidence/pc2-dsp-eight-window-handoff-2026-11-13.json) · [Validatore indipendente](tools/verify_pc2_dsp_eight_handoff.py).

## Nuovo studio offline: record DSP ripetuti e scelta Program per calibrazione (13/11/2026)

Sul corpus ufficiale PC2 di **293 layer**, la scansione ha trovato **tre marcatori costanti** ai relativi **182=`50`**, **198=`51`**, **214=`52`**, distanziati di **16 byte**. I byte successivi **183** e **199** assumono rispettivamente **19** e **13** valori distinti: sono buoni punti per correlare l'editor con il formato, **non identificativi di algoritmo già confermati**. È disponibile una shortlist di Program/layer GM ufficiali con valori differenti per una verifica mirata.

**Limite ufficiale importante:** il manuale del **PC2** (pagine 4-10 e 5-2) specifica che l'editor **sul pannello** non consente di sostituire le funzioni DSP assegnate in fabbrica; il comportamento di **PC2 Manager 1.1** va verificato a parte. Prima di chiedere prove di modifica algoritmo all'altro agente, verificare se il software offre tale possibilità. In alternativa usare Program factory differenti e confrontare i nomi DSP con i byte relativi 183/199. Nessuna scrittura PC1X.

[Rapporto strutturale DSP](docs/pc2-dsp-structural-records-2026-11-13.md) · [Script statistico](tools/profile_pc2_dsp_structural_windows.py) · [Evidenza e Program campione](evidence/pc2-dsp-record-structure-2026-11-13.json).

## Quartetti Source 2 isolati per Pitch, Filter e Amp (13/11/2026)

PC1X Next ha isolato in PC2 Manager 1.1, Solar Lead Natural OFF, **12 campi Source 2** (selettore chiamato Depth, Min Depth, Max Depth, Source 2) con **36 varianti a byte singolo e 12 ripristini**, riferiti validati localmente. Nel Program PC1X OS riportato **1.01**, i candidati per il primo layer sono **Pitch 464–467**, **Filter 480–483**, **Amp 512–515**. L'atlante sale a **52 campi**.

Il dato strutturale rilevante è l'ordine ripetuto `Depth(source selector), Min, Max, Source2`; questa Depth **seleziona una sorgente di controllo**, non è la profondità numerica Source1. Il valore grezzo `01` rappresenta 1 ct in Pitch Min, 2 ct in Filter Min e 1 dB in Amp Min; **non è lecito creare un unico codec globale**. Il campo Pitch Max `2E` visualizza **110 ct**, incompatibili con l'estensione lineare di +5 ct/byte dei primi tre campioni (prevederebbe 105 ct).

Sui **293 layer PC2 GM ufficiali**, Pitch Source2 codice LFO1=`72` compare in **171**, Filter Source2 `00` in **221** e Amp Source2 `00` in **142**. Nessun effetto sonoro, invio/eco o compatibilità OS 2.02 provati per i nuovi campi; gli offset derivano solo dall'allineamento Solar Lead.

[Rapporto tecnico](docs/pc1x-source2-pitch-filter-amp-handoff-2026-11-13.md) · [Atlante v0.9](schemas/pc1x-layer-field-atlas-v0.9.json) · [Metadati delle prove](evidence/pc1x-next-source2-pitch-filter-amp-2026-11-13.json) · [Parser read-only](tools/inspect_source2_fields.py).

## Primo routing di modulazione individuato nell'editor PC2 (13/11/2026)

PC1X Next ha isolato **nove controlli** con **27 modifiche isolate e nove reset** su PC2 Manager, Solar Lead Natural OFF: **FUN1 Function/Input a/Input b** (candidati PC1X primo layer 329–331), **Pitch Source1/Depth** (462–463), **Filter Source1/Depth** (478–479) e **Amp Source1/Depth** (510–511).

**Catena editor osservata:** Filter Source 1=`LFO1` (raw `72`) e Depth numerico nel byte successivo, nella pagina **Frequency, 2POLE LOWPASS DSP1**. Non è stato isolato un identificativo binario universale della destinazione, né un effetto audio sulla PC1X. Per Depth filtro è stato utilizzato un **riferimento intermedio** con LFO1 già selezionato (uno dei byte variati rispetto a tale riferimento, due rispetto all'originale ENV2).

La verifica statistica indipendente nei **293 layer GM ufficiali PC2** trova **3 layer** con Filter Source 1=`72` e Depth `E9` (2) o `30` (1), codici **non convertibili in cents** usando soltanto i quattro punti dell'editor. **Source 2 e relativi controlli Depth source selector / Min/Max, FUN aggiuntive e altri DSP restano aperti.** Nessuna prova hardware PC1X su questi campi; OS 1.01 e 2.02 separati.

[Rapporto tecnico](docs/pc1x-modulation-routing-handoff-2026-11-13.md) · [Atlante v0.8](schemas/pc1x-layer-field-atlas-v0.8.json) · [Evidenza JSON](evidence/pc1x-next-modulation-routing-2026-11-13.json) · [Lettore offline](tools/inspect_modulation_fields.py).

## Nuova mappa LFO1/LFO2 (13/11/2026)

Nel **PC2 Manager 1.1**, Solar Lead layer 1, Natural OFF, PC1X Next ha isolato **30 varianti** di **10 controlli LFO** (Rate Control, Min/Max Rate, Phase, Shape per ciascuno dei due LFO), con **10 reset accettati**. Un reset iniziale non byte-identico di LFO2 Phase è stato escluso prima della validazione finale. I campi sono **relativi 48–52** per LFO1 e **56–60** per LFO2; nel Program PC1X OS indicato **1.01** gli offset candidati del primo layer sono **338–342** e **346–350**.

Le frequenze PC2 osservate hanno **due codifiche locali distinte**: `(byte-26)/10` nella zona 2–6,9 Hz e `byte/100` nella zona 0–0,11 Hz; la curva completa è **sconosciuta**. Phase campionata: `00/01/02/03 → 0/90/180/270°`. Depth, Sync e destinazioni di modulazione non sono state identificate nel riquadro esaminato.

La verifica indipendente su **293 layer PC2 ufficiali** conferma che i dieci byte presentano distribuzioni distinte; per LFO2 Rate Control e Max Rate entrambi `00` compaiono in **245 layer**. Questa correlazione **non prova** comportamento audio né possibilità di scrittura PC1X, che **non è stata testata** per gli LFO.

[Rapporto LFO](docs/pc1x-lfo1-lfo2-handoff-2026-11-13.md) · [Atlante v0.7](schemas/pc1x-layer-field-atlas-v0.7.json) · [Evidenza con tutti i campioni](evidence/pc1x-next-lfo1-lfo2-2026-11-13.json) · [Lettore offline](tools/inspect_lfo_fields.py).

## Nuovo traguardo: Ampenv Loop e Loop Count (13/11/2026)

PC1X Next ha isolato due controlli dell'editor PC2 Manager (**Loop** e **Loop Count**) che occupano **un unico byte**, relativo al layer **103**: nel Program Solar Lead PC1X OS 1.01 il candidato è **393** (quindi **625, 857, 1089** negli altri layer). Loop corrisponde ai codici editor `00,01,02,03,05,06,07` con maschera **`0x07`**; il contatore Inf/1x/2x/3x contribuisce `00,08,10,18`; la prova combinata **Seg3F + 2x = `13`** conferma l'uso dei due gruppi di bit nello stesso byte. Il codice `04` e i contatori superiori sono ancora ignoti.

Il collaboratore riferisce **13 campioni validati** (inclusi 3 reset esatti) nel solo **editor PC2**. La nostra scansione indipendente di **293 layer PC2 GM ufficiali** trova però sempre **`00`** a questo offset: **non conferma i codici non nulli**. Nessun test DEVICE_PC1X per Loop. Il byte **406** resta sconosciuto.

[Studio Loop/Count](docs/pc1x-ampenv-loop-2026-11-13.md) · [Atlante v0.6](schemas/pc1x-layer-field-atlas-v0.6.json) · [Validatore metadati e lettore bitfield](tools/inspect_ampenv_loop.py).

## Aggiornamento: 13 campi Ampenv isolati (13/11/2026)

Il nuovo resoconto **PC1X Next** descrive **39 modifiche isolate** (3 per ognuno di 13 campi `Ampenv`) in **PC2 Manager 1.1**, su Solar Lead layer 1 con **Natural OFF**. Sono state riferite come verificate localmente anche 39 immagini e 9 ripristini esatti; gli originali non sono disponibili in questo repository.

I candidati **PC1X OS 1.01, primo layer, byte zero-based** sono **394–405 e 407**, con byte **406 ancora non attribuito**. I controlli comprendono Attack 1/2/3 (livelli e durate), Decay 3 (livello e durata), Release 1/2 (livelli e durate) e Release 3 (sola durata). Nessun Sustain esplicito e nessun Release 3 level separato sono stati identificati. I controlli Loop non sono stati modificati.

La corrispondenza percentuale/byte e la relazione locale `secondi = 0.02 * (byte - 3)` sono supportate **solo dai punti campionati nell'editor PC2**. Il codice `00` è esplicitamente visualizzato `0.000 s` in diversi segmenti, mentre `01–03` non sono stati provati: **nessuna conversione generalizzata**. Tutti i nuovi campi sono **EDITOR_PC2**, con allineamento a un backup PC1X, **non prove DEVICE_PC1X di scrittura o audio**.

[Rapporto dettagliato](docs/pc1x-ampenv-segments-2026-11-13.md) · [Atlante JSON v0.5](schemas/pc1x-layer-field-atlas-v0.5.json) · [Metadati delle 39 varianti](evidence/pc1x-next-ampenv-full-segments-2026-11-13.json) · [Lettore offline](tools/inspect_pc1x_program_layers.py).

**Verifica statistica indipendente:** nel corpus di 293 layer PC2 ufficiali il byte relativo **116** (PC1X candidato **406**) è `00` in tutti; **Release 2 level** è `00` in 290/293 e **Release 3 time** in 255/293. Queste frequenze **non assegnano automaticamente un significato** al byte 406 né dimostrano l'effetto sul PC1X. [Analisi completa](docs/pc1x-ampenv-segments-2026-11-13.md#risultati-della-verifica-indipendente-sui-program-pc2-ufficiali).

## Nuova scoperta: Ampenv e Env Control (13/11/2026)

Dal resoconto di **12 cambi isolati in PC2 Manager su Solar Lead**, emerge una nuova mappa candidata dell'inviluppo nel Program PC1X OS riportato 1.01:

| Campo | Offset PC1X primo layer | Stato |
|---|---:|---|
| Ampenv Natural ON/OFF | **362** | Confronto PC2 Manager / backup PC1X |
| Env Control Attack Adjust | **363** | Modifiche isolate nell'editor PC2 |
| Env Control Release Adjust | **372** | Modifiche isolate nell'editor PC2 |
| Ampenv Attack 1 | **395** | Modifiche isolate nell'editor PC2 |
| Ampenv Release 1 | **403** | Modifiche isolate nell'editor PC2 |

La formula `secondi = 0.02 × (byte - 3)` coincide con **otto punti campionati** delle durate Attack 1/Release 1 nell'editor PC2 (e **non** con i moltiplicatori di velocità Env Control). L'estratto PC2 di 1.096 byte e il backup PC1X di 1.218 byte sono stati confrontati dal collaboratore nei quattro layer per **232/232/232/206 byte**: il solo disallineamento riportato è la Keymap B del layer 1 (relative 158–159).

**Nessuno di questi cinque nuovi campi è stato modificato sulla tastiera PC1X.** Gli offset sono candidati da evidenza EDITOR_PC2 e allineamento dei corpi di Solar Lead, non codici di installazione validati. OS 1.01 e OS 2.02 rimangono separati.

[Rapporto integrale](docs/pc1x-amplitude-envelope-handoff-2026-11-13.md) · [Atlante campi v0.4](schemas/pc1x-layer-field-atlas-v0.4.json) · [Dati dell'esperimento](evidence/pc1x-next-amp-envelope-2026-11-13.json) · [Lettore offline aggiornato](tools/inspect_pc1x_program_layers.py).

## Handoff successivo: scala di Filter Coarse e bit Stereo (13/11/2026)

La prova controllata PC2 di *Solar Lead* ha ricostruito una corrispondenza **C2=E8(−24), C3=F4(−12), C4=00(0), C5=0C(+12)**, compatibile con passi di semitono rispetto a C4 nell'editor PC2. **Non è una misura in Hz sulla PC1X**.

La modalità **Stereo OFF→ON** nell'editor PC2 cambia soltanto il **bit 0x20** del byte relativo **7** del layer: candidato PC1X **297, 529, 761, 993**. Una verifica indipendente su 293 layer PC2 ufficiali ha trovato **17 con il bit ON**, tutti con Keymap B diversa da 0/999, e **276 OFF**, di cui 34 con una Keymap B comunque diversa da 0/999. Lo stato stereo è quindi distinto dalla selezione della seconda keymap.

Il backup PC1X OS 1.01 contiene **448–449 = 00 00** nel primo layer, ma **nessuna scrittura/eco del campo B o del bit stereo è stata eseguita**. Questa evidenza è di livello editor-PC2/statistico; i dump hardware confermati rimangono solo gli offset 453 e 474. Non assumere compatibilità OS 2.02 o canali fisici Left/Right.

[Rapporto dell'ultimo handoff](docs/pc1x-filter-stereo-handoff-2026-11-13.md) · [Atlante v0.3](docs/pc1x-layer-field-atlas.md) · [Schema JSON v0.3](schemas/pc1x-layer-field-atlas-v0.3.json) · [Analisi bit PC2](tools/profile_pc2_stereo_bit_0x20.py).

## Aggiornamento: editor PC2 controllato e verifica reale PC1X

Il collaboratore PC1X Next ha eseguito **con successo il validatore sui tre file .syx reali**: SHA-256, checksum candidato e differenze isolate **453:174→177** e **474:F4→00** coincidono con i rapporti. I dump restano locali e non sono stati letti direttamente in questo repository.

L'editor PC2 isolato ha fornito **due correlazioni funzionali nuove**: Filter Coarse di Solar Lead **C3→C4** modifica soltanto il byte decodificato **474** e un descrittore originale da 16 byte è stato riferito identico al PC1X; due selettori keymap distinti modificano i campi **448–449** e **452–453**. La prima coppia non è stata ancora testata sul PC1X e **non sappiamo quale dei due campi sia Left o Right né dove si attivi lo stereo**.

Il corpus ufficiale PC2 conferma un'asimmetria fra le due coppie: il secondo selettore (448–449) contiene **999 Silence in 186/293 layer** e **0 in 56/293**; nel Program *Grand Piano* le coppie A/B sono 5/6, 3/4 e 1/2. Questa è evidenza strutturale, **non** prova del comportamento del motore PC1X.

L'atlante distingue ora esplicitamente **STAT_PC2 (statistica), EDITOR_PC2 (cambio controllato), DEVICE_PC1X (roundtrip hardware OS 1.01)**. Le unità del Filter Coarse, l'abilitazione stereo e la compatibilità con OS 2.02 rimangono sconosciute.

[Atlante v0.2](docs/pc1x-layer-field-atlas.md) · [Schema JSON v0.2 per il secondo agente](schemas/pc1x-layer-field-atlas-v0.2.json) · [Prove registrate, senza dump](evidence/pc1x-next-cross-editor-2026-11-13.json).

## Novità: Program PC1X reale, OS 1.01 (fonte PC1X Next)

Il progetto PC1X Next riferisce un dump **Solar Lead / Bank 1 User 001** da **1.419 byte SysEx**, con corpo decodificato **1.218 byte = 290 + 4×232**. Il checksum MSB-first 7-bit e due modifiche isolate sono stati conservati e restituiti byte-identici dal PC1X:
- **Offset decodificato 453**, valore 174 → 177: candidato **keymap ID**, effetto audio non chiaro.
- **Offset decodificato 474**, valore F4 → 00: candidato **Filter Coarse**, effetto audio qualitativo non misurato.

**Non abbiamo i file .syx in questo repository**. Il collaboratore ha eseguito con esito positivo il nostro validatore sui dump locali; questo CI non ha letto i file reali. OS **1.01** e firmware di riferimento **2.02** vanno mantenuti separati.

**Confronto indipendente:** in 293 layer PC2 il valore **174** del campo relativo 163 compare 18 volte, **177** compare 5 volte; il valore **F4** del campo relativo 184 compare 3 volte e **00** 23 volte. La coppia **174/F4** compare nel primo layer del Program PC2 *5th Saw Wave*. Questo non dimostra il significato musicale dei byte.

[Rapporto PC1X Next](docs/pc1x-next-os101-direct-observations.md) · [Metadati e hash senza dump](evidence/pc1x-next-os101-solar-lead.json) · [Validatore offline locale](tools/validate_pc1x_next_os101.py).

## Nuova scoperta: keymap a 16 bit

La posizione **relativa 162–163** di ciascun layer PC2 si comporta come un **ID keymap big-endian a 16 bit**. In 293 layer ufficiali produce ID documentati da Kurzweil, tra cui **174 = Sawtooth Wave**, **177 = Saw Wave Dullest**, **274 = Marimba**, **280 = Layer Vibes** e **999 = Silence**. Il byte alto è 0, 1 o 3; con ID 999 si conferma che non è sufficiente il solo byte basso.

Per Solar Lead di PC1X Next (OS indicato come 1.01) gli offset candidati del primo layer diventano **452–453** per la keymap e **474** per un parametro di filtro *ancora non identificato*. La restituzione hardware del byte 453 modificato è riferita dall'agente PC1X Next; il byte alto 452 e il comportamento sonoro non sono verificati indipendentemente in questo repository.

[Atlante campi e fonti](docs/pc1x-layer-field-atlas.md) · [Schema JSON per l'altro agente](schemas/pc1x-layer-field-atlas-v0.2.json) · [Lettore offline dei layer](tools/inspect_pc1x_program_layers.py).

**Analisi DSP:** nei 293 layer PC2 il relativo 182 è sempre `0x50`, il 183 assume 19 valori diversi e il 184 ne assume 88. La prova controllata nell'editor PC2 associa invece Filter Coarse al byte 474; la scala fisica e il comportamento PC1X non sono dimostrati; [rapporto e script](docs/pc1x-layer-field-atlas.md#analisi-statistica-del-contesto-dsp-nuovo-risultato-offline).

## Ricerca approfondita del motore sonoro

**Risultato principale aggiornato:** il README ufficiale OS 2.02 conferma che il pacchetto PC1X include **Operating System + Preset Objects**. In parallelo, il parser sperimentale ha ricostruito con successo **138/138 Program SysEx PC2** (128 bitstream 7-bit, 10 nibble) e ha individuato il modello dimensionale `290 + 232×N` per 128 programmi GM. **Aggiornamento:** l'agente PC1X Next riferisce roundtrip su una PC1X reale con OS indicato come 1.01; non è una verifica indipendente dei file né una prova per OS 2.02.

- [Nuovo rapporto: codec PC2, layer da 232 byte e candidati parametro](docs/pc2-object-codec-and-layer-analysis.md)
- [Rapporto firmware PC1X](docs/offline-research-2026-11-13.md)
- [Handoff all'agente che acquisisce i dump](docs/handoff-device-agent.md)

[**Piano firmware → motore sonoro → parametri profondi**](docs/sound-engine-research.md) · [Esperimenti A/B sui Program SysEx](docs/sysex-a-b-experiments.md) · [Schema di handoff fra agenti](schemas/sound-recipe-schema.json).

Il futuro agente di installazione è **separato**: riceverà solo Program e specifiche verificati, non firmware o ipotesi da flashare.

[**Milestone: checksum Program PC2 verificato e frame Flash PC1X confrontati**](docs/sysex-checksum-and-flash-milestone-2026-11-13.md).

**Ricerca periodica:** uno scan iniziale a 232 byte ha prodotto falsi positivi per pattern di due byte alternati. Dopo filtri sull'entropia e confronto con sette stride concorrenti restano **82 posizioni candidate**, localizzate soprattutto in specifiche regioni dei frame PC1X. **Non sono 82 Program identificati.** [Rapporto con i limiti](docs/pc1x-232-periodicity-research.md).

## Analizzare il firmware ufficiale

Gli script base richiedono Python 3.9+. Il disassemblaggio diagnostico opzionale usa `capstone>=5,<6`; nessuno degli strumenti trasmette MIDI.

~~~bash
python tools/analyze_firmware.py --download --output reports/official-firmware.json
python tools/analyze_firmware.py firmware/PC1X_COMB202.zip --json
python tools/triage_firmware.py firmware/PC1X_COMB202.zip --output reports/triage-firmware.json
python tools/inspect_engine_layout.py firmware/PC1X_COMB202.zip --output reports/engine-layout.json
# Per confrontare due dump REALI del PC1X (ricevuti dall'apparecchio):
python tools/diff_program_sysex.py A.syx B.syx --output reports/program-diff.json
python -m unittest discover -s tests -v
~~~

L'archivio viene scaricato da Kurzweil in firmware/ (ignorata da Git).
Lo script legge lo ZIP senza estrarlo su disco, conta i file MIDI, ricostruisce i messaggi SysEx e calcola hash, dimensioni, header e frammenti. Non trasmette MIDI.

**Esecuzione su GitHub:** apri la scheda **Actions** → **Analyze PC1X firmware** → **Run workflow**. L'azione scarica l'archivio sul runner e pubblica soltanto il rapporto JSON come artifact **pc1x-firmware-analysis**.

## Analisi PC2 Program (offline, senza tastiera)

~~~bash
python tools/decode_pc2_program_objects.py --output reports/pc2-decoded-programs.json
python tools/profile_pc2_parameter_candidates.py --output reports/pc2-candidate-parameter-offsets.json
# Confronto di piccoli fingerprint tra PC2 e PC1X, non installazione:
python tools/match_pc1x_pc2_fingerprints.py firmware/PC1X_COMB202.zip --output reports/cross-model-fingerprints.json
~~~

Sono metadati e statistiche relativi a Program ufficiali PC2; non producono Program PC1X pronti da inviare. Il checksum `xsum = sum(byte MIDI codificati) & 0x7F` e la rigenerazione byte-identica del payload sono stati verificati sui **138 Program PC2**. **Non** è una specifica installabile sul PC1X.

## Materiali e metodologia

- [Fonti](docs/sources.md)
- [Hardware](docs/hardware.md)
- [Analisi firmware: metodologia e limiti](docs/firmware-analysis.md)
- [Primi risultati verificati OS 2.02](docs/observed-firmware-v2.02.md)
- [Roadmap](docs/roadmap.md)

**Importante:** il firmware OS aggiornabile NON coincide con i campioni nella Sound ROM. E non dimostra che il PC1X supporti oscillatori liberamente configurabili: è una domanda a cui deve rispondere l'analisi. La decodifica del payload SysEx e del codice macchina 68k richiede ulteriori studi. Non importare firmware, dump o schemi proprietari nei commit senza permesso/licenza.

## Trasporto firmware PC1X (dato verificato)

I byte 10–12 dell'header dei 35 frame dati, letti come valore base-128 a tre cifre, producono **32,64,...,992** nei primi 31 frame; gli ultimi quattro frame ripetono esattamente le unità 28–31. [Script di verifica](tools/verify_pc1x_flash_frame_sequence.py) · [rapporto completo](docs/offline-research-2026-11-13.md#nuova-verifica-del-campo-di-progressione-nel-trasporto-pc1x). **Non è ancora provato che il campo sia un indirizzo Flash.**

## Indagine interamente offline

I 128 Program SysEx ufficiali PC2 mostrano quattro classi dimensionali con campo 7-bit (offset 10–11) pari a **522/754/986/1218**, cioè uno scarto costante di **232 byte**, compatibile con un record per layer. È una **ipotesi PC2**, non ancora il formato PC1X. [Evidenze e limiti](docs/offline-research-2026-11-13.md).

Per la riproducibilità: [Program layout probe](tools/probe_program_layout.py), [README inspector](tools/inspect_official_readme.py) e [GitHub Actions](.github/workflows/analyze-firmware.yml).

## Dump PC1X Next: disponibili solo nel progetto hardware

Non serve ripetere il test A/B già effettuato da PC1X Next. È disponibile il resoconto delle modifiche e degli hash, mentre i file .syx restano locali.

Lo strumento offline può verificare indipendentemente i tre frame quando i file vengono resi accessibili sul computer dell'agente hardware:

    python tools/validate_pc1x_next_os101.py --baseline backup.syx --keymap keymap-returned.syx --filter filter-returned.syx --output reports/validation.json

I test CI sul nostro repository usano **soltanto dati sintetici**, non i tre dump reali. Il comando non invia MIDI.

## Sicurezza

Il progetto è solo lettura. Prima di qualsiasi futura prova sullo strumento reale, esportare via SysEx i Program/Setup utente. Non eseguire flash modificati in assenza di una procedura affidabile di ripristino.
