# Raccomandazioni per le prossime attività

Revisione esterna del coordinamento, 2026-12-21. Proposte da valutare e trasformare in task nelle code esistenti, evitando duplicazioni. Non costituiscono autorizzazione alla scrittura o a prove fisiche.

## P0 — Primo editor concretamente utilizzabile

1. Integrare nella UI reale i punti osservati di Mix Chorus, Reverb Time e selettore FX-A, riusando i decoder esistenti. Mostrare contesto, provenienza, valori sconosciuti e limiti; nessuna interpolazione o promozione automatica. Consegna: schermata tablet, test decoder/UI e build APK.
2. Definire un candidato di modifica offline per un singolo parametro FX già osservato, preferibilmente Mix Chorus nel contesto documentato. Prima verificare identità del Program, integrità, codec e checksum, riproducibilità delle coppie storiche e round-trip byte-identico. Usare fixture sintetiche per eventuali prove di mutazione; nessuna modifica di dump reali, esportazione operativa o MIDI senza autorizzazione specifica. GO solo per le proprietà effettivamente provate; richiedere revisione separata prima di qualsiasi promozione.
3. Trasformare i domini DSP1/DSP2 osservati in un validatore consultivo: distinguere combinazioni osservate, non osservate e sconosciute; non interpretare assenza statistica come incompatibilità. Test su corpus e controlli negativi, evidenziare supporto debole algoritmo 4. Nessuna regola bloccante senza prova indipendente.

## P1 — Ricerca mirata

4. **Localizzazione compatta strutturale:** PC1X-166/172 aggiungono i 17 mapping AmpEnv/Env Control lasciati aperti da C-PC1X-089; la riconciliazione C-PC1X-090 porta a 56/56 ID con una regola di localizzazione nel corpus factory, non a 56 campi semanticamente noti o sempre presenti. Non ripetere la ricerca dei tag. Restano UNKNOWN semantica, dominio, comportamento runtime, compatibilità e scrivibilità; per 0x20 il consumer OS 1.01 non è verificato. Riutilizzare i limiti e i prossimi passi di PC1X-115/118/120 e il NO-GO PC1X-140, senza attribuzioni per analogia PC2.
5. Definire una ricetta di timbro originale come obiettivo musicale e piano strutturato, indicando ogni parametro non ancora verificato. Non dichiarare un Program originale funzionante senza evidenza.

## Metodo e metriche

Privilegiare circa 70% delle attività su funzionalità e verifiche che sbloccano l'editor, 30% su ricerca mirata (orientamento, non quota rigida). Misurare separatamente campi localizzati, semanticamente verificati, domini verificati, campi autorizzati alla modifica e funzionalità UI realmente testate; non usare il numero di task come misura di copertura. Conservare gate, manifest, limiti e distinzione self-review/review indipendente. Per ogni nuova ricerca esplicitare quale funzionalità sblocca e un criterio di arresto. Nessuna prova fisica, installazione, flash, MIDI outbound o pubblicazione di dati proprietari senza consenso e vincoli già stabiliti.
