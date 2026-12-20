# C-PC1X-085 — Co-variazione fra campi candidati nel corpus factory OS 1.01

**Esito: `GO_STRUCTURAL_COVARIATION`, limitato alla misura di co-variazione osservata fra i 18 campi dell'ispettore v2 sui 416 layer factory OS 1.01.** Nessuna semantica, causalità, unità o scrivibilità.

## Risultato

Su 306 coppie dirette, con una metrica robusta alla cardinalità (**purezza condizionata** `P(a)·max_b P(b|a)`, filtrata per supporto) sopravvive **una sola dipendenza forte**:

| Sorgente | Target | Purezza | MI normalizzata | Layer | Valori sorgente | Supporto min/mediano |
|---|---|---:|---:|---:|---:|---|
| `dsp1_function_selector_candidate` | `structure.dsp_algorithm_selector` | 0,9928 | 0,9842 | 416 | 20 | 3 / 13 |

Nessuna coppia è **deterministica** in senso stretto (nessun `source_determines_target`). Altre coppie mostrano purezza alta ma con sorgenti ad alta cardinalità (es. `fun1_input_a_candidate → fun1_function_candidate`, 0,9685; `keymap_id_candidate → lfo1_phase_candidate`, 0,925): la purezza può essere gonfiata da valori con pochissime osservazioni, quindi **non** sono riportate come forti. Il filtro di supporto scarta le sorgenti con più di 32 valori distinti o con meno di 3 osservazioni per valore.

Lettura strutturale, senza semantica: il selettore DSP1 è fortemente **vincolato dall'algoritmo DSP** — nel corpus factory i codici DSP1 legali dipendono dall'algoritmo selezionato. È un'indicazione di dipendenza del dominio, non una prova di tipo, validità o causalità.

## Interpretazione e limiti

- La co-variazione osservata **non** dimostra causalità, né consumer, né scrivibilità: indica solo che la distribuzione di un campo cambia con l'altro sui dati factory 1.01.
- La mutua informazione grezza è dominata dai campi ad alta cardinalità: per questo la conclusione si basa sulla purezza condizionata con filtro di supporto. Il metodo e la soglia (≥ 0,99, ≤ 32 valori, ≥ 3 osservazioni) sono dichiarati e riproducibili.
- Dati factory **OS 1.01**; nulla è attestato su runtime, audio, firmware installato, OS 2.02 o Program utente.
- Allowlist invariata, 0 writable. Nessun hardware, MIDI, audio, emulatore o installazione.

## Riproduzione

`python coordination/coordinator-results/C-PC1X-085/covariation_audit.py`

Verifica gli hash degli input, estrae i 416 layer con gli stessi strumenti di C-PC1X-084, calcola su ogni coppia diretta purezza, mutua informazione (grezza e normalizzata) e supporto, e ripete l'estrazione per determinismo. Fallisce su hash errato o estrazione non deterministica. Output dettagliato `covariation.json` `local_only`; in Git solo aggregati, conteggi e hash.
