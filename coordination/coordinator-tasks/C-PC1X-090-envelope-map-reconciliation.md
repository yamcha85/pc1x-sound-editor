# C-PC1X-090 — Riconciliare la mappa compatta AmpEnv/Env Control

## Obiettivo e contesto

Chiarire lo stato attuale dei 17 campi che C-PC1X-089 lasciava senza localizzazione compatta. La successiva consegna PC1X-166 e il port locale PC1X-172 dichiarano una mappa strutturale nei tag 0x20/0x21. Questo task verifica la coerenza dei riferimenti già nel repository, non ripete l'audit firmware e non costituisce una review indipendente completa di PC1X-166/172.

La domanda funzionale è se l'indicatore di copertura debba passare da 39/56 a 56/56 per la sola localizzazione strutturale. Semantica, dominio, comportamento runtime, compatibilità e scrivibilità restano separati e UNKNOWN.

## Prerequisiti e fonti

- Base fissata all'avvio: `903da0fce4a3b857c79e64765026598c6033a977`.
- C-PC1X-088/089 completati; conservare i loro risultati come fotografia storica.
- PC1X-166: branch `origin/codex/pc1x-166`, head `77a840af3f92b84c1c01bc40f730aca560529412`, sorgente testata `23ac19ef4d3d4427a00678c4ebd5d64cc556eaa6`.
- PC1X-172: integrazione locale testata `82fc01c4249185fc01657664b555cbef05ad0219`.
- Fonti di verifica: report/manifest PC1X-166 e PC1X-172, report e script C-PC1X-089, `schemas/pc1x-layer-field-atlas-v0.14.json`, `tools/sound_inspection_extended.py`.
- Non richiede firmware, dump o altri input `local_only`; non leggere né acquisire byte raw.

## Metodo delimitato

1. Verificare che i 17 ID aggiunti da PC1X-166/172 coincidano con quelli in `ENVELOPE_FIELDS`, abbiano width 1 e che tag+offset corrisponda alle coordinate dichiarate nell'atlante.
2. Controllare le famiglie: 15 candidati AmpEnv e 2 Env Control. Distinguere coordinate mappate da tag/valori presenti in un particolare layer.
3. Riconciliare l'insieme con le 39 mappe di C-PC1X-089: nessuna sovrapposizione, copertura strutturale risultante 56/56. Riportare la limitazione PC1X-166 per il consumer OS 1.01 del tag 0x20 e mantenere il conteggio 416/416 come risultato riferito alla verifica sorgente PC1X-166/172, non come nuova prova.
4. Aggiornare solo questa scheda, il risultato C-PC1X-090 e la raccomandazione di prodotto pertinente. Non alterare atlante, codice di produzione, allowlist, risultati storici C-PC1X-088/089 o task PC1X Next.

## Criteri e arresto

- PASS documentale se i 17 mapping coincidono con atlante e implementazione, sono disgiunti dalle 39 mappe precedenti e la somma è 56.
- In caso di mismatch, STOP: non correggere coordinate né attribuire tag per analogia; registrare il dettaglio del conflitto senza dati raw.
- Nessuna semantica, unità, dominio, causalità, comportamento audio, compatibilità OS, scrivibilità o capability può essere promossa.
- Budget: un controllo statico di metadati e un passaggio di documentazione. Nessuna scansione, replay, ricerca firmware, hardware, MIDI, audio o emulatore.

## Consegna

`coordination/coordinator-results/C-PC1X-090/REPORT.md` e `manifest.json`; aggiornamento puntuale di `coordination/PRODUCT-FOCUS-RECOMMENDATIONS.md`. Gate locale focused per Markdown/JSON/manifest con `python tools/run_task_checks.py --base 903da0fce4a3b857c79e64765026598c6033a977`. Registrare SHA, esito e limiti. Self-review dichiarata; non presentare il controllo di coerenza come review indipendente di PC1X-166/172.
