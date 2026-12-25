# PC1X-172 — Integrare l'ispezione raw Envelope v3 sulla base aggiornata

**Esecutore:** PC1X Next · **Priorità:** P0.

## Obiettivo e base

Portare nella catena locale aggiornata l'incremento read-only dei 17 campi AmpEnv/Env Control, già implementato e accettato sul ramo distinto `origin/codex/pc1x-166` (head `77a840af3f92b84c1c01bc40f730aca560529412`, sorgente testata `23ac19ef4d3d4427a00678c4ebd5d64cc556eaa6`). Quel ramo condivide la base storica `65ff873`, non la base corrente `2bf01e0`; è stato verificato separatamente un follow-up indipendente `APPROVE` sul fix P3.

Base di questo task: fissare l'HEAD locale corrente prima del claim. Dipendenze applicative già accettate: PC1X-143, PC1X-145 e PC1X-164. Preservare inoltre la catena locale PC1X-167/169/171. **Non modificare o pubblicare il ramo remoto PC1X-166** e non usare l'ID PC1X-166 nella coda locale, dove è stato riservato per la mappa hardware storica.

## Lavoro delimitato

1. Verificare manifest e hash degli 11 artefatti Git della consegna sorgente e i tre pin locali PC1X-153, PC1X-063 e PC1X-064 prima di riusare i risultati. Se disponibile, ripetere il suo verificatore aggregato in modalità locale; non emettere firmware, dump o byte raw.
2. Portare solo le modifiche necessarie al report `pc1x-sound-inspection/3`, allo schema v3, al generatore/ispettore, al decoder Android e ai test/guardie del confronto. Escludere le modifiche estranee del ramo sorgente a `AGENTS.md`, code, raccomandazioni e cancellazioni di task 167–169.
3. Riconciliare manualmente le sovrapposizioni, in particolare `tools/inspect_sound.py` e i relativi test, preservando il modello LFO/FUN di PC1X-169 e i report/decoder v1 e v2. Non sovrascrivere codice della base corrente con una cherry-pick cieca.
4. Mantenere i 17 nuovi campi come byte raw e non editabili; semantica, unità, dominio, valori legali, runtime e scrivibilità restano `UNKNOWN`. Conservare le motivazioni canoniche v3, vincolate alla classe del campo, e il rifiuto fail-closed di claim comparativi non attestati.
5. Testare estrazione e schema v3, regressione dei report v1/v2, controlli JVM/Compose disponibili e build Android. Eseguire il gate locale completo `python tools/run_task_checks.py --base <SHA-inizio-task>` sul nuovo HEAD pulito.

## Accettazione e limiti

- L'ispettore esistente rende navigabili 35 campi per layer (18 preesistenti + 17 raw Envelope); il generatore accetta i contesti fissati e rifiuta tag/layout non validi.
- Restano invariati catalogo/allowlist dei 56 ID, serializer, autorizzazioni di scrittura e funzioni MIDI/TX.
- Registrare chiaramente se Compose è stato solo compilato o effettivamente eseguito. Nessun emulatore, dispositivo, test fisico, installazione, audio o MIDI è implicito nel gate.
- Se un conflitto impedisce di preservare le garanzie di PC1X-169 o v1/v2, fermarsi e documentare il blocco invece di degradare i controlli.

Nessuna nuova ricerca firmware, scansione, modifica di dati reali, pubblicazione di contenuti proprietari, prova hardware, scrittura, export installabile o push. Consegna in `coordination/results/PC1X-172/` con report, manifest e self-review esplicita.
