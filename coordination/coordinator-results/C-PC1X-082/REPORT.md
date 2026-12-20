# C-PC1X-082 — Coordinamento più leggero

**Consegnato:** `tools/coordination_snapshot.py` legge entrambe le code e produce una sintesi JSON dei task non conclusi, dipendenze e possibili branch remoti già noti localmente. È read-only: non esegue fetch, claim o modifica di stati. ID duplicati, dipendenze mancanti o cicliche e struttura non valida causano errore, senza output parziale. La corrispondenza dei branch è euristica; ref mancanti o obsoleti non escludono lavoro concorrente né attestano una PR o la disponibilità di un task.

Due skill brevi in `.agents/skills/` concentrano le istruzioni operative per coordinamento e review/consegna. OpenCode le ha rilevate in questa sessione; non sostituiscono `AGENTS.md`, le letture obbligatorie, i controlli o il consenso hardware. `AGENTS.md` indica il comando di sintesi; le code restano le fonti ufficiali.

## Misura e verifiche

- Con le code locali e i ref disponibili durante la prova, la lettura integrale dei due JSON contiene **252.316 byte**; l'output UTF-8 dello snapshot è **2.756 byte**, circa **98,9% in meno di byte trasferiti** per questa specifica consultazione. La sintesi contiene meno informazioni: non sostituisce la lettura della scheda o degli artefatti pertinenti. Dimensioni variabili al variare delle code.
- Lo snapshot ha evidenziato `origin/codex/pc1x-164-android-os101` mentre PC1X-164 su main era `pending`: indizio utile per evitare duplicazioni, non attestazione dello stato effettivo del lavoro.
- Test mirati `python -m unittest tests.test_coordination_snapshot -v`: **5/5 PASS**, inclusi cross-queue, ID duplicati, cicli, dipendenze/queue mancanti e suffissi dei branch.
- Gate su `d12de7953a3eabe968dade45f436000b1ef8293b`: **12/12 PASS**, 508 test Python raccolti, 506 passati e 2 saltati; test JVM e build Android passati. Log locali `%LOCALAPPDATA%/Temp/opencode/pc1x-checks-wox6b11n`. Gli artefatti PC1X-047 rigenerati sono stati ripristinati.
- Dopo l'aggiunta del richiamo documentale in `AGENTS.md`, ripetuti i test delle code: **7/7 PASS**. Nessuna modifica al codice dopo il gate.

## Misurazione dei costi futuri

Non sono stati misurati token, fatture o risparmi economici; i byte non sono token e cache, modello e prezzi incidono sui costi. Per una prova affidabile confrontare task simili prima/dopo, a parità di modello e verifiche, registrando token input/output e cache, costo riportato dal provider, numero di richieste, tempo e correzioni; evitare dati privati. Se i risultati peggiorano o il riepilogo non viene usato, rivedere o rimuovere le skill. Nessun cambio a modelli, billing, gate o configurazione globale.

Nessuna prova hardware, MIDI, installazione, emulatore o esecuzione strumentale; CI non verificata.
