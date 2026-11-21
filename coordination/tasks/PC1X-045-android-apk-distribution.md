# PC1X-045 — Distribuire APK Android di prova offline (P0)

**Obiettivo utente immediato:** poter installare e provare l'app Android sul proprio tablet, senza compilazione manuale e senza attendere il completamento della ricerca dei parametri.

## Implementazione
1. Da `main` aggiornato, verificare Gradle e costruire un APK **debug installabile** (non AndroidTest); registrare SHA-256, dimensione, versione, applicationId e commit sorgente. Non pubblicare file proprietari o dump.
2. Pubblicare il binario tramite **GitHub Actions artifact** con retention ragionevole o release prerelease privata nel repository; scegliere un canale realmente accessibile all'utente. Se Actions è bloccato per billing, non dichiarare pubblicato: valutare upload tramite un canale consentito e documentare il blocco. Non committare APK nel repository sorgente per aggirare il problema.
3. Fornire URL esatto alla pagina di download, nome APK, SHA-256, requisiti Android, procedura essenziale d'installazione, cosa funziona offline e cosa è disabilitato. Attenzione: l'utente non deve installare l'APK androidTest.
4. Smoke test offline sul tablet/emulatore disponibile: apertura, catalogo 56 read-only, preview JSON sintetico, navigazione migliorata PC1X-043; nessuna scrittura o TX MIDI/SysEx. Non installare sul dispositivo dell'utente senza richiesta separata.
5. Salvare `coordination/results/PC1X-045/REPORT.md` e `manifest.json`, aggiornare la propria queue a submitted; distinguere build esistente, artifact pubblicato e download realmente verificato.

**Vincoli:** 0/56 writable; nessun MIDI outbound, SysEx, test PC1X fisica, flash o modifica Program. Non esporre segreti o dati proprietari. Non alterare le PR già integrate. Se il canale di distribuzione è bloccato, consegnare esattamente il blocker e il passo minimo richiesto, senza simulare disponibilità.
