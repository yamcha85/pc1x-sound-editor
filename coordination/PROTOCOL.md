# Protocollo operativo PC1X

Riferimento per [AGENTS.md](../AGENTS.md) e [code](DUAL-QUEUE-RULES.md). Non richiede lettura integrale per ogni task.

## Consegna minima
- Riprendere in_progress; altrimenti pending con dipendenze submitted/accepted, salvo requisiti più restrittivi della scheda. Claim con claimed_at_utc.
- REPORT.md: risultato, test realmente eseguiti, limiti o blocco. Per piccoli task bastano poche righe; niente duplicazione del diff.
- manifest.json: artefatti pertinenti e storage (git/local_only); hash e dimensioni quando necessari a riprodurre la prova. Preservare struttura richiesta dai validatori esistenti.
- Aggiornare solo il task pertinente: submitted, oppure blocked con blocking_reason. Il coordinatore decide accepted o correzioni; per i propri task usa gli stati della propria coda. Continuare sui task pronti indipendenti.
- Nuove idee Codex in proposals/, pianificazione a cura del coordinatore. Le code JSON sono la fonte degli stati.

## Date essenziali (entrambe le code)
- `created_at_utc`: creazione del task; `claimed_at_utc`: presa in carico (inizio lavoro).
- `updated_at_utc`: ultimo avanzamento concreto o cambio di stato; non aggiornare per semplice monitoraggio.
- `submitted_at_utc`: consegna Codex; `completed_at_utc`: accettazione Codex o completamento del coordinatore.
- Usare ISO 8601 UTC (es. `2026-11-20T19:30:00Z`), null se non applicabile o ignoto. Non inventare date pregresse; compilare progressivamente al prossimo aggiornamento del task. Conservare le date già note; mantenere `blocking_reason` per i blocchi. Nessun log aggiuntivo obbligatorio.

## Verifiche proporzionate
Documentazione: link, coerenza e JSON se toccato. Codice: test pertinenti e regressioni; Android: build APK e test applicabili prima di integrazione, come da missione. Ricerca binaria: baseline normalizzata, hash, diff integrale, contesto, persistenza e rollback; distinguere PC2, PC1X, OS, sintetico e hardware. Non dichiarare prove non eseguite.
Non pubblicare dati proprietari neppure in release private; conservare local_only e metadati non sensibili. Nessun test fisico, installazione o TX senza consenso specifico.

## Git
Sincronizzare prima del lavoro e ricontrollare HEAD prima del push. Commit coerenti, niente force-push/reset distruttivi o sovrascrittura concorrente. Branch/PR se main protetto o modifica Android non verificabile. In caso di conflitto preservare il lavoro e segnalare il blocco.
