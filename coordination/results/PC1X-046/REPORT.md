# PC1X-046 — guida primo avvio e diagnostica

**Esito:** checklist consegnata; pagina About/Diagnostica e casi negativi JSON sono inclusi nell'APK 0.1.0 descritto in PC1X-045.

La pagina **Advanced → About** espone versione app, commit, API Android, sessione offline e stato MIDI senza inviare messaggi. Il cold start mostra `OFFLINE`; nei test sul TB370FU non è stato richiesto accesso USB/MIDI. Il runner Compose verifica About e che la schermata rimanga offline.

La checklist per l'utente è in [USER-CHECKLIST.md](USER-CHECKLIST.md), con sette passi, esiti attesi ed errori SAF/JSON/Program. La guida usa il link e SHA dell'APK della release privata PC1X-045.

## QA realmente eseguita

- Installazione/upgrade via ADB Wi-Fi sul Lenovo TB370FU, Android 15/API 35; apertura, vista offline, default `Stereo Grand`, navigazione al catalogo, rotazione portrait/landscape e About incluse nella suite tablet.
- Test strumentali: 28/28 via `adb shell am instrument`; dettagli e limitazione runner Gradle/UTP in PC1X-045.
- I test Kotlin coprono preview sintetica JSON bloccata e casi errati; nessuna telemetria.
- Il ritorno manuale da un SAF file picker non è stato ripetuto in questa sessione. La conservazione di una libreria personale preesistente durante upgrade/disinstallazione non è stata misurata. La checklist avverte che uninstall elimina i dati locali.

Nessun MIDI TX, SysEx, collegamento alla PC1X o firmware è stato coinvolto.
