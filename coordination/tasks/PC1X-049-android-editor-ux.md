# PC1X-049 — Editor tablet: navigazione gerarchica e filtri di evidenza

**Priorità:** P1. **Responsabile:** PC1X Next / Codex. **Dipendenze:** PC1X-045 e integrazione grafica PC1X-043.

## Obiettivo e risultato atteso
Rendere navigabile su tablet il catalogo crescente di parametri senza appesantire la UI e senza mostrare controlli di editing fittizi.

## Attività operative
1. Audit UX PC1X-043 e screenshot attuali; elencare problemi reali prima di intervenire.
2. Gerarchia Program → layer → famiglie con breadcrumb, ricerca per ID/etichetta, filtri per OS, evidenza e read-only.
3. Scheda dettaglio con descrizione, valore solo se realmente noto, offset contestualizzato, fonte e motivo del blocco; unknown deve apparire unknown.
4. Gestire liste lunghe, orientamento portrait/landscape, stato ricerca dopo navigazione e layout tablet; niente obbligo TalkBack come gate.
5. Conservare accesso alle funzioni offline esistenti e non spostare in primo piano split/loop.
6. Verificare screenshot e test Compose, prestazioni di scorrimento e nessuna regressione di avvio.

## Criteri di accettazione
- [ ] Navigazione coerente sui 56 candidati e predisposta a nuovi gruppi.
- [ ] Nessuno slider attivo per 0/56 writable; errori/unknown comprensibili.
- [ ] Build APK, screenshot portrait/landscape e report regressioni.
- [ ] `REPORT.md` e `manifest.json` in `coordination/results/PC1X-049/` con commit, comandi, ambiente, risultati, artefatti e limiti; file grandi/binari non versionati nel sorgente.
- [ ] Stato `submitted` solo dopo consegna; accettazione riservata al coordinatore.

## Vincoli di sicurezza e qualità
PC1X OS 1.01 è il target reale; non inferire PC1X da PC2/OS2.02. Tutti i 56 campi restano read-only finché non esistono prove e autorizzazioni. Niente MIDI outbound, SysEx, modifica Program, flash, test sulla tastiera o installazione sul dispositivo dell'utente senza consenso specifico. Nessun dump, firmware, audio proprietario o segreto nel repository. Conservare l'app Android funzionante, testare prima del merge, evitare codice duplicato e documentare i blocchi reali senza dichiarare successi non verificati.
