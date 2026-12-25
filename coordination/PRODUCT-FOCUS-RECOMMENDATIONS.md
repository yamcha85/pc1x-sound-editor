# Raccomandazioni per le prossime attività

Revisione esterna del coordinamento, 2026-12-21. Proposte da valutare e trasformare in task nelle code esistenti, evitando duplicazioni. Non costituiscono autorizzazione alla scrittura o a prove fisiche.

## P0 — Primo editor concretamente utilizzabile

1. **Consegnato in forma reference-only (PC1X-173/174):** UI per i punti osservati Mix Chorus, Reverb Time e selettore FX-A, con contesto, provenienza, valori sconosciuti e limiti. I test decoder/UI sintetici e il build APK passano; UI runtime su tablet/emulatore non verificata. Non duplicare l'integrazione e non promuovere i punti a impostazioni sonore verificate.
2. **Parziale e sospeso:** PC1X-175 verifica solo la meccanica di mutazione/round-trip su fixture sintetiche per Mix Chorus; non implementa un serializer applicativo né abilita un Program reale. PC1X-098 resta sospeso in attesa della decisione dell'utente; PC1X-099 è bloccato a valle. Non procedere con writer, export operativo o MIDI finché il task non venga esplicitamente riaperto e le prove per il campo siano sufficienti.
3. **Consegnato in forma consultiva (PC1X-168):** il validatore distingue combinazioni osservate, non osservate e sconosciute; l'assenza statistica non è incompatibilità. L'algoritmo 4 resta a supporto debole; non duplicare il validatore e nessuna regola bloccante senza prova indipendente.

## P1 — Ricerca mirata

4. **Localizzazione compatta strutturale:** PC1X-166/172 aggiungono i 17 mapping AmpEnv/Env Control lasciati aperti da C-PC1X-089; la riconciliazione C-PC1X-090 porta a 56/56 ID con una regola di localizzazione nel corpus factory, non a 56 campi semanticamente noti o sempre presenti. Non ripetere la ricerca dei tag. Restano UNKNOWN semantica, dominio, comportamento runtime, compatibilità e scrivibilità. Per 0x20, C-PC1X-091 ha ottenuto tre ancore OS 1.01 univoche ma il trace rooted ha raggiunto il budget di 80 posizioni: NO-GO, consumer non verificato e nessun follow-up oltre il limite. Per Release1, PC1X-121/178 hanno riprodotto il prefisso Note On e non hanno trovato accessi distinti nelle 11 o 16 istruzioni aggiuntive, secondo la traccia, fino allo stop già ancorato; non continuare la stessa radice senza un nuovo ancoraggio indipendente. Riutilizzare i limiti e i prossimi passi di PC1X-115/118/120 e il NO-GO PC1X-140, senza attribuzioni per analogia PC2.
5. Definire una ricetta di timbro originale come obiettivo musicale e piano strutturato, indicando ogni parametro non ancora verificato. Non dichiarare un Program originale funzionante senza evidenza.

## Metodo e metriche

Privilegiare circa 70% delle attività su funzionalità e verifiche che sbloccano l'editor, 30% su ricerca mirata (orientamento, non quota rigida). Misurare separatamente campi localizzati, semanticamente verificati, domini verificati, campi autorizzati alla modifica e funzionalità UI realmente testate; non usare il numero di task come misura di copertura. Conservare gate, manifest, limiti e distinzione self-review/review indipendente. Per ogni nuova ricerca esplicitare quale funzionalità sblocca e un criterio di arresto. Nessuna prova fisica, installazione, flash, MIDI outbound o pubblicazione di dati proprietari senza consenso e vincoli già stabiliti.
