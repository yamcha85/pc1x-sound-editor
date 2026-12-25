# Raccomandazioni per le prossime attività

Riferimento operativo aggiornato dopo C-PC1X-096 e PC1X-190. Le code restano la fonte degli stati; i report storici conservano i risultati e i limiti alla data della prova. Nessuna autorizzazione alla scrittura o a prove fisiche.

## P0 — Primo editor concretamente utilizzabile

1. **Riferimenti FX in sola lettura (PC1X-173/174, C-PC1X-096):** UI per i punti osservati Mix Chorus, Reverb Time e selettore FX-A, con contesto, provenienza e limiti. I test sintetici, inclusi test strumentali su emulatore GitHub, sono passati; nessuna verifica della versione corrente su tablet fisico. I riferimenti non dimostrano un dominio generale o la scrittura.
2. **Parziale e sospeso:** PC1X-175 verifica solo la meccanica di mutazione/round-trip su fixture sintetiche per Mix Chorus; non implementa un serializer applicativo né abilita un Program reale. PC1X-098 resta sospeso in attesa della decisione dell'utente; PC1X-099 è bloccato a valle. Non procedere con writer, export operativo o MIDI finché il task non venga esplicitamente riaperto e le prove per il campo siano sufficienti.
3. **DSP consultivo (PC1X-168/189/190, C-PC1X-096):** il classificatore su corpus fissato e il planner con limiti aggregati distinguono ciò che è osservato, assente nel corpus o ignoto. L'assenza non è incompatibilità e l'algoritmo 4 ha supporto debole. La PR #90 e le consegne locali sono state riconciliate conservando le rispettive prove. Nessuna regola bloccante o promozione di capability.

## P1 — Ricerca mirata

4. **Localizzazione compatta strutturale:** PC1X-166/172 aggiungono i 17 mapping AmpEnv/Env Control lasciati aperti da C-PC1X-089; la riconciliazione C-PC1X-090 porta a 56/56 ID con una regola di localizzazione nel corpus factory, non a 56 campi semanticamente noti o sempre presenti. Non ripetere la ricerca dei tag. Restano UNKNOWN semantica, dominio, comportamento runtime, compatibilità e scrivibilità. Per 0x20, C-PC1X-091 ha ottenuto tre ancore OS 1.01 univoche ma il trace rooted ha raggiunto il budget di 80 posizioni: NO-GO, consumer non verificato e nessun follow-up oltre il limite. Per Release1, PC1X-121/178 hanno riprodotto il prefisso Note On e non hanno trovato accessi distinti nelle 11 o 16 istruzioni aggiuntive, secondo la traccia, fino allo stop già ancorato; non continuare la stessa radice senza un nuovo ancoraggio indipendente. Riutilizzare i limiti e i prossimi passi di PC1X-115/118/120 e il NO-GO PC1X-140, senza attribuzioni per analogia PC2.
5. **Ricette di ricerca (PC1X-183–188):** la preview e il rapporto JSON distinguono layer e campi comuni FX, indicano contesto e prove mancanti e restano bloccati per l'applicazione. Non dimostrano che un Program originale sia modificabile o funzionante.

## Primo parametro modificabile: stato e ostacolo

- **Localizzazione:** 56/56 ID hanno una regola strutturale nel corpus; non sono 56 significati o domini verificati.
- **Osservazioni circoscritte:** Mix Chorus ha tre punti dichiarati nella stessa serie (PC1X-157); Reverb Time ha quattro punti dichiarati nella stessa serie (PC1X-159). C-PC1X-095 verifica un readback storico aggiuntivo e il restore per un codice intermedio, ma il valore sul display non fu registrato.
- **Modifica:** la meccanica di PC1X-175 è sintetica. Esiste una prova storica di scrittura/readback e ripristino per un singolo valore FX in un solo Program (C-PC1X-095); non prova una capacità generale. L'allowlist generale resta 0/56.
- **Prossimo ostacolo:** ottenere una corrispondenza indipendente tra valore e codice nel contesto preciso e dimostrare un percorso offline con preservazione e rollback. Se serve una prova fisica, prepararla offline e avviarla solo su richiesta esplicita e con i consensi previsti. Non riaprire automaticamente PC1X-098/099 o Solar Lead.

## Metodo e metriche

Privilegiare circa 70% delle attività su funzionalità e verifiche che sbloccano l'editor, 30% su ricerca mirata (orientamento, non quota rigida). Misurare separatamente campi localizzati, semanticamente verificati, domini verificati, campi autorizzati alla modifica e funzionalità UI realmente testate; non usare il numero di task come misura di copertura. Conservare gate, manifest, limiti e distinzione self-review/review indipendente. Per ogni nuova ricerca esplicitare quale funzionalità sblocca e un criterio di arresto. Nessuna prova fisica, installazione, flash, MIDI outbound o pubblicazione di dati proprietari senza consenso e vincoli già stabiliti.
