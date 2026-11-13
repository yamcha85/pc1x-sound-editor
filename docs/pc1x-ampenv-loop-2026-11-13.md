# Ampenv Loop e Loop Count: un byte condiviso (13 novembre 2026)

**Stato:** atlante v0.6, ricerca offline. **Fonte:** README di PC1X Next fornito dall'utente il 13/11/2026, con risultati da **PC2 Manager 1.1** in Wine isolato, MIDI simulato, *Solar Lead*, layer 1, Single Layer Edit, **Natural OFF**. Nessuna prova nuova sulla tastiera PC1X e nessuna modifica al firmware.

Il riferimento è un **corpo PC2 Manager estratto da 1.096 byte**, con SHA-256 `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b`, Loop **Off** e contatore **Inf**. Le modifiche ai controlli sono isolate nell'editor PC2, **non** da SysEx PC1X.

## 1. Due controlli nello stesso byte

Il selettore Loop e il contatore **modificano entrambi il medesimo byte**, offset estratto PC2 **297**, relativo al layer **103**. Nell'allineamento *Solar Lead* riferito (base estratto PC2 **194**, base dump PC1X OS 1.01 **290**, passo layer **232**) corrisponde all'offset PC1X candidato **393**.

### Loop, contatore fissato su Inf

| Controllo editor | Byte esadecimale | Numerico | Parte del byte |
|---|---|---:|---|
| Off | `00` | 0 | codifica selettore 0 |
| Seg1F | `01` | 1 | selettore 1 |
| Seg2F | `02` | 2 | selettore 2 |
| Seg3F | `03` | 3 | selettore 3 |
| Seg1B | `05` | 5 | selettore 5 |
| Seg2B | `06` | 6 | selettore 6 |
| Seg3B | `07` | 7 | selettore 7 |

L'ipotesi compatibile con i test è **`loop = raw & 0x07`**: campo di tre bit inferiori. Il codice **`04` non è stato osservato nell'editor** e il suo significato resta ignoto. Le lettere F/B sono riportate esattamente come in PC2 Manager: nessuna direzione audio è stata misurata sulla PC1X.

### Contatore, selettore fissato su Off

| Contatore editor | Byte esadecimale | Numerico | Contributo osservato |
|---|---|---:|---:|
| Inf | `00` | 0 | 0 |
| 1x | `08` | 8 | 1 × 8 |
| 2x | `10` | 16 | 2 × 8 |
| 3x | `18` | 24 | 3 × 8 |

Nei campioni osservati **`count_code = raw >> 3`** e **`raw = selector | (count_code << 3)`**. **Non conosciamo la larghezza effettiva e il massimo del contatore**, né l'effetto sonoro del parametro quando Loop è Off.

### Conferma combinata

Il test con **Seg3F + 2x** produce **`13`**, coerente con **`03 | 10 = 13`** in esadecimale. Cambia un solo byte nell'intero corpo estratto, anche se sono stati modificati due controlli dell'editor. È una prova di separazione dei campi sul campione verificato, **non** una validazione di ogni combinazione o di ogni codice.

## 2. Riproducibilità e provenienza

PC1X Next riferisce **13 campioni validati localmente**, compresi:
- 6 cambi di selettore da Off (contatore Inf);
- 3 cambi del contatore da Inf (selettore Off);
- 1 modifica combinata Seg3F/2x;
- 3 ripristini esatti a Off/Inf, identici a tutti i **1.096 byte** del riferimento.

Manifest locale `manifest.json`, SHA-256 dichiarato **`dab61e5326b5a819672614ff3518fb53961222fdfe24d1399f3255a778545bb2`**. Il progetto PC1X Next dichiara validazione tramite `tools/verify_pc2_ampenv_loop.py` su manifest, riferimento, 13 corpi e screenshot, più confronto layer **232/232/232/206 byte** con Solar Lead PC1X OS 1.01. **Questo repository non possiede i file .body, il manifest né le immagini e non dichiara una verifica indipendente di tali SHA-256**. I test qui eseguiti verificano la coerenza dei metadati e dei valori.

## 3. Mappa candidata per i quattro layer PC1X

| Layer | Byte Loop+Count (stesso byte) | Base + relativo |
|---:|---:|---|
| 1 | **393** | 290 + 103 |
| 2 | **625** | 522 + 103 |
| 3 | **857** | 754 + 103 |
| 4 | **1089** | 986 + 103 |

Non è stato eseguito un test di **scrittura, readback o variazione audio PC1X** sul byte 393 o sugli altri tre. L'allineamento è limitato al backup *Solar Lead* su PC1X con OS indicato **1.01**; non implica compatibilità con il pacchetto firmware OS **2.02**.

## 4. Il byte relativo 116 rimane sconosciuto

Il byte PC2 Manager estratto **310**, relativo **116**, candidato PC1X **406**, era `00` e **non è cambiato** in nessuno dei 13 nuovi campioni. Era rimasto invariato anche nelle precedenti 39 modifiche isolate dei segmenti Ampenv.

L'editor non mostra un controllo separato chiamato *Release 3 level*. Non sappiamo se il byte sia riservato, un parametro non esposto o parte di un'altra struttura. In precedenza abbiamo constatato che nel banco ufficiale GM PC2 questo byte è **`00` in 293/293 layer**: anche ciò **non dimostra che sia inutilizzato**.

## Verifica indipendente completata: tutti i Loop GM sono Off / Inf

La scansione indipendente del corpus ufficiale Kurzweil **GMRAM (128 Program, 293 layer)** ha trovato una distribuzione **costante**: il byte relativo **103** vale `00` in **293 layer su 293**, indipendentemente dal selettore Natural.

| Condizione nel corpus PC2 GM | Numero di layer | Byte Loop/Count |
|---|---:|---|
| Natural OFF (`00`) | 238 | `00` in tutti |
| Natural ON (`01`) | 55 | `00` in tutti |
| **Totale** | **293** | **`00` in tutti** |

La posizione relativa **116** è anch'essa `00` in tutti i 293 layer. Nei Program GM non compare quindi neppure il codice Loop `04` né un contatore superiore a 3, ma questo **non prova che siano codici invalidi**.

**Conclusione metodologica:** il banco PC2 GM fornisce soltanto un baseline uniforme **Off/Inf** e non verifica autonomamente la semantica dei codici Loop non nulli. Per la relazione `0x07` / `8*n` e il caso combinato `13` la fonte resta esclusivamente l'esperimento controllato dell'**editor PC2 Manager**. Anche un possibile loop interno dei campioni/keymap è distinto dal controllo *Ampenv Loop* e non può essere escluso dai risultati.

[GitHub Actions: scansione riuscita](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43438327455). Il report `pc2-ampenv-loop-bitfield-stats.json` è nell'artefatto `pc1x-firmware-analysis`.

## 5. Analisi indipendente e livello di evidenza

- **EDITOR_PC2:** confermata secondo il collaboratore la corrispondenza Loop+Count al byte relativo 103, maschera bassa `07`, contatore osservato con contributi multipli di otto e somma OR combinata.
- **STAT_PC2:** lo script [profile_pc2_ampenv_loop.py](../tools/profile_pc2_ampenv_loop.py) analizza la distribuzione del byte relativo 103 nei **293 layer** PC2 GM ufficiali, controllando anche il codice sconosciuto `04`.
- **DEVICE_PC1X:** **non eseguito** per il controllo Loop/Count; esistono solo il precedente confronto di baseline e le prove separate dei byte 453 e 474.

Lo [strumento offline inspect_ampenv_loop.py](../tools/inspect_ampenv_loop.py) restituisce nomi di controlli soltanto per i codici elementari già osservati. Distingue i byte completi verificati dall'editor dalle **combinazioni ipotetiche** e non interpreta il codice `04` o contatori superiori a 3x. È integrato nel [lettore Program](../tools/inspect_pc1x_program_layers.py).

[Registro dati del nuovo handoff](../evidence/pc1x-next-ampenv-loop-2026-11-13.json) · [Atlante strutturato v0.6](../schemas/pc1x-layer-field-atlas-v0.6.json) · [Roadmap](roadmap.md).
