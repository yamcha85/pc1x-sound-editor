# PC1X-096 — Validazione e scelta della via di riproduzione (2/3, P0)

Owner PC1X Next. Dipendenze 095, 058, 071 accepted; non partire prima della review 095. Baseline piano 08c5c2357964a01ce819fcf4d9d39903a21818c4; fissare HEAD effettivo. Obiettivo: arrivare a una ricetta eseguibile sulla PC1X OS1.01 con il minimo rischio e senza dipendere da ulteriori ricerche teoriche. Priorità alla riproduzione nativa; un eventuale candidato digitale non deve ritardarla.

## Input
Ricetta 095, manuale locale, evidenze 058/069/071 e originali locali OS1.01 già fissati (Solar Lead SHA256 44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893; A/B/restore documentati). PC2 Manager isolato se già disponibile, 060/077/089/091. Verificare hash e disponibilità; non presumere OS o slot da un nome/hash. Nessuna installazione o nuova acquisizione obbligatoria.

## Passi
1. Revisione incrociata della ricetta 095 contro manuale/appendice e contesto preset: controlli, menu, intervalli, persistenza, ritorno non distruttivo. Se disponibile un'analoga funzione nel PC2 Manager isolato, verificare solo i controlli effettivamente equivalenti in massimo due prove offline; nessuna affermazione audio PC1X. Altrimenti usare il manuale e dichiarare il limite. Non richiedere emulazione audio, non simulare un suono per spacciarlo come hardware.
2. Verificare facoltativamente la fattibilità digitale su dati già acquisiti: validare frame, diff e rollback delle due coppie storiche con strumenti esistenti, e verificare se i gate 071 sono effettivamente soddisfatti per almeno un campo nel contesto esatto. Non modificare la policy per ottenere GO. Echo/rollback non sono prova di semantica. Se anche un gate manca, via digitale NO-GO, nessun .syx installabile, nessuna nuova scrittura, nessun serializer o allowlist. Anche se emerge evidenza nuova, consegnare una proposta di review e non generare payload installabile senza approvazione separata. Il tempo speso qui non deve superare la rilettura di due coppie già note.
3. Congelare una ricetta primaria e una sola alternativa di 095, con valori e passi verificati nelle fonti, criteri udibili, modalità temporanea e uscita sicura. Eliminare passaggi incerti. Specificare chiaramente se è un Program modificato nativamente o un Setup. Il requisito "mai sentito" sarà confermato dall'utente, non dal diff.
4. Consegnare READY-FOR-USER solo come piano da eseguire manualmente con consenso, non READY per TX. Se la ricetta non è supportata, dichiarare blocco esatto e scegliere alternativa documentata; nessun ulteriore filone.

## Consegna
REPORT.md + manifest.json, ricetta finale breve e risultato preflight in coordination/results/PC1X-096. Hash, verifiche, limiti, eventuale NO-GO digitale. Nessun dato proprietario in Git, nessun Android/registry/allowlist/serializer, hardware o MIDI. Gate unico `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.
