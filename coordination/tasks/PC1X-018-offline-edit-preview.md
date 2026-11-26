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

## Ripresa mirata — decisione del coordinatore (26 novembre 2026)

Dipendenze operative aggiuntive: PC1X-069 accepted **e decisione GO esplicita** sul campo e sul perimetro di editing offline; accepted da solo non basta (069 può concludersi NO-GO). Resta blocked fino a review positiva del coordinatore. Il 058 è una dimostrazione sintetica e una prova storica riportata, non abilita l'editing reale; il 067 consolida solo evidenze strutturali OS 2.02. Non riaprire la UI né ripetere l'audit generale.

Primo incremento: **un solo parametro PC1X** nel contesto dimostrato dal 069, non un'allowlist generale. Riusare il codec e OfflineEditSession già integrati. Esigere una proof card che identifichi OS/Program/layer/algoritmo, coordinate e codifica, unità e valori consentiti effettivamente verificati, baseline/hash e vincoli di applicabilità; se il frame non identifica OS/algoritmo richiedere evidenza contestuale indipendente e rifiutare i casi ignoti. Distinguere il gate di editing in memoria da qualunque futuro gate di trasmissione. Il primo edit resta solo in una copia volatile con original-byte guard, delta esatto, repacking/roundtrip e rollback bit-identico; non toccare altri campi, non rendere scrivibili valori non provati. Aggiungere casi negativi e regressioni JVM/Python, build APK e test applicabili; nessuna installazione, salvataggio, export, TX o test hardware. Il coordinatore accetta il perimetro e riapre il task solo dopo evidenza sufficiente. Se NO-GO, indicare il singolo dato mancante e la minima prova discriminante; eventuale prova fisica soltanto nella coda opt-in, previo consenso specifico.
