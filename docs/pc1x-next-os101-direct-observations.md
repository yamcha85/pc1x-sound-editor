# PC1X Next → PC1X Research: evidenze dirette OS 1.01

**Ricevuto il 13 novembre 2026. Provenienza:** resoconto del progetto PC1X Next, trasmesso dall'utente. **Verifica indipendente dei file:** non ancora effettuata, perché i dump .syx originali sono locali e non sono stati pubblicati.

Questa documentazione non sostiene che abbiamo esaminato personalmente i tre dump. Le osservazioni si riferiscono a un PC1X con **OS indicato come 1.01** e non provano il comportamento dell'aggiornamento **2.02** studiato nel nostro repository.

## Ambiente delle prove

Kurzweil PC1X, Device ID 0. Tablet Android collegato direttamente tramite CME C2MIDI Pro. Program di prova: copia di Solar Lead nello slot Bank 1 User 001. Dump e prova di rollback eseguiti nel progetto PC1X Next.

## Backup

| Campo | Valore riferito |
|---|---|
| SysEx Program | **1.419 byte** |
| SHA-256 | 44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893 |
| Corpo decodificato | **1.218 byte** |
| Struttura compatibile | **290 + 4 × 232** |
| Trasporto su corpus provato | MSB-first 7-bit e somma dei byte dati MIDI codificati modulo 128 |
| Dump di ritorno | Identico al frame originale, secondo il resoconto |

**Conseguenza aritmetica:** 1.218 byte decodificati diventano esattamente 1.392 byte MIDI con codifica MSB 7-bit. Se il messaggio contiene un solo checksum prima di F7, i 1.419 byte totali lasciano **25 byte iniziali** per l'intestazione. Questa deduzione può essere controllata offline senza conoscere ancora tutti i campi dell'header PC1X.

## Modifica isolata candidata keymap: offset decodificato 453

- Prima **174**, dopo **177** (offset zero-based del corpo, non del SysEx grezzo).
- Sequenza dei quattro campi omologhi, ipotizzando layer a passo 232: **174 / 174 / 177 / 177 → 177 / 174 / 177 / 177**.
- SHA-256 del messaggio di ritorno modificato: **e0e5e021e428c035a88b80452d1b9d3b2172923d89e2c85a313db030800c1626**.
- Il PC1X ha restituito il frame modificato identico; dopo il rollback, il backup originale identico.
- **Interpretazione semantica:** possibile ID di keymap, sulla base dei confronti PC2; effetto sonoro della prova giudicato poco chiaro. Non è dimostrato che il motore abbia utilizzato la nuova keymap.

## Modifica isolata candidata filtro: offset decodificato 474

- Prima **F4 (244)**, dopo **00 (0)**.
- SHA-256 del messaggio di ritorno: **ee43422a839917bbbc5a23136abfb0901e26998fb19ab54f7097e66ad8ec6566**.
- Anche qui, frame restituito identico e backup recuperato integralmente dopo rollback.
- Differenza uditiva inizialmente poco chiara; riferita come avvertibile tornando al suono originale, ma **nessuna registrazione o misurazione**.
- **Interpretazione semantica:** possibile Filter Coarse dal confronto PC2. La relazione con Hz e range effettivi è sconosciuta.

## Modifiche multiple

Varianti con **3** e **8** byte modificati congiuntamente sono state restituite identiche e ripristinate. L'inventario locale del 12 novembre riporta **11 offset distinti e 13 coppie offset/valore**, ma non è stato condiviso l'elenco completo: non viene inventato in questo progetto.

## Convergenza con i Program PC2

I Program GM PC2 studiati prima rispettano la formula dimensionale **290 + N×232**. I due byte modificati sul PC1X coincidono con posizioni relative precedentemente riscontrate molto variabili nel corpus PC2:

| Posizione | Calcolo | Ipotesi di disposizione |
|---:|---|---|
| 453 | 290 + 163 | Layer 1, campo relativo 163 |
| 474 | 290 + 184 | Layer 1, campo relativo 184 |
| 685 | 290 + 232 + 163 | Layer 2, possibile campo omologo |
| 917 | 290 + 2×232 + 163 | Layer 3, possibile campo omologo |
| 1149 | 290 + 3×232 + 163 | Layer 4, possibile campo omologo |

Questa è una **correlazione strutturale forte**. Non conferma che tali byte siano keymap o filtro né che il PC1X accetti qualunque altro campo Program PC2.

## Correlazione indipendente nel corpus PC2

Una nuova analisi offline dei **293 layer candidati** dei 128 Program GM PC2 ha confrontato i valori riferiti da PC1X Next con le **stesse posizioni relative (163 e 184)**.

| Campo relativo nel layer | Valore sperimentato PC1X | Ricorrenze PC2 |
|---:|---:|---:|
| 163 (offset assoluto primo layer 453) | 174 (AE) | 18 su 293 |
| 163 | 177 (B1) | 5 su 293 |
| 184 (offset assoluto primo layer 474) | 244 (F4) | 3 su 293 |
| 184 | 0 (00) | 23 su 293 |

Il primo campo presenta **103 valori distinti** nel corpus PC2, il secondo **88**. Sono entrambe posizioni ad alta variabilità.

**Coincidenza particolarmente interessante:** la coppia **(174, F4)** compare in un solo layer PC2, **5th Saw Wave — layer 1**. La coppia **(177, 00)** compare una volta, in **Helicopter — layer 2**. Le altre combinazioni incrociate fra i quattro valori non compaiono nel corpus.

L'analisi non stabilisce che il primo byte sia davvero un ID keymap, il secondo un filtro, o che Solar Lead e 5th Saw Wave abbiano gli stessi campioni. È una correlazione indipendente quantitativa da approfondire con i dati, non una prova di DSP o compatibilità completa.

[Script di correlazione](../tools/correlate_pc1x_next_pc2_fields.py) · [Workflow GitHub Actions completato](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43408165397) · artefatto JSON pc1x-next-pc2-field-correlation.json.

## Identificazione della keymap a due byte — nuova evidenza PC2

Il corpus GM PC2 contiene un campo nei byte relativi **162–163**, che interpretato come intero big-endian a 16 bit riproduce ID ufficiali: **174 Sawtooth Wave**, **177 Saw Wave Dullest**, **274 Marimba**, **280 Layer Vibes**, **999 Silence** (nel Program *Seashore*). Il byte alto vale 0 in 186 layer, 1 in 106 e 3 in uno. Il byte relativo 164 è 0 in tutti i 293 layer.

Quindi, nel layout candidato PC1X Next, l'ID keymap sarebbe in **452–453**, non solo in 453. La prova OS 1.01 ha cambiato il byte basso 453; non abbiamo verificato indipendentemente il byte alto del dump reale.

[Analisi dettagliata, cautela sui limiti](pc1x-layer-field-atlas.md).

## Validatore confermato dal collaboratore e prove PC2 controllate

Il progetto **PC1X Next ha eseguito con esito positivo** il validatore del repository sui **tre dump reali locali**, verificando checksum candidato, hash e singole differenze **453** e **474**. Quindi non sono più semplici hash non controllati nel progetto hardware; rimangono **non indipendentemente verificati in questo repository**, che non contiene i file raw.

L'editor PC2 isolato ha prodotto inoltre due **modifiche controllate con un solo parametro alla volta**:
- modificando **Filter Coarse da C3 a C4** sul Solar Lead cambia **solo il byte corrispondente a 474**; il **descrittore originale di 16 byte** è stato riferito identico a quello del dump PC1X, senza condividerne i byte;
- i **due selettori keymap** cambiano campi distinti: **448–449** e **452–453** nel primo layer. Il PC1X Next ha testato **453**, non **448–449**. L'assegnazione Left/Right e il controllo di attivazione stereo **non sono noti**.

Questi dati alzano la confidenza nella funzione **Filter Coarse dell'editor PC2** e nell'esistenza di **due selettori keymap PC2**, ma non dimostrano la conversione in Hz/semitoni, l'esecuzione del DSP PC1X o l'equivalenza con OS 2.02.

[Atlante a tre livelli](pc1x-layer-field-atlas.md) · [Evidenze strutturate](../evidence/pc1x-next-cross-editor-2026-11-13.json).

## Secondo handoff PC1X Next: stato delle prove sullo stereo

Il collaboratore ha letto offline il backup PC1X OS 1.01, ottenendo **448–449 = 00 00** (Keymap B candidata ID 0 nel primo layer). Nessuna nuova scrittura MIDI è stata effettuata: il tablet non risultava elencato da ADB.

Le prove successive sono **solo nell'editor PC2**: Filter Coarse C2/C3/C4/C5 si associa a E8/F4/00/0C; Stereo OFF→ON cambia il bit 0x20 ai byte corrispondenti ai candidati PC1X 297 e 761. Due selettori keymap in *Stereo Grand* isolano i campi 448–449 e 452–453. Vedi [handoff completo](pc1x-filter-stereo-handoff-2026-11-13.md).

Questo aggiornamento **non** aggiunge una prova reale di Stereo ON/Keymap B sulla PC1X, né conferma il comportamento OS 2.02.

## Verifica locale senza accesso alla tastiera

Usare lo strumento [validate_pc1x_next_os101.py](../tools/validate_pc1x_next_os101.py) sulle copie dei tre dump quando saranno disponibili nello stesso ambiente del repository. Il validatore misura SHA-256, checksum, dimensioni, variazioni puntuali e possibili valori omologhi per quattro layer. Non trasmette MIDI, non emette dati di Program e non aggiorna il firmware.

Esempio di comando da eseguire **solo sul computer contenente i file locali**:

    python tools/validate_pc1x_next_os101.py --baseline backup.syx --keymap keymap-returned.syx --filter filter-returned.syx --output reports/pc1x-next-os101-validation.json

I test CI del validatore utilizzano **soltanto file SysEx sintetici**; il CI non può certificare gli hash reali finché i file non vengono forniti.

## Quattro livelli di prova distinti

1. **Packing + checksum:** confermati nel corpus di test secondo l'agente hardware; indipendentemente verificabili solo con i file.
2. **Conservazione e rilettura dal dispositivo:** confermata per le varianti riferite.
3. **Effetto sul segnale audio:** non dimostrato per la keymap, qualitativo ma non misurato per il filtro.
4. **Semantica musicale e compatibilità generale:** ancora aperte, inclusi gli altri campi, valori arbitrari, Program di altri modelli e OS 2.02.

**Consegna all'altro agente:** nessuna generalizzazione automatica; ogni futura ricetta deve riportare versione OS, dump di origine, offset, valore, checksum, evidenza di import/rollback, eventuale risultato audio e grado di fiducia.

Registro strutturato: [evidence/pc1x-next-os101-solar-lead.json](../evidence/pc1x-next-os101-solar-lead.json).
