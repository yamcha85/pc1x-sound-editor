# Atlante dei campi Program — keymap e candidato filtro

**Stato: 13 novembre 2026.** Questo documento incrocia dati PC2 ufficiali verificati offline con evidenze su una PC1X OS 1.01 **riferite** dall'agente PC1X Next. Nessun dump reale PC1X è stato disponibile a questo agente. **Non è una specifica di installazione per PC1X OS 2.02.**

## Risultato nuovo: identificativo keymap a 16 bit, big-endian (PC2)

Il corpus di 128 Program GM PC2 contiene 293 layer candidati, distribuiti come corpo comune di 290 byte + layer da 232 byte. Nei layer, i byte relativi **162 e 163**, interpretati come intero a **16 bit big-endian** (`id = 256*byte162 + byte163`), riproducono keymap ufficialmente documentate da Kurzweil.

| Program PC2 | Byte alto | Byte basso | ID | Nome keymap nel manuale PC2 |
|---|---:|---:|---:|---|
| Synth Bass 1 | 0 | 174 | 174 | Sawtooth Wave |
| Marimba | 1 | 18 | 274 | Marimba |
| Vibraphone | 1 | 24 | 280 | Layer Vibes |
| Seashore | 3 | 231 | **999** | Silence |

Il caso **999 Silence** è discriminante: non potrebbe essere rappresentato dal solo byte 163. Questo dimostra che la coppia **162–163** è una rappresentazione credibile di un ID completo PC2 (valore 16 bit). Sul corpus, la distribuzione del byte alto è:
- 0 per **186 layer**;
- 1 per **106 layer**;
- 3 per **1 layer** (Seashore, ID 999).

Gli ID ricostruiti sono **119 distinti**, da 1 a 999. La disposizione e i nomi di keymap 174, 177, 274, 280 e 999 coincidono con l'appendice *PC2 Keymaps* del [PC2 Musician's Guide ufficiale](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf).

### Controllo sugli offset vicini

Su 293 layer:
- relativo **162**: soltanto valori 0, 1 o 3 (un probabile byte alto);
- relativo **163**: 103 valori diversi, fra cui molti ID documentati;
- relativo **164**: valore **0 in tutti e 293**.

Nel sottoinsieme documentato di 19 keymap, **94/293** valori del byte 163 corrispondono a ID noti; nei byte vicini 162 e 164 le corrispondenze sono zero. È una verifica di coerenza **su un sottoinsieme**, non una verifica esaustiva dell'intera tabella.

## Mappa candidata per PC1X Next — quattro layer

Il dump riferito per Solar Lead (OS indicato 1.01) ha 1.218 byte decodificati, perciò la seguente struttura è **compatibile**:

`base_layer(i) = 290 + 232*i`, con `i = 0,1,2,3`.

| Layer | ID keymap byte alto | ID keymap byte basso | Candidato Filter Coarse |
|---:|---:|---:|---:|
| 1 | 452 | 453 | 474 |
| 2 | 684 | 685 | 706 |
| 3 | 916 | 917 | 938 |
| 4 | 1148 | 1149 | 1170 |

**Nota cruciale:** PC1X Next ha modificato **solo il byte basso 453**, 174→177, lasciando invariati gli altri byte secondo il resoconto. Non ha ancora fornito l'intero raw del Program per una verifica indipendente del byte alto 452. La struttura PC2 suggerisce una rappresentazione **a 16 bit** anche sulla PC1X, ma non ne abbiamo una prova completa.

### Identificativi keymap 174 e 177

- 174 = **Sawtooth Wave**, dente di sega.
- 175 = Saw Wave Dull.
- 176 = Saw Wave Duller.
- 177 = **Saw Wave Dullest**, dente di sega più smorzato.

La sostituzione 174→177 nel **solo primo layer** è quindi una modifica musicalmente significativa **se** il motore utilizza il campo come quello del PC2; una differenza uditiva sottile sarebbe plausibile perché le altre tre sorgenti restano invariate. Non abbiamo una misura dello spettro né una prova che il PC1X abbia effettivamente suonato la nuova keymap.

L'esempio didattico *PC2 Made Easy* (sezione Timbre, esempi sulle keymap) descrive proprio l'uso di Sawtooth Wave e Saw Wave Dullest in diversi layer, e l'appendice PC2 associa le rispettive numerazioni.

## Byte relativo 184 — filtro? Ancora non dimostrato

L'altro test PC1X Next modifica il byte assoluto **474 = 290+184**, da **F4 (244)** a **00 (0)**, con ritorno byte-identico. I valori compaiono anche nel corpus PC2, dove questo byte assume **88 valori distinti**.

La lettura di F4 come un intero **signed 8-bit** produrrebbe **-12**, e 00 produrrebbe **0**, ma questa è **solo una possibile rappresentazione numerica**: non è dimostrato che siano semitoni, centesimi, Hz, cutoff o Filter Coarse. I Program PC2 che condividono F4 includono 5th Saw Wave, Grand Piano e Alto Sax; la variabilità è reale ma il significato non è inferibile dal solo confronto dei nomi.

**Stato del campo 474:** il PC1X Next ha riferito la conservazione del byte e una differenza sonora qualitativa al rollback; **nessuna identificazione definitiva del tipo di filtro o scala**.

## Analisi statistica del contesto DSP (nuovo risultato offline)

Su **293 layer candidati** dei Program ufficiali PC2 sono stati misurati i byte relativi **178–190** per comprendere la struttura attorno al candidato filtro 184.

| Posizione relativa | Valori distinti | Osservazione |
|---:|---:|---|
| 180 | 3 | valori 1/2/3 |
| 182 | **1** | **50 esadecimale in tutti i 293 layer** |
| 183 | **19** | 2 (103 layer), 15 (42), 16 (26), 19 (25), altri |
| 184 | **88** | da 0 a 255, con valori alti e bassi |
| 185 | 5 | **0 in 286 layer su 293** |

Nei **103 layer** con valore 183 = 2, il valore 184 assume **53 valori distinti**. Nei 12 layer con 183 = 61, il valore 184 è sempre 0. Queste distribuzioni sono **compatibili** con una zona a struttura tipizzata (ad esempio selettore e parametro), ma non ne determinano il significato.

Esempio estratto dalla decodifica **PC2** del Program *5th Saw Wave*, layer 1:

- relativi 180–185: `01 00 50 02 F4 00`.
- il relativo 184 contiene **F4**, lo stesso valore iniziale riferito dal PC1X Next per il byte assoluto 474.

**Non identificato:** se il byte 183 sia un ID DSP, se 184 sia davvero Filter Coarse, se 0x50 sia un tag oppure una costante, e quali unità siano utilizzate. La sola ripetizione di `50 02 F4` non dimostra che il PC1X esegua quell'operazione.

[Script di analisi indipendente](../tools/profile_pc2_dsp_neighbors.py) e [workflow completato](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43410448385). I report JSON contengono soltanto statistiche e piccoli frammenti, non gli oggetti sonori completi.

## Livelli di confidenza e responsabilità

| Osservazione | Confidenza | Base |
|---|---|---|
| PC2: coppia relativa 162–163 forma un ID keymap big-endian | **Alta** | Numerosi valori corrispondono alla tabella ufficiale, incluso 999 |
| PC2: 174 = Sawtooth Wave, 177 = Saw Wave Dullest | **Documentato** | Manuale PC2 |
| PC1X Next OS 1.01: byte 453 conserva modifica 174→177 | **Attestazione hardware** | SHA e dump di ritorno riferiti |
| PC1X OS 1.01: coppia 452–453 è ID keymap a 16 bit | **Ipotesi molto plausibile** | Analogia strutturale PC2; byte alto non verificato direttamente |
| PC1X OS 1.01: byte 474 causa cambiamento filtro | **Non dimostrato** | Test qualitativo senza misure e senza semantica verificata |
| PC1X OS 2.02: stessa struttura Program | **Sconosciuto** | OS 2.02 studiato come firmware, non come dump Program |
| Modifica libera oscillatori e DSP via SysEx | **Non dimostrata** | Richiede la decodifica e la verifica di altri campi |

## Codice per la ricerca e la consegna

- [profile_pc2_keymap_field.py](../tools/profile_pc2_keymap_field.py): profila il valore relativo 163 e confronta offset vicini.
- [verify_pc2_16bit_keymaps.py](../tools/verify_pc2_16bit_keymaps.py): ricostruisce ID a 16 bit, cerca 999 e raccoglie esempi su Program PC2.
- [inspect_pc1x_program_layers.py](../tools/inspect_pc1x_program_layers.py): legge **solo offline** un Program OS 1.01 da file .syx, visualizza keymap candidate e byte filtro, non modifica il file.
- [validate_pc1x_next_os101.py](../tools/validate_pc1x_next_os101.py): verifica localmente SHA-256, dimensioni, checksum e modifiche isolate.
- [Evidenze esterne PC1X Next](pc1x-next-os101-direct-observations.md).

Comando *solo quando il file locale è accessibile*, senza uso della tastiera:

```bash
python tools/inspect_pc1x_program_layers.py /path/to/pc1x-backup.syx --decoded-size 1218 --output reports/layer-atlas.json
```

L'agente di ricerca non richiede nuovi test MIDI e non marca questi campi come installabili senza verifica del modello/versione e delle dipendenze Sound ROM. I raw .syx e i firmware proprietari **non** vengono pubblicati.
