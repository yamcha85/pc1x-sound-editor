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

## Guardrail contro riduzione simultanea del catalogo — 15/11/2026

Individuato un caso non coperto: se le due matrici perdono lo stesso campo e aggiornano entrambi i contatori a 55, il confronto reciproco precedente poteva approvare un atlante incompleto. Il checker ora richiede **esattamente 56 record per matrice** e `candidate_count` di tipo integer esattamente 56, rifiutando anche booleani JSON. Aggiunti due test sintetici mirati: troncamento sincronizzato e conteggio booleano; la suite contiene ora 15 test. Commit: `71282e0` (guard), `784d632` (test), `9233a77` (workflow).

**Verifiche:** lettura dei sorgenti e controllo della modifica effettuati tramite GitHub; nessuna esecuzione Python/CI attestata. L'endpoint disponibile per Actions elenca soltanto workflow PR e non ha restituito run; non è prova di CI verde o rossa. Il task resta `in_progress` fino all'esecuzione attestata. Nessuna autorizzazione di scrittura modificata; 0/56, nessun MIDI.

## Guardrail aggiuntivo — 16/11/2026

Individuato che la definizione dei gate poteva mantenere `required: true` ma perdere il vocabolario degli stati; questo avrebbe indebolito la tracciabilità del contratto di evidenza. Il guard ora rifiuta gate privi della lista `status_values` o del valore di baseline `not_independently_proven`. Aggiunto un test negativo sintetico (`test_reject_weakened_gate_vocabulary`), totale 16 casi definiti. Commit guard `9f36eb71d6ffe0f7890be00942278e969e9a3d31`, test `07ee1f79c220e35535696e53c23efa2768dce18c`. I test Python non sono stati eseguiti in questa sessione; commit statuses vuoti non attestano né successo né fallimento GitHub Actions. Nessuna modifica all'allowlist 0/56.

## Audit gate identity — 16/11/2026

Individuata una falla di coerenza: il validatore precedente controllava solo il numero dei dieci gate e la corrispondenza dei nomi tra definizioni e campi. Una rinomina coordinata del gate `physical_pc1x_test_with_specific_consent` (anche verso un nome che omette il consenso) poteva lasciare passare la matrice. Correzione: insieme esatto dei dieci nomi vincolato alla baseline revisionata in `tools/check_pc1x_promotion_matrix.py` (commit `dd0516b`). Test negativo sintetico `test_reject_coordinated_gate_rename` aggiunto (commit `dd78c2f`); etichetta workflow aggiornata a 17 test (commit `aa0286e`). **I 17 unittest Python non sono attestati come eseguiti** e non si dichiara CI verde: l'endpoint GitHub disponibile per i run associati ai commit filtra i soli run PR. Task ancora in_progress. Allowlist 0/56, nessun MIDI, nessuna verifica PC1X fisica.

## Audit contatore approvazioni — 16/11/2026

Rilevato un caso Python `False == 0`: il campo `approved_for_general_edit: false` poteva essere interpretato come contatore numerico zero. Corretto il controllo con verifica di tipo `int` esatto (`2d44cdd37eac8960c13eec267e878504d031e580`) e aggiunto test negativo `test_reject_boolean_approval_count` (`44e6670fd5d29926357f2a638ff6418e6e0ef981`), portando i metodi unittest definiti a 18. Revisione sorgente statica, non esecuzione Python attestata; GitHub Actions non confermata. Task ancora in_progress. Nessun MIDI, allowlist 0/56.

## Audit vocabolario gate — 16/11/2026

Rilevato che `status_values` poteva contenere elementi numerici, stringhe vuote o valori duplicati pur includendo `not_independently_proven`. Il guard ora rifiuta queste definizioni (`b81abe6bb7186136b62c400f2b3ddc5b8164fa8c`); aggiunto test negativo con tre sottocasi (`0b34e6409e884fad2435ed395b9f08c56d102a70`), portando a **19 metodi unittest definiti**. Controllo statico del codice, non esecuzione Python/CI verificata. Stato C-PC1X-010 ancora `in_progress` finché la suite non è eseguita con evidenza. Nessuna modifica alle autorizzazioni 0/56, nessun MIDI.

## Audit chiavi gate — 16/11/2026

Individuato un crash del guard su definizioni di gate con chiavi JSON non-stringa? Nota: JSON ammette solo chiavi stringa, quindi questo caso è raggiungibile solo tramite chiamate Python dirette a `check()`, non dal caricamento JSON standard. Inserito controllo difensivo che restituisce errore strutturato per chiavi non-stringa o vuote (`9b5a1f2`) e un metodo unittest sintetico con tre sottocasi (`874beade`); ora **20 metodi definiti**. Aggiornata l'etichetta del workflow (`d3571e8`). Verifica statica via GitHub; **nessuna esecuzione Python o CI attestata**, task ancora in_progress. Nessuna modifica a permessi o allowlist, 0/56; nessun MIDI.

## Verifica CI attestata — 16/11/2026

Risolto il precedente limite di osservabilità interrogando la lista generale dei run GitHub Actions (non l'endpoint filtrato per PR). **Run 43800341060**, workflow `PC1X promotion guard`, commit `d3571e89c23ea4d544d76acb23d8a6483a1b0db8`: conclusione **success**. Nel job `promotion-guard` risultano **success** sia lo step `Run twenty synthetic regression tests` sia `Audit 56 candidate fields and write allowlist`. Fonte: https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43800341060 . I 20 metodi unittest sono pertanto attestati come eseguiti dalla CI; non è una prova su PC1X reale né autorizza alcuna scrittura. La verifica soddisfa i criteri software del task C-PC1X-010; allowlist 0/56.
