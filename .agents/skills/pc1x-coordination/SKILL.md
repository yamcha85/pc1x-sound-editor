---
name: PC1X coordinamento
description: Usare per scegliere, assegnare o riprendere task PC1X, verificando code e lavoro concorrente.
---

# Coordinamento PC1X

1. Seguire `AGENTS.md`, missione e regole delle code: questa skill non sostituisce le letture obbligatorie o le responsabilità dei ruoli.
2. Verificare checkout e sincronizzazione, quindi eseguire `python tools/coordination_snapshot.py`. Il comando è read-only e usa solo ref già presenti: fare `git fetch` separatamente quando opportuno.
3. Riprendere l'incarico in corso; altrimenti scegliere per priorità. Leggere scheda, dipendenze e sole fonti pertinenti. Lo snapshot non decide se un task è pronto: verificare i vincoli particolari della scheda.
4. Un branch associato è solo un indizio; controllare SHA, diff, branch e PR effettivi prima di claim o pianificazione. L'assenza di branch non prova che nessuno stia lavorando. Ricontrollare il remoto prima di assegnare un ID e prima di pubblicare: non garantisce esclusione reciproca.
5. Non consultare la coda hardware salvo richiesta esplicita dell'utente. Non includere dump, firmware, file privati o segreti negli output.
