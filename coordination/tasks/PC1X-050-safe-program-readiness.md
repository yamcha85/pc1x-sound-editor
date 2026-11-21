# PC1X-050 — Preparazione import Program originale e backup offline

P1. Dopo PC1X-045, coordinare con PC1X-044 senza duplicarne i due test fisici. Audit dei requisiti per import locale e backup di Program OS1.01, validazione formato/checksum e metadati di destinazione, confronto byte-identico e rollback in dry-run. Mai pubblicare dump proprietari, mai inviare SysEx o scrivere slot, nessuna falsa garanzia di compatibilità. Solo fixture sintetiche e test negativi; documentare gate ancora aperti, report/manifest.

## Consegna
REPORT.md e manifest.json in `coordination/results/PC1X-050/`; evidenza test realmente eseguiti, SHA/commit e limiti. Branch/PR se cambia Android; non rompere main. Stato `submitted` soltanto dopo consegna, accettazione al coordinatore.
