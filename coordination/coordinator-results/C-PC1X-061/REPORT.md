# C-PC1X-061 — audit di conformità, prima fase (2026-11-22)

Stato: **avanzamento parziale**, non completato. Baseline verificata tramite JavaScript sui contenuti JSON originali restituiti dal connettore GitHub; non è un test Kotlin/Gradle né una esecuzione Python nel checkout.

- Catalogo Android blob SHA: `f447327abee1f602cab2413fd4b25578a436853d`; matrice blob SHA: `e0093b61f5a56841ae363937fa66e2748abfcbb0`.
- Baseline PASS: 56 ID univoci, corrispondenza biunivoca, categorie coerenti, 0 writable, ogni campo read-only e nessun TX/export installabile/staged edit.
- Gate addizionale PASS: per tutti i 56 candidati `valid_write_range`, `enum_verified_pc1x` e `units_verified_pc1x` sono null: non introdurre controlli typed fittizi.
- Mutazioni negative eseguite in JS e respinte (10): duplicate ID; write count; stage; transmit; installable; category; missing; invented range; invented units; wrong mode.
- Non verificati: schema JSON esterno e UI Android end-to-end, compatibilità OS, serializzazione, Python CI, dispositivo fisico. Nessun dato binario, nessuna trasmissione.

## Prossimo passo
Creare test riproducibile nel repo che verifichi le stesse invarianti insieme al contratto JSON esterno e lo esegua in CI; distinguere il catalogo di sola ispezione da una allowlist di scrittura hardware, che resta vuota. Non duplicare i task Codex 048/054.

## Avanzamento 2026-11-22 — suite riproducibile

- Aggiunto `test_catalog_contract.py` (unittest Python standard library): baseline dei due asset originali, 14 mutazioni negative, JSON malformato. Nessun payload MIDI o dato proprietario.
- Workflow `.github/workflows/pc1x-coverage-validation.yml` esteso per eseguire la suite su push/PR, inclusi cambi della directory C-PC1X-061.
- Eseguita separatamente verifica JavaScript sui **due JSON originali restituiti dal connettore GitHub** (blob matrice `e0093b61`, catalogo `f447327a`): PASS per parità 56 ID e gate read-only/null constraints.
- **Non eseguita** la nuova suite Python in checkout; GitHub Actions non ha restituito run associati al commit interrogato (l'API consultata copre soltanto un sottoinsieme di trigger). Non dichiarare CI verde.
- Il test è volutamente limitato ai candidati del catalogo attuale: non dimostra copertura completa PC1X, compatibilità OS, editing hardware né conformità end-to-end del JSON esterno.
- Prossimo gate: eseguire `python3 coordination/coordinator-results/C-PC1X-061/test_catalog_contract.py` nel checkout/CI e controllare l'esito; poi estendere a schema/fixture patch esterne con preflight atomico.

## Verifica indipendente aggiuntiva — 2026-11-22

Riletti direttamente dal connettore GitHub gli asset originali ai blob `e0093b61f5a56841ae363937fa66e2748abfcbb0` (matrice) e `f447327abee1f602cab2413fd4b25578a436853d` (catalogo Android). Eseguito nel runtime JavaScript un controllo indipendente sui 56 ID, conteggi 0 writable, access mode read-only, assenza di staged edit/TX/export installabile e vincoli range/enum/units null: **PASS**. Cinque mutazioni sintetiche negative (TX, staged edit, range inventato, writable count, ID duplicato tra famiglie) sono state tutte respinte (**5/5**). Queste cinque prove sono una regressione parziale, **non** una esecuzione della suite Python nel repository. CI, Gradle, dispositivo fisico e compatibilità Program restano non verificati da questa esecuzione. Nessun MIDI inviato.

## Estensione regressioni delle famiglie e OS 1.01 — 22/11/2026

Aggiunti cinque casi negativi sintetici alla suite `test_catalog_contract.py`: ID famiglia duplicato, conteggio famiglia incoerente, promozione accesso famiglia non autorizzata, falsa verifica scrittura PC1X OS 1.01, collisione di ID fra famiglie. Il totale delle mutazioni definite nella suite passa da 14 a **19**. Ogni mutazione è mirata a una guardia già presente in `check()`, senza cambiare i dati o abilitare scritture. Commit `8716628`.

**Limite:** modifica verificata testualmente sul sorgente GitHub; la suite Python completa non è stata eseguita in questa sessione e l'esito Actions push non è verificato. Il task rimane in_progress. Nessuna prova hardware, SysEx o scrittura.

## Avanzamento successivo — 3 guardie addizionali

- Riesaminati via connettore GitHub gli asset originali: matrice `e0093b61f5a56841ae363937fa66e2748abfcbb0`, catalogo Android `f447327abee1f602cab2413fd4b25578a436853d`. Audit JavaScript indipendente **PASS** su 56 ID, 13 famiglie, parità di ID, accesso read-only e 0/56 scrivibili.
- Aggiunte alla suite Python tre mutazioni negative (`wrong_schema_version`, `invented_completeness`, `candidate_total_mismatch`): ora **22 mutazioni definite**. Non si dichiara la loro esecuzione Python.
- Consultazione CI per commit `cf4cf9d`: combined statuses vuoti e workflow runs PR vuoti; questo endpoint non consente di concludere che il workflow push sia passato o fallito.
- Nessuna trasmissione MIDI, scrittura o prova hardware. Il task resta `in_progress` finché non si esegue la suite nel checkout/CI con esito osservabile.

## Avanzamento — metadati mancanti (2026-11-22)

Aggiunte quattro mutazioni negative sintetiche alla suite Python: flag `can_transmit` assente, vincolo `valid_write_range` assente, ID parametro `null`, lista `candidate_ids` famiglia assente. Il totale dei casi di mutazione definiti passa da 25 a **29** (più baseline e JSON malformato). I nuovi casi sono pensati per impedire che metadati incompleti siano interpretati come capability positive; nessuna modifica al catalogo o all'allowlist. Commit `c851069`.

**Limite:** modifica del test effettuata tramite connettore GitHub; la suite Python non è stata eseguita in questa esecuzione. Il test non copre ancora il contratto JSON esterno end-to-end e non prova Android/OS/hardware. Task ancora in_progress.

## Controllo integrità delle fixture negative — 22/11/2026

Aggiunta alla suite una guardia che richiede a ciascuna delle 29 mutazioni negative di modificare davvero almeno uno dei due oggetti sintetici isolati rispetto alla baseline. Questo evita falsi risultati utili quando una fixture diventa un no-op a seguito di refactoring. Commit `28e0b60`.

Riletti i due asset GitHub originali (SHA `e0093b61` e `f447327a`); audit JavaScript indipendente di 56 candidati/13 famiglie, ID univoci, capability read-only, assenza di trasmissione e range/enum/unità non verificati: **PASS**. L'audit JS non sostituisce l'esecuzione della suite Python. La consultazione Actions sul commit `c282032` ha restituito zero workflow PR; l'endpoint non copre i push e non prova CI verde. La suite Python aggiornata rimane **non eseguita** da questa sessione, così come il test end-to-end Android. Nessuna operazione su hardware o MIDI.

## Correzione regressione baseline — 22/11/2026

Individuato un difetto concreto nella suite: sei famiglie a zero candidati hanno legittimamente `source_categories: []`, ma `check()` richiedeva sempre una lista non vuota. Inoltre le mutazioni `empty_source_categories` e `empty_source_category` agivano su `families[0]`, già vuota, producendo rispettivamente un no-op e un errore non mirato. Corretto il controllo: la provenienza è obbligatoria solo per famiglie con candidati; entrambe le mutazioni ora colpiscono `families[2]` (keymap, tre candidati). Commit `e4f2d6c`.

**Eseguito** controllo JavaScript indipendente sui due asset GitHub originali: baseline PASS (56 candidati, 13 famiglie, sei famiglie vuote, zero writable) e **2/2** mutazioni di provenienza respinte. Non equivale alla suite Python: esecuzione Python e Actions push restano da verificare; task in_progress. Nessuna trasmissione MIDI o prova hardware.

## Correzione fixture collisione fra famiglie — 22/11/2026

Audit statico della suite: la mutazione `family_id_collision` prendeva un ID da `families[0]`, ma `program_common` e `layer` hanno entrambe `candidate_ids: []` nella baseline. Il test sollevava quindi `IndexError` **prima** di arrivare al controllo `check()`, falsando la regressione. Corretto il vettore per inserire il primo ID della famiglia `keymap` (indice 2, 3 candidati) nella famiglia `algorithm_dsp` (indice 3, 3 candidati). La guardia `len(ids) == candidate_count` deve ora respingere la mutazione. Commit `ab0b327`.

Questa è una **correzione verificata staticamente rispetto alla matrice originale**; non è una esecuzione della suite Python. Non dichiarare suite o CI verdi. È prioritario eseguire l'intero file nel checkout prima di ulteriori ampliamenti. Nessun cambiamento alle capability, nessuna scrittura hardware.

## Correzione mirata del vettore collisione — 22/11/2026

Riletta la suite Python su GitHub: `family_id_collision` aggiungeva un ID alla famiglia `algorithm_dsp`, incrementando la lunghezza senza aggiornare `candidate_count`. Il controllo `len(ids) == candidate_count` avrebbe respinto il caso **prima** della guardia di unicità, dando una copertura fuorviante. Il vettore ora **sostituisce** il primo ID di `algorithm_dsp` con un ID di `keymap`, mantenendo invariato il conteggio e facendo raggiungere la guardia `key not in mapped`. Commit `22ef3c6`. Verifica statica del flusso di controllo; esecuzione Python completa ancora non osservata, CI push non confermata. Nessun MIDI, dispositivo o write-enable.

## Rafforzamento harness mutazioni — 22/11/2026

Corretto il test delle 29 mutazioni: `assertRaises` ora ammette soltanto `AssertionError` e `KeyError` (contratto violato o chiave obbligatoria mancante). In precedenza `TypeError` e `ValueError` potevano trasformare bug della fixture o del validatore in falsi PASS. Commit `ce602b8`. Modifica sorgente verificata via GitHub; **suite Python non eseguita in questa sessione**, CI push non confermata. Rimane `in_progress` fino a esecuzione osservabile; nessuna modifica ad allowlist, MIDI o hardware.

## Correzione sintattica e diagnosi CI — 23/11/2026

Rilevato un difetto concreto nel commit `ce602b8`: il blocco dei commenti che precede `assertRaises` conteneva sequenze letterali `\\n` anziché veri ritorni a capo, rendendo il file Python non valido. Corretto in `07f72df` senza cambiare le 29 mutazioni o la logica del validatore. Consultata la API Actions `actions/runs`: i tre workflow sul precedente HEAD `1d1089d` risultano **failure** (run 45079108883, 45079108819, 45079108814); non sono dunque CI non osservabili. Sul nuovo HEAD `07f72df` i run 45084517515, 45084517500 e 45084517486 erano **queued** al controllo. Non dichiarare CI verde né suite completa eseguita. Il task resta in_progress. Nessuna operazione MIDI/hardware e 0/56 scrivibili.

## Verifica Actions — 23/11/2026, 00:37 UTC

Controllati direttamente i tre run del commit `07f72df`: [45084517515](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/45084517515) (`validate-coverage`), [45084517500](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/45084517500) (`validate`) e [45084517486](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/45084517486) (`validate-queue`). **Tutti e tre i job risultano completed/failure**, non più queued. L'endpoint dei log dei tre job restituisce `BlobNotFound` (404), e quello dei passi restituisce lista vuota: la causa del fallimento non è diagnosticabile dai dati disponibili. Non attribuire il fallimento alla suite Python senza prova. Nessun test locale eseguito; task ancora in_progress. Prossimo passo: ottenere log Actions o eseguire la suite Python in un checkout e correggere la prima causa riproducibile. Nessuna attività MIDI/hardware.

## Rafforzamento tipi e stato di copertura — 23/11/2026

Nel test Python aggiunte guardie strette per `candidate_count` e `pc1x_os101_write_verified_count` (esattamente `int`, non `bool`) e per `unknown_total is True`. Tre nuove mutazioni negative: `candidate_count=False` in una famiglia con zero candidati, `pc1x_os101_write_verified_count=False` e `unknown_total=False`. Il primo vettore esercita il caso Python `False == 0` che prima sarebbe passato. Commit `75fa708` e correzione del vettore `8ee5024`.

**Eseguito realmente:** controllo JavaScript indipendente sui JSON originali via GitHub Contents API (matrice blob `e0093b61`, catalogo `f447327a`): baseline PASS e 3/3 mutazioni negative respinte. **Non eseguito:** script Python completo su checkout originale, Gradle, MIDI, hardware. C-PC1X-061 resta in_progress fino al gate Python e alla copertura del JSON patch esterno.

## 23/11/2026 — regressione booleani nei conteggi di autorizzazione

Individuata una lacuna nel gate Python `test_catalog_contract.py`: in Python `False == 0`, quindi `write_verified_total=False` e `writable_count=False` potevano passare un confronto numerico con zero. Inseriti controlli di tipo esatto `type(...) is int` e due fixture negative dedicate (`boolean_write_verified_total`, `boolean_writable_count`), commit `854e3b3025140088e9e2e2dd0a7be787beed49d5`.

**Verifica eseguita:** letti via GitHub Contents API i due JSON originali (matrice SHA `e0093b61`, catalogo SHA `f447327a`); controllo indipendente JavaScript sulla baseline PASS, 2/2 mutazioni booleane respinte. **Non eseguita** la suite Python sul checkout originale né Android/Gradle/CI; non chiudere il task prima di una esecuzione Python verificata. Nessun MIDI, SysEx o dato proprietario.

## Verifica Python del 25 novembre 2026

La suite originale falliva su quattro mutazioni booleane perché l'uguaglianza Python equipara False e 0. Il controllo ora confronta le rappresentazioni JSON prima di invocare il validatore. Gli assert di tipo esatto vengono quindi esercitati.

Verificati matrice, atlante, catalogo Android, allowlist e fixture proposta originali. La parità degli offset usa gli estremi inclusivi nell'asset Android. Per un campo di un byte, l'atlante elenca una sola posizione e l'asset ripete lo stesso estremo. Il preflight Python verifica lo schema effettivo, duplicati ID/layer, ordine indipendente, indice fuori dal contesto, campi sconosciuti, metadati incompleti, tipi incompatibili e claim OS 2.02. I casi sintattici invalidi, duplicati e non finiti sono rifiutati. Con una proposta valida, valore corrente e range rimangono sconosciuti e ogni operazione di modifica resta bloccata. I sette vettori operativi del task ora vengono eseguiti dalla suite.

```sh
python -m pip install -r coordination/coordinator-results/C-PC1X-061/requirements.txt
python coordination/coordinator-results/C-PC1X-061/test_catalog_contract.py
```

Esito: **5 test passati**, zero failure, error e skip. Il comando stampa anche un riepilogo JSON. Le decisioni sono quelle del riferimento Python, non del runtime Android. Dal sorgente Android su main risulta ancora l'uso di optString per la versione, che può convertire il numero 0.1 nella stringa prevista. Per il fix Android usare un confronto con il valore JSON originale e un test di regressione JVM. Per distinguere meglio la compatibilità nel pannello, esporre il claim OS divergente come tale mantenendo l'identità non verificata.

Suite Python generale: 295 casi, un fallimento antecedente in test_coordination_queue. Il test cerca la dipendenza C-PC1X-060 di PC1X-054 solo nella coda Codex. Nessun file di governance o coda è stato modificato.
