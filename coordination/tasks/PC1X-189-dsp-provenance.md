# PC1X-189 — Provenienza corretta nel classificatore DSP

Owner PC1X Next · P0 · base `908c722f2dee68cfd3407972de49b24a4919661b`. Dipendenza PC1X-168 accepted in self-review.

## Problema e obiettivo
La funzione pura `classify_dsp_combination` accetta un riepilogo fornito dal chiamante ma in caso osservato scrive `pinned corpus` anche con fixture sintetiche. Rimuovere l'attribuzione non comprovata: la classificazione deve riferirsi al riepilogo fornito senza attribuirgli verifica o identità. Conservare comportamento e dati di supporto, unknown, fail-closed, limiti su OS e byte, read-only e CLI. Il loader di corpus reale continua a verificare pin e aggregati, ma non trattare un campo JSON come attestazione.

## Prove e limite
Test sintetico riproduce la falsa dicitura e verifica output corretto; controllo negativo tupla assente e test replay locale hash-pinned già disponibile. Nessun input reale pubblicato, scrittura, MIDI o promozione. Budget un cambiamento di testo e test, al massimo due cicli correttivi; fermarsi se gate non verificabile. Gate completo `python tools/run_task_checks.py --base 908c722f2dee68cfd3407972de49b24a4919661b`. Report/manifest/review e self-review esplicita, mantenere separata la PR #90 e non sovrascrivere PC1X-168.
