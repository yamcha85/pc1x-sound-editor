# PC1X-050 — Preparazione import Program originale e backup offline

**Priorità:** P1. **Responsabile:** PC1X Next / Codex. **Dipendenze:** PC1X-045; coordinarsi con PC1X-044.

## Obiettivo e risultato atteso
Preparare importazione e backup locale di Program originali in vista delle due prove future, senza autorizzare trasferimenti alla tastiera.

## Attività operative
1. Audit del codec PC1X OS1.01, framing, lunghezze, checksum, identificativi dispositivo e indirizzamento; marcare ogni ipotesi non verificata.
2. Definire formato di backup locale e metadati (hash, sorgente, modello, OS, slot di origine/destinazione proposto) separando bytes da informazioni di controllo.
3. Usare fixture sintetiche per import valido, checksum errato, lunghezza errata, device/OS mismatch, duplicato e input eccessivo; bloccare senza modificare originali.
4. Implementare dry-run con confronto byte-identico e preview; se non si può provare la reversibilità, non abilitare export di Program modificati.
5. Definire criteri di stop e preflight per PC1X-044, senza duplicare preparazione artistica dei preset né chiedere ora prove hardware.
6. Nessun dump reale nel repository, log o screenshot; materiale originale soltanto locale e con consenso.

## Criteri di accettazione
- [ ] Import/backup dry-run con test negativi e log; dati originali immutabili.
- [ ] Zero MIDI TX/SysEx, zero scrittura slot; limiti esplicitati.
- [ ] Report dei gate mancanti prima di prove A/B.
- [ ] `REPORT.md` e `manifest.json` in `coordination/results/PC1X-050/` con commit, comandi, ambiente, risultati, artefatti e limiti; file grandi/binari non versionati nel sorgente.
- [ ] Stato `submitted` solo dopo consegna; accettazione riservata al coordinatore.

## Vincoli di sicurezza e qualità
PC1X OS 1.01 è il target reale; non inferire PC1X da PC2/OS2.02. Tutti i 56 campi restano read-only finché non esistono prove e autorizzazioni. Niente MIDI outbound, SysEx, modifica Program, flash, test sulla tastiera o installazione sul dispositivo dell'utente senza consenso specifico. Nessun dump, firmware, audio proprietario o segreto nel repository. Conservare l'app Android funzionante, testare prima del merge, evitare codice duplicato e documentare i blocchi reali senza dichiarare successi non verificati.
