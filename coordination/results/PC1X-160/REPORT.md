# PC1X-160 — Corpus factory strutturale OS 1.01

**GO strutturale circoscritto alle immagini ufficiali e ai campi esaminati.** La scansione ripetuta del banco Primary 1.01 termina su tutti i 128 record, con 416 layer e nessun nome duplicato. I 128 record corrispondono per ordine/ID e nome ai record 2.02. Numero di layer, sequenza dei tag e campi raw esposti dall'ispettore esteso coincidono per tutti i 128. Questa verifica riguarda i campi estratti, non l'identità integrale dei record o dei suoni.

| Controllo | Risultato |
|---|---:|
| Selettore principale candidato risolto nella directory 1.01 | 416/416 layer |
| Campo secondario candidato che coincide con un ID di famiglia 133 | 236/416; gli altri 180 non risolvono |
| Risoluzione del selettore principale diversa fra le due immagini | 0/128 Program |
| Famiglia 133 | 355 record nella 1.01, 357 nella 2.02 |
| Record presenti soltanto in 2.02 | 2, rispettivamente 564 e 160 byte, senza riferimento come selettore principale o secondario nei 128 Primary esaminati |

Il campo secondario viene contato solo come coincidenza strutturale con la directory. La mancata risoluzione non dimostra l'assenza di un layer o una funzione di disattivazione. I due record esclusivi 2.02 non hanno timbro assegnato. Non è stato applicato il classificatore lessicale del 146.

Piano & Strings e Stereo Grand sono i due riferimenti documentati selezionati prima della scansione, con Warm Grand come holdout factory e Solar Lead come riferimento del brief 149. L'ispettore riutilizzato estrae rispettivamente 4, 3, 3 e 4 layer. Tutti i selettori principali di questi layer si risolvono nelle rispettive directory delle due immagini. Warm Grand è un holdout factory, non una terza cattura hardware. I riferimenti piano/layer sono descrizioni di Program, non identificazioni di campioni né prova di layer udibili.

I profili locali per Piano & Strings e Solar Lead, più i due riferimenti preregistrati, sono osservazioni dei campi raw estratti con la grammatica del 064/107 e le funzioni dell'ispettore 144. L'ispettore pubblico vincola il formato factory a 2.02; il verificatore locale applica le sue funzioni strutturali direttamente all'immagine 1.01, etichetta la fonte e non chiama le previsioni runtime 2.02. Il contesto del dispositivo rimane da verificare. Nessuna modifica o ricetta installabile.

Il verificatore locale PC1X-160-audit.py controlla i pin degli input, rileva record/ID duplicati, verifica il terminatore, riesegue l'estrazione 1.01 e registra i profili e l'inventario dettagliato fuori Git. Le dimensioni dei due record esclusivi e il conteggio dei riferimenti provengono dal parser delimitato, senza riprodurre tabelle proprietarie nel repository.
