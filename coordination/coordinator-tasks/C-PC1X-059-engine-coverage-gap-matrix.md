# C-PC1X-059 — Matrice di copertura profonda del motore sonoro (P0, coordinatore)

## Scopo
Produrre un inventario **per famiglia e sottosistema** dei parametri realmente documentati, candidati e ancora ignoti della PC1X. Non confondere i 56 campi binari candidati con la copertura totale del motore. Non duplicare PC1X-047: usare il suo inventario come baseline e approfondire lacune e dipendenze.

## Input obbligatori
Missione V3; output PC1X-047 e C-PC1X-053/057/058; registro/atlante parametri e fonti già presenti; manuali utilizzabili legalmente. Annotare versione OS e origine per ogni affermazione.

## Deliverable
1. `coordination/coordinator-results/C-PC1X-059/coverage-matrix.json`: famiglie Program, layer, keymap, algoritmo/DSP, filtri, envelope, LFO, modulazione, amp, FX, controller e routing; per ciascuna: numero di candidati, evidenza PC1X diretta/PC2/firmware/documentazione, accesso read-only/write-verified/unknown, dipendenze, lacune e priorità.
2. `GAP-ANALYSIS.md`: differenza tra parametri UI generici e veri parametri per-layer/algoritmo; mappa di priorità P0/P1/P2 e criteri per chiudere ciascuna lacuna.
3. Validatore statico Python su JSON: schema coerente, famiglie uniche, riferimenti tracciabili, nessun writable senza evidenza OS1.01 verificata; test sintetici positivi/negativi.
4. REPORT.md e manifest con test eseguiti, commit, limiti.

## Criteri di accettazione
Nessun conteggio inventato; unknown esplicito; 0/56 resta non scrivibile; nessun dato proprietario. Non implementare UI né prove hardware.
