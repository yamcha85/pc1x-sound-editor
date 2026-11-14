# Consegne degli agenti

Ogni task dispone di una sottocartella con:

- `REPORT.md` — descrizione comprensibile, metodologia riproducibile, risultati effettivi, limiti, interpretazioni non dimostrate.
- `manifest.json` — identificativo task, data, ambiente, file con SHA-256, dimensioni, posizione/visibilità, risultati dei diff e livello di evidenza.
- Altri artefatti **consentiti**, per esempio screenshot non sensibili, dati estratti redatti, script read-only o tabelle.

Esempio di scheletro `manifest.json`:

```json
{
  "task_id": "PC1X-001",
  "evidence_tier": "EDITOR_PC2",
  "hardware_tested": false,
  "firmware_modified": false,
  "status": "submitted",
  "samples": [
    {
      "name": "baseline",
      "sha256": "<64 caratteri esadecimali calcolati>",
      "bytes": 82752,
      "storage": "local_only",
      "path_or_url": "<percorso o URL reale>"
    }
  ],
  "diffs": [],
  "limitations": ["I raw proprietary files are not available in Git."]
}
```

Mai scrivere hash inventati o usare `storage: git` per un file che non compare sul branch. Conservare link a commit o PR nella conclusione.
