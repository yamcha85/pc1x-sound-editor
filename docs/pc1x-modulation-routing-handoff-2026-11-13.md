# Solar Lead: sorgenti e profondità di modulazione, Pitch / Filter / Amp / FUN1

**Data:** 13 novembre 2026 · **Atlante:** v0.8 · **Evidenza:** `EDITOR_PC2` + allineamento `PC1X OS 1.01` di baseline; nessuna nuova verifica `DEVICE_PC1X`.

Fonte: README del collaboratore **PC1X Next**, caricato dall'utente. L'altro agente ha usato **PC2 Manager 1.1**, *Solar Lead*, layer 1, Single Layer Edit, Natural OFF, Wine isolato e MIDI simulato. Non ha collegato la PC1X né modificato il firmware; le etichette del PC2 Manager **non costituiscono misure audio**.

## Risultato principale: catena LFO1 → Filter Source 1 → Depth → Frequency (2POLE LOWPASS)

La pagina editor **Frequency (2POLE LOWPASS), DSP1** contiene **Source 1** e la sua **Depth numerica**. I due parametri si trovano in **byte consecutivi ma distinti** nel corpo PC2 Manager estratto:

| Funzione | Byte estratto PC2 (zero-based) | Relativo al layer PC2 | Candidato PC1X layer 1 | Dato osservato |
|---|---:|---:|---:|---|
| Filter Source 1 | **382** | **188** | **478** | ENV2=`79`; LFO1=`72`, LFO1ph=`73`, LFO2=`74` |
| Filter Source 1 Depth | **383** | **189** | **479** | −1700 ct=`D3`, −1600 ct=`D4`, −1300 ct=`D7`, −600 ct=`DE` |

**Attenzione alla baseline del test LFO1:** la sorgente Filter Source 1 nel **riferimento originale** è **ENV2 (`79`)**. Per valutare Depth con sorgente LFO1, il collaboratore ha prima creato un riferimento intermedio con **LFO1 (`72`)**, cambiando soltanto il byte 382. La Depth originale `D3` resta uguale; le tre varianti Depth toccano soltanto **383 rispetto al riferimento intermedio**, ma **382 e 383 rispetto all'originale**.

- SHA-256 riferimento originale `manual-off.body` (1.096 byte): `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b`
- SHA-256 riferimento intermedio LFO1: `dd5d8850a9330cf715c66f6e8262b7ab969b0667334b28f746ecd9f7fdd11086`

Questa prova stabilisce una **catena di controlli nell'interfaccia PC2 Manager** fra sorgente, valore Depth e pagina di destinazione frequenza del filtro. **Non** isola un identificativo binario universale della destinazione: il target è attribuito dalla **pagina / blocco DSP selezionato**. Il risultato non dimostra un effetto sonoro PC1X e non convalida il routing nel motore PC1X.

## Nove controlli isolati e candidati nel Program PC1X

Tutti gli offset sono zero-based. L'allineamento è quello riferito dal collaboratore per **Solar Lead**, corpo PC2 Manager da base **194**, corpo Program PC1X OS dichiarato **1.01** da base **290**, layer da **232 byte**. **Non** generalizzare `+96` ad altri file/Program.

| Controllo editato | Offset PC2 estratto | Relativo layer | Candidato PC1X primo layer | Riferimento → tre varianti |
|---|---:|---:|---:|---|
| FUN 1 Function | 233 | 39 | **329** | a+b `01` → a-b `02`, (a+b)/2 `03`, a/2+b `04` |
| FUN 1 Input a | 234 | 40 | **330** | MWheel `01` → Breath `02`, MIDI03 `03`, Foot `04` |
| FUN 1 Input b | 235 | 41 | **331** | MPress `21` → BMPress `22`, PWheel `23`, Bi-Mwl `24` |
| Pitch Source 1 | 366 | 172 | **462** | OFF `00` → MWheel `01`, Breath `02`, MIDI03 `03` |
| Pitch Source 1 Depth | 367 | 173 | **463** | 0 ct `00` → 1 ct `01`, 4 ct `04`, 11 ct `0B` |
| Filter Source 1 | 382 | 188 | **478** | ENV2 `79` → LFO1 `72`, LFO1ph `73`, LFO2 `74` |
| Filter Source 1 Depth | 383 | 189 | **479** | −1700 ct `D3` → −1600 ct `D4`, −1300 ct `D7`, −600 ct `DE` (riferimento LFO1) |
| Amp Source 1 | 414 | 220 | **510** | MIDI13 `0D` → MIDI14 `0E`, MIDI15 `0F`, Ctl A `10` |
| Amp Source 1 Depth | 415 | 221 | **511** | −5 dB `FB` → −4 dB `FC`, −1 dB `FF`, +6 dB `06` |

Il report del collaboratore dichiara **27 varianti di un solo byte** rispetto al riferimento corretto, **9 ritorni byte-identici** e rollback finale allo stato originale. Il validatore locale `tools/verify_pc2_modulation.py` avrebbe inoltre controllato **37 screenshot**, manifest e SHA-256 dei corpi da 1.096 byte. Il manifest ha hash riferito `08804353c0799a8fde5a56d6449628d581d95fec1ecad9e26c5ad7b7be2829c6`. **Questo repository non dispone di manifest, .body o screenshot e non ha ricalcolato i loro hash**: ha verificato soltanto la coerenza delle informazioni riportate.

## Codifiche locali e limiti di semantica

- I selettori sono **compatibili** con una tabella di sorgenti condivisa in alcuni punti: MWheel=`01`, Breath=`02`, MIDI03=`03` compaiono in Pitch Source 1 e FUN 1 Input a. **Non** sappiamo se la tabella sia universale per tutti i contesti.
- Per **Amp Source 1 Depth**, i quattro display coincidono con l'interpretazione signed8 in complemento a due (`FB`=−5, `FC`=−4, `FF`=−1, `06`=+6 dB): regola **campionata**, non generalizzabile senza altre prove.
- Per **Pitch Source 1 Depth**, nel solo intervallo campionato il byte corrisponde al valore positivo in **centesimi di semitono** (ct).
- Per **Filter Source 1 Depth**, `D3/D4/D7/DE` corrispondono ai quattro display indicati. **Nessuna conversione generale in cents** è stata convalidata; non assumere che tutti i byte abbiano passi costanti.
- **Source 2** non è stato variato. La voce chiamata `Depth` **nella riga Source 2** è un **selettore di sorgente**, non la stessa **Depth numerica di Source 1**.
- La pagina Pitch mostrava Source 2 già LFO1, il selettore di Depth FUN1, Min 0 ct e Max 50 ct. La pagina Frequency mostrava Source 2 ON, selettore Depth Data, Min 0 ct e Max 7200 ct. In Amplification Source 2 e il relativo selettore erano OFF. Sono **soltanto valori UI di riferimento**, non campi binari isolati nella serie.
- Env Control mostrava Source, Depth e Adjust, non modificati in questi test. Gli altri FUN, i routing Source 2, i limiti Min/Max, gli altri DSP e la semantica fisica del motore restano aperti.

## Risultati statistici indipendenti su 293 layer PC2 GM

La pipeline [GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43449074795) ha completato con successo i test e la profilazione dei **128 Program GM ufficiali PC2**, da cui sono stati decodificati **293 layer**. Sono distribuzioni **STAT_PC2**, indipendenti dal laboratorio PC2 Manager; le etichette dei campi provengono dal test **EDITOR_PC2**.

| Campo relativo al layer | Valori raw distinti | Raw `00` su 293 |
|---|---:|---:|
| FUN 1 Function (39) | 15 | 107 |
| FUN 1 Input a (40) | 31 | 148 |
| FUN 1 Input b (41) | 31 | 146 |
| Pitch Source 1 (172) | 12 | 182 |
| Pitch Source 1 Depth (173) | 49 | 185 |
| Filter Source 1 (188) | 18 | 159 |
| Filter Source 1 Depth (189) | 64 | 164 |
| Amp Source 1 (220) | 16 | 194 |
| Amp Source 1 Depth (221) | 39 | 192 |

Riscontro particolarmente pertinente al routing trovato: **3 layer** utilizzano il codice `72` (*LFO1*) nel campo **Filter Source 1**, ma i rispettivi Depth sono **`E9` (2 layer) e `30` (1 layer)**, valori **non presenti** nella tabella di intensità misurata dall'altro agente (`D3/D4/D7/DE`). **Non** possiamo quindi associare a `E9` o `30` una profondità in cents con le prove attuali.

Il codice filtro **ENV2=`79`** compare in **65 layer**, mentre Filter Source 1=`00` in **159 layer**. Per Pitch Source 1, **182 layer** hanno contemporaneamente Source 1=`00` e Depth=`00`, ma **3 layer** hanno una sorgente non nulla con Depth=`00`. Il parser deve quindi tenere distinti selettore e intensità anche quando uno dei due è a zero.

I campi FUN sono molto più vari dei quattro punti dell'editor: ad esempio FUN 1 Function possiede **15 valori raw distinti**, incluse opzioni non isolate nel test. Questo **non autorizza** a inventare i nomi delle funzioni sconosciute.

I dati indipendenti sono archiviati nel report JSON `pc2-modulation-source1-depth-fun1.json` dell'artefatto GitHub Actions. Le statistiche di utilizzo non provano la riproduzione audio sulla PC1X.

## Candidati nei quattro layer PC1X OS 1.01

| Layer | FUN1 (Function, Input a/b) | Pitch Source1 / Depth | Filter Source1 / Depth | Amp Source1 / Depth |
|---:|---|---|---|---|
| 1 | **329–331** | **462–463** | **478–479** | **510–511** |
| 2 | **561–563** | **694–695** | **710–711** | **742–743** |
| 3 | **793–795** | **926–927** | **942–943** | **974–975** |
| 4 | **1025–1027** | **1158–1159** | **1174–1175** | **1206–1207** |

L'equivalenza di allineamento tra PC2 Manager e backup PC1X si riferisce ai blocchi confrontati di **232/232/232/206 byte**. In particolare, l'offset **220/221 nel quarto layer non rientra nella parte finale da 206 byte precedentemente confrontata**: è una **proiezione dello stride**, non un confronto diretto dei byte del quarto layer. Questa distinzione è importante.

**Le prove reali PC1X OS 1.01 già riferite riguardano soltanto i byte 453 e 474; nessuno dei nove campi qui aggiunti è stato scritto/restituito/misurato.** La compatibilità con i Program OS 2.02 non è stabilita.

## Analisi indipendente

[inspect_modulation_fields.py](../tools/inspect_modulation_fields.py) legge i nove byte di ciascun layer senza modificare il Program, mostrando nomi e unità solo per **valori esatti** incontrati nelle prove PC2, applicando alla profondità del filtro il giusto contesto del riferimento intermedio. La [profilazione del corpus](../tools/profile_pc2_modulation_fields.py) confronta, in modo indipendente, gli stessi nove offset nei **128 Program GM ufficiali PC2 (293 layer)**. Le statistiche descrivono co-occorrenze e distribuzioni; non convalidano per sé i nomi dei controlli e neppure gli effetti DSP.

[Schema atlas v0.8](../schemas/pc1x-layer-field-atlas-v0.8.json) · [Registro strutturato](../evidence/pc1x-next-modulation-routing-2026-11-13.json) · [Roadmap](roadmap.md).
