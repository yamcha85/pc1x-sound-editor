# Due code esclusive

La [missione V3](../docs/SOUND-DESIGN-MISSION.md) definisce le priorità; [AGENTS.md](../AGENTS.md) il ciclo ordinario.

| Ruolo | Coda | Schede | Risultati |
|---|---|---|---|
| Codex | queue.json | tasks/ | results/ |
| ChatGPT | coordinator-queue.json | coordinator-tasks/ | coordinator-results/ |

Percorsi relativi a coordination/. Codex esegue i propri task, aggiorna solo i propri stati in_progress/submitted/blocked, propone nuove attività in proposals/. ChatGPT consulta entrambe le code, pianifica e revisiona Codex (accepted o richiesta correzioni), esegue i propri incarichi. Nessun agente duplica il lavoro dell'altro; Codex non modifica la coda o i risultati del coordinatore.

Codex: Android/Gradle, strumenti desktop e fixture locali autorizzate. ChatGPT: ricerca, schemi, verifiche, codice e test fattibili con i propri strumenti. Per dettagli su consegne e casi particolari: [protocollo](PROTOCOL.md).
