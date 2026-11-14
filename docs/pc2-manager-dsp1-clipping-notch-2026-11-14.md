# DSP1 e Clipping in PC2 Manager: tre funzioni e primo campo dipendente

**14 novembre 2026** · **Atlante v0.11** · Fonte: **README (9).md** di PC1X Next. Prove realizzate con **PC2 Manager 1.1**, Wine in contenitore isolato, rete disattivata e MIDI simulato; Program **Solar Lead**, **layer 1**, **Single Layer Edit**, **Natural ON** come nel riferimento A1. **Nessun messaggio inviato alla PC1X e nessuna modifica firmware.**

## Sintesi del risultato

L'altro agente ha variato il controllo **Clipping** da solo nel contesto **DSP1 = 2POLE LOWPASS** e isolato la terza funzione **NOTCH FILTER** nel menu DSP. È stata ottenuta una reversibilità integrale **A1→D→E** per il solo Clipping: **E = A1 byte per byte sull'intero file** dopo chiusura e riapertura.

| Osservazione editor PC2 | Relative layer | Corpo PC2 | Offset `.pc2` normalizzato | PC1X layer1 candidato | Prima→Dopo |
|---|---:|---:|---:|---:|---|
| DSP1 Function: 2POLE LOWPASS → NOTCH FILTER | **183** | **377** | **50751** | **473** | `02→04` |
| Clipping: Medium → None, DSP1=2POLE LOWPASS | **227** | **421** | **50795** | **517** | `05→06` |
| Clipping: None → Medium, DSP1=2POLE LOWPASS | **227** | **421** | **50795** | **517** | `06→05` |
| Effetto collaterale osservato durante la selezione NOTCH | **227** | **421** | **50795** | **517** | `05→01` |

**Doppio cambiamento:** da A1 alla selezione di NOTCH in F il byte relativo 183 **e** il 227 cambiano. Non esiste quindi prova che tutte le modifiche DSP1 debbano cambiare un solo byte: il precedente **BANDPASS** (`02→03`) modificava soltanto 183, mentre **NOTCH** (`02→04`) modifica **183 e 227**.

## Codici DSP1 direttamente osservati in PC2 Manager

| Raw relativo 183 | Etichetta editor | Fonte |
|---|---|---|
| `02` | **2POLE LOWPASS** | A1, E e precedenti baseline |
| `03` | **BANDPASS FILT** | B, rapporto precedente README (8) |
| `04` | **NOTCH FILTER** | F, salvato e riaperto dal collaboratore |

I tre punti non costituiscono una tabella completa degli algoritmi. **Gli altri 16 codici** fra i 19 distinti trovati nel corpus PC2 GM ufficiale non hanno ancora un nome verificato nell'editor; neppure un algoritmo al relativo 199 è stato dimostrato. L'offset PC1X è **candidato**, calcolato dall'allineamento Solar Lead: `290 + 183 = 473`, non da un test dispositivo.

## Che cosa significa il byte 227?

**Ora c'è una prova isolata che il byte 227 partecipa alla rappresentazione del controllo Clipping** nell'editor, in almeno un contesto:

- A1 (**2POLE LOWPASS**, **Clipping Medium**) ha `227=05`.
- D (**2POLE LOWPASS**, **Clipping None**) ha `227=06`, e **solo questo byte è cambiato**.
- E (**2POLE LOWPASS**, **Clipping Medium**) torna a `227=05` e l'intero file **E è identico ad A1**.

Tuttavia nel vecchio C dell'esperimento precedente l'interfaccia mostrava **2POLE LOWPASS e Clipping Medium con `227=01`**. Nel nuovo F l'interfaccia mostra **NOTCH FILTER**, con `227=01`, ma **non è riportato quale fosse il valore visualizzato del Clipping dopo la selezione NOTCH**.

Dunque **non si può sostenere che `01` equivalga a Medium**, né che **`05` equivalga sempre a Medium** fuori dal caso 2POLE LOWPASS. Il byte potrebbe includere flag, una codifica dipendente dalla funzione DSP oppure dati normalizzati automaticamente quando si seleziona l'algoritmo. Sono **ipotesi**, non fatti stabiliti. È corretto denominarlo **campo associato al controllo Clipping**, non ancora **codifica generale completa del Clipping**.

Per il PC1X OS dichiarato 1.01, il relativo **227** corrisponde al candidato **517** nel primo layer e a **749, 981, 1213** nei successivi. Il **quarto layer** è una proiezione oltre i **206 byte** direttamente confrontati in passato: non è una corrispondenza dispositiva provata.

## Salvataggi, hash e differenze complete

I quattro file `A1/D/E/F` hanno **82.752 byte**. Il Program Solar Lead estratto comincia all'offset file **50374**, lungo **1096 byte**; il primo layer inizia al relativo del corpo **194**.

| File | Schermata riferita dopo riapertura | SHA-256 del file |
|---|---|---|
| A1 | 2POLE LOWPASS, Clipping Medium | `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d` |
| D | 2POLE LOWPASS, Clipping None | `526300cb492b4f9801ac63500bae6ffe3e9b4973f43986bceb0aaf248ca40e5f` |
| E | 2POLE LOWPASS, Clipping Medium | `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d` |
| F | NOTCH FILTER | `e8f6a5f82e1f0a9640da342c815ca3f48cf3c4af28bc88ed2fa75b5fee913148` |

| Confronto dei file completi | Differenze |
|---|---|
| **A1→D** | **227 `05→06`** (1 byte) |
| **D→E** | **227 `06→05`** (1 byte) |
| **A1→E** | **nessuna differenza** |
| **A1→F** | **183 `02→04`; 227 `05→01`** (2 byte) |

Gli offset full-file sono **50751** per 183 e **50795** per 227. Il rapporto fa riferimento a `D.pc2`, `E.pc2`, `F.pc2`, `manifest.json` e screenshot `D-reopen.png`, `E-reopen.png`, `F-reopen.png`, ma **abbiamo ricevuto soltanto README (9).md**. Gli SHA, i byte diff e la persistenza nell'editor sono attestati dall'altro agente; **questo repository non ha ricalcolato da file binari gli hash**. I test automatici controllano aritmetica, metadati e la sicurezza delle etichette condizionate.

## Statistica indipendente e livelli di evidenza

Lo strumento [`tools/profile_pc2_dsp1_clipping_pairs.py`](../tools/profile_pc2_dsp1_clipping_pairs.py) esamina **congiuntamente** i codici relativi **183 e 227** nei **293 layer** ufficiali PC2 GM, separando le frequenze per algoritmi raw `02`, `03`, `04`. Anche una correlazione perfetta non dimostrerebbe da sola il significato del byte 227, a causa degli esempi discordanti dell'editor.

- **EDITOR_PC2:** tre funzioni DSP1 campionate; due etichette Clipping **condizionate a LOWPASS**; A1→E completamente reversibile; F cambia due byte.
- **STAT_PC2:** profilazione di codici senza etichette aggiuntive di Clipping e senza prova DSP audio.
- **DEVICE_PC1X:** nessuna prova di algoritmo o Clipping, nessuna certezza di compatibilità OS 2.02.

## Verifica indipendente: 293 layer PC2 GM

La [pipeline GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43569337301) ha completato con successo i test e confrontato il **byte relativo 183** e il **227** nei **293 layer dei 128 Program GM PC2 ufficiali**.

Il corpo GM contiene **19 codici distinti DSP1**, **15 codici diversi al relativo 227** e **79 coppie grezze distinte** (183,227).

| DSP1 raw, etichetta dall'editor Solar Lead | Layer GM | Distinti al rel. 227 | rel. 227=`01` | `05` | `06` |
|---|---:|---:|---:|---:|---:|
| `02` — 2POLE LOWPASS | **103** | **8** | 9 | **0** | 5 |
| `03` — BANDPASS FILT | **17** | **5** | 0 | **13** | 0 |
| `04` — NOTCH FILTER | **14** | **7** | **6** | 1 | 0 |

Il codice `05` del 227, che nel test Solar Lead corrispondeva a **Clipping Medium con DSP1=`02`**, non compare in nessuno dei 103 layer GM che hanno DSP1=`02`. È una differenza importante fra il campione controllato e il corpus; **non** ne deduciamo che il campione sia sbagliato o che i Program GM abbiano una stessa etichetta Clipping. Il corpus contiene molte combinazioni che non sono state osservate nella GUI.

Il codice `01` al relativo 227 compare in **6 dei 14 layer con DSP1=`04`**, come nello stato F, ma questi conteggi **non** indicano quale valore Clipping mostrerebbe il Manager per ciascun Program.

La distribuzione di un byte può riflettere controller, bit, normalizzazioni o significati diversi a seconda della funzione. **Nessuna interpretazione audio è stata provata.** Il file JSON aggregato della pipeline è `pc2-dsp1-clipping-code-pairs.json`.

## Prossima verifica consigliata

**Prima attività:** usare il file **F** stabile con **NOTCH FILTER** per leggere e registrare il **valore Clipping visualizzato** mentre il relativo 227 vale `01`. Se il comando è disponibile, variare *soltanto Clipping* su F, salvare una variante in file separato, chiudere/riaprire e confrontare tutti i byte con F; poi ripristinare l'impostazione e controllare il rollback esatto. Ripetere se necessario con BANDPASS **B** su riferimento stabile, distinguendo le modalità DSP.

**Seconda attività opzionale:** selezionare una quarta funzione DSP1 dal menu su A1, salvare e riaprire, documentando **tutte** le differenze senza aspettarsi necessariamente un solo byte.

Non servono test sulla PC1X reale né nuove estrazioni degli otto casi GM per questa fase. Non modificare direttamente i byte sconosciuti.

[Metadati strutturati](../evidence/pc2-manager-dsp1-clipping-and-notch-2026-11-14.json) · [Atlante v0.11](../schemas/pc1x-layer-field-atlas-v0.11.json) · [Inspector v0.11](../tools/inspect_dsp1_clipping_v011.py).
