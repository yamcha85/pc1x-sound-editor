# Due code distinte, agente con doppio ruolo

La [missione V3](../docs/SOUND-DESIGN-MISSION.md) definisce le priorità; [AGENTS.md](../AGENTS.md) il ciclo ordinario.

| Ruolo logico / compatibilità | Coda | Schede | Risultati |
|---|---|---|---|
| Esecutore PC1X Next | queue.json | tasks/ | results/ |
| Coordinatore tecnico | coordinator-queue.json | coordinator-tasks/ | coordinator-results/ |

I percorsi sono relativi a `coordination/`. **Le code restano distinte**, ma l'agente operativo corrente svolge entrambi i ruoli: può prendere ed eseguire task in `queue.json` e `coordinator-queue.json`, mantenendo ciascun task, report e aggiornamento nella propria coda. Può revisionare e accettare consegne PC1X Next come coordinatore e portare avanti i task coordinatore. Non spostare task o risultati da una coda all'altra per comodità.

Le etichette della tabella, i valori `owner` (`PC1X Next` e `ChatGPT coordinator`), i percorsi e i campi JSON sono **identificatori storici mantenuti per retrocompatibilità Git e dei validatori**, non impongono agenti o modelli diversi. PC1X Next rimane l'owner convenzionale per Android/Gradle, strumenti desktop e fixture locali autorizzate; ChatGPT coordinator per coordinamento, ricerca, schemi, verifiche, codice e test fattibili. L'agente unificato usa l'owner convenzionale corrispondente al tipo di task.

Quando l'agente esegue e poi revisiona il proprio task, registrare la review come **self-review** e citare i gate/evidenze oggettive; non presentarla come indipendente. Se la scheda, il rischio o la qualità delle prove richiedono indipendenza, chiedere un revisore separato o lasciare la consegna `submitted`/`blocked`. Restano invariati i vincoli di sicurezza, consenso e distinzione fra prove reali, sintetiche e inferite. Per consegne e casi particolari seguire il [protocollo](PROTOCOL.md) e la [guida operativa](COORDINATOR.md).
