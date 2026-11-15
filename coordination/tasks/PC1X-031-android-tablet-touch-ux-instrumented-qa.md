# PC1X-031 — QA touch-first della app Android canonica su emulatore tablet

**Priorità 1 · dipendenze: PC1X-022, PC1X-026, PC1X-029, PC1X-030 (accepted).**

## Obiettivo
Verificare con test strumentali **eseguiti** che la app canonica `it.giuseppe.pc1xcontrol` sia utilizzabile su un tablet Android in landscape e portrait, senza connessione MIDI, usando dati sintetici. Il viewer Windows non è il prodotto.

## Attività
1. Usare un AVD con profilo tablet e risoluzioni/densità dichiarate; avviare l'Activity canonica. Documentare versione API, dimensioni schermo, orientamento, configurazione e comandi di riproduzione.
2. Eseguire test Compose/UI di navigazione touch del browser Program, Layer, parametri, diff, cronologia, undo/redo e persistenza offline **dove effettivamente disponibili**. Non simulare la presenza di funzionalità inesistenti: segnare esplicitamente le lacune UX e, se possibile, correggere difetti limitati con test di regressione.
3. Verificare rotazione landscape/portrait, overflow/clipping, accessibilità di pulsanti e testo, stato dopo ricreazione Activity e assenza di connessione MIDI al cold-start. Conservare screenshot PNG autentici dell'emulatore (se ottenibili), XML JUnit, log e run CI.
4. Non introdurre accesso USB reale, trasmissione MIDI/SysEx, modifica di dump proprietari, nuove funzionalità Windows o duplicazione di app.

## Accettazione
Test strumentali eseguiti su emulatore **tablet** (non solo compilati), almeno un percorso di navigazione offline in entrambe le orientazioni, screenshot verificabili o motivazione tecnica dell'assenza, evidenza di cold-start senza MIDI, run Actions con XML e report; bug e funzionalità mancanti elencati con severità. Se l'emulatore non è disponibile, `blocked` con log riproducibili. Non dichiarare ergonomia su tablet fisico né compatibilità PC1X reale. REPORT, manifest, commit e aggiornamento queue secondo protocollo.
