# PC1X — istruzioni operative

Leggi la [missione V3](docs/SOUND-DESIGN-MISSION.md) e le [regole delle due code](coordination/DUAL-QUEUE-RULES.md) a inizio sessione o quando cambiano. Il [protocollo](coordination/PROTOCOL.md) è un riferimento per i casi particolari, non una rilettura obbligatoria per ogni task.

1. Sincronizza main, consulta la tua coda, riprendi in_progress o scegli il primo task pronto per priorità. Leggi solo scheda e fonti pertinenti.
2. Claim, implementa, esegui test pertinenti e consegna report breve + manifest; aggiorna lo stato. Ricontrolla HEAD prima di push. Solo il coordinatore accetta le consegne Codex.
3. Mantieni Android utilizzabile: build e regressioni per cambi applicativi, funzioni incomplete disabilitate, branch separato se non verificabile.
4. Campi non provati read-only; PC2 non prova PC1X. Nessuna scrittura, MIDI outbound, flash, installazione o prova fisica senza consenso specifico. Mai pubblicare dump, firmware, audio proprietari o segreti.

Priorità: editor dei suoni, non performance o AI integrata. Evita lavoro e documentazione duplicati.
