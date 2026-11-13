# PC2 Solar Lead — Source 2, Depth selector, Min Depth e Max Depth

**Data:** 13 novembre 2026 · **Atlante:** v0.9 · **Provenienza:** resoconto PC1X Next `README (5).md` caricato dall'utente. PC2 Manager 1.1 in Wine isolato e MIDI simulato, *Solar Lead*, layer 1, Single Layer Edit, **Natural OFF**. Nessuna connessione alla PC1X, nessun test audio e nessuna modifica firmware.

## Risultato: 12 campi isolati, 3 quartetti strutturali

Su ciascuna delle pagine **Pitch**, **Frequency (2POLE LOWPASS) DSP1**, e **Amplification (FINAL AMP)**, l'altro agente ha studiato quattro controlli con **3 varianti isolate ciascuno** (36 varianti complessive), **12 ritorni esatti** al riferimento e **48 screenshot** validati secondo il verificatore locale `tools/verify_pc2_source2.py`.

Il byte chiamato **Depth** nella riga Source 2 seleziona una **sorgente di modulazione**, non è lo stesso controllo di **profondità numerica Source 1** già mappato in v0.8.

L'ordine dei quattro byte in ogni gruppo è **Depth (selettore) → Min Depth → Max Depth → Source 2**.

| Campo | Offset PC2 estratto, layer 1 | Relativo al layer | Candidato PC1X OS 1.01, layer 1 |
|---|---:|---:|---:|
| Pitch Depth selector | 368 | 174 | **464** |
| Pitch Min Depth | 369 | 175 | **465** |
| Pitch Max Depth | 370 | 176 | **466** |
| Pitch Source 2 | 371 | 177 | **467** |
| Filter Depth selector | 384 | 190 | **480** |
| Filter Min Depth | 385 | 191 | **481** |
| Filter Max Depth | 386 | 192 | **482** |
| Filter Source 2 | 387 | 193 | **483** |
| Amp Depth selector | 416 | 222 | **512** |
| Amp Min Depth | 417 | 223 | **513** |
| Amp Max Depth | 418 | 224 | **514** |
| Amp Source 2 | 419 | 225 | **515** |

**Offset zero-based**: l'estratto PC2 Manager confrontato parte dal layer a byte **194** e il Program PC1X OS indicato 1.01 parte da **290**, stride **232**. Questo allineamento **+96 è riferito soltanto al Solar Lead confrontato**, non al formato di ogni altro Program.

## 1. Selettori Source 2 e Depth (sono due controlli distinti)

| Pagina / controllo | Riferimento editor = byte | Tre varianti editor = byte |
|---|---|---|
| Pitch Source 2 | LFO1 = `72` | FUN1=`70`; LFO1ph=`73`; MWheel=`01` |
| Pitch Depth selector | FUN1 = `70` | LFO1=`72`; LFO1ph=`73`; MWheel=`01` |
| Filter Source 2 | ON = `7F` | FUN1=`70`; LFO1=`72`; MWheel=`01` |
| Filter Depth selector | Data = `06` | FUN1=`70`; LFO1=`72`; MWheel=`01` |
| Amp Source 2 | OFF = `00` | FUN1=`70`; LFO1=`72`; MWheel=`01` |
| Amp Depth selector | OFF = `00` | FUN1=`70`; LFO1=`72`; MWheel=`01` |

I campioni riportano una tabella **parziale** di codici condivisi: FUN1=`70`, LFO1=`72`, MWheel=`01`, e LFO1ph=`73` dove campionato. Non si assume che tutti i possibili codici siano validi su ogni pagina.

Ogni modifica Source 2 **ha lasciato invariati** Depth selector, Min, Max e il resto del corpo estratto PC2 da 1.096 byte. Tutti i campi erano modificabili anche quando **Amp Source 2 = OFF**; **non** si deduce da ciò che il motore produca un effetto sonoro mentre Source 2 è disabilitato.

## 2. Limiti numerici, scale diverse per pagina

| Controllo | Riferimento display / hex | Varianti isolate display / hex |
|---|---|---|
| Pitch Min Depth | 0 ct / `00` | 1 ct/`01`, 4 ct/`04`, 11 ct/`0B` |
| Pitch Max Depth | 50 ct / `23` | 55 ct/`24`, 70 ct/`27`, **110 ct/`2E`** |
| Filter Min Depth | 0 ct / `00` | 2 ct/`01`, 8 ct/`04`, 22 ct/`0B` |
| Filter Max Depth | 7200 ct / `64` | 7100 ct/`63`, 6800 ct/`60`, 6100 ct/`59` |
| Amp Min Depth | 0 dB / `00` | 1 dB/`01`, 4 dB/`04`, 11 dB/`0B` |
| Amp Max Depth | 0 dB / `00` | 1 dB/`01`, 4 dB/`04`, 11 dB/`0B` |

**Non è provata una conversione unica byte→unità.** Il medesimo codice `01` è 1 ct per Pitch Min, 2 ct per Filter Min e 1 dB per Amp Min. Anche due limiti della stessa pagina possono usare scale diverse.

**Caso Pitch Max da preservare integralmente:** il resoconto fornisce `23` (decimale 35) → 50 ct, `24` (36) → 55 ct, `27` (39) → 70 ct, `2E` (46) → 110 ct. I primi tre campioni sono coerenti con **+5 ct per byte**, ma l'estrapolazione per il quarto produrrebbe **105 ct, non 110 ct**. Possibili step/quantizzazioni diverse non sono stati studiati. Riportiamo il campione originale senza inventare correzioni o formule generali.

Filter Min `0/1/4/11→0/2/8/22 ct` e Filter Max `100/99/96/89→7200/7100/6800/6100 ct` presentano andamenti regolari nei soli punti testati. Intervalli completi, valori negativi, arrotondamenti, Min superiore a Max e relativo effetto DSP sono **sconosciuti**.

## 3. Integrità, baselines e limiti

**Un solo riferimento:** `manual-off.body`, corpo PC2 Manager estratto da **1.096 byte**, SHA-256 `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b`, Natural OFF. **Non è stato necessario un riferimento intermedio**, contrariamente ai precedenti test Source 1 Filter Depth in v0.8. Ciascuna delle **36 varianti** cambia esattamente un byte rispetto al riferimento originale; ciascuno dei **12 ripristini** è byte-identico al riferimento.

Manifest locale `manifest.json`, SHA-256 **`76ee3a64d702f44722f322f1ba61ebb9d8f9e89502649de509e3f55e1c9bd43f`**. PC1X Next riferisce validazione dei **48 corpi/screenshot**, differenze complete e hash tramite `tools/verify_pc2_source2.py`. **Il nostro repository non possiede i raw `.body`, il manifest o gli screenshot**, dunque può verificare coerenza dei valori/offset, non rifare i digest SHA-256 originali.

**Confronto cross-device:** il precedente confronto del backup Solar Lead PC1X con corpo PC2 Manager ha coperto **232/232/232/206 byte** dei quattro layer. Nel **layer 4** il quartetto Amp è a offset relativi **222–225**, quindi **fuori dai 206 byte confrontati**: gli offset assoluti PC1X del quarto layer sono una **proiezione dello stride**, non una corrispondenza diretta byte-a-byte.

| Layer PC1X candidato | Pitch quartetto | Filter quartetto | Amp quartetto |
|---:|---:|---:|---:|
| 1 | **464–467** | **480–483** | **512–515** |
| 2 | **696–699** | **712–715** | **744–747** |
| 3 | **928–931** | **944–947** | **976–979** |
| 4 | **1160–1163** | **1176–1179** | **1208–1211** |

**DEVICE_PC1X:** nessuno dei dodici campi è stato variato, restituito o misurato sul PC1X. **OS 2.02** resta non verificato compatibile nel layout dei User Program. Le etichette dell'editor PC2 sono evidenza `EDITOR_PC2`, non prova del motore sonoro PC1X.

## 4. Risultati della verifica statistica indipendente PC2 GM

La pipeline [GitHub Actions riuscita](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43486082018) ha eseguito i nuovi test e la scansione dei **128 Program GM ufficiali PC2** ricavando **293 layer**. I valori qui sono **STAT_PC2**, distinti dal significato dei campi documentato sperimentalmente nell'editor PC2 Manager.

| Campo | Valori raw distinti | Byte `00` (su 293) |
|---|---:|---:|
| Pitch Source 2 | 9 | 19 |
| Pitch Depth selector | 13 | 19 |
| Pitch Min Depth | 16 | 248 |
| Pitch Max Depth | 35 | 22 |
| Filter Source 2 | 13 | 221 |
| Filter Depth selector | 14 | 230 |
| Filter Min Depth | 20 | 263 |
| Filter Max Depth | 38 | 231 |
| Amp Source 2 | 13 | 142 |
| Amp Depth selector | 15 | 188 |
| Amp Min Depth | 8 | 273 |
| Amp Max Depth | 22 | 196 |

**Dettagli rilevanti:**
- Il valore **Pitch Source 2 = `72`** (etichetta LFO1 nei campioni PC2 Manager) compare in **171/293** layer. Sono **6** i layer con FUN1 `70` nello stesso campo.
- **Filter Source 2 = `00`** è presente in **221/293** layer, e il codice LFO1 `72` in **5**.
- **Amp Source 2 = `00`** è presente in **142/293** layer, e il codice LFO1 `72` in **37**.
- Quando Source 2 è `00`, almeno un altro byte del suo quartetto è non nullo in **1 layer Filter** e **3 layer Amp**. Questa co-occorrenza conferma la possibilità di conservare valori associati indipendentemente dall'impostazione Source 2; **non** dimostra effetto audio.
- I tanti valori distinti di Pitch Max (35), Filter Max (38) e Amp Max (22) richiedono maggiore campionamento editor per costruire la **conversione completa**, senza generalizzare la scala di quattro punti.

Report verificabile nell'artefatto della pipeline: `pc2-source2-quartet-stats.json`. Non include dump proprietari o Program completi.

## 5. Strumenti e prossima fase

- [Metadati delle 36 varianti e dei riferimenti](../evidence/pc1x-next-source2-pitch-filter-amp-2026-11-13.json)
- [Atlante v0.9, con evidenze separate](../schemas/pc1x-layer-field-atlas-v0.9.json)
- [Inspector offline read-only per quartetti Source 2](../tools/inspect_source2_fields.py)
- [Profilazione indipendente dei 293 layer PC2 GM](../tools/profile_pc2_source2_fields.py)

**Prossimo obiettivo ragionevole:** indagare i selettori **algoritmo DSP** e gli altri blocchi, oppure completare FUN2/FUN3 e Env Control Source/Depth. Per l'obiettivo di creare nuovi suoni, la priorità scientifica rimane capire la semantica delle destinazioni DSP e verificare, quando disponibile, la modificabilità reale dei parametri nel PC1X.
