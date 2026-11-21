# PC1X-042 — Test contratto semantico su checkout GitHub reale

**Codex P1, dopo PC1X-041**. Supporto mirato al coordinatore per chiudere C-PC1X-050; non cambiare Android e non creare branch se non indispensabile.

Su checkout aggiornato di main, ambiente con `jsonschema`:

1. `python -m unittest discover -s tests -p 'test_pc1x_semantic*.py' -v` (16 test previsti).
2. `python -m tools.validate_pc1x_semantic_document schemas/examples/pc1x-semantic-contract-v1-synthetic.json` (exit 0).
3. Crea in temp un documento JSON sintetico con `capability.writable=true` e controlla exit 1; JSON malformato exit 2.
4. Riporta versione Python/jsonschema, comandi, exit code, log, SHA e anomalie. Correggi solo errori verificati, preservando fail-closed. Non dichiarare PASS se test non eseguiti.
5. Consegna report/manifest in `coordination/results/PC1X-042/` e stato submitted. Il coordinatore userà il risultato per chiudere C-PC1X-050.

Nessun device fisico, MIDI outbound, modifica parametri reali, installazione o pubblicazione dump.
