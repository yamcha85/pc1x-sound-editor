# C-PC1X-096 — Consolidamento Git e PR 90

Owner ChatGPT coordinator · P0 · base locale `71c38227c3c38597b198ce0780e43f384ae73991`, main remoto iniziale `3b7975cfcf26ff1257ef78844287fa892bd12179`, ramo PR corretto `e2296d1bb76618946d2c16c62150005acc800151`. Dipendenze PC1X-168/189/190 accettate in self-review.

## Obiettivo
Conservare e integrare le storie senza reset, force-push o perdita di report. La PR #90 e la consegna locale usano lo stesso ID PC1X-168: mantenere attivo il report locale, conservare copie fedeli degli originali PR con riferimento al commit e qualificare il manifest storico, e mantenere il planner locale PC1X-190. Integrare la correzione della PR senza duplicare la tabella dei margini e armonizzare `unknown` per algoritmo non coperto. Nessuna modifica a allowlist, codec o operazioni hardware.

## Controlli e arresto
Verificare storia da pubblicare per file protetti e segreti, scostamenti manifest rispetto a oggetti storici, confronto con main/PR remoti, test dei due classificatori con corpus locale fissato, casi avversi e 203 combinazioni. Gate completo su commit di merge `python tools/run_task_checks.py --base 71c38227c3c38597b198ce0780e43f384ae73991`; report e manifest, self-review esplicita, CI e HEAD ricontrollati prima dell'eventuale integrazione in main. Non considerare test Android build come prova su tablet. Un merge controllato e massimo due cicli correttivi; fermarsi su dati protetti, divergenza non riconciliabile o gate fallito. Pubblicare solo artefatti ammessi; non chiudere PR se non effettivamente integrata.
