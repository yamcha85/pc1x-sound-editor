# PC1X-018 — Editor Android offline: anteprima modifiche e rollback sicuro

**Priorità 1.** Dipende da PC1X-016 e PC1X-017 accepted. Destinazione unica: `android/` package `it.giuseppe.pc1xcontrol`. Nessun dispositivo o emulatore necessario per il core; nessuna scrittura MIDI, SysEx o file.

## Scopo

Trasformare l'import locale read-only in una **sessione di editing offline in memoria**, con confronto prima/dopo e ripristino, senza esportazione, trasmissione, installazione o modifica dell'originale. Non convertire ipotesi PC2 in controlli PC1X affidabili.

## Attività

1. Analizzare prima `ResearchProgramCodec`, `ExperimentalSolarLeadDraft`, `ResearchRestoreGuard`, `AndroidResearchProgramImporter`, `ResearchLayerView` e i test. **Non duplicare** le funzioni di editing sperimentali già presenti; riusare il codec canonico e circoscrivere l'editor a un oggetto `OfflineEditSession` testabile.
2. Conservare una copia immutabile del frame originale importato e un draft separato in memoria. Esporre **diff offset/byte prima/dopo**, nome Program, numero layer, checksum e livelli di evidenza. Reset/undo e confronto A/B devono essere verificabili con test. Nessuna persistenza di dump o file importati.
3. Permettere soltanto **modifiche su campi esplicitamente ammessi da una allowlist sperimentale**, con valori validati, original-byte guard e limiti/range. Il bit sconosciuto `+227 / 0x04` e gli algoritmi non dimostrati restano read-only. Se la mappatura non è sufficientemente fondata, implementare la UI di anteprima **senza controlli modificabili** e documentare il blocco: non inventare slider.
4. Validare roundtrip packing/unpacking, lunghezza, checksum, header, campi non toccati e rollback con vettori sintetici. Rifiutare input invalidi, file OS non supportati, conflitti di offset e cambi che alterano byte fuori allowlist.
5. UI touch per tablet: vista Program/Layer, modifica **chiaramente etichettata ESPERIMENTO OFFLINE**, confronto A/B e tasto ripristina, messaggi leggibili. Niente autosend, salvataggio su disco, export SysEx, permessi di scrittura o chiamate MIDI. Nessun effetto collaterale sul codice MIDI preesistente.
6. Test JVM del modello e della validazione; compilare APK/test Android con CI sul package canonico. Eventuali test Compose strumentali vanno dichiarati non eseguiti se mancano emulatore/tablet. Non reinstallare APK debug sopra un'app firmata diversamente.

## Deliverable e criteri di accettazione

- Sorgenti e test sotto `android/`, documentazione `docs/android-offline-edit-preview.md` con livelli di prova, limiti e minacce, report `coordination/results/PC1X-018/REPORT.md` e `manifest.json`.
- CI verde su commit del task, test sintetici positivi/negativi, diff byte precisi, reset bit-identico e nessuna trasmissione MIDI, esportazione o modifica dell'originale.
- Se l'implementazione reale è bloccata, consegnare analisi e prove del blocco; non marcare accepted una funzione non testata.
- Una futura fase separata potrà aggiungere esportazione/trasmissione **solo dopo** validazione con backup PC1X reali e consenso specifico.

## Chiusura e sostituzione del perimetro non realizzato — 26 novembre 2026

Decisione del coordinatore su richiesta dell'utente: chiudere il 018 **esclusivamente per l'anteprima read-only già integrata** e annullare la parte di implementazione dell'editing reale nel presente task. Il report storico conserva i limiti e i test dichiarati: nessuna mutazione di Program, nessun roundtrip di draft modificato, nessun controllo sonoro abilitato. L'originale e la preview fail-closed restano invariati. Non dichiarare completato l'editing, non alterare le evidenze storiche, non riaprire questo task.

Il lavoro residuo è trasferito a [PC1X-071](PC1X-071-first-scoped-offline-edit.md), successivo al gate [PC1X-069](PC1X-069-first-parameter-evidence-gate.md), con esito GO/NO-GO esplicito, test e consegna delimitata. Nessuna autorizzazione di scrittura, esportazione o MIDI. La CI attuale non è certificata; la chiusura riguarda soltanto quanto già integrato e documentato nel report storico, non una nuova validazione Android.
