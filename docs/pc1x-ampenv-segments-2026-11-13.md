# Solar Lead: Ampenv completo — 13 campi isolati nell'editor PC2 (13/11/2026)

**Atlante v0.5.** Fonte: README di **PC1X Next** fornito dall'utente. L'altro agente ha utilizzato **PC2 Manager 1.1** su *Solar Lead*, layer 1, **Single Layer Edit, Natural OFF**, in Wine isolato e con MIDI simulato. Le prove **non hanno utilizzato né modificato la tastiera PC1X**.

## Risultato verificato localmente dal collaboratore

Sono stati isolati **13 controlli** dell'inviluppo d'ampiezza: per ciascuno, tre varianti modificano un unico byte rispetto al riferimento Natural OFF. Il progetto PC1X Next dichiara di avere verificato gli hash del riferimento, del manifest, dei **39 corpi** estratti da **1.096 byte**, dei **39 screenshot**, le differenze complete e **9 reset byte-identici al riferimento**. Le prove sono state eseguite nel progetto dell'altro agente; qui abbiamo soltanto il rapporto testuale, non i raw né le immagini.

- **Riferimento Natural OFF, SHA-256:** `397633fe79d6e66f7c443fd33622627a54c3891d8e44153519be09fcb760696b`.
- **Riferimento Natural ON, SHA-256:** `4a72cf7805b310af8e596bc4a1d2b73eb54b0a96d83f155f39c6d17f2e701efa`.
- **Manifest locale, SHA-256 riferito:** `8e3159798e57d802d70f0ea8da28f92c4f36693cab56ae845317ed220245ffba`.
- La commutazione Natural ON→OFF modifica unicamente il byte **PC2 266: 01→00**, separato dai 13 campi.

L'evidenza strutturata con tutti i 13×4 riferimenti/varianti è in [evidence/pc1x-next-ampenv-full-segments-2026-11-13.json](../evidence/pc1x-next-ampenv-full-segments-2026-11-13.json).

## Campo per campo

Tutti gli offset sono **zero-based**. `PC2 estratto` è il corpo da 1.096 byte di PC2 Manager; il relativo è calcolato dalla base **194**. L'offset PC1X candidato deriva **solo dall'allineamento Solar Lead** con base **290** e stride layer **232**, non da una conversione universale fra dump.

| Controllo PC2 Manager | PC2 estratto | Relativo layer | PC1X layer 1 candidato | Riferimento → tre varianti (byte hex, display) |
|---|---:|---:|---:|---|
| Attack 1 level | 298 | 104 | **394** | 64 (100%) → 63 (99%), 5F (95%), 53 (83%) |
| Attack 1 time | 299 | 105 | **395** | 19 (0,44 s) → 1A (0,46), 1E (0,54), 2A (0,78) |
| Attack 2 level | 300 | 106 | **396** | 64 (100%) → 63, 5F, 53 |
| Attack 2 time | 301 | 107 | **397** | 00 (0,000 s) → 04 (0,02), 08 (0,10), 14 (0,34) |
| Attack 3 level | 302 | 108 | **398** | 64 (100%) → 63, 5F, 53 |
| Attack 3 time | 303 | 109 | **399** | 00 (0,000 s) → 04 (0,02), 08 (0,10), 14 (0,34) |
| Decay 3 level | 304 | 110 | **400** | 4C (76%) → 4B (75%), 47 (71%), 3B (59%) |
| Decay 3 time | 305 | 111 | **401** | 24 (0,66 s) → 25 (0,68), 29 (0,76), 35 (1,00) |
| Release 1 level | 306 | 112 | **402** | 00 (0%) → 01 (1%), 05 (5%), 11 (17%) |
| Release 1 time | 307 | 113 | **403** | 20 (0,58 s) → 21 (0,60), 25 (0,68), 31 (0,92) |
| Release 2 level | 308 | 114 | **404** | 00 (0%) → 01, 05, 11 |
| Release 2 time | 309 | 115 | **405** | 00 (0,000 s) → 04 (0,02), 08 (0,10), 14 (0,34) |
| Release 3 time | 311 | 117 | **407** | 00 (0,000 s) → 04 (0,02), 08 (0,10), 14 (0,34) |

**Una posizione non assegnata:** il byte estratto **310**, relativo **116**, candidato PC1X **406**, non ha una funzione identificata. Non chiamarlo automaticamente *Release 3 level*: l'editor non presenta questo controllo separato. **Non è stato identificato un controllo Sustain esplicito**, quindi *Decay 3 level* resta con il proprio nome. L'editor mostra **Loop e un contatore Loop**, ma i loro valori non sono stati variati.

## Codifica locale osservata (non estendere indiscriminatamente)

**Livelli:** in tutti i punti campionati, il valore **percentuale mostrato** in PC2 Manager coincide con il valore numerico unsigned del byte (`64` hex = 100%, `4C` hex = 76%, `00` = 0%). Non è una prova per tutti i valori da 0 a 255 né per la risposta audio PC1X.

**Durate positive:** per i punti non nulli del campione è valida la relazione:

`secondi = 0,02 × (valore_byte − 3)`

**Valore `00` delle durate:** per Attack 2, Attack 3, Release 2, Release 3 il display PC2 mostra `0,000 s`. È una **eccezione osservata** rispetto alla formula lineare (che altrimenti darebbe una durata negativa). I codici `01–03` **non sono stati testati**. Non si sa se `00` significhi durata realmente nulla, valore di default o un comportamento dipendente dalla modalità. Il lettore offline restituisce la durata soltanto per **valori campionati esattamente**, senza interpolazione.

**Distinzione dai parametri Env Control:** i cinque campi dell'atlante v0.4 (Natural, Attack Adjust, Release Adjust, Attack 1 time, Release 1 time) rimangono validi come scoperte separate. Gli Adjust modificano moltiplicatori di **velocità** con Natural ON nell'esperimento precedente; i 13 controlli Ampenv qui sono **livelli/durate di segmento**, tutti isolati con **Natural OFF**.

## Quanto sappiamo davvero sulla PC1X

Il confronto offline riferito dal collaboratore fra *Solar Lead* PC2 e backup PC1X OS indicato **1.01** ha verificato **232 + 232 + 232 + 206 = 902 byte** dei layer. Nel primo layer differiscono soltanto i due byte relativi **158–159** (Keymap B), e gli altri confrontati coincidono: **900/902 byte identici**.

Questa corrispondenza rende la **posizione** dei campi Ampenv nel Program PC1X molto plausibile, ma resta una correlazione di file, non un test dell'effetto sonoro. Nessuno dei **13 campi** qui isolati è stato modificato e restituito dalla PC1X. Gli esperimenti di eco hardware già riusciti riguardavano solo i byte **453 (keymap)** e **474 (Filter Coarse)**. L'OS 2.02 del firmware separato non è stato verificato con questi Program.

## Analisi aggiuntiva indipendente

Il repository esegue [profile_pc2_ampenv_segments.py](../tools/profile_pc2_ampenv_segments.py) sui Program GM PC2 ufficiali per calcolare distribuzioni dei tredici campi e della posizione **116 non assegnata**, separate per Natural ON/OFF. Queste statistiche possono rafforzare la struttura ma **non permettono di interpretare una durata o un livello dall'uso dei byte da parte di Program diversi**.

## Risultati della verifica indipendente sui Program PC2 ufficiali

La pipeline GitHub Actions ha completato con esito positivo [l'analisi sui 128 Program GM PC2](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43434131733), ricavando **293 layer**. Abbiamo profilato tutti i **13 offset relativi** isolati da PC1X Next, distinguendo le distribuzioni anche per Natural ON/OFF. Il risultato è di livello **STAT_PC2**, indipendente dalle prove dell'editor PC2 Manager ma **non** equivalente a una misura audio o a un test PC1X.

| Campo relativo | Controllo | Valori distinti nel corpus |
|---:|---|---:|
| 104 | Attack 1 level | 24 |
| 105 | Attack 1 time | 27 |
| 106 | Attack 2 level | 48 |
| 107 | Attack 2 time | 56 |
| 108 | Attack 3 level | 34 |
| 109 | Attack 3 time | 47 |
| 110 | Decay 3 level | 37 |
| 111 | Decay 3 time | 85 |
| 112 | Release 1 level | 12 |
| 113 | Release 1 time | 56 |
| 114 | Release 2 level | **2** |
| 115 | Release 2 time | 14 |
| 117 | Release 3 time | 25 |

Tra le osservazioni quantitative:

- **Natural** rimane `00` in **238** layer e `01` in **55**.
- **Attack 1 level** è 100 (percentuale mostrata nei campioni PC2) in **242/293** layer.
- **Release 1 level** è 0 in **275/293** layer.
- **Release 2 level** è 0 in **290/293** layer e **32** negli altri tre.
- **Release 3 time** è 0 in **255/293** layer.
- Il byte relativo **116**, candidato PC1X **406**, è `00` in **tutti i 293 layer**.

L'ultima osservazione è importante soprattutto per evitare errori: **il byte 406 resta senza attribuzione**. Essere costante zero nel banco GM non dimostra che sia un *Release 3 level*, un flag, un valore di riempimento o che lo sia in tutti i Program. Servono dati controllati dell'editor per assegnargli un significato. Le frequenze di valori zero negli altri campi non dimostrano che un certo segmento non suoni.

Report verificabile nell'artefatto `pc2-ampenv-13-segments.json`; script [profile_pc2_ampenv_segments.py](../tools/profile_pc2_ampenv_segments.py). Il corpus ufficiale viene scaricato temporaneamente nel runner, senza redistribuire i dump.

## Conseguenza per il lavoro successivo

I segmenti disponibili nell'editor sono ora mappati come candidati; il lavoro offline più utile è capire i **Loop**, il byte relativo **116**, le codifiche fuori dai punti campionati e poi i controlli **LFO** con il medesimo metodo A/B. Non richiedere nuovi dump per le prove già concluse.

**Nessun Program o firmware è stato alterato o inviato alla PC1X.**
