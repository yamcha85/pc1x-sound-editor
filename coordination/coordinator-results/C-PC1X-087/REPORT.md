# C-PC1X-087 — Supporto per codice e relazione DSP1/DSP2 entro l'algoritmo

**Esito: `GO_DSP1_DOMAIN_SUPPORT`, limitato ai 416 layer factory OS 1.01.** Nessuna semantica, causalità, unità o scrivibilità.

## Risultato

Supporto per codice (numero di layer in cui il codice compare) nei due algoritmi principali:

**Algoritmo 1 (219 layer)**

| Campo | Codici ben supportati (≥ 5 layer) | Codici isolati (≤ 2) |
|---|---|---|
| DSP1 | {2: 99, 3: 23, 4: 21, 5: 27, 7: 6, 11: 13, 51: 22, 61: 5} | nessuno |
| DSP2 | {15: 37, 19: 7, 42: 19, 60: 145} | {22, 34, 45} |

**Algoritmo 2 (194 layer)**

| Campo | Codici ben supportati (≥ 5 layer) | Codici isolati (≤ 2) |
|---|---|---|
| DSP1 | {15: 56, 16: 6, 22: 38, 34: 10, 41: 5, 45: 25, 60: 39} | nessuno |
| DSP2 | {15: 57, 16: 7, 19: 12, 22: 22, 23: 6, 34: 10, 45: 14, 60: 61} | {27, 41} |

**Algoritmo 4 (3 layer):** DSP1 `{23}`, DSP2 `{42}` — supporto debole, non generalizzabile.

Osservazioni: nell'algoritmo 1 il codice DSP1 `2` (99 layer) e DSP2 `60` (145 layer) sono i più frequenti; nell'algoritmo 2 lo sono DSP1 `15` (56) e DSP2 `60` (61). **Nessun codice DSP1 è isolato** entro il proprio algoritmo, mentre DSP2 ha alcuni codici isolati — il dominio osservato di DSP1 è quindi più robusto di quello di DSP2.

## Relazione DSP1/DSP2 entro l'algoritmo

Purezza condizionata `DSP1→DSP2` e `DSP2→DSP1`:

| Ambito | DSP1→DSP2 | DSP2→DSP1 |
|---|---:|---:|
| Algoritmo 1 | 0,6758 | 0,4749 |
| Algoritmo 2 | 0,4330 | 0,3918 |
| Non condizionata (tutti i layer) | 0,5601 | 0,3125 |

I due selettori **non sono indipendenti nemmeno a parità di algoritmo** (purezze moderate, mai vicine a 1): l'algoritmo non spiega da solo la relazione fra DSP1 e DSP2. La purezza è una metrica a massimo e non è monotona sotto condizionamento, quindi questi valori vanno letti come indicazione di legame residuo, non come prova di dipendenza.

## Interpretazione e limiti

- Lettura strutturale: fornisce, per algoritmo, un **dominio candidato con supporto** per DSP1/DSP2, utile all'editor. Non è un'enumerazione verificata, un range valido o una prova di tipo/consumer/scrivibilità.
- Un codice isolato è un'osservazione debole, non un dominio; i codici ben supportati sono più affidabili come candidati.
- Algoritmo 4 ha solo **3 layer**: non va generalizzato.
- Dati factory **OS 1.01**; nulla è attestato su runtime, audio, firmware installato, OS 2.02 o Program utente.
- Allowlist invariata, 0 writable. Nessun hardware, MIDI, audio, emulatore o installazione.

## Riproduzione

`python coordination/coordinator-results/C-PC1X-087/domain_support_audit.py`

Verifica gli hash degli input, estrae i 416 layer, calcola supporto per codice e purezze entro algoritmo, e ripete l'estrazione per determinismo. Fallisce su hash errato o estrazione non deterministica. Output dettagliato `domain_support.json` `local_only`; in Git solo aggregati, conteggi e hash.
