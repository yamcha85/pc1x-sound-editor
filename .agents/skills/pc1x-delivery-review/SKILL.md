---
name: PC1X review e consegna
description: Usare per revisionare o consegnare un task PC1X con evidenze, gate e limiti verificabili.
---

# Review e consegna PC1X

1. Leggere `AGENTS.md` e la scheda pertinente; per review seguire anche `coordination/COORDINATOR.md`. Controllare separatamente sorgente, submission, baseline, diff e lavoro concorrente.
2. Verificare manifest e disponibilità degli artefatti applicando le convenzioni di hash dichiarate; distinguere controlli ripetuti, risultati riportati e prove non disponibili. Non pubblicare contenuti `local_only`.
3. Dopo il commit sorgente usare una volta `python tools/run_task_checks.py`; l'opzione `--base <SHA-inizio-task>` consente di saltare soltanto Android per diff documentali/di coda. Leggere riepilogo e, solo se fallisce, il log pertinente. Ripetere il gate se cambia il codice; eseguire a parte le prove specifiche della scheda.
4. Non equiparare build a prove su emulatore o hardware; CI non verificata non è PASS. Rispettare le autorizzazioni e i campi read-only.
5. Registrare SHA testato, esiti e limiti in report e manifest, aggiornare esclusivamente gli stati consentiti dal ruolo e ricontrollare il remoto prima della pubblicazione. Solo il coordinatore accetta una consegna PC1X Next.
