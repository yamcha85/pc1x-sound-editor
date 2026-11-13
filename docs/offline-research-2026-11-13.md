# Ricerca offline: firmware e Program profondi (13 novembre 2026)


> **AGGIORNAMENTO POST-TEST PC1X NEXT (13/11/2026):** questo documento contiene una *fase storica* della ricerca. PC1X Next ha già eseguito dump reali e il validatore locale su OS 1.01 (byte 453 e 474, checksum/hash confermati dall'agente hardware). L'editor PC2 ha associato tramite variazioni isolate Filter Coarse al candidato 474 e due selettori keymap ai campi 448–449 e 452–453. **Non chiedere di ripetere i dump come se mancassero.** Per le conclusioni attuali e i tre livelli di prova, usa [l'atlante aggiornato](pc1x-layer-field-atlas.md) e [lo schema JSON v0.2](../schemas/pc1x-layer-field-atlas-v0.2.json). OS 2.02, stereo e scala del filtro restano aperti.

**Perimetro:** esclusivamente analisi statica e documentazione. Nessun PC1X fisico, nessun flash, nessun MIDI trasmesso. Il team che raccoglierà dump dalla tastiera è distinto da questa attività.

## 1. Punto di svolta: il pacchetto OS 2.02 contiene Preset Objects

**Evidenza diretta dal pacchetto originale Kurzweil:** il file \`PC1X-README.html\` nell'archivio \`PC1X_COMB202.zip\` dichiara esplicitamente che la versione 2.02 include **Operating System e Preset Objects combinati in un unico file**.

Il codice di analisi è [inspect_official_readme.py](../tools/inspect_official_readme.py). Vedi [workflow](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43384669930), artifact \`official-readme-metadata.json\`.

**Conseguenza:** cercare esclusivamente funzioni Motorola 68k sarebbe insufficiente. Il file è anche una fonte di dati dei preset di fabbrica. Lo scopo primario è individuare dove sono serializzati i **Program/preset objects**, risalire ai campi di ciascun layer e poi cercare i relativi reader/dispatcher nell'OS.

**Non dimostrato:** che il pacchetto contenga i sample PCM delle Sound ROM (base/orchestrale/Classic Keys). Il nome “Preset Objects” non dimostra che il file contenga tutte le waveform o che le strutture possano essere caricate come User Program tramite SysEx ordinario.

## 2. Contenitore PC1X v2.02 — dati osservati

- ZIP Kurzweil: SHA-256 \`648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd\`
- Un file MIDI \`pc1xcomb202.mid\` (2.644.223 byte), con 37 messaggi SysEx ricostruiti.
- Messaggio 0: header di 39 byte. Messaggi 1–35: 74.919 byte ciascuno. Messaggio 36: footer di 13 byte.
- Dei 35 messaggi dati, **31 distinti**; 32–35 ripetono byte-per-byte 28–31.
- In ogni messaggio dati \`message[19:-1]\` è lungo 74.899 byte. Una ricostruzione 7→8 bit MSB-first produce 65.536 byte, e lascia 5 bit residui. Alcuni residui non sono zero: **il codec non è ancora convalidato**, e i byte finali possono essere padding/trailer/checksum.
- I byte 11 e 12 dell'header di frame evolvono regolarmente e ricominciano nei quattro frame ripetuti; sembrano campi di segmento/offset, ma non è stata provata una mappa di indirizzi.

Il software [probe_sound_engine.py](../tools/probe_sound_engine.py) confronta sei codifiche; [inspect_engine_layout.py](../tools/inspect_engine_layout.py) classifica tutti i frame. La ricerca di opcode 68k con Capstone non ha ancora prodotto una funzione credibile: sequenze che iniziano con \`JSR\` non sono di per sé codice eseguibile.

### Nuova verifica del campo di progressione nel trasporto PC1X

Il [workflow verificato](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43391631998) ha ricontrollato direttamente l'archivio ufficiale usando [verify_pc1x_flash_frame_sequence.py](../tools/verify_pc1x_flash_frame_sequence.py):

- I byte 0–9 del messaggio dati sono identici nei 35 frame.
- Interpretando i byte **10–12 come tre cifre MIDI base 128**, i primi 31 frame producono la serie esatta **32, 64, 96, …, 992**, tutti con incremento **32**.
- I messaggi 32–35 ripetono la serie **896, 928, 960, 992** e sono identici byte per byte rispettivamente ai messaggi 28–31.
- L'header ha tipo di messaggio 01, i frame dati tipo 02, il footer tipo 00 (settimo byte del SysEx).

**Interpretazione ancora da dimostrare:** un campo che cresce di 32 per frame potrebbe indicare un indice, un offset o un intervallo. Se fosse espresso in unità da 2 KiB, sarebbe compatibile con un passo di 64 KiB, ma l'unità non è stata identificata. Non trattare questo valore come indirizzo di memoria per il disassemblaggio.

## 3. Risultato più concreto sui Program: un incremento di 232 byte in PC2

I manuali Kurzweil documentano che i **Program PC2** contengono da 1 a 4 layer, ciascuno con propri parametri sonori. È un sistema affine al PC1X, **non una prova di identità del formato**.

Sono stati analizzati 128 Program SysEx dal pacchetto ufficiale \`GMRAM.zip\` del PC2. I messaggi formano **quattro famiglie di lunghezza**:

| Famiglia | Program osservati | Lunghezza SysEx, byte | Mediana SysEx | Campo bytes 10–11 (base 128) |
|---|---:|---:|---:|---:|
| A | 41 | 618–629 | 624 | 522 |
| B | 31 | 883–893 | 889 | 754 |
| C | 34 | 1149–1160 | 1155 | 986 |
| D | 22 | 1414–1424 | 1419 | 1218 |

Il campo combinato \`(message[10] << 7) | message[11]\` **cresce esattamente di 232** in ogni passaggio tra famiglie: 522 → 754 → 986 → 1218. Le dimensioni dei messaggi crescono invece di ~265 byte, coerenti con \`232 × 8/7 ≈ 265,14\` dopo il trasporto MIDI a 7 bit.

**Ipotesi forte:** nei Program PC2 esiste un record addizionale **di 232 byte binari per layer**; i quattro gruppi sarebbero Program da 1, 2, 3 e 4 layer. La misura del delta è **confermata dai 128 file**, mentre l'interpretazione come “record layer” deve ancora essere provata con parsing e correlazioni.

Il differenziale \`lunghezza_messaggio - ceil(campo*8/7)\` è compreso tra 21 e 33 byte; probabilmente include framing e campi variabili. Anche questo resta da decodificare.

**Eccezione rilevante:** i dieci Program del pacchetto \`PC2Ep.zip\` hanno SysEx da 2.640–2.645 byte e lo stesso campo 10–11 pari a 1306. Non vanno forzati nello schema delle quattro famiglie: potrebbero usare oggetti/varianti speciali, da studiare separatamente.

Rapporti generati da [probe_program_layout.py](../tools/probe_program_layout.py) e [analyze_pc2_examples.py](../tools/analyze_pc2_examples.py) nel [workflow con verifica incrementi](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43385391745), file \`program-layout-hypotheses.json\`.

### Correlazione con PC1X

Il manuale PC1X (sezione “Dumping Objects”, capitolo 4) menziona la possibilità di trasportare oggetti verso altri PC1X e modelli PC2/X/R che li accettano. È un motivo concreto per confrontare i formati della famiglia. **Non garantisce che ogni Program PC2 venga accettato dal PC1X, né che campi nuovi siano scrivibili in RAM utente.**

La ricerca di 12 nomi noti di preset nei dati di trasporto PC1X e in sei possibili decodifiche ha prodotto soltanto una corrispondenza \`KB3\` nel flusso MIDI grezzo. Non è sufficiente per identificare una tabella Program; l'assenza degli altri nomi non dimostra che gli oggetti non ci siano.

## 4. Architettura sonora e limiti di editing documentati

**PC1X:** il Program Editor mostra i valori di cinque controller programmati per il timbro (Knob C/D, Mod Wheel, SW2, SW4); il manuale menziona filtro, risonanza e LFO come destinazioni possibili. Questo è un editor di *macro/controller* e **non descrive necessariamente tutte le strutture interne del Program**.

**PC2:** il Program Editor permette di modificare keymap, filtri ed altri parametri **per layer**, ma il manuale specifica che non si possono aggiungere layer né cambiare i blocchi DSP assegnati a un Program con l'interfaccia. Queste limitazioni del pannello PC2 non provano limitazioni del formato binario.

**Risorse disponibili:** la pagina Kurzweil PC1X dichiara PC2 Sound ROM, Orchestral ROM e slot Classic Keys. Una ricetta che punti a una waveform non presente fisicamente non diventa riproducibile soltanto perché il SysEx è valido.

## 5. Sequenza di lavoro interamente offline

1. **Decodificare il framing binario** del file PC1X, verificare checksum e gli ultimi cinque bit. Una corrispondenza statistica non basta.
2. **Localizzare la sezione Preset Objects** nell'immagine e cercare strutture con dimensioni/layer compatibili con quelle dedotte dai Program PC2; controllare alternative (compressione, archiviazione, differenze di generazione).
3. **Analizzare il SysEx PC2 Program** e ricostruire il valore del campo 10–11, framing, nomi, checksum e record da 232 byte tramite confronti fra 128 oggetti esistenti.
4. **Associare gli offset ai parametri musicali** (keymap, pitch, filter, envelope, LFO, modulation routing, velocity) soltanto quando più evidenze convergono.
5. **Disassemblare l'OS** dopo aver individuato il payload codice, entry point e mappa memoria; cercare lettura oggetti, allocazione voci e scritture verso MABEL-2/LISA.
6. **Provare la possibilità di import ordinario**, senza confondere il canale *Boot Block/FlashROM* con il canale User Program SysEx. Il secondo agente verificherà soltanto alla fine sul dispositivo reale.

## 6. Contratto per l'agente che raccoglierà dump

Il nostro agente di ricerca consegna:
- fatti misurati, con fonte e hash;
- ipotesi con confidenza e prove contrarie;
- parser **solo lettura** e validatori;
- [schema Sound Recipe](../schemas/sound-recipe-schema.json), inizialmente \`research_only\`;
- elenco esplicito dei campi non ancora decodificati.

Il secondo agente potrà usare dump PC1X originali per validare/invalidare le ipotesi, creare backup e controllare l'import. **Non deve utilizzare uno scanner di firmware flash per installare singoli Program**.

## Fonti primarie

- [Kurzweil PC1X ufficiale](https://kurzweil.com/pc1x/)
- [PC1X Musician's Guide](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf), cap. 4
- [Kurzweil PC2 Musician's Guide](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf), cap. 4
- [Kurzweil PC2, GMRAM / patch aggiuntivi](https://kurzweil.com/pc2/)
- Il pacchetto ufficiale PC1X v2.02, con README originale e dati del trasporto, analizzato localmente nel runner, non ridistribuito nel repository
