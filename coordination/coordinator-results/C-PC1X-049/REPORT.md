# C-PC1X-049 — validatore semantico unificato

Aggiunto `tools/validate_pc1x_semantic_document.py` come gate locale unico: verifica JSON Schema Draft 2020-12 e, solo dopo successo strutturale, invarianti cross-field C-PC1X-048. CLI `python -m tools.validate_pc1x_semantic_document schemas/examples/pc1x-semantic-contract-v1-synthetic.json`; exit 0 per documento valido, 1 per invalidità, 2 per errore lettura/parsing o dipendenza mancante. Un documento valido descrive **solo metadati**, non abilita alcuna scrittura PC1X.

Aggiunti cinque test end-to-end sintetici in `tests/test_pc1x_semantic_document.py` per fixture valida, blocco `writable=true`, duplicati, OS mismatch, intervalli invertiti. **Non eseguiti in questa sessione**: non dichiarare CI PASS; resta obbligatoria verifica Python/jsonschema e regressioni. Nessun accesso a device o codice Android; 0/56 writable.

Osservazione: branch Android `codex/pc1x-android-integrated-review` 23 ahead / 17 behind rispetto a main al controllo iniziale; PC1X-041 in_progress, nessun merge. Non sono state accettate le consegne Android in assenza dei gate.
