# PC2 Solar Lead — LFO 1 e LFO 2: 10 controlli isolati (13 novembre 2026)

**Atlas:** v0.7 · **Provenienza:** `README (3).md` fornito dall'utente, con rapporto del collaboratore PC1X Next. **Ambiente:** PC2 Manager 1.1 in Wine isolato, MIDI simulato; Solar Lead, layer 1, Single Layer Edit, **Natural OFF**. Nessuna connessione alla PC1X e nessuna modifica al firmware.

## Risultato operativo

L'interfaccia PC2 Manager espone in **entrambi gli LFO** cinque controlli: `Rate Control`, `Min Rate`, `Max Rate`, `Phase`, `Shape`. Ogni controllo è stato variato **tre volte**, partendo dal riferimento comune `manual-off.body` da **1.096 byte**, SHA-256 `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b`.

L'altro agente riferisce che **30 varianti isolate** differiscono in un **solo byte** nell'intero corpo, e **10 ripristini accettati** sono byte-identici al riferimento. Il manifest locale ha SHA-256 `ef20a98e987ee2448fefbb98158ab9a22f4807df8fb253007910614aff647198`.

**Eccezione documentata correttamente:** il primo salvataggio etichettato come ritorno di `LFO 2 Phase` risultò ancora `03` anziché `00` al byte PC2 estratto **253**. **È stato escluso** dai file accettati; una successiva prova isolata a 180° e il relativo ripristino risultarono corretti. Non attribuiamo una causa all'anomalia. I file `.body`, il manifest e gli screenshot **non sono disponibili in questo repository**: verifichiamo i metadati, non gli hash dei file sorgenti.

## I dieci campi (tutti gli offset sono zero-based)

Il corpo PC2 Manager parte dal layer a **194**, il candidato nel Program PC1X OS 1.01 a **290**, con stride **232**. Lo spostamento `+96` è valido solo per il confronto *Solar Lead* riferito; **non è una regola universale**.

| Parametro PC2 | Offset estratto PC2 | Relativo layer | PC1X primo layer candidato | Originale → tre varianti, valori hex |
|---|---:|---:|---:|---|
| LFO 1 Rate Control | 242 | **48** | **338** | FUN1 `70` → FUN2 `71`, LFO1 `72`, LFO1ph `73` |
| LFO 1 Min Rate | 243 | **49** | **339** | 4,70 Hz `49` → 4,80 `4A`, 5,10 `4D`, 5,80 `54` |
| LFO 1 Max Rate | 244 | **50** | **340** | 5,80 Hz `54` → 5,90 `55`, 6,20 `58`, 6,90 `5F` |
| LFO 1 Phase | 245 | **51** | **341** | 0° `00` → 90° `01`, 180° `02`, 270° `03` |
| LFO 1 Shape | 246 | **52** | **342** | Triangle `14` → 1/4 +Tri `15`, 1/2 +Tri `16`, 3/4 +Tri `17` |
| LFO 2 Rate Control | 250 | **56** | **346** | OFF `00` → MWheel `01`, Breath `02`, MIDI03 `03` |
| LFO 2 Min Rate | 251 | **57** | **347** | 2,00 Hz `2E` → 2,10 `2F`, 2,40 `32`, 3,10 `39` |
| LFO 2 Max Rate | 252 | **58** | **348** | 0,00 Hz `00` → 0,01 `01`, 0,04 `04`, 0,11 `0B` |
| LFO 2 Phase | 253 | **59** | **349** | 0° `00` → 90° `01`, 180° `02`, 270° `03` |
| LFO 2 Shape | 254 | **60** | **350** | Sine `04` → 1/4 +Sine `05`, 1/2 +Sine `06`, 3/4 +Sine `07` |

I due blocchi omologhi sono separati da **8 byte**. I tre byte fra i blocchi e gli altri offset del layer non sono stati attribuiti a parametri LFO in questa ricerca.

## Codifiche osservate e limiti

- **Phase:** per i quattro campioni di entrambi gli LFO, `gradi = raw × 90` con raw `00..03`. L'editor non è stato usato per decodificare valori binari superiori.
- **Rate (frequenze intermedie):** nei punti 2,00–6,90 Hz, `Hz = (raw - 26) / 10`.
- **Rate (frequenze basse):** nei quattro punti 0,00/0,01/0,04/0,11 Hz, `Hz = raw / 100`.
- **Attenzione:** la soglia fra i due segmenti e l'eventuale tabella completa non sono state misurate. Le due formule **non costituiscono un decoder generale**.
- **Rate Control** e **Shape** sono identificativi/nomi visualizzati, non una dimostrazione di tutti gli enumerativi esistenti. `Rate Control` descrive una sorgente di controllo, non una prova di Sync.
- **Dipendenze:** LFO2 nel riferimento mostra Min 2,00 Hz, Max 0,00 Hz e Rate Control OFF; l'editor conserva tali valori senza modificare altri byte. Non possiamo dedurre il comportamento del motore quando Max è inferiore a Min o il controller è OFF.
- **Depth e Sync:** non compaiono come controlli dedicati nel riquadro LFO del test. **Non è provato** che non esistano altrove, né sono state cercate le destinazioni di modulazione.

## Mappa per quattro layer PC1X (candidata)

| Layer | LFO 1 (RateCtrl, Min, Max, Phase, Shape) | LFO 2 (RateCtrl, Min, Max, Phase, Shape) |
|---:|---|---|
| 1 | **338–342** | **346–350** |
| 2 | **570–574** | **578–582** |
| 3 | **802–806** | **810–814** |
| 4 | **1034–1038** | **1042–1046** |

Le coppie derivano dalla formula `290+layer_index*232+relative_offset`, applicata al Program Solar Lead decodificato. L'altro agente ha riferito un precedente confronto del baseline su **232/232/232/206 byte** del layout PC2/PC1X. **Non ha effettuato modifiche né eco sulla PC1X** per i campi LFO. La tastiera con OS indicato **1.01** e il firmware **2.02** studiato separatamente non devono essere equiparati.

## Risultato indipendente sui Program PC2 GM ufficiali

La pipeline [GitHub Actions riuscita](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43442368256) ha verificato il formato e analizzato **128 Program GM ufficiali, 293 layer**. Per ciascuno dei dieci offset il corpus mostra queste distribuzioni, separate dalle modifiche isolate di PC2 Manager:

| Campo | Valori raw distinti | Numero di `00` su 293 |
|---|---:|---:|
| LFO 1 Rate Control | 8 | 63 |
| LFO 1 Min Rate | 34 | 13 |
| LFO 1 Max Rate | 23 | 62 |
| LFO 1 Phase | 3 | 279 |
| LFO 1 Shape | 13 | 29 |
| LFO 2 Rate Control | 5 | 247 |
| LFO 2 Min Rate | 28 | 99 |
| LFO 2 Max Rate | 9 | 245 |
| LFO 2 Phase | 4 | 288 |
| LFO 2 Shape | 11 | 102 |

**Co-occorrenza:** LFO 2 Rate Control `00` e Max Rate `00` compaiono insieme in **245 layer**; altri **2 layer** hanno Rate Control `00` ma Max Rate non nullo. Non emerge nessun layer con Rate Control diverso da `00` e Max Rate `00`. Questi sono **pattern di valori conservati**, non misure del funzionamento del motore sonoro.

Le frequenze `Min Rate` e `Max Rate` contengono numerosi codici raw non compresi nei punti osservati nell'editor, dunque non esiste ancora un decoder Hz generale. LFO1 Phase contiene 3 codici distinti nel GM, LFO2 Phase ne contiene 4; anche ciò **non** convalida la semantica dei codici non esplorati nell'editor.

**Provenienza:** le etichette Rate Control/Min/Max/Shape/Phase provengono dai test EDITOR_PC2 del collaboratore; il numero di occorrenze è un risultato STAT_PC2 indipendente. Il report JSON `pc2-lfo-ten-fields.json` è contenuto nell'artefatto del workflow.

## Prossime attività di ricerca

Lo script [inspect_lfo_fields.py](../tools/inspect_lfo_fields.py) è **solo lettura** e riconosce etichette unicamente per i valori esatti campionati; non genera SysEx e non interpola rate/forme sconosciute. Lo script [profile_pc2_lfo_fields.py](../tools/profile_pc2_lfo_fields.py) misura **separatamente** la variabilità di questi offset nei 293 layer dei 128 Program GM PC2 ufficiali; un dato statistico non assegna automaticamente significati musicali.

Per arrivare a modificare profondamente i suoni servirà individuare **sorgenti e destinazioni di modulazione**, verificare le curve complete dei Rate e, soltanto quando utile, controllare sulla PC1X reale il significato DSP. Non è necessario ripetere le 30 prove già concluse.

**Tre livelli di evidenza:** `STAT_PC2` (statistica corpus), `EDITOR_PC2` (variante controllata PC2 Manager), `DEVICE_PC1X` (attualmente **assente** per i 10 campi LFO).

[Metadati esperimento](../evidence/pc1x-next-lfo1-lfo2-2026-11-13.json) · [Atlante v0.7](../schemas/pc1x-layer-field-atlas-v0.7.json) · [Roadmap](roadmap.md).
