# Due code esclusive

La [missione V3](../docs/SOUND-DESIGN-MISSION.md) definisce le priorità; [AGENTS.md](../AGENTS.md) il ciclo ordinario.

| Ruolo | Coda | Schede | Risultati |
|---|---|---|---|
| Esecutore PC1X Next | queue.json | tasks/ | results/ |
| Coordinatore tecnico | coordinator-queue.json | coordinator-tasks/ | coordinator-results/ |

Percorsi relativi a coordination/. L'esecutore PC1X Next svolge i propri task, aggiorna solo i propri stati in_progress/submitted/blocked, propone nuove attività in proposals/. Il coordinatore tecnico consulta entrambe le code, pianifica e revisiona le consegne PC1X Next (accepted o richiesta correzioni), esegue i propri incarichi. Nessun agente duplica il lavoro dell'altro; L'esecutore PC1X Next non modifica la coda o i risultati del coordinatore.

PC1X Next: Android/Gradle, strumenti desktop e fixture locali autorizzate. Coordinatore: ricerca, schemi, verifiche, codice e test fattibili con i propri strumenti. Per dettagli su consegne e casi particolari: [protocollo](PROTOCOL.md).

Il ruolo è assegnato dal proprietario e può essere trasferito fra agenti. Nel JSON i nomi storici `PC1X Next` e `ChatGPT coordinator` identificano i ruoli e rispettano i validatori esistenti. Per il subentro e i compiti del coordinatore seguire la [guida operativa](COORDINATOR.md).
