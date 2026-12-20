# C-PC1X-086 — Dominio condizionato di DSP1/DSP2 per algoritmo

**Esito: `GO_DSP1_ALMOST_PARTITIONED` (con un solo codice condiviso), limitato ai 416 layer factory OS 1.01.** Nessuna semantica, causalità, unità o scrivibilità.

## Risultato

Sui 416 layer, il selettore di algoritmo DSP prende **{1, 2, 4}**. I domini dei due selettori di funzione si comportano in modo diverso:

**DSP1 (`dsp1_function_selector_candidate`) è quasi partizionato per algoritmo** — i codici dei due algoritmi principali sono disgiunti:

| Algoritmo | Layer | Valori DSP1 | N |
|---|---:|---|---:|
| 1 | 219 | {2, 3, 4, 5, 7, 9, 11, 51, 61} | 9 |
| 2 | 194 | {15, 16, 19, 20, 22, 23, 27, 34, 41, 45, 60} | 11 |
| 4 | 3 | {23} | 1 |

Un solo codice su 20 è condiviso: **23** compare sotto algoritmo 2 e 4. Nessun codice è condiviso fra algoritmo 1 e 2.

**DSP2 (`dsp2_function_selector_candidate`) è invece condiviso** fra algoritmi: 8 codici compaiono sotto più di un algoritmo ({15, 16, 19, 22, 34, 42, 45, 60}), quasi tutti fra algoritmo 1 e 2.

| Algoritmo | Layer | Valori DSP2 | N |
|---|---:|---|---:|
| 1 | 219 | {15, 16, 19, 22, 30, 34, 42, 45, 60} | 9 |
| 2 | 194 | {15, 16, 19, 20, 22, 23, 27, 34, 41, 45, 60} | 11 |
| 4 | 3 | {42} | 1 |

**Direzione della dipendenza:** `DSP1 → algoritmo` ha purezza **0,9928**, mentre `algoritmo → DSP1` ha purezza **0,3798**. La relazione è quindi essenzialmente a senso unico: il codice DSP1 determina (quasi sempre) l'algoritmo, non viceversa.

## Interpretazione e limiti

- Lettura strutturale, senza semantica: nel corpus factory OS 1.01 il **codice DSP1 è specifico dell'algoritmo DSP** (con l'eccezione del codice 23), mentre il **codice DSP2 è condiviso**. È un'informazione di dipendenza di dominio, utile all'editor, non una prova di tipo, validità, consumer o scrivibilità.
- L'algoritmo 4 ha solo **3 layer**: le sue osservazioni sono debolmente supportate e non vanno generalizzate.
- La purezza non è causalità: indica solo che la distribuzione osservata dei codici cambia con l'algoritmo.
- Dati factory **OS 1.01**; nulla è attestato su runtime, audio, firmware installato, OS 2.02 o Program utente.
- Allowlist invariata, 0 writable. Nessun hardware, MIDI, audio, emulatore o installazione.

## Riproduzione

`python coordination/coordinator-results/C-PC1X-086/conditional_domain_audit.py`

Verifica gli hash degli input, estrae i 416 layer con gli stessi strumenti di C-PC1X-084/085, calcola i domini DSP1/DSP2 per algoritmo, i codici condivisi e la purezza nelle due direzioni, e ripete l'estrazione per determinismo. Fallisce su hash errato o estrazione non deterministica. Output dettagliato `conditional_domain.json` `local_only`; in Git solo aggregati, conteggi e hash.
