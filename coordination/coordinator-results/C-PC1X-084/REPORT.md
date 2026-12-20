# C-PC1X-084 — Variabilità dei campi candidati nel corpus factory OS 1.01

**Esito: `GO_STRUCTURAL_VARIABILITY`, limitato alla misura di variabilità dei 18 campi dell'ispettore v2 sui 128 Program Primary factory OS 1.01 (416 layer).** Nessuna semantica, unità, scrivibilità o promozione.

## Risultato

Tutti i **18 campi** estratti dall'ispettore v2 sono **presenti e variabili** nel corpus factory: nessun campo costante e nessun campo sempre assente. I campi non sono quindi riempimento fisso: assumono valori dipendenti dal Program/layer nei dati ufficiali.

| Classe di dominio (solo conteggio valori distinti) | Campi |
|---|---|
| `tiny` (≤ 4) | `structure.dsp_algorithm_selector` (3: {1,2,4}), `lfo1_phase_candidate` (4: 0–3) |
| `small` (≤ 16) | `dsp1_clipping_related_byte_candidate` (16: 0–15), `dsp2_function_selector_candidate` (13), `fun1_function_candidate` (14) |
| `medium` (≤ 64) | source1/depth/source2 filtro, Depth Source (19), Depth min/max (49/81→broad), Input A/B FUN1 (40/44), Shape LFO (18), keymap secondaria (41), DSP1 (20) |
| `broad` (> 64) | `keymap_id_candidate` (143, max 999), `filter_source1_depth_candidate` (108), `filter_coarse_candidate_unverified` (94), `filter_max_depth_candidate` (81) |

Dettaglio per campo (presente/assente, valori distinti, min/max, classe):

| Campo | Presenti | Assenti | Valori distinti | Min–Max | Classe |
|---|---:|---:|---:|---|---|
| `structure.dsp_algorithm_selector` | 416 | 0 | 3 | 1–4 | tiny |
| `lfo1_phase_candidate` | 400 | 16 | 4 | 0–3 | tiny |
| `dsp1_clipping_related_byte_candidate` | 416 | 0 | 16 | 0–15 | small |
| `dsp2_function_selector_candidate` | 416 | 0 | 13 | 15–60 | small |
| `fun1_function_candidate` | 413 | 3 | 14 | 1–70 | small |
| `lfo1_shape_candidate` | 400 | 16 | 18 | 0–40 | medium |
| `filter_depth_source_selector_candidate` | 416 | 0 | 19 | 0–253 | medium |
| `dsp1_function_selector_candidate` | 416 | 0 | 20 | 2–61 | medium |
| `filter_source2_candidate` | 416 | 0 | 20 | 0–254 | medium |
| `filter_source1_candidate` | 416 | 0 | 23 | 0–254 | medium |
| `fun1_input_a_candidate` | 413 | 3 | 40 | 0–247 | medium |
| `stereo_keymap_selector_b_candidate` | 416 | 0 | 41 | 0–999 | medium |
| `fun1_input_b_candidate` | 413 | 3 | 44 | 0–254 | medium |
| `filter_min_depth_candidate` | 416 | 0 | 49 | 0–254 | medium |
| `filter_max_depth_candidate` | 416 | 0 | 81 | 0–255 | broad |
| `filter_coarse_candidate_unverified` | 416 | 0 | 94 | 0–255 | broad |
| `filter_source1_depth_candidate` | 416 | 0 | 108 | 0–251 | broad |
| `keymap_id_candidate` | 416 | 0 | 143 | 1–999 | broad |

Osservazioni strutturali, senza attribuzione semantica: il selettore algoritmo DSP prende solo **{1, 2, 4}**; il byte clipping DSP1 copre **0–15**; la fase LFO copre **0–3**; i campi FUN1 e LFO1 sono assenti in una minoranza di layer (16 e 3), coerentemente con presenza condizionata dal blocco. I domini `tiny`/`small` sono compatibili con selettori/enum, quelli `broad` con valori continui o identificatori — è una lettura dei conteggi, non una prova di tipo o unità.

## Interpretazione e limiti

- La variabilità **non** dimostra che un campo sia modificabile via SysEx, né che la sua posizione sia corretta in ogni contesto: un valore che cambia fra Program factory può riflettere un default diverso. Un campo costante avrebbe invece suggerito default condiviso o offset da rivedere; qui non se ne osservano.
- I dati sono i **factory OS 1.01**; nulla è attestato su runtime, audio, firmware installato, OS 2.02 o Program utente.
- La classe di dominio è solo un conteggio di valori distinti su 416 layer: non è un range valido, un'enumerazione verificata o un'unità.
- Nessun valore è promosso: allowlist invariata, 0 writable. Nessun hardware, MIDI, audio, emulatore o installazione.

## Correzione di supporto

Il gate ha esposto un difetto latente di `tools/coordination_snapshot.py` (C-PC1X-082) su Windows: l'output era codificato con la code page locale, quindi non decodificabile con UTF-8 in sottoprocesso quando un titolo contiene caratteri non ASCII. Il tool ora emette JSON ASCII-safe (`ensure_ascii=True`), indipendente dalla code page; `tests/test_coordination_snapshot` torna 5/5. Non cambia contenuto né informazione del riepilogo.

## Riproduzione

`python coordination/coordinator-results/C-PC1X-084/variability_audit.py`

Verifica gli hash di `%LOCALAPPDATA%/Pc1xResearch/PC1X-153/firmware.bin` e `%LOCALAPPDATA%/Pc1xResearch/PC1X-064/object-provenance-final.json`, estrae i 128 record Primary con `primary_records`, i campi con `catalog_fields(extended=True)` e `sound_inspection_extended.FIELDS` via `compact_layers(extended=True)`, e ripete l'estrazione per determinismo. Fallisce su hash errato, conteggio Program/layer inatteso o estrazione non deterministica. L'output dettagliato `variability.json` resta `local_only`; in Git solo aggregati, conteggi e hash.
