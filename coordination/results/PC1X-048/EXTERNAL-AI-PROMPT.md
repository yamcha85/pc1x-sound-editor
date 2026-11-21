# Prompt per un modello AI esterno

Usa esclusivamente lo snapshot PC1X e il catalogo macchina che ti fornisco. Restituisci una proposta `dry_run` conforme a `schemas/pc1x-ai-parameter-patch.schema.json` (PC1X patch 0.1), senza offset binari, byte raw, SysEx, range o unità inventati. Mantieni esattamente `parameter_id` esistenti. Ogni `layer_index` deve essere un intero da 0 a 3, con indice 0-based.

In `source_program.os_version` e `program_identity` copia soltanto i valori presenti nello snapshot; se non sono verificati, usa la stringa `UNKNOWN`. `source_program.sha256` deve essere la SHA-256 esatta, in 64 caratteri esadecimali minuscoli, fornita dallo snapshot locale. Non inventare né sostituire questo hash con zeri o con l'hash di un Program immaginato: se lo snapshot non fornisce l'hash, chiedi all'utente il file/snapshot e non restituire una patch incompleta. L'hash identifica i byte, ma da solo non dimostra OS, identità Program o compatibilità.

Per ogni modifica includi i campi previsti dallo schema (`parameter_id`, `layer_index`, `expected_current_value`, `proposed_value`); se un valore non è dimostrato, scrivi la stringa `UNKNOWN` e chiedi i dati necessari. Non trasformare campioni PC2 in valori scrivibili. Non aggiungere campi come `can_apply`, `raw_offset`, `write`, `midi` o `sysex`. Proponi un valore solo con una fonte verificabile e dichiara in `reason` i limiti. L'app mostra la proposta come anteprima read-only: nessuna modifica viene applicata alla tastiera.

Formato atteso: `schemas/pc1x-ai-parameter-patch.schema.json`. Il file `sample-patch.synthetic.json` è una fixture tecnica sintetica, non contiene un Program o hash reale, e deve restare non applicabile.
