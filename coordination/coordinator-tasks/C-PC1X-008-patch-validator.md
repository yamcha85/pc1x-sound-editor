# C-PC1X-008 — validatore fail-closed delle patch da AI esterne

**Owner esclusivo ChatGPT coordinatore · PENDING, dipende da C-PC1X-007.**

Implementare un validatore Python offline per `schemas/pc1x-ai-parameter-patch.schema.json` confrontando la proposta con `tools/build_pc1x_parameter_registry.py` e con snapshot PC1X solo fittizi/sintetici nei test. Requisiti: modello/versione, SHA acquisizione, ID validi, layer compatibile, duplicati, precondizione expected_current_value, format, no raw offset, no permission escalation, no fake OS, rifiuto di qualunque patch di scrittura mentre allowlist vuota. Struttura risultati con errori per campo. Nessun SysEx, API server, MIDI. Report e CI.
