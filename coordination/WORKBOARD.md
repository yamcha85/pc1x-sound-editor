# PC1X — bacheca di lavoro

**Ultimo piano pubblicato: 14 novembre 2026.** Questa è la vista per gli esseri umani; gli stati aggiornati stanno in [queue.json](queue.json).

| Priorità | Task | Obiettivo | Stato iniziale |
| --- | --- | --- | --- |
| 1 | [PC1X-001](tasks/PC1X-001-bit-04-clipping.md) | Capire se un controllo visibile modifica il bit `0x04` del relativo 227 | pending |
| 2 | [PC1X-002](tasks/PC1X-002-dsp2-selector.md) | Calibrare selettore e parametri DSP2 (senza assumere che rel199 sia sempre l'ID) | pending |
| 3 | [PC1X-003](tasks/PC1X-003-dsp1-fourth-function.md) | Verificare una quarta funzione DSP1 dopo salvataggio stabile | pending |

**Come inviare una consegna:** il collaboratore crea `results/<ID>/REPORT.md`, `results/<ID>/manifest.json`, deposita le prove consentite e aggiorna lo stato in `queue.json`.

**Come chiedere una nuova attività:** il coordinatore modifica la coda e pubblica un task file. L'utente può dire semplicemente all'agente: **«Apri il repository PC1X, leggi AGENTS.md e lavora sulla coda.»**

Si prosegue soltanto durante sessioni avviate dall'utente; GitHub non fa lavorare automaticamente i due agenti.
