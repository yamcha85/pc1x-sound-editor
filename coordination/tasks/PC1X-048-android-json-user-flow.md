# PC1X-048 — Flusso AI esterna → JSON → anteprima Android senza scrittura

**Priorità:** P1. **Responsabile:** PC1X Next / Codex. **Dipendenze:** PC1X-045; riusare PC1X-038.

## Obiettivo e risultato atteso
Permettere a un'AI esterna di produrre un JSON comprensibile all'app e ottenere una anteprima sicura, non una modifica simulata della tastiera.

## Attività operative
1. Audit delle funzioni PC1X-038 e dei contratti JSON già esistenti; evitare duplicati.
2. Definire esempio sintetico completo: snapshot contestualizzato (modello, OS, Program/layer, versione schema), richiesta patch e risultato di validazione.
3. Verificare import tramite Android SAF, gestione versioni schema, ID inesistenti, tipi errati, contesto OS sbagliato, range sconosciuto e patch duplicate.
4. Visualizzare diff chiaro tra originale e proposta, spiegando per ogni campo se è read-only e perché non si può applicare.
5. Conservare soltanto bozza offline, con reset/undo coerente con le capacità effettive; se undo non è implementato, disabilitarlo esplicitamente.
6. Scrivere un prompt/template breve da usare con ChatGPT esterno che non chieda di inventare offset o valori.

## Criteri di accettazione
- [ ] Esempio JSON e test positivi/negativi riproducibili; UI mostra canApply=false per campi non autorizzati.
- [ ] Nessuna API TX/Program write e nessuna promessa di suono applicato.
- [ ] Build, test e screenshot; compatibilità retroattiva documentata.
- [ ] `REPORT.md` e `manifest.json` in `coordination/results/PC1X-048/` con commit, comandi, ambiente, risultati, artefatti e limiti; file grandi/binari non versionati nel sorgente.
- [ ] Stato `submitted` solo dopo consegna; accettazione riservata al coordinatore.

## Vincoli di sicurezza e qualità
PC1X OS 1.01 è il target reale; non inferire PC1X da PC2/OS2.02. Tutti i 56 campi restano read-only finché non esistono prove e autorizzazioni. Niente MIDI outbound, SysEx, modifica Program, flash, test sulla tastiera o installazione sul dispositivo dell'utente senza consenso specifico. Nessun dump, firmware, audio proprietario o segreto nel repository. Conservare l'app Android funzionante, testare prima del merge, evitare codice duplicato e documentare i blocchi reali senza dichiarare successi non verificati.
