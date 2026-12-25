# Review PR 90 — PC1X-168, provenienza replay e coordinamento

**Decisione: PR originale ancora draft, non accettata né integrata.** La PR #90 (`4053781c83969541544245413b48e13a26cf41f0`) implementa limiti marginali e advisory nel planner. Nel checkout locale separato esiste già un'altra implementazione accettata in self-review dello stesso PC1X-168 (`2f193ced16517b19070a76a28d42cbe9f5123543`), con stessi percorsi di report/manifest: riconciliare i contributi e preservare entrambe le provenienze prima di integrare.

## Riscontro e correzione proposta

Nell'API della PR originale `summarize(..., replay={})` dichiarava `pinned_corpus_replay` e `[0,0]` per la tripla `(1,2,60)`, benché i margini pubblicati ne garantiscano almeno 25. L'interfaccia CLI verificava già gli input e il planner non passava il parametro replay: il difetto riguarda l'uso programmato della funzione, non prova un errore della CLI o dei risultati storici.

La proposta locale su `codex/pr90-replay-provenance-fix` separa la funzione pubblica per i limiti marginali dal percorso di replay che carica e controlla i file fissati. La funzione interna per dati forniti riporta `supplied_counts_unverified`; la CLI usa il percorso file verificato. L'errore del caricatore storico per input con hash errato viene convertito da `SystemExit` in `ValueError`, senza terminare il processo chiamante. Il controllo è un confine API di correttezza, non un isolamento di sicurezza contro codice Python ostile nello stesso processo.

## Evidenze

- PR originale `4053781`: manifest 5/5 artefatti Git verificati; 19 test mirati PASS, compreso replay sui dati originali fissati; gate locale completo PASS 12/12, Python 525 test e 2 skip, Android test/build PASS; log `%LOCALAPPDATA%/Temp/pc1x-checks-wo_zs8ac`. Tre workflow GitHub Actions della PR risultano success.
- Correzione `a4a47f75458a2cbf7e096e70c0406e1b959ad492`: 20 test mirati PASS, inclusi input arbitrari, hash errato e replay su dati locali; gate completo PASS 12/12, Python 526 test e 2 skip, Android test/build PASS; log `%LOCALAPPDATA%/Temp/pc1x-checks-c8jwrtbs`. I test sono stati eseguiti in worktree separato, senza modifica di firmware o dump.
- La PR originale rimane invariata; il suo manifest descrive il suo commit e non la correzione proposta. La verifica della correzione è una **self-review**, non indipendente. Nessun dispositivo, MIDI, installazione, export operativo o nuova capacità di scrittura.

Prima di accettare: riportare la correzione sulla PR solo dopo verifica dell'head corrente; aggiornare manifest e risultati per il commit integrato; riconciliare la collisione PC1X-168 con il branch locale senza perdere nessuna consegna e ripetere i controlli quando il codice risultante cambia.

Gate metadata su `32770f0e578b2fb79ff9a01a144bddecbae564c0`: PASS 3/3; full suite e Android NOT RUN nel gate focused. Log `%LOCALAPPDATA%/Temp/pc1x-checks-ovwv1wv6`.
