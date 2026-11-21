# C-PC1X-060 — Grafo semantico e dipendenze per editor typed (P1, coordinatore)

## Scopo
Formalizzare le dipendenze che l'editor deve rispettare tra Program, layer, algoritmo, keymap, blocchi DSP, controller e FX, senza dedurre capacità PC1X da PC2/OS2.02.

## Dipendenze
C-PC1X-059 e contratto C-PC1X-057/058; leggere eventuali schemi esistenti prima di creare nuovi formati.

## Implementazione
Definire JSON additivo versionato per `parameter_id`, `scope`, `requires`, `visible_when`, `editable_when`, `value_type`, `allowed_values`, `unknown_reason`, `evidence_refs`; specificare semantica tri-state true/false/unknown con **unknown = non modificabile**. Costruire esempi sintetici per cambio algoritmo, cambio layer e keymap stereo, senza inventare valori reali. Scrivere validatore Python per cicli, riferimenti assenti, valori non tipizzati, promozione indebita, OS mismatch; test negativi.

## Output
`coordination/coordinator-results/C-PC1X-060/`: schema, esempi, validatore, test, REPORT.md, manifest. Nessuna trasmissione, nessun dato reale proprietario.

## Accettazione
Ogni dipendenza non provata è unknown; la UI può leggere il contratto senza ottenere permessi di scrittura. Nessuna duplicazione del catalogo 56.
