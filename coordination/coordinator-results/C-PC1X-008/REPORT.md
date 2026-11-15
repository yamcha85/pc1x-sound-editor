# Report C-PC1X-008 — validatore patch AI esterne fail-closed

Implementato `tools/validate_pc1x_parameter_patch.py` per proposte `dry_run` indipendenti da ChatGPT, da un provider AI specifico e da un MCP server. Usa il registro evidence-scoped costruito dalla matrice v0.14; controlla schema di base, modello, OS dichiarato, SHA locale opzionale, formato dei valori, id, layer, precondizione expected/current, duplicati, campi raw sconosciuti e permessi. **Nessuna patch può essere applicata** (can_apply=false per ogni input).

Test negativi e positivi nel modulo `tests/test_pc1x_parameter_patch.py`; CI da verificare sul commit. Le prove sono solo software/sintetiche, senza file Program reali, dispositivi, SysEx/MIDI, audio o MCP. Modifiche richiedono validazioni reali di campo/codec prima di progettare apply/serialize.
