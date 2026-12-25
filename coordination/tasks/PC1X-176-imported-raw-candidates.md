# PC1X-176 — Valori raw candidati del Program importato nel catalogo parametri

**Esecutore:** PC1X Next · **Priorità:** P0 (ispezione dei parametri nell'editor).

## Obiettivo e contesto

Collegare la sessione locale del Program importato al catalogo Android dei 56 candidati, così il dettaglio di un campo mostri i byte raw letti dalle coordinate candidate già dichiarate. Oggi `ParameterCatalogPanel` riporta sempre il valore corrente UNKNOWN, mentre l'import read-only del Program è in un'altra sezione.

Il catalogo ha 56 candidati, tutti read-only; le coordinate sono candidate e la relativa geometria è quella espansa già consumata dal decoder. L'import accetta solo il formato osservato supportato e verifica il frame/checksum, ma non autentica Program, modello o OS né stabilisce il comportamento PC1X. I byte mostrati non sono valori semantici, intervalli o prove di scrivibilità.

## Prerequisiti e base

- Dipendenze accettate: PC1X-018 (sessione offline d'import) e PC1X-036 (catalogo Android).
- Base task: `eb40e636c876ec6b069d17134a7782a35cbc25a0`.
- Riusare `ResearchProgramImport`, `OfflineEditSession`, `ResearchProgramCodec` e `ParameterCatalog`; non duplicare codec o catalogo.
- Le prove nuove devono usare frame sintetici in memoria. Non leggere, modificare o includere fixture/dump privati.

## Lavoro

1. Esporre dal Program importato solo un accesso read-only ai byte del body originale già validato. Non leggere il draft, non mutare il frame e non aggiungere serializer/export/TX.
2. Nel dettaglio del candidato selezionato mostrare i byte separati, in esadecimale, ai suoi offset body candidati per il layer selezionato. Gli array del catalogo possono ripetere una coordinata (per esempio un candidato width 1): verificare i distinti indirizzi rispetto a width/geometria e leggere ogni indirizzo una sola volta, mantenendo visibili le coordinate dichiarate. Mostrare stato `CANDIDATE RAW`; non aggregare byte multi-byte in un intero né applicare label/unità/range semantici.
3. Riconoscere il Program solo come file locale importato con checksum osservato valido. Lasciare modello, OS e identità/autenticità `UNKNOWN`. Senza Program importato mantenere lo stato UNKNOWN corrente.
4. Fallire chiuso: se offset, larghezza, layer o copertura del body non concordano con la geometria già dichiarata o con i layer presenti, mostrare UNKNOWN/motivo e non tentare offset alternativi. Nessun campo diventa modificabile.
5. Aggiornare solo UI/modello/test strettamente necessari; non cambiare atlante, matrice allowlist, semantica del catalogo, limiti dell'import o codec di scrittura.

## Criteri osservabili e verifiche

- Fixture sintetiche positive: per tutti i candidati dei quattro layer, i byte visualizzati corrispondono agli indirizzi body distinti dichiarati e alla width candidata; il buffer originale resta immutato.
- Controlli negativi: layer assente, offset/width non coerenti, frame/import non valido e assenza di Program non mostrano valori inventati e non aggirano il blocco.
- La UI conserva tutti i 56 candidati e `0 editable`; il Program e l'OS non vengono inferiti dal nome o dai byte.
- Eseguire i test JVM pertinenti e `python tools/run_task_checks.py --base eb40e636c876ec6b069d17134a7782a35cbc25a0` dopo il commit del codice. Il gate deve includere build APK e compilazione AndroidTest; eseguire il test Compose solo se un emulatore è disponibile e riportare esplicitamente ogni skip.
- Nessun device, installazione, MIDI/SysEx, hardware o accesso a dump proprietari.

## Budget, arresto e consegna

Budget: una implementazione UI/modello e un giro di correzione mirato. Se la geometria delle coordinate non è verificabile per un candidato, visualizzare UNKNOWN e fermare quella proiezione; non ricercare o inferire una mappatura sostitutiva.

Deliverable: codice/test Android e `coordination/results/PC1X-176/{REPORT.md,manifest.json}`, con SHA testato, gate, limiti e prove eseguite. Review in `coordination/reviews/PC1X-176.md`; eventuale self-review va dichiarata non indipendente. Questa consegna resta read-only e non richiede né autorizza prove fisiche o scrittura.
