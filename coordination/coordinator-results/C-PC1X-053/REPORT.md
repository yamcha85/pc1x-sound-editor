# C-PC1X-053 — Censimento verificabile dell'atlante v0.14

Fonte: `schemas/pc1x-layer-field-atlas-v0.14.json`, letto da main il 2026-11-21. Analisi strutturale via parsing JSON in coordinator, **non** prova hardware.

## Numeri effettivi
- 56 record campo, 56 ID distinti; 58 posizioni byte distinte in un layer di 232 byte. Questi NON rappresentano il totale dei parametri del motore PC1X.
- Raggruppamento euristico per prefisso ID (non tassonomia ufficiale): keymap/stereo 3, filter 7, pitch 6, amp/pad 7, envelope 17, LFO 10, DSP 3, FUN 3; totale 56.
- 0/56 campi abilitati alla scrittura secondo la matrice allowlist corrente; nessun aumento autorizzato.
- I 56 record contengono etichette `DEVICE_PC1X` tra le evidenze, **ma tale etichetta non significa prova di scrittura**: in molti record il testo dice espressamente `not device tested`. Non contare i tier per stimare il progresso.

## Priorità per prove di codifica
1. `keymap_id_candidate`, relativo 162 (byte 452-453 nel layer 1): il report esterno afferma modifica+echo del byte basso 453; manca validazione indipendente dei file e della semantica audio.
2. `filter_coarse_candidate_unverified`, relativo 184 (byte 474 layer 1): report esterno di modifica+echo F4→00; manca validazione indipendente del mapping, scala e resa audio.
3. `stereo_keymap_selector_b_candidate`, relativo 158 (byte 448-449): osservazioni PC2, nessuna scrittura PC1X.

## Gap per contare davvero tutti i parametri
Inventariare distintamente campi Program comuni, per-layer, dipendenti da algoritmo DSP, FX, controller, Setup e risorse ROM. L'atlante attuale è un sottoinsieme di campi candidati per layer, non un catalogo esaustivo. Per ogni nuovo campo richiedere fonte, contesto OS1.01, intervallo/enum, dipendenze e livello di accesso esplicito. Non dedurre PC1X da PC2.

## Controllo CI
Sul commit main `364ead5846016578ff7c3abd7a3637973e481d8c` la query GitHub ha restituito 0 status e 0 workflow PR associati; **assenza di dati non è PASS**. PC1X-041 resta in_progress, PC1X-042/043/044 pending. Nessuna build, suite Python, Gradle o prova fisica eseguita in questo task.
