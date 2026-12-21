# PC1X-046 — guida primo avvio e diagnostica

**Esito:** checklist consegnata; pagina About/Diagnostica e casi negativi JSON sono inclusi nell'APK 0.1.0 descritto in PC1X-045.

La pagina **Advanced → About** espone versione app, commit, API Android, sessione offline e stato MIDI senza inviare messaggi. Il cold start mostra `OFFLINE`; nei test sul TB370FU non è stato richiesto accesso USB/MIDI. Il runner Compose verifica About e che la schermata rimanga offline.

La checklist per l'utente è in [USER-CHECKLIST.md](USER-CHECKLIST.md), con sette passi, esiti attesi ed errori SAF/JSON/Program. La guida usa il link e SHA dell'APK della release privata PC1X-045.

## QA realmente eseguita

- Installazione/upgrade via ADB Wi-Fi sul Lenovo TB370FU, Android 15/API 35; apertura, vista offline, default `Stereo Grand`, navigazione al catalogo, rotazione portrait/landscape e About incluse nella suite tablet.
- Test strumentali: 28/28 via `adb shell am instrument`; dettagli e limitazione runner Gradle/UTP in PC1X-045.
- I test Kotlin coprono preview sintetica JSON bloccata e casi errati; nessuna telemetria.
- Alla consegna iniziale il ritorno SAF e la conservazione dei dati durante un upgrade in-place non erano stati misurati; il follow-up del coordinatore è riportato sotto. La disinstallazione non è stata usata per provare l'upgrade.

Nessun MIDI TX, SysEx, collegamento alla PC1X o firmware è stato coinvolto.

## Follow-up QA del coordinatore — 2026-12-21

Verifiche aggiuntive sul Pixel Tablet AVD `PC1X_Tablet_API_35` (Android 15/API 35, x86_64; Android Emulator 37.3.10). Nessun dispositivo fisico, interfaccia MIDI o rete ADB esterna è stato usato.

- **Aggiornamento dati locali:** APK PC1X-045 `0.1.0`, versionCode 1, SHA-256 `b3074405a7b00bcffaa560f20ce80ede5a9abe94d9ebfb2620c61d0b1bfc5f8c`, installato con `adb install`. Poi installata con `adb install -r` una build temporanea dello stato sorgente `7ec299297bbd729506ee2d789b13097219d7b073`, con versionCode 2/versionName `0.1.1-qa` impostati da init script Gradle esterno al checkout. APK test SHA-256 `1790e8c7c1367ed923d150d0172d00a55d9a0608da2a3e1b22ea832ba79747fc`; la firma debug coincide (certificato SHA-256 `d94a2513fbdd9f48165b613a3ebb827c8bc27af3cbf1aaf85bf3f0129989d8fe`). Nessun uninstall o wipe. Un record `LibraryPreset` sintetico è stato inserito direttamente nelle SharedPreferences dell'AVD (ADB root, solo per predisporre il dato di prova; non tramite la UI): prima e dopo l'upgrade l'hash del file è rimasto `61f731dd71b98ebe6eee7c83fd8f52b0809e5d656df3f7852a6bb3c2851cac9a`, e la UI ha mostrato `QA Persistence 046`.
- **SAF import/cancel:** in **Open JSON**, il tasto Back ha chiuso il picker e riportato il focus alla `MainActivity`. Una copia della fixture sintetica PC1X-048 (`sample-patch.synthetic.json`, SHA-256 `d641376689ffa55fa79e139ac26922a87b3b0a56b5b0738ff40ebe2eda86f04e`) è stata poi scelta da Downloads; la UI ha mostrato `File loaded locally`. La preview bloccata resta documentata dalla schermata e dal test PC1X-045 verificati sotto.
- **SAF export:** **Save registry** ha creato `Downloads/pc1x-registry.json`; la UI ha mostrato `Registry metadata saved locally`. Il file locale è JSON valido, 7.194 byte, SHA-256 `7263262bfe5d2031615244cb61248c98d395b825c565a785de29c6903bda8734`.
- **Diagnostica/offline:** su About sono stati osservati `Source commit: 7ec299297bbd`, `Android API: 35`, `MIDI session: OFFLINE` e la nota che non vengono richiesti permessi, scansionati dispositivi USB o inviati messaggi MIDI.

Il test di upgrade è una build di verifica (versionName/versionCode temporanei), non una nuova release. Il record sintetico è stato predisposto con ADB root e il test non verifica il flusso UI di creazione libreria. L'hash e il contenuto del log strumentale PC1X-045 (`OK (28 tests)`) e gli hash della schermata startup/preview JSON sono stati verificati contro il manifest originale; i test strumentali non sono stati rieseguiti in questo follow-up.

Screenshot, APK di verifica, SharedPreferences e JSON esportato restano **local_only** sotto `%LOCALAPPDATA%/Temp/opencode/`; dimensioni e SHA-256 sono elencati in `manifest.json`. L'AVD è stato arrestato dopo le prove. Nessun campo è stato promosso o reso scrivibile.

## Gate documentale

Sul commit `0124573cd7bf33623521d60822ccb74148a40342`, `python tools/run_task_checks.py --base 7ec299297bbd729506ee2d789b13097219d7b073`: **PASS**, metadata-only, 3/3 controlli (metadata JSON; queue PC1X 3 test; queue coordinatore 4 test), zero skip. Full suite e Android **NOT RUN** per scope metadata-only. Il controllo è stato ripetuto dopo aver registrato questo esito nel commit finale; il riepilogo è riportato nella consegna.
