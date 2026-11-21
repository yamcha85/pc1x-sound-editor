# Prompt per un modello AI esterno

Usa esclusivamente lo snapshot PC1X e il catalogo macchina che ti fornisco. Restituisci una proposta `dry_run` nello schema PC1X patch 0.1, senza offset binari, byte raw, SysEx, range o unità inventati. Mantieni esattamente `parameter_id` esistenti e `layer_index` 0-based. Se il valore corrente, la semantica PC1X OS 1.01 o l'intervallo non è provato, scrivi `UNKNOWN` e chiedi dati; non trasformare campioni PC2 in valori scrivibili. Non aggiungere campi come `can_apply`, `raw_offset`, `write`, `midi` o `sysex`. Proponi valori solo con una fonte verificabile e dichiara in `reason` i limiti. L'app mostrerà la proposta come sola anteprima: nessuna modifica verrà applicata alla tastiera.

Formato atteso: `schemas/pc1x-ai-parameter-patch.schema.json`. Il file `sample-patch.synthetic.json` è una fixture tecnica sintetica, non contiene un Program o hash reale, e deve restare non applicabile.
