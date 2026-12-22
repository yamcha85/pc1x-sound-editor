# PC1X-187 — Ricetta v0.2 con lo stesso parametro su layer distinti

Owner PC1X Next · P1 · base `11dedceb652c5dfe5801006da74b3e880028293d`. Dipendenze PC1X-185/186 accepted in self-review.

## Risultato e perimetro

La preview v0.2 rifiuta lo stesso ID anche su layer distinti, impedendo ricette multilayer. Consentire ID ripetuti solo per coppie `(id, layer_index)` distinte; duplicati della stessa coppia restano invalidi. Conservare il rifiuto duplicati ID v0.1. Nessuna modifica a codec, allowlist, schemi, staging, applicazione o trasporto. Le ricette restano research-only e non applicabili.

Usare catalogo e fixture sintetiche disponibili; nessun Program reale, dispositivo o prova fisica. Verificare che preview e rapporto JSON conservino ogni layer, compresi binding valido e mismatch, che il duplicato stessa coppia sia rifiutato, v0.1 invariato e `canApply=false`. Controllare che campi raw/valori non entrino nel rapporto. Il riferimento al frame dimostra solo identità binaria, non semantica o editabilità.

Budget: un incremento limitato al parser e test, massimo due iterazioni correttive; fermarsi e registrare il blocco se non riproducibile con fixture o gate. Eseguire `python tools/run_task_checks.py --base 11dedceb652c5dfe5801006da74b3e880028293d` dopo commit; gate completo Android richiesto. Report e manifest in `coordination/results/PC1X-187/`, decisione in `coordination/reviews/PC1X-187.md`, self-review esplicita, senza dichiarare verifiche non eseguite. Nessuna autorizzazione hardware.
