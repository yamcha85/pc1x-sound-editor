# PC1X-168 — Validatore consultivo dei domini DSP osservati

**Esito: accepted in self-review, non indipendente.** La classificazione è consultiva e read-only: non autorizza editing, non promuove capability e non interpreta l’assenza dal corpus come incompatibilità.

## Base e risultato

- Base del task: commit PC1X-167 verificato `350a0982ff23fbde0e54f73e427fe9bfc7bb17de`; claim `bc08b86`; sorgente testata `2f193ced16517b19070a76a28d42cbe9f5123543`.
- Branch: `codex/pc1x-168-dsp-domain-validator-main`; implementazione già esistente riutilizzata senza duplicare il lavoro.
- `tools/inspect_dsp_context_v013.py` ricostruisce le combinazioni algoritmo/DSP1/DSP2 da 416 layer factory PC1X OS 1.01 local-only, controlla i riferimenti locali e gli aggregati C-PC1X-086/087, quindi espone `observed_in_corpus`, `not_observed_in_corpus` o `unknown`.
- La risposta include supporto marginale e congiunto, contesto OS e `editing_authorized: false`. OS non coperto, algoritmo assente e byte non validi restano `unknown`; una tupla mancante è `not_observed_in_corpus`, non incompatibile.
- Algoritmo 4 è presente in 3 layer e viene etichettato `low_sample`. I 56 candidati restano read-only; allowlist invariata a 0 scrivibili.

## Riscontri CLI sul corpus fissato

- `--algorithm 4 --dsp1 23 --dsp2 42 --os 1.01`: `observed_in_corpus`, 3/3 occorrenze, `low_sample`, editing disabilitato.
- La stessa tupla con `--os 2.02`: `unknown`, perché il corpus è OS 1.01.
- `--algorithm 1 --dsp1 2 --dsp2 22 --os 1.01`: `not_observed_in_corpus`, benché entrambi i codici abbiano osservazioni marginali; la risposta dice esplicitamente che non è prova d’incompatibilità.

Nessun firmware, dump Program o riepilogo local-only è stato aggiunto a Git. Non si inferiscono semantica, causalità, compatibilità, range valido di scrittura o comportamento audio.

## Verifiche e limiti

- Test mirati `python -m unittest tests.test_inspect_dsp_domain -q`: **9/9 PASS**, incluso il corpus locale hash-pinned, accordo degli aggregati, tuple osservate/non osservate, algoritmo 4, input invalidi, OS mismatch, guardia sui percorsi e CLI JSON.
- Regressione `python -m unittest tests.test_handoff_v013 -q`: **3/3 PASS**.
- Gate `python tools/run_task_checks.py --base 350a098`: **PASS 12/12**, scope `full`, `dirty=false`, su `2f193ced16517b19070a76a28d42cbe9f5123543`. Python: **527 test, 2 skip**. Android: PASS con SDK locale selezionato tramite `ANDROID_HOME` e `ANDROID_SDK_ROOT` solo per il processo.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-5ocslvsk`. Nessun emulatore/dispositivo, test strumentale, CI, MIDI/SysEx, audio o hardware.
- Self-review, non indipendente. PR/remoto non verificati; branch non pubblicato.
