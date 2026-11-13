# Solar Lead: mappatura Ampenv e Env Control (13 novembre 2026)

**Versione atlante:** v0.4. **Provenienza:** README fornito dal progetto PC1X Next, che descrive 12 modifiche isolate in PC2 Manager 1.1 eseguito in container Wine senza rete con MIDI simulato. **Non** sono stati eseguiti test o scritture sul PC1X per i campi dell'inviluppo. I file originali `.body`, il manifest, gli screenshot e i dump PC1X **non sono presenti in questo repository**: qui registriamo il resoconto e controlliamo aritmetica/coerenza; non possiamo rifare i suoi confronti binari.

## Distinzione fondamentale: due tipi di parametri

- **`Ampenv / Attack 1` e `Release 1`:** durate di singoli segmenti, mostrate in secondi nell'editor PC2. Per intervenire direttamente sui segmenti, l'altro agente ha disattivato `Ampenv / Natural`.
- **`Env Control / Attack / Adjust` e `Release / Adjust`:** fattori di variazione della **velocità** dell'inviluppo, mostrati come moltiplicatori, non durate. I test sono stati effettuati con Natural ON.

L'esperimento non prova che l'intero inviluppo sia un semplice ADSR a quattro byte, né che i campi funzionino allo stesso modo sulla PC1X.

## Riferimenti binari e due basi differenti

| Riferimento PC2 Manager | SHA-256 del corpo di 1.096 byte | Funzione |
|---|---|---|
| `natural-on.body` | `4a72cf7805b310af8e596bc4a1d2b73eb54b0a96d83f155f39c6d17f2e701efa` | Origine dei test Adjust |
| `manual-off.body` | `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b` | Origine dei test di Attack 1 / Release 1 |

Il passaggio Natural ON → OFF cambia **un solo byte nell'estratto PC2**, offset **266: 01 → 00**. I due hash si riferiscono ai **corpi PC2 estratti**, non a SysEx PC1X.

Il resoconto dichiara un `manifest.json` con 12 varianti, SHA-256 e screenshot, verificati nel progetto locale da `tools/verify_pc2_amp_envelope.py`. Il presente repository non possiede questi file e non pretende di averne ricalcolato gli hash.

## Mappatura dei campi isolati

Gli offset sono zero-based. `+96` descrive **l'allineamento verificato soltanto per Solar Lead in questo confronto**: estratto PC2 a partire dal byte 194 e corpo PC1X OS indicato 1.01 a partire dal 290; passo layer 232. Non è una regola di conversione universale.

| Controllo editor PC2 | Offset nell'estratto PC2 | Relativo layer | Candidato PC1X layer 1 | Stato |
|---|---:|---:|---:|---|
| Ampenv Natural | 266 | 72 | **362** | EDITOR_PC2; solo confronto binario PC1X |
| Env Control / Attack Adjust | 267 | 73 | **363** | EDITOR_PC2; solo confronto binario PC1X |
| Env Control / Release Adjust | 276 | 82 | **372** | EDITOR_PC2; solo confronto binario PC1X |
| Ampenv Attack 1 | 299 | 105 | **395** | EDITOR_PC2; solo confronto binario PC1X |
| Ampenv Release 1 | 307 | 113 | **403** | EDITOR_PC2; solo confronto binario PC1X |

### Attack 1 e Release 1, con Natural OFF

| Parametro | Riferimento PC2 | Varianti controllate (byte → durata mostrata) |
|---|---|---|
| Attack 1 | `19` (25) → 0,44 s | `1A` (26) → 0,46 s; `1E` (30) → 0,54 s; `2A` (42) → 0,78 s |
| Release 1 | `20` (32) → 0,58 s | `21` (33) → 0,60 s; `25` (37) → 0,68 s; `31` (49) → 0,92 s |

Tutti gli **8 punti** (due riferimenti e sei varianti) rispettano, nel tratto testato:

`secondi = 0.02 * (valore_byte - 3)`

È una relazione **locale del display PC2**; non è dimostrata per l'intero intervallo, altri segmenti o l'effettiva durata audio PC1X. Nei confronti Attack, Release 1 rimane invariato; nei confronti Release, Attack 1 rimane invariato.

### Attack Adjust e Release Adjust, con Natural ON

| Parametro | Riferimento PC2 | Varianti controllate (byte → moltiplicatore mostrato) |
|---|---|---|
| Attack Adjust | `E6` (230) → 0,090× | `E7` (231) → 0,100×; `F1` (241) → 0,250×; `FD` (253) → 0,730× |
| Release Adjust | `0E` (14) → 3,600× | `0D` (13) → 3,300×; `08` (8) → 2,000×; `01` (1) → 1,100× |

I display dei moltiplicatori **non** sono proporzionali a un passo binario costante nei valori campionati. Non è giustificato interpolare linearmente o convertire questi byte in secondi.

Ogni singola variante modifica, secondo la verifica locale, **un solo byte dell'intero corpo estratto**, senza alterazioni agli altri parametri. Per le durate il confronto è rispetto a Natural OFF; per gli Adjust rispetto a Natural ON.

## Confronto diretto dei layer PC2 / PC1X

L'altro agente ha riferito la comparazione dei blocchi da 232 byte:
- **layer 1–3:** 232 byte confrontati ciascuno;
- **layer 4:** **206 byte** confrontati, poiché il corpo estratto PC2 termina prima;
- **layer 1:** differiscono soltanto i relativi **158–159**, candidati Keymap B;
- **restanti regioni confrontate:** coincidono.

Ciò fornisce una **forte evidenza di layout condiviso**, per le sole aree e versioni documentate. Non è una prova che ogni valore editor PC2 possa essere inviato e utilizzato dal PC1X.

### Offset candidati per ogni layer del PC1X

| Layer | Natural | Attack Adjust | Release Adjust | Attack 1 | Release 1 |
|---:|---:|---:|---:|---:|---:|
| 1 | 362 | 363 | 372 | 395 | 403 |
| 2 | 594 | 595 | 604 | 627 | 635 |
| 3 | 826 | 827 | 836 | 859 | 867 |
| 4 | 1058 | 1059 | 1068 | 1091 | 1099 |

Gli offset sono calcolati con `290 + layer_index*232 + relativo`. La corrispondenza dei contenuti è **riferita** per l'estratto 1.096/1.218 byte, non una nuova prova hardware su tutti i layer. I cinque offset del layer 4 rientrano nei 206 byte confrontati.

## Analisi statistica indipendente: 293 layer dei Program ufficiali PC2

Il nostro script [profile_pc2_amp_envelope_fields.py](../tools/profile_pc2_amp_envelope_fields.py) ha decodificato i **128 Program PC2 GM originali**, individuando **293 layer** e leggendo gli stessi **offset relativi** 72, 73, 82, 105 e 113. Questa analisi è **indipendente** dalle modifiche PC2 Manager riferite dal collaboratore e non convalida da sola il significato di un campo.

Il relativo **72** contiene soltanto `00` o `01` nel corpus: **238 layer con 00** e **55 con 01**. È coerente con il selettore Natural individuato dalle prove isolate dell'editor.

| Natural byte | Layer | Attack Adjust nonzero | Release Adjust nonzero | Attack 1 nonzero | Release 1 nonzero |
|---|---:|---:|---:|---:|---:|
| **00** | **238** | 52 | 49 | 120 | 156 |
| **01** | **55** | 8 | 31 | 5 | 16 |

I byte relativi 73, 82, 105 e 113 assumono rispettivamente **33, 32, 27 e 56** valori distinti. Quando Natural=01, ad esempio, Attack 1 è `00` in 50/55 layer. Tuttavia **anche con Natural=00** compaiono molti valori `00` nelle durate.

**Conclusione operativa:** i valori a zero o molto piccoli possono essere riservati, predefiniti o interpretati diversamente a seconda dello stato (non lo sappiamo). La formula campionata `0.02*(byte-3)` per Attack 1 / Release 1 **non può essere applicata a tutti i codici grezzi**: per `00` produrrebbe una durata negativa. Nessuna semantica di questi valori speciali viene inventata.

[GitHub Actions: test e corpus completati](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43423516962). Report JSON: `pc2-amp-envelope-field-statistics.json`.

## Classificazione e limiti

| Livello | Prova disponibile per i nuovi campi |
|---|---|
| `STAT_PC2` | Distribuzione ufficiale dei byte (indagine offline distinta) |
| `EDITOR_PC2` | **Sì:** controlli isolati con baseline corrette e valori visualizzati |
| `DEVICE_PC1X` | **No:** sola corrispondenza tra dati del Program di backup e del PC2, nessuna modifica/eco di questi cinque campi |

**OS 1.01** è la versione indicata dalla PC1X Next; **OS 2.02** è l'aggiornamento esaminato nel ramo firmware. Non è stata verificata l'equivalenza dei due parser Program, né l'esecuzione di queste variazioni sul motore PC1X.

## File del repository

- [Registro dei 12 esperimenti e dei due hash base](../evidence/pc1x-next-amp-envelope-2026-11-13.json)
- [Atlante strutturato v0.4](../schemas/pc1x-layer-field-atlas-v0.4.json)
- [Lettore offline Program](../tools/inspect_pc1x_program_layers.py)
- [Analisi statistica nel corpus PC2 GM](../tools/profile_pc2_amp_envelope_fields.py)
- [Handoff generale](handoff-device-agent.md)
