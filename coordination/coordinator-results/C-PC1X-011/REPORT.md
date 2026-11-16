# C-PC1X-011 — avanzamento 2026-11-16

Definiti dodici casi di conformità e invarianti per patch JSON indipendenti dall'AI. Il documento è una specifica di test, non una suite eseguita. Non è stata modificata l'app Android né il validatore esistente. Rimangono da confrontare i codici proposti con quelli reali, produrre fixture sintetiche ed eseguire CI. Nessuna autorizzazione hardware/MIDI, allowlist invariata 0/56.

Fonte: coordination/coordinator-tasks/C-PC1X-011-external-patch-conformance.md

## Avanzamento 16/11 — suite di regressione

Pubblicati 12 test Python offline in `tests/test_external_patch_conformance.py` (commit `8552bd1`). Sono asserzioni del comportamento reale di `tools/validate_pc1x_parameter_patch.py`, con registro sintetico, senza dati proprietari.

Differenze dalla proposta iniziale: EXT-01 e' rifiutato con `no_changes`, non no-op valido; EXT-03 usa `duplicate_target`; EXT-08 usa `expected_value_mismatch`; EXT-09 usa `unexpected_change_keys`; EXT-10 usa `non_dry_run`. EXT-06 verifica il valore non finito, non il range (che resta privo di limiti verificati). EXT-07 controlla `os_unverified`, non una vera compatibilita' algoritmo. EXT-12 copre un oggetto non valido, non ancora JSON malformato o profondita' eccessiva.

**Stato:** test committati ma non ancora attestati da un'esecuzione CI; task resta in_progress. `can_apply=False` e allowlist 0/56; nessuna prova hardware, MIDI o SysEx.

## Avanzamento — rifiuto JSON malformato (16/11)

Il CLI del validatore ora intercetta JSON malformato, UTF-8 non valido, errori di lettura e limiti di ricorsione nel parsing; restituisce un risultato strutturato `invalid_json`, `can_apply=false` ed exit code 2, senza traceback e senza operazioni su PC1X. Aggiunto test subprocess EXT-12 per input malformato. Commit: `4896ac1` (fix), `2c6e05c` (test). Suite ora 13 test definiti; esecuzione locale e CI **non ancora verificate**. La profondità eccessiva e l'atomicità di eventuale staging reale restano fuori dalla prova. Allowlist 0/56.

## Avanzamento — input profondi e UTF-8 non valido (16/11)

Aggiunti due test subprocess EXT-12: JSON con 2000 livelli di annidamento e byte UTF-8 non validi. Entrambi richiedono rifiuto fail-closed (`invalid_json`, `can_apply=false`, exit code 2), senza traceback. Commit `fdf6891bed1d4cfdfab9fbe98b8c6aa513507fa0`. Totale: **15 test definiti**. Non risultano ancora attestati test eseguiti su questa revisione; la query dei workflow legati al commit ha restituito nessuna run, ma copre solo run PR. Rimangono fuori dal test limiti dimensionali dei file e staging atomico reale. Nessuna operazione MIDI; allowlist 0/56.

## CI dedicata alla conformità JSON (16/11)

Creato `.github/workflows/pc1x-external-patch-conformance.yml` (commit `3121e6ec6c935f28c814d83025e9338816815c64`). Il workflow esegue `python -m unittest discover -s tests -p 'test_external_patch_conformance.py' -v` su Python 3.11, con trigger per modifiche al validatore, ai test o al workflow e avvio manuale. Run iniziale `43861585671` osservata **queued**: non equivale a test superati. Le altre CI riuscite non sostituiscono la verifica di questi 15 casi. C-PC1X-011 resta in_progress fino a conclusione e revisione dei risultati. Nessun MIDI/SysEx, hardware o scrittura Program.

## Verifica CI completata (16/11/2026)

GitHub Actions run [43861585671](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43861585671): job `external-patch-conformance` status `completed`, conclusion `success`; step `Validate synthetic external JSON patches (no MIDI)` conclusion `success`. Il workflow esegue la suite di 15 test Python sintetici con unittest. Conformità software verificata per i casi implementati, non equivalenza piena con tutti i codici inizialmente proposti; nessun test Android end-to-end, staging atomico reale, limiti dimensionali o hardware. Allowlist 0/56; nessun MIDI/SysEx.
