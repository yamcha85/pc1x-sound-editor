# PC1X-053 — QA end-to-end SAF JSON e backup su tablet (P1, Codex)

## Dipendenze e confini
PC1X-048 **accepted dopo eventuali correzioni** e PC1X-050 accepted. Non duplicare 048/050: questo task verifica **l'interazione reale** picker/import/preview/export e gestione errori. Non toccare PC1X-052 in_progress o la sua release.

## Percorsi da ispezionare
`ParameterCatalogPanel.kt`, `ExternalPatchPreview`, `LocalProgramBackup.kt`, import SAF/ActivityResult, test `ParameterCatalogPanelTabletTest.kt`, documentazione `docs/local-program-backup-v1.md` e report 048/050. Individuare le classi effettive prima di modificare.

## Procedura
1. Sincronizzare main e registrare SHA, device/emulatore, versione Android, app version, build variant.
2. Eseguire Gradle unit + assemble + androidTest; riportare runner, conteggi e skipped separati.
3. Con file **sintetici** e selettore Android reale: JSON valido→anteprima read-only→nessuna azione apply; JSON errato/duplicati/oversize/OS mismatch→errore; annullamento picker; riapertura dopo rotazione/background.
4. Importare Program SysEx **sintetico** supportato dal parser e salvarne backup con CreateDocument; leggere il file salvato, confrontare hash e roundtrip byte-identico; provare annullamento, storage negato e input invalido. Non installare sulla PC1X.
5. Se non è disponibile tablet/emulatore, consegnare suite automatica e segnare gate real-device non verificato; non dichiarare test eseguiti.
6. Nessun MIDI TX, Program write, firmware, file dump reale; nessun backup nel repo.

## Accettazione
Evidenze riproducibili per picker effettivo, hash del backup sintetico, blocco apply, regressioni e screenshot redatti; `coordination/results/PC1X-053/REPORT.md` + manifest con SHA sorgente e comandi. Eventuali fix minimi solo su propri file non concorrenti.
