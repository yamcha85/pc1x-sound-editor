# C-PC1X-011 — avanzamento 2026-11-16

Definiti dodici casi di conformità e invarianti per patch JSON indipendenti dall'AI. Il documento è una specifica di test, non una suite eseguita. Non è stata modificata l'app Android né il validatore esistente. Rimangono da confrontare i codici proposti con quelli reali, produrre fixture sintetiche ed eseguire CI. Nessuna autorizzazione hardware/MIDI, allowlist invariata 0/56.

Fonte: coordination/coordinator-tasks/C-PC1X-011-external-patch-conformance.md

## Avanzamento 16/11 — suite di regressione

Pubblicati 12 test Python offline in `tests/test_external_patch_conformance.py` (commit `8552bd1`). Sono asserzioni del comportamento reale di `tools/validate_pc1x_parameter_patch.py`, con registro sintetico, senza dati proprietari.

Differenze dalla proposta iniziale: EXT-01 e' rifiutato con `no_changes`, non no-op valido; EXT-03 usa `duplicate_target`; EXT-08 usa `expected_value_mismatch`; EXT-09 usa `unexpected_change_keys`; EXT-10 usa `non_dry_run`. EXT-06 verifica il valore non finito, non il range (che resta privo di limiti verificati). EXT-07 controlla `os_unverified`, non una vera compatibilita' algoritmo. EXT-12 copre un oggetto non valido, non ancora JSON malformato o profondita' eccessiva.

**Stato:** test committati ma non ancora attestati da un'esecuzione CI; task resta in_progress. `can_apply=False` e allowlist 0/56; nessuna prova hardware, MIDI o SysEx.
