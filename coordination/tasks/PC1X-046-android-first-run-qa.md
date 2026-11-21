# PC1X-046 — Primo avvio Android: checklist utente e diagnosi problemi

**Priorità:** P0. **Responsabile:** PC1X Next / Codex. **Dipendenze:** PC1X-045 per identificare l'APK di riferimento.

## Obiettivo e risultato atteso
Ridurre a pochi minuti il primo collaudo da parte dell'utente e rendere diagnosticabili i problemi senza raccogliere dati sensibili.

## Attività operative
1. Analizzare le schermate esistenti prima di aggiungere nuove funzioni; riusare componenti PC1X-043.
2. Implementare, solo se manca, pagina About/Diagnostica con versione, build commit, Android API, modalità offline e stato permessi MIDI senza inviare messaggi.
3. Preparare una checklist utente in 5–8 passaggi: installazione, primo avvio, navigazione 56 candidati, selezione, preview JSON sintetico, SAF import/export, rotazione, riapertura.
4. Aggiungere messaggi di errore utili per file non valido, SAF negato e versione JSON non supportata; non mostrare stack trace o dump.
5. Testare aggiornamento APK senza perdita di dati locali e gestione del ritorno dall'app file picker; documentare esattamente cosa è stato verificato su dispositivo reale e cosa solo su emulatore.

## Criteri di accettazione
- [ ] Guida breve e schermata diagnostica realmente utilizzabili.
- [ ] Test di primo avvio e casi negativi con log/screenshot; niente MIDI TX.
- [ ] Nessuna telemetria o raccolta di dati personali.
- [ ] `REPORT.md` e `manifest.json` in `coordination/results/PC1X-046/` con commit, comandi, ambiente, risultati, artefatti e limiti; file grandi/binari non versionati nel sorgente.
- [ ] Stato `submitted` solo dopo consegna; accettazione riservata al coordinatore.

## Vincoli di sicurezza e qualità
PC1X OS 1.01 è il target reale; non inferire PC1X da PC2/OS2.02. Tutti i 56 campi restano read-only finché non esistono prove e autorizzazioni. Niente MIDI outbound, SysEx, modifica Program, flash, test sulla tastiera o installazione sul dispositivo dell'utente senza consenso specifico. Nessun dump, firmware, audio proprietario o segreto nel repository. Conservare l'app Android funzionante, testare prima del merge, evitare codice duplicato e documentare i blocchi reali senza dichiarare successi non verificati.
