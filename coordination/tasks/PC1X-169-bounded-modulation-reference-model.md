# PC1X-169 — Modello numerico offline delimitato LFO e FUN

Owner PC1X Next. Priorità P1. Dipendenze PC1X-128, PC1X-139, C-PC1X-071. Fissare HEAD iniziale.

Audit preliminare dei modelli già presenti; riutilizzare e consolidare solo se manca un'interfaccia eseguibile comune. Implementare funzioni pure per trasformazioni LFO shape20/21 e ADD/SUB saturanti FUN documentate, con contesti e precondizioni espliciti. Separare modello matematico, compilazione e runtime; nessuna frequenza, collegamento voce o fedeltà sonora inferita. Test vettori archiviati, overflow, signedness, exhaustive 16-bit dove utile e controlli negativi. CLI JSON con risultati numerici e UNKNOWN per combinazioni non provate. Non simulare audio né inventare un motore completo. Stop se non emerge delta rispetto ai tool esistenti.

Budget iniziale: un audit mirato, una implementazione e massimo due cicli di correzione; se non basta, documentare blocco e proposta motivata. Riutilizzare strumenti esistenti e snapshot sintetico; non rileggere report non pertinenti. REPORT.md e manifest.json in coordination/results/PC1X-169. Gate python tools/run_task_checks.py --base <SHA-inizio-task>; distinguere self-review da review indipendente. Nessun hardware, MIDI outbound, flash, installazione, modifica dump reali, export operativo, pubblicazione dati proprietari o promozione allowlist.
