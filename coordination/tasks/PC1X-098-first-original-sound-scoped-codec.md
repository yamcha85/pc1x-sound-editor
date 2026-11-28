# PC1X-098 — Codec limitato per primo Program originale (2/3, P0)

Owner PC1X Next. Dipendenza 097 accepted, fissare HEAD effettivo. Baseline piano a1fdf21f022967bd9b447e28a39074c63154e9b3. Obiettivo: preparare un percorso digitale originale e riproducibile, non una preview del pannello. La scrittura di un Program reale non è autorizzata da questo task; il gate 071 prevale fino a revisione esplicita con evidenze.

## Passi
1. Riutilizzare frame parser, encoder di ricerca preesistente se disponibile, validatore storico e risultati 097. Verificare contratto packing/checksum/identità/destinazione nel contesto preciso. Implementare o riusare solo un codec offline strettamente limitato alla forma osservata, con fixture sintetiche originali. Roundtrip byte-identico, padding, checksum errato, troncamento, modifica fuori perimetro, destinazione non confermata, versione/contesto non verificati devono essere controllati; il percorso reale resta fail-closed. Nessun serializer generico.
2. Elaborare una ricetta originale del progetto (Aurora Lead o nome provvisorio) con contrasto musicale previsto. Non riutilizzare i valori controller 095/096 come byte DSP. Massimo uno o due campi realmente provati nel contesto 097, con valore nuovo rispetto alla baseline, senza estrapolare range, senza assumere che due cambi isolati siano indipendenti. Se manca semantica, il progetto resta una ricetta non applicabile. Una variante storica già ascoltata da utente non vale come nuovo timbro. Un nome diverso non vale.
3. Su fixture sintetiche soltanto, verificare diff limitato alla ricetta, assenza di cambi collaterali, preservazione byte opachi, ripetibilità e rollback. Se consentito dal gate, preparare una proposta specifica per review del coordinatore (campo, valore, contesto, prove e motivo). Nessun cambiamento dell'allowlist, nessun payload reale modificato o installabile, nessuna scrittura in memoria reale, nessun TX. In assenza di evidenza semantica, riportare BLOCKED_REAL_EXPORT ma consegnare quanto verificato offline. Non aggirare policy attraverso debug.
4. Budget: un Program base, un disegno, una forma di frame, un test set mirato; stop se il codec non è verificabile. Nessun lavoro Android UI salvo una proposta per futuro collegamento, nessuna installazione o hardware. Il risultato deve rendere chiaro quale singolo gate manca per generare il file reale.

## Consegna
REPORT.md + manifest.json e ricetta JSON dichiaratamente non installabile in coordination/results/PC1X-098, eventuale helper e test sintetici originali. Dati proprietari local_only. Gate unico `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.

## Sospensione
Incarico sospeso su decisione dell'utente del 28 novembre 2026: non perseguire una variante incrementale di Solar Lead. Non eseguire fino a nuova decisione esplicita del coordinatore. Nessun test fisico o trasmissione autorizzati.
