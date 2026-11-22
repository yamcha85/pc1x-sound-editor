# PC1X-055 — preparazione prova Aurora Lead

**Esito:** consegna `submitted` per la Fase A offline. La Fase B audio/hardware resta chiusa e richiede evidenze e consenso separato.

## Cosa contiene davvero Aurora Lead

Nel commit sorgente `e36257eff50de1d0c91707c29d3505361c4c75a8`, la schermata `Advanced → SOUND TEST` è implementata in `android/app/src/main/java/it/giuseppe/pc1xcontrol/ui/TwoSoundTrialPanel.kt`. La card Aurora indica `Sound-design brief only · no Program payload`; i pulsanti `TRY SOUND A/B` sono disabilitati e non hanno callback. Il brief locale `docs/sound-design/original-preset-001-aurora-lead.md` è una specifica creativa. Non c'è un payload Program PC1X OS 1.01 né un suono generato dall'app.

Il r3 presente sul tablet è `pc1x-next-v0.1.0-debug-r3-20261121.apk`, versione 0.1.0 / versionCode 1, SHA-256 `29C1C9A641FA4CA4F30147EFB01001EB15F2792587764494ED8FBEF95D0737C3`. La schermata osservata mostra inoltre `0/56 generally writable fields`, nessuno slot di destinazione confermato e nessun trasferimento attivo.

## Percorso offline riproducibile

1. Avvia PC1X Next sul tablet.
2. Tocca **ADVANCED**.
3. Tocca **SOUND TEST**.
4. Leggi la card **SOUND B · NEW DESIGN — Aurora Lead** e le sue etichette di origine/stato. `TRY SOUND B` deve apparire disabilitato.

Esito atteso: consultazione del brief e dei limiti; nessun audio, selezione Program reale, MIDI o SysEx. Screenshot: [aurora-sound-test.png](aurora-sound-test.png).

Questa è una prova offline della preparazione UI, non la prova del timbro Aurora. Per ascoltare Aurora sulla PC1X manca un Program creato con campi serializzabili e convalidati: il backup originale non è presente nel checkout, l'allowlist resta 0/56, non è stato confermato uno slot sicuro e `User 001` non va sovrascritto. Un hash del vecchio Program non può ricostruirne i byte. Non ho fabbricato un file che sembri installabile.

## Test eseguiti

- Build `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest`: `BUILD SUCCESSFUL`.
- Unit JVM: 128, 0 fallimenti/errori, 32 skipped.
- `:app:connectedDebugAndroidTest` sul Lenovo TB370FU Android 15/API 35 via ADB Wi-Fi: 30, 0 fallimenti, 0 skipped.
- Verifica della schermata r3 sul tablet: card Aurora leggibile, stato `NOT READY`, CTA disabilitata; nessuna funzione di invio esposta.

La build non modifica il firmware. Non è stata collegata la PC1X né eseguita trasmissione, prova audio o acquisizione MIDI.

## Gate per una futura prova fisica

1. Recuperare un backup originale noto e conservarlo fuori da GitHub; verificarne frame, nome, dimensione, hash e readback documentato.
2. Ottenere la prova dei campi PC1X OS 1.01 effettivamente modificabili e un serializer limitato a quell'allowlist; nessun dato derivato dal solo editor PC2 basta.
3. Identificare un Program User di prova e verificarne esplicitamente la disponibilità, senza usare User 001.
4. Preparare diff, backup e rollback verificabile prima di qualsiasi scrittura.
5. Chiedere consenso specifico su payload e destinazione prima di ogni invio/test hardware.

Finché questi gate non sono soddisfatti, Aurora è solo un brief visibile nell'app: non può essere selezionata per suonare sulla PC1X.
