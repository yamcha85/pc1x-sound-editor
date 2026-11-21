# PC1X-044 — preparazione offline delle prove A/B

**Esito:** flusso generico di scrittura non pronto; checklist e gate sono espliciti. **Nessuna porta MIDI aperta, nessun TX o test hardware eseguito in questo task.** Base ispezionata: `1a0f76590b0045ea011a43f5b5802d53a59e1904`.

## Audit verificabile

- `ResearchProgramCodec` legge solo la forma di frame osservata: header `F0 07 00 78 09 01 0A 01 02`, lunghezze corpo 522/754/986/1218, checksum osservato e padding. Non ha serializer, non valida un protocollo universale Kurzweil, e non ricava OS/device ID o destinazione Program.
- Il corpo espone quattro candidati raw per layer (offset relativi 183, 199, 226, 227); non interpreta il resto né crea payload scrivibili. La matrice generale mantiene 0/56 campi scrivibili.
- `OfflineEditSession` / importer SAF fanno preview in memoria. Nessun export di Program modificati. Separatamente esiste un percorso di ricerca debug per User 001 con invio esplicito e risposta; è preesistente, fuori da questo task, non è stato invocato e non prova l'importazione generica sicura.
- Le osservazioni esterne OS 1.01 documentano un backup Solar Lead User 001 (SHA-256 `44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893`) e modifiche isolate riportate agli offset decoded 453/474 con rollback. Il file originale non è disponibile qui e non è stato ricostruito dall'hash; ciò non dimostra readback completo né compatibilità generale/OS 2.02.
- Il brief sonoro di coordinatore Aurora Lead esiste già in `docs/sound-design/original-preset-001-aurora-lead.md`: è una specifica creativa, non un Program installabile. Nessun brief duplicato creato.

## Checklist future con stop gate

Le due prove sotto sono piani per una sessione futura separata. Ognuna richiede consenso esplicito sul payload e sullo slot **al momento del test**; questo report non concede tale consenso. Restano esattamente due prove fisiche pianificate, senza invii impliciti.

### A — roundtrip del Program originale User 001

1. Prima di collegare TX, identificare localmente il dump originale esatto già usato nei test e verificare SHA atteso, dimensione, frame, nome, slot/documentazione di origine e che la PC1X bersaglio sia quella autorizzata. Non copiare il dump nel repository.
2. Se il file manca, l'hash non coincide, non è possibile dimostrare il frame, il modello/OS o lo slot non sono confermati: **STOP**. Non ricostruire da hash né sostituire un preset.
3. Fare un backup locale nuovo e read-only del Program/slot destinatario; confrontarne metadati e bytes con l'originale. Confermare esplicitamente slot User 001 e payload preciso.
4. Eseguire un solo invio soltanto dopo consenso specifico dell'utente in quella sessione. Interrompere su rifiuto, timeout, risposta ambigua o qualsiasi avviso.
5. Rileggere/dumpare lo stesso slot, confrontare byte completi dopo normalizzazione documentata e verificare identità. Se differisce, non proseguire; ripristino solo con consenso e backup verificato.

**Gate attuale A:** non pronto. Dump proprietario non disponibile localmente in questo checkout; nessun encoder/serializer, readback byte-identico indipendentemente riproducibile o modello di compatibilità generale. Il passo di chiedere l'originale resta riservato alla fase fisica, secondo la scheda.

### B — nuovo Program Aurora Lead

1. Completare A e validare serializer/packing/checksum/destinazione e ripristino per il contesto esatto OS/modello; dimostrare prima i campi scrivibili con allowlist specifica e test di roundtrip.
2. Produrre il candidato solo da una copia esatta del backup A e dal brief esistente. Tutti i campi fuori allowlist devono restare byte-identici. Se nessun campo ha prova OS 1.01 applicabile, **STOP**: non creare `.syx` installabile.
3. Verificare offline hash, diff campo-per-campo, validità frame/checksum, preflight e backup. Presentare nome del suono, slot e payload preciso per consenso esplicito separato.
4. Con consenso, scrivere una sola volta in un User slot confermato e libero, mai sovrascrivere implicitamente. Rileggere lo slot, controllare il diff, effettuare ascolto solo se concordato; rollback al backup con consenso se qualsiasi anomalia.

**Gate attuale B:** non pronto: allowlist Android generica 0/56; non esistono serializer né applicabilità dimostrata per i parametri del brief. Nessun payload installabile è stato generato.

## Verifiche offline

Audit documentale/codice a `1a0f765`; nessun test di scrittura eseguito o dichiarato. Fonti: `docs/pc1x-codec-contract.md`, `docs/android-offline-edit-preview.md`, `docs/android-edit-allowlist-evidence.md`, `evidence/pc1x-edit-allowlist-matrix-v0.14.json`, `docs/pc1x-next-os101-direct-observations.md`, brief Aurora Lead. Il task resta consegnabile come preparazione; i gate A/B restano chiusi.
