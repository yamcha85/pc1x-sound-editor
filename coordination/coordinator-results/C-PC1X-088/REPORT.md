# C-PC1X-088 — Localizzabilità dei 56 campi dell'atlante e variabilità/co-variazione

**Esito: `GO_ATLAS_COMPACT_LOCATABILITY`, limitato ai campi localizzabili nella geometria compatta factory OS 1.01.** Nessuna semantica, causalità, unità o scrivibilità.

## Localizzabilità

Dei **56 campi** dell'atlante v0.14, **33 sono localizzabili** nella geometria compatta factory usando le sole regioni già dichiarate (`sound_inspection_extended.BLOCKS` e `inspect_sound.NATIVE_FIELDS`):

- **25** nei blocchi tag 0x40/0x50/0x51/0x52 (keymap A/B, pitch/filter/amp source e depth, selettori DSP1/DSP2, clipping, pad);
- **5** LFO1 nel tag 0x14 (rate/min/max/phase/shape);
- **3** FUN1 nel tag 0x18 (function, input A, input B).

I restanti **23 non sono localizzabili** con le mappature dichiarate e restano un **gap di mappatura**: LFO2 (5), AmpEnv (15: 13 campi di segmento, Natural e loop/count), Env Control (2), stereo enable mask (1). La famiglia AmpEnv era conteggiata erroneamente come 13; il totale dei campi non localizzati resta 23. Non è stata inventata alcuna nuova mappatura.

## Variabilità (33 campi localizzabili, 416 layer)

**Tutti e 33 i campi localizzabili variano**: nessun campo costante. Classi di dominio notevoli:

| Classe | Esempi |
|---|---|
| `tiny` (≤ 4) | `amplification_pad_candidate` (0–3) |
| `small` (≤ 16) | `lfo1_rate_control_candidate` (15 valori; assente in 16 layer) |
| `medium` | `pitch_source1_candidate` (20), `amp_min_depth_candidate` (29), sorgenti/profondità pitch/filter/amp |
| `broad` (> 64) | `keymap_id_candidate` (143, max 999), `filter_coarse_candidate_unverified` (94) |

Estrazione deterministica; conteggi completi nel dettaglio locale.

## Co-variazione (33 campi localizzabili)

Nessuna coppia raggiunge la soglia forte (purezza ≥ 0,99 con supporto). Le coppie affidabili con purezza più alta:

| Sorgente | Target | Purezza | Supporto min |
|---|---|---:|---:|
| `lfo1_phase_candidate` | `amplification_pad_candidate` | 0,9800 | 9 |
| `dsp1_function_selector_candidate` | `amplification_pad_candidate` | 0,9784 | 3 |
| `lfo1_phase_candidate` | `pitch_min_depth_candidate` | 0,9000 | 9 |
| `dsp1_function_selector_candidate` | `pitch_min_depth_candidate` | 0,8918 | 3 |

Nota: `structure.dsp_algorithm_selector` non è un campo dell'atlante (è un campo di estensione), quindi la dipendenza forte DSP1↔algoritmo di C-PC1X-086 **non** ricade in questo insieme. Le coppie sopra possono riflettere cluster di Program e non sono causalità.

## Interpretazione e limiti

- L'analisi **estende la copertura di variabilità da 18 a 33 campi** e quantifica esplicitamente il gap di mappatura (23 campi). Fornisce, per ciascun campo localizzabile, un dominio candidato con supporto — utile all'editor.
- Un campo non localizzabile non è un campo assente dal motore: significa che la mappatura compatta non è ancora dichiarata. La variabilità degli ampenv/LFO2 resta non misurata offline.
- La co-variazione osservata non è causalità; la purezza è una metrica a massimo e può riflettere cluster di Program.
- Dati factory **OS 1.01**; nulla è attestato su runtime, audio, firmware installato, OS 2.02 o Program utente.
- Allowlist invariata, 0 writable. Nessun hardware, MIDI, audio, emulatore o installazione.

## Riproduzione

`python coordination/coordinator-results/C-PC1X-088/atlas_locatability_audit.py`

Verifica gli hash degli input, deriva la mappatura dalle sole regioni dichiarate, estrae i 416 layer compatti, calcola variabilità e co-variazione per i campi localizzabili e ripete l'estrazione per determinismo. Fallisce su hash errato o estrazione non deterministica. Output dettagliato `locatability.json` `local_only`; in Git solo aggregati, conteggi, mappatura dichiarata e hash.
