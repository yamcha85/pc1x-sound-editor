# PC1X-045 — Pubblicare APK Android installabile per prova offline su tablet

**Priorità:** P0. **Responsabile:** PC1X Next / Codex. **Dipendenze:** Indipendente da nuove mappature e dal task PC1X-044.

## Obiettivo e risultato atteso
Consegnare all'utente un APK installabile sul proprio tablet Android, con download diretto e istruzioni verificabili. Il task è completato solo quando il file è effettivamente disponibile, non quando Gradle dice BUILD SUCCESSFUL.

## Attività operative
1. Sincronizzare main e identificare commit, applicationId, minSdk, versione, signing debug e percorso esatto dell'APK.
2. Eseguire build Gradle pertinente e test unitari; distinguere APK app-debug.apk da APK androidTest; raccogliere hash SHA-256 e dimensioni.
3. Scegliere un canale di distribuzione accessibile all'utente: artifact GitHub Actions o prerelease privata; verificare che URL e permessi permettano il download. Se Actions è bloccato da billing, registrare blocco reale e un'alternativa sicura, senza inventare URL.
4. Eseguire smoke test offline su dispositivo/emulatore disponibile, incluse apertura, catalogo read-only, JSON sintetico, cambio orientamento.
5. Scrivere guida installazione Android con passaggi essenziali, upgrade/disinstallazione, nome pacchetto, verifica SHA, eventuale avviso per installazione da fonte autorizzata.

## Criteri di accettazione
- [ ] APK realmente scaricabile, nome/versione/hash/commit documentati e link verificato.
- [ ] Build e test con log; nessun dump, firmware o dato proprietario incluso.
- [ ] Funzioni non verificate disabilitate; nessun MIDI outbound o SysEx.
- [ ] `REPORT.md` e `manifest.json` in `coordination/results/PC1X-045/` con commit, comandi, ambiente, risultati, artefatti e limiti; file grandi/binari non versionati nel sorgente.
- [ ] Stato `submitted` solo dopo consegna; accettazione riservata al coordinatore.

## Vincoli di sicurezza e qualità
PC1X OS 1.01 è il target reale; non inferire PC1X da PC2/OS2.02. Tutti i 56 campi restano read-only finché non esistono prove e autorizzazioni. Niente MIDI outbound, SysEx, modifica Program, flash, test sulla tastiera o installazione sul dispositivo dell'utente senza consenso specifico. Nessun dump, firmware, audio proprietario o segreto nel repository. Conservare l'app Android funzionante, testare prima del merge, evitare codice duplicato e documentare i blocchi reali senza dichiarare successi non verificati.
