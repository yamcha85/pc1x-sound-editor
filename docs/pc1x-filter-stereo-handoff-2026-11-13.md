# Handoff: Filter Coarse, keymap stereo e bit di abilitazione

**13 novembre 2026.** Ricerca offline, nessun MIDI trasmesso. Sorgente esterna: documento fornito da PC1X Next, agent-handoff-filter-stereo-2026-11-13.md. I raw .syx e i README nelle cartelle research/ del progetto hardware non sono stati consegnati qui.

**Livelli di prova:** STAT_PC2 = analisi corpus ufficiale PC2; EDITOR_PC2 = modifiche controllate nell'editor PC2 riferite dal collaboratore; DEVICE_PC1X = test sui dump PC1X OS 1.01 riferiti e validati localmente dal collaboratore. L'OS 2.02 resta separato.

## 1. Filter Coarse di Solar Lead: codifica delle note nell'editor PC2

| Valore editor | Byte corpo PC2 estratto @ 378 | signed8 |
|---|---|---:|
| C2 | E8 | -24 |
| C3 (controllo) | F4 | -12 |
| C4 | 00 | 0 |
| C5 | 0C | +12 |
| C#3 (precedente) | F5 | -11 |

Per le note provate, il campo è coerente con **12 × (ottava - 4)** per le C e con un incremento di 1 per C#3. In ogni variazione C2-C5 il corpo estratto PC2 (lunghezza 1.096 byte) cambia in un **solo byte**: posizione 378. Nel descrittore originale di 16 byte cambia soltanto il **terzo byte**.

Il candidato corrispondente nel corpo PC1X è **474** (spostamento +96 in questa specifica estrazione). Non generalizzare lo spostamento +96 a formati o dump differenti. Il PC1X Next ha già verificato su OS 1.01 che il byte 474 F4→00 viene conservato/restituito identico e il backup recuperato; non ha misurato gli Hz né dimostrato che il DSP utilizzi la stessa scala del PC2.

Fonte esterna dichiarata: research/pc2-filter-coarse-octaves-2026-11-13/README.md, non disponibile in questo repository.

## 2. Stereo Grand: due selettori keymap indipendenti

Nel Program PC2 originale **Stereo Grand**, layer 1, Stereo ON:

| Selettore | Campione originale | Variazione controllata | Offset PC2 estratto | Candidato PC1X |
|---|---|---|---:|---:|
| A | Piano mp Left, ID 5 | Piano mp Right, ID 6; 05→06 | 357 | 453 |
| B | Piano mp Right, ID 6 | Piano 3Vel L, ID 7; 06→07 | 353 | 449 |

Ciascun esperimento cambia **un solo byte** nel corpo estratto PC2 da 864 byte e non altera l'altro selettore.

I nomi del Program originale supportano A associato a campioni denominati Left e B a campioni denominati Right **in quell'esempio**. Tuttavia il selettore B può selezionare un campione chiamato Left: il nome del campione non equivale al canale fisico di uscita. Non assegnare Left/Right universalmente né al PC1X.

Il backup PC1X OS 1.01 è stato letto offline dal collaboratore: **448-449 = 00 00**, ID candidato 0. Il campo non è stato modificato sulla tastiera.

Fonte esterna dichiarata: research/pc2-editor-stereo-keymaps-2026-11-12/README.md.

## 3. Stereo OFF→ON in Solar Lead PC2

| Layer | Offset PC2 estratto | OFF | ON | Offset PC1X candidato |
|---:|---:|---|---|---:|
| 1 | 201 | 02 | 22 | 297 |
| 3 | 665 | 06 | 26 | 761 |

L'unico bit variato è **0x20**. Entrambi i casi sono compatibili con il byte relativo **7** del record layer da 232 byte. Nel Program PC1X a quattro layer le posizioni candidate sono **297, 529, 761, 993**.

Il secondo selettore mostra in PC2 rispettivamente Silence (ID 999) nel primo layer e Take6 Ooh Loop (valore candidato 124) nel terzo. Non considerare gli ID 0/999 come bit di attivazione. Questi test stereo **non sono stati effettuati sulla PC1X**.

Fonti esterne dichiarate: research/pc2-editor-solar-stereo-mode-2026-11-12/README.md e research/pc2-editor-solar-layer3-stereo-2026-11-12/README.md.

## 4. Controllo indipendente su 293 layer PC2 GM ufficiali

Il nuovo script profile_pc2_stereo_bit_0x20.py misura il byte relativo 7 nei Program del banco GM PC2 ufficiale.

| Bit 0x20 | Layer | Keymap B = 0 | Keymap B = 999 | Keymap B diverso |
|---|---:|---:|---:|---:|
| Attivo | **17** | **0** | **0** | **17** |
| Disattivo | **276** | **56** | **186** | **34** |

Tutti i 17 layer con il bit attivo hanno una seconda keymap non silenziosa/non nulla. Ci sono però **34 layer** con bit disattivo e seconda keymap diversa da 0 e 999. Quindi lo stato del bit non dipende esclusivamente dall'ID della seconda keymap.

Grand Piano e Bright Grand hanno il byte di layer 26 (bit attivo) nei primi tre layer, associati alle coppie A/B 5/6, 3/4 e 1/2.

**Interpretazione:** forte riscontro strutturale per il bit 0x20 come modalità stereo/dual-keymap *nel PC2*. Questo è un riscontro offline indipendente dai test editor, ma **non** una validazione del comportamento PC1X.

## 5. Mappa aggiornata per PC1X OS 1.01 (candidata)

| Layer | Byte stereo candidato | Keymap B | Keymap A | Filter Coarse |
|---:|---:|---|---|---:|
| 1 | 297 | 448–449 | 452–453 | 474 |
| 2 | 529 | 680–681 | 684–685 | 706 |
| 3 | 761 | 912–913 | 916–917 | 938 |
| 4 | 993 | 1144–1145 | 1148–1149 | 1170 |

Solo i byte **453** e **474** sono stati modificati e restituiti byte-identici dal PC1X Next. Il **448–449** è stato letto offline; il bit stereo è documentato soltanto dalle variazioni editor PC2.

Il tablet non era disponibile via ADB e nessuna nuova sessione hardware è stata avviata. Non chiedere di ripetere prove già concluse. Nessun firmware né Program PC2 è stato scritto sul PC1X.

## 6. Artefatti

- [Schema di campo v0.3](../schemas/pc1x-layer-field-atlas-v0.3.json)
- [Registro con provenienza](../evidence/pc1x-next-filter-stereo-followup-2026-11-13.json)
- [Analisi indipendente del bit](../tools/profile_pc2_stereo_bit_0x20.py)
- [Atlante commentato](pc1x-layer-field-atlas.md)

**Stato del serializer PC1X:** non generalizzabile e non pronto all'installazione di Program arbitrari. I valori e gli effetti musicali vanno convalidati per il modello e la versione OS prima di dichiarare implementabile una funzione.
