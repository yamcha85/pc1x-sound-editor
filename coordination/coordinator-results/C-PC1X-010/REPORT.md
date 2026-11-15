# C-PC1X-010 — rapporto intermedio (15 novembre 2026)

**Stato: in_progress.** Creati `tools/check_pc1x_promotion_matrix.py` e `tests/test_pc1x_promotion_consistency.py`, oltre alla scheda del task.

**Controllo indipendente eseguito in questa sessione:** parsing dei due JSON direttamente da GitHub e confronto in memoria tramite JavaScript: 56 ID unici e corrispondenti, 56 record per fonte, 10 gate per campo, nessun permesso edit/write attivo, nessun gate promosso, allowlist vuota. Risultato: 0 anomalie. Il controllo non accede a dump, hardware, MIDI o SysEx.

**Limite essenziale:** il nuovo script Python e i sei test unittest sono stati pubblicati ma **non eseguiti** in questa sessione; non dichiarare CI verde finché un run verificato non li abbia eseguiti. Il guard è intenzionalmente conservativo: qualunque futura promozione richiede revisione umana e nuova versione del controllo, non sblocco automatico. Il task sarà `done` dopo evidenza di esecuzione e review dei risultati.

**Prossimo passo:** eseguire `python -m unittest tests/test_pc1x_promotion_consistency.py` (o discovery da `tests`) e `python tools/check_pc1x_promotion_matrix.py`, verificare Actions, registrare esito. Nessun permesso di scrittura PC1X concesso.

## Verifica indipendente del 15/11/2026, ciclo successivo

Riletti dal repository entrambi i JSON di evidenza; eseguiti **sei scenari equivalenti in JavaScript** con la stessa logica di controllo del guard Python: baseline valida (0 errori), campo mancante (2 errori), permesso Android non autorizzato (1), gate mancante (1), gate promosso senza review (1), allowlist sorgente non vuota (1). **6/6 scenari con esito atteso**; 56 campi, 10 gate. Non è una esecuzione del file Python né una prova di GitHub Actions: i sei `unittest` Python restano da eseguire e verificare prima di chiudere C-PC1X-010. Nessun accesso hardware, MIDI o modifica dei permessi.

## Audit statico successivo — 15/11/2026

Riletti missione v3, entrambe le code, sorgente Python, sei unittest e workflow `pc1x-promotion-guard.yml`; commit HEAD osservato `573b252e3e87d6de2975eeadf79bdf612e43dd8e`. La pipeline configura Python 3.11 ed esegue esplicitamente discovery dei sei test e audit del catalogo. **Non è disponibile una prova di esecuzione CI:** combined commit statuses vuoto; il metodo di ricerca dei workflow associati al commit restituisce zero run (è limitato ai run PR). Non dedurre che il workflow sia fallito o passato. I test Python restano non attestati.

**Problema statico rilevato:** `check()` costruisce set degli ID senza verificare che ogni ID sia una stringa hashable; input JSON malformati con ID lista/dizionario possono provocare TypeError invece di un errore strutturato. Prima di dichiarare concluso il task aggiungere test negativo e fail-closed controllato per ID non stringa, poi ottenere evidenza di esecuzione reale. Nessuna modifica alla write allowlist.


## Correzione fail-closed — 15/11/2026

Commit `9fe845d`: `check()` rifiuta ora radici JSON non-oggetto e ID nulli, vuoti, numerici o non hashable (liste/dizionari) prima di costruire set, restituendo errori strutturati anziché eccezioni. Commit `f1deb93`: due test unittest aggiuntivi coprono questi casi, portando la suite da 6 a 8 metodi. La pipeline esistente include automaticamente i nuovi test tramite discovery. **I test Python e la CI non sono ancora attestati come eseguiti:** i controlli commit status sono vuoti e l'endpoint workflow disponibile filtra soltanto i run da PR. Non dichiarare il task done senza esecuzione verificata. Allowlist invariata 0/56, nessun MIDI.
