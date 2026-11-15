# Report C-PC1X-007 — base del registro dei parametri e contratto AI esterna

Consegnati: `schemas/pc1x-parameter-registry.schema.json`, `schemas/pc1x-ai-parameter-patch.schema.json`, `tools/build_pc1x_parameter_registry.py`, `tests/test_pc1x_parameter_registry.py`, `docs/pc1x-parameter-contract.md`. Il generatore legge la matrice di evidenza già presente e rappresenta ogni candidato come read-only; **non genera valori o byte installabili**.

Le patch JSON sono **proposte dry_run**, indipendenti dall'AI che le produce. Non è stato costruito un MCP server, chatbot, synth o serializzatore. Esclusi MIDI, SysEx e hardware reale. Successivo C-PC1X-008: validatore di patch fail-closed. Il risultato è una infrastruttura JSON/schema a sostegno di un editor, non un editor Android già implementato.

I test sono pubblicati e GitHub Actions deve verificarne l'esecuzione sul commit di consegna.
