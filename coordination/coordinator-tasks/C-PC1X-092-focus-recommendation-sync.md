# C-PC1X-092 — Riallineare il focus P0 alle consegne FX

## Obiettivo

Aggiornare `coordination/PRODUCT-FOCUS-RECOMMENDATIONS.md`, senza duplicare report o modificare codice, per distinguere le proposte già realizzate da quelle ancora parziali o bloccate. Il documento è un riferimento per scegliere il prossimo lavoro, non una seconda coda.

## Fonti e dipendenze

- Base task: `1cc8144c2be82778c855b4c936231d956f81a724`.
- PC1X-168 accepted: validatore DSP consultivo; PC1X-173/174 accepted: pannello FX reference-only per Program importato; PC1X-175 accepted: sola meccanica sintetica; PC1X-176 accepted: proiezione raw dei 56 candidati read-only.
- C-PC1X-091 done con `NO_GO_OS101_ROOTED_TRACE_LIMIT`: il consumer OS 1.01 tag 0x20 non è chiuso.
- PC1X-098/099 restano blocked per la decisione dell'utente; non riaprirli né inferire autorizzazione.

## Metodo e criteri

1. Verificare i risultati citati e gli stati nelle due code.
2. Aggiornare solo la raccomandazione P0 pertinente: segnare come consegnati UI reference-only e validatore consultivo, qualificare PC1X-175 come test sintetico e PC1X-176 come read-only; mantenere espliciti i limiti runtime/device e 0 campi scrivibili.
3. Segnalare che l'audit OS 1.01 è NO-GO e che la modifica applicativa resta sospesa; non trasformare la raccomandazione in piano di prove o task aggiuntivi.
4. Verificare link e claim; preservare il resto del documento e le code non coinvolte.

Accettazione: testo breve, riferimenti ai report esistenti, nessuna nuova asserzione tecnica oltre alle fonti, nessuna duplicazione dei risultati, nessuna modifica a serializer, allowlist, UI, task PC1X Next o autorizzazioni.

## Consegna

Modificare il solo file di raccomandazioni e aggiungere report/manifest in `coordination/coordinator-results/C-PC1X-092/`. Eseguire validazione Markdown/JSON, test della coda coordinatore e il gate metadata-only con `python tools/run_task_checks.py --base 1cc8144c2be82778c855b4c936231d956f81a724`. Completare come self-review, non indipendente.
