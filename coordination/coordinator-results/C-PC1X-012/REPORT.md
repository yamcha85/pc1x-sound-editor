# C-PC1X-012 — Audit semantico iniziale del catalogo (16/11/2026)

## Fonti confrontate
- `evidence/pc1x-edit-allowlist-matrix-v0.14.json` (PC1X-019)
- `evidence/pc1x-editability-promotion-matrix-v1.json` (C-PC1X-009)
- `schemas/pc1x-parameter-registry.schema.json` (C-PC1X-007)
- `coordination/results/PC1X-033/REPORT.md`

## Riscontro meccanico riproducibile
Le due matrici contengono **56 record** ciascuna; ID e ordine corrispondono esattamente (56/56). Ogni record sorgente ha `missing_proof` non vuoto. Tutti i 56 record della matrice di promozione hanno i **10 gate** a `not_independently_proven`, `android_edit_allowed=false` e `pc1x_write_allowed=false`; `general_android_write_allowlist=[]`. Il registro schema prevede un access mode read-only. Questi controlli sono un'ispezione statica dei JSON via GitHub, **non una nuova CI eseguita**.

Raggruppamento **euristico per prefisso ID**, non tassonomia validata dell'hardware: keymap/stereo **3**, inviluppi **17**, LFO **10**, FUN/pitch/modulazione **9**, filtri/DSP **10**, amplificazione **7**; totale **56**. Non ci sono record autonomi per FX, controller o Program/setup: **zero nel campione non dimostra assenza di controlli reali**. La categoria stereo è aggregata a keymap per convenienza, non per semantica. Mancano quindi ancora un catalogo esaustivo e dipendenze verificate per Program/layer/algoritmo.

Livello di prova dispositivo riportato: **2/56** singole osservazioni di echo/rollback PC1X OS1.01, non ricontrollate indipendentemente, senza prova semantica audio; **54/56** senza write isolato PC1X indipendentemente verificato. **0/56** con autorizzazione generale all'editing. Le osservazioni PC2 non diventano prova PC1X; OS2.02 rimane ignoto.

## Gap prioritari per PC1X-039 e UI PC1X-036
1. Definire tassonomia esplicita di famiglie e scope (Program, layer, keymap, FX, controller, dipendenze) invece di inferire la famiglia dal nome del campo; distinguere assenza dal catalogo e assenza effettiva nel dispositivo.
2. Rendere visibili per ogni campo origine PC1X vs PC2, OS, Program, layer/algoritmo, range/enum/unità sconosciuti, ragione del blocco; mai mostrare uno slider abilitato per il solo offset candidato.
3. Collegare ogni futura promozione al fascicolo di prova per tutti i dieci gate, inclusi maschere condivise, codec roundtrip, semantica PC1X, backup e consenso fisico.
4. Priorità documentale: recuperare fonti PC1X specifiche per FX e controller e separare controllo performance/Setup da parametro di sintesi interno. Nessuna prova real-device in questa attività.

## Limiti
Nessuna GUI Android, PC2 Manager, hardware, MIDI, SysEx o prova sonora. Non aggiornati permessi o allowlist. **C-PC1X-012 resta in_progress**: prossimo passo controllo statico eseguibile e test automatici di copertura, senza duplicare PC1X-039.

## Controllo automatico di copertura (16/11/2026)

Aggiunti `tests/test_pc1x_catalog_coverage.py` (4 test unittest) e workflow `.github/workflows/pc1x-catalog-coverage.yml`. Controlli: 56 ID/ordinali unici e allineati, provenienza PC1X/PC2 esplicita, prove mancanti documentate, 10 gate non promossi, blocco editing e allowlist vuota. I test rappresentano **invarianti dell'attuale baseline**: qualsiasi futura promozione verificata richiederà aggiornamento esplicito dei test e revisione delle evidenze; non attribuiscono accessibilità reale a un parametro. Commit test `cd33cf8`, workflow `6d1e037`. **CI non ancora verificata come completata** su questa revisione. Nessun hardware/MIDI o prova sonora.

## Guard contro perdita silenziosa dei candidati (16/11/2026)

Il test `test_unique_aligned_candidate_ids` ora verifica anche la cardinalità baseline **56** e gli ordinali esatti **1–56**. Prima un'eliminazione sincronizzata di record da entrambe le matrici (con `candidate_count` aggiornato) poteva lasciare il test verde pur perdendo parametri. Commit `5f4f17047f22bad62459be45d113f030ec4b613b`. Si tratta di un vincolo sulla baseline corrente, non di un limite hardware: quando il catalogo crescerà servirà una revisione intenzionale del test. Esecuzione GitHub Actions successiva al commit **non ancora attestata**; non dedurre il successo dai commit. Nessuna modifica Android, hardware o MIDI; allowlist 0/56.

## Guard contesto PC1X vs PC2 e OS2.02 (16/11/2026)

Aggiunto un quinto test in `tests/test_pc1x_catalog_coverage.py` (commit `fcbdb10605d5da32852f85c3e1613522a95eb9fd`): per ciascuno dei 56 candidati richiede modello PC1X esplicito, OS2.02 ancora `untested`, dominio di scrittura `NOT ESTABLISHED` e quattro proiezioni layer numerate 1–4. Protegge da promozioni implicite dovute a esempi PC2 o offset proiettati; è un vincolo della baseline attuale, da aggiornare solo dopo evidenze indipendenti. **Test e CI di questa revisione non ancora attestati come eseguiti**. Nessun dispositivo, MIDI, SysEx o audio coinvolto; allowlist 0/56.

## Handoff verificabile per la UI parametrica PC1X-036 (16/11/2026)

Requisiti di accettazione derivati dall'audit, **non implementazione Android**:

1. Ogni riga dell'atlante deve avere una scheda ispezionabile con ID stabile, famiglia, scope Program/layer, sorgente della prova e livello di confidenza; campi ignoti mostrati come `unknown`, mai inventati.
2. Per tutti i 56 candidati, l'azione di modifica deve risultare disabilitata; esporre esplicitamente `missing_proof` e i gate non soddisfatti. La sola presenza di un offset non abilita uno slider.
3. Un filtro per famiglia deve distinguere **famiglia non censita** da **famiglia non supportata**: FX, controller e Program/Setup vanno indicati come gap di catalogazione, non come assenti dalla PC1X.
4. La UI deve distinguere PC1X OS1.01 da OS2.02 `untested`, e dato PC2 da prova PC1X. Nessun passaggio automatico da `candidate` a `editable`.
5. Test sintetici minimi: conteggio 56; selezione di campo con prova mancante; selezione di famiglia vuota; cambio di contesto OS; tentativo di editing rifiutato con messaggio comprensibile. Le prove GUI/emulatore appartengono a Codex e non sono state eseguite qui.

Verifica CI: l'endpoint GitHub disponibile per le esecuzioni associate ai commit `fcbdb106` e `ffd8bc1` ha restituito array vuoti, **ma filtra solo run da pull request**. Questo non prova assenza né successo di run su push. La CI più recente resta **non attestata**; serve controllo Actions che includa gli eventi push.

## Chiusura audit documentale (16/11/2026)

Deliverable C-PC1X-012 completati **a livello sorgente**: conteggi e gap documentati, sei controlli statici presenti in `tests/test_pc1x_catalog_coverage.py`, handoff con criteri verificabili per PC1X-036/039. Il sesto test (commit `8e825321`) controlla ID non vuoti, ruolo/ambiguità e proiezioni layer non duplicate. **Non è attestato il risultato della CI del commit**: l'endpoint workflow-run disponibile restituisce soltanto PR e nessuna esecuzione; non si dichiara esito verde. La verifica CI push è un follow-up operativo separato, non prova hardware. Nessuna promozione: allowlist 0/56. Il completamento del task indica consegna dell'audit, **non completezza del catalogo né validazione PC1X**.
