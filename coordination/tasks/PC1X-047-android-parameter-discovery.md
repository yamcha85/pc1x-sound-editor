# PC1X-047 — Catalogo parametri completo: gap analysis e roadmap misurabile

**Priorità:** P0. **Responsabile:** PC1X Next / Codex. **Dipendenze:** Nessuna dipendenza dall'APK; può procedere in parallelo.

## Obiettivo e risultato atteso
Trasformare i 56 campi candidati in una roadmap concreta verso un editor completo, senza confondere campi osservati, semantica provata e scrivibilità.

## Attività operative
1. Leggere atlante v0.14, proof cards, matrice C-PC1X-051 e missione V3; censire famiglie Program common, layer, keymap, DSP1/2, FX, envelopes, LFO, FUN, controller, Setup e routing.
2. Creare inventario machine-readable dei gruppi con: source_ref, OS, context, observed_vs_hypothesized, semantic_status, readback_status, write_status, missing_evidence, priority, dependencies.
3. Separare ciò che è documentato per PC1X OS1.01 da PC2 e da firmware PC1X OS2.02. Nessun range/enum/offset inventato.
4. Individuare le 10 verifiche read-only più informative, con condizioni e criteri stop; non eseguire prove hardware.
5. Produrre una vista di copertura per gruppi con denominatore dichiarato (gruppi noti), senza attribuire una percentuale di completamento del motore senza inventario completo.
6. Testare unicità ID, integrità riferimenti e fail-closed di tutti i campi.

## Criteri di accettazione
- [ ] Inventario JSON validabile e report con lacune ordinate per valore tecnico.
- [ ] Nessun candidato promosso writable; ogni ipotesi ha fonte e livello di certezza.
- [ ] Nessuna duplicazione dei 56 record senza collegamento agli ID originali.
- [ ] `REPORT.md` e `manifest.json` in `coordination/results/PC1X-047/` con commit, comandi, ambiente, risultati, artefatti e limiti; file grandi/binari non versionati nel sorgente.
- [ ] Stato `submitted` solo dopo consegna; accettazione riservata al coordinatore.

## Vincoli di sicurezza e qualità
PC1X OS 1.01 è il target reale; non inferire PC1X da PC2/OS2.02. Tutti i 56 campi restano read-only finché non esistono prove e autorizzazioni. Niente MIDI outbound, SysEx, modifica Program, flash, test sulla tastiera o installazione sul dispositivo dell'utente senza consenso specifico. Nessun dump, firmware, audio proprietario o segreto nel repository. Conservare l'app Android funzionante, testare prima del merge, evitare codice duplicato e documentare i blocchi reali senza dichiarare successi non verificati.
