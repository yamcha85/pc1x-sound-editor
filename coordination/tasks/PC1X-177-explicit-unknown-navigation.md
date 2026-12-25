# PC1X-177 — Percorso del catalogo con algorithm/block UNKNOWN

Owner PC1X Next. Priorità P1. Base task `fcb4e21d0fa0504c5d7e39c2d583d618a8cca6d9`. Dipendenze accettate PC1X-165 e PC1X-176. Branch di lavoro `codex/pc1x-177-explicit-unknown-navigation`.

## Contesto e obiettivo

PC1X-054 resta blocked: la review PC1X-054 vieta di mescolare i sette esempi `synthetic.*` con i 56 candidati reali e non autorizza mapping semantici. PC1X-165 ha già separato parser sintetico e guardie del catalogo; PC1X-176 mostra i candidati raw read-only. L'attuale breadcrumb mostra identità Program UNKNOWN, layer e famiglia del catalogo, ma tace algoritmo e blocco.

Rendere esplicito il percorso che l'app è in grado di sostenere, mantenendo `Program identity UNKNOWN → layer → algorithm UNKNOWN → block UNKNOWN → catalog family → candidate ID`. Il testo UNKNOWN è informativo, non una selezione o una classificazione. Questo task è un miglioramento separabile di navigazione; non riapre né completa PC1X-054.

## Metodo e limiti

1. Verificare che il catalogo attuale contenga 56 candidati con categorie di catalogo, ma nessun mapping provato che abiliti un algoritmo o un blocco PC1X nel contesto importato.
2. Aggiungere un piccolo modello di presentazione testabile senza Compose. I soli dati dinamici ammessi sono layer, filtro categoria e ID stabile scelto dal catalogo; Program identity, algorithm e block restano hardcoded UNKNOWN.
3. Mostrare chiaramente la distinzione tra family/category di catalogo e block DSP; senza selezione mostrare `candidate not selected`. Non includere nodi sintetici, valori, nuovi contesti, controlli editabili, serializer, export o TX.
4. Aggiungere test JVM per percorso selezionato/non selezionato e layer invalido; aggiornare il test Compose pertinente perché asserisca gli UNKNOWN. Nessun test su emulator/device senza consenso.

Accettazione: browsing path veritiero e stabile, ID dal catalogo, 0/56 editable, nessun cambiamento a dati/semantica/allowlist e nessuna regressione. Se per riempire algorithm/block servono nuove evidenze, mantenerli UNKNOWN e fermarsi.

## Consegna

Codice UI e test in `android/`, report e manifest in `coordination/results/PC1X-177/`, review in `coordination/reviews/PC1X-177.md`. Dopo il commit sorgente eseguire una volta `python tools/run_task_checks.py --base fcb4e21d0fa0504c5d7e39c2d583d618a8cca6d9`; per Android usare solo un `ANDROID_HOME` temporaneo se necessario. Riportare che build/test AndroidTest non equivalgono a esecuzione UI. Self-review esplicita, nessuna dichiarazione indipendente.
