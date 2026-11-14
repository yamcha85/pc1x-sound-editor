# PC1X-019 — audit eseguito dal coordinatore, consegna per review

## Esito
**Allowlist Android per modifica dei Program generali: VUOTA (0/56).** Esaminati tutti i 56 campi dell'atlante v0.14; creata matrice JSON con contesto Program/OS/modello/layer, offset decoded per 4 layer, intervalli in payload 7-bit separati, eventuali maschere, endian, campioni PC2, prima/dopo riferiti su PC1X, livello di evidenza, guardie e prova mancante.

Due soli campi hanno evidenza **riferita** di modifica isolata e readback sul PC1X OS1.01, Solar Lead User001, rispettivamente decoded **453** (`AE→B1`, parte bassa ID keymap candidato) e **474** (`F4→00`, filtro candidato). Questo non sblocca alcuna modifica nell'app generale: il dump originale rimane locale, non rehashato qui, OS2.02 non provato, effetti audio/keymap non oggettivamente misurati.

## Artefatti
- [Specifica e matrice completa](../../../docs/android-edit-allowlist-evidence.md)
- [Dati macchina 56 campi](../../../evidence/pc1x-edit-allowlist-matrix-v0.14.json)
- [Test Python strutturale](../../../tests/test_pc1x_edit_allowlist_v019.py)
- [Test JVM sintetico guard](../../../android/app/src/test/java/it/giuseppe/pc1xcontrol/pc1x/ResearchEditEvidenceGuardTest.kt)
- [Test UI + schermata con messaggio checksum derivato dal compare](../../../android/app/src/androidTest/java/it/giuseppe/pc1xcontrol/ui/OfflineEditPreviewTest.kt)

La preview Android ora deriva testo del checksum da `preview.checksumMatches` e testo differenze dal confronto, invece di affermarli sempre. **Non** sono stati aggiunti controlli di editing, export, MIDI, pack o scrittura dispositivo.

## Test e limiti
I test sono stati **pubblicati su GitHub e sono in attesa dell'esecuzione CI** al momento della consegna; non dichiarare 148/153 test passati per questo commit finché GitHub Actions non li esegue. Test Android Compose strumentali compilabili, ma nessun emulatore/tablet testato qui. Nessun file proprietario nel repository.

**PC1X-018 resta blocked**; sbloccarlo richiede prove di sicurezza per un Program/OS, allowlist contextual, packing/checksum/diff/roundtrip e rollback per modifiche effettive, prima dell'eventuale export/hardware.
