# PC1X-165 — Separare parser sintetico e guardie del catalogo dalla UI

**Esecutore:** PC1X Next · **Priorità:** P2 · **Stato iniziale:** pending.

## Risultato funzionale e partenza

Integrare soltanto i componenti riutilizzabili della review C-PC1X-081, senza riprendere la UI sintetica di PC1X-054 e senza dichiarare completata la navigazione reale richiesta da quel task. Base `7bde4ed`; sorgente da consultare, non da fondere interamente: `ac0dacd`, branch `codex/pc1x-054`. Leggere `coordination/reviews/PC1X-054.md`, il contratto `coordination/coordinator-results/C-PC1X-060/semantic-dependencies.synthetic.json` e gli attuali `ParameterCatalog.kt`/test.

Dipendenza C-PC1X-081 completata. Non richiede firmware, file SysEx, hardware o dispositivi.

## Lavoro consentito

1. Selezionare il solo parser del grafo sintetico e le guardie di `ParameterCatalog` compatibili con il main corrente. Rinominare il componente, se necessario, per non presentarlo come contratto dei parametri reali.
2. Mantenere `StrictProposalJson`, controlli esatti dei tipi, ID univoci e limitati al namespace sintetico, riferimenti esistenti, assenza di cicli, domini coerenti, scenari blocked e `editable=false`.
3. Non modificare `ParameterCatalogPanel.kt`, gli asset ordinari dell'app, il catalogo dei 56 ID o il contratto C-PC1X-060. Nessun nodo `synthetic.*` nella UI, nessun mapping verso ID reali e nessun nuovo algoritmo/categoria.
4. Collocare fixture e test nel modulo Android, senza riferimenti `../../coordination` o altri percorsi dipendenti dal layout del checkout. Conservare un caso positivo e i negativi del ramo: OS/tipo/policy incoerenti, duplicati, riferimento mancante, ciclo, editing/capability vera e dominio numerico duplicato.
5. Manifest con convenzione newline/hash esplicita; nessun APK o fixture privata committata.

## Accettazione, budget e arresto

Accettazione limitata a parser sintetico e validazione catalogo: test JVM e build Android passano, nessun controllo editing/export/TX abilitato e nessuna modifica UI osservabile. Se l'estrazione richiede cambiare UI o semantica del contratto, fermarsi e segnalare il singolo conflitto; non ampliare a navigazione reale, ricerca firmware o chiusura di PC1X-054.

Branch separato `codex/pc1x-165`; una sola consegna con `REPORT.md`, `manifest.json`, test mirati e `python tools/run_task_checks.py` sul commit sorgente. Stato `submitted`; review e merge spettano al coordinatore. Nessuna prova fisica, installazione o emulatore automatico.
