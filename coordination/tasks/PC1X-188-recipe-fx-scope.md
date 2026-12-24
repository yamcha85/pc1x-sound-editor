# PC1X-188 — Scope Program-common per ricette FX di ricerca

Owner PC1X Next · P1 · base `7ea619665b4ff00fff8e66176ece63ed181d8242`. Dipendenze PC1X-174/185/186/187 accettate in self-review.

## Obiettivo e limiti
La preview usa soltanto il catalogo layer e mostra come ignoti i tre ID FX Program-common già documentati. La v0.2 richiede un indice di layer per ogni riga e non può rappresentare correttamente questi campi. Produrre un contratto di ricetta di ricerca versionato nuovo, con scope esplicito `layer` o `program_common`, `layer_index` richiesto solo per layer e vietato per Program-common; mantenere v0.1/v0.2 invariati. Integrare nella preview gli ID del catalogo FX esistente con contesto e provenienza dichiarati, sempre read-only e senza attribuzione automatica del valore o contesto dispositivo. Per report machine-readable usare versione schema nuova se cambia il contratto; preservare versione precedente.

## Verifica e stop
Usare soltanto asset e fixture sintetiche: testare tutti e tre gli ID, layer corretto, ID ignoto, scope errato, campi mancanti/extra, v0.1/v0.2 invariati, catalogo FX assente o malformato fail-closed, impossibilità di apply, assenza di valori/raw/hash nel report. Nessun codec, allowlist, staging, Program reale, trasmissione o hardware. Un incremento e al massimo due cicli correttivi; se non verificabile mantenere branch e registrare il blocco. Gate completo `python tools/run_task_checks.py --base 7ea619665b4ff00fff8e66176ece63ed181d8242`; report, manifest e self-review esplicita, senza attribuire conferma PC1X.
