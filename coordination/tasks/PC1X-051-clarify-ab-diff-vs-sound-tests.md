# PC1X-051 — Correggere ambiguità «Suono A/B» nel comparatore SysEx Android

**Priorità P0 · Codex · dipendenze: PC1X-043 (accepted) · indipendente da PC1X-044.**

## Problema riprodotto e causa nel sorgente
L'utente preme A e B aspettandosi due suoni da provare, ma si apre il selettore documenti Android. In `android/app/src/main/java/it/giuseppe/pc1xcontrol/ui/Pc1xApp.kt`:
- righe circa 209–210: `diffPickerA` e `diffPickerB` usano `LocalOpenDocument()`;
- riga circa 427: `ResearchDiffPanel(onSelect=...)` avvia `launch(arrayOf("*/*"))`.
Questo è **confronto di due file locali**, non trasferimento o scelta di preset. Non alterare la logica dei picker né abilitarne l'invio.

## Intervento richiesto
1. Ispezionare `ResearchDiffPanel` e tutte le stringhe, descrizioni e bottoni collegati; non fidarsi dei numeri di riga se main è cambiato.
2. Rinominare le etichette e l'intestazione in modo inequivocabile: «Confronta file SysEx», «Seleziona file A», «Seleziona file B», «Confronta file». Aggiungere una spiegazione breve e visibile **prima** dei bottoni: «A e B sono file locali da confrontare, non suoni da caricare sulla tastiera».
3. Se esiste già una sezione per i due test di suono PC1X-044, distinguerla esplicitamente e mostrarla come «Prova suono originale» / «Prova suono nuovo» **solo** se realmente implementata. Altrimenti inserire una nota non interattiva «Le due prove sonore non sono ancora disponibili»; non aggiungere bottoni finti o trasferimento.
4. Conservare accessibilità visiva, layout tablet, selezione SAF e confronto esistenti. Nessun nuovo permesso.
5. Aggiungere test Compose/stringhe dove possibile: le etichette non chiamano A/B «suoni»; il tap su «Seleziona file A/B» continua ad aprire il picker; nessun MIDI outbound è richiamato da questa UI.
6. Build APK e test pertinenti, screenshot prima/dopo se disponibili. Se non si dispone dell'ambiente Android, consegnare PR senza merge e documentare la mancata verifica.

## Criteri di accettazione
- [ ] A/B sono chiaramente identificati come **file SysEx locali**, non preset pronti.
- [ ] La nota sullo stato delle due prove sonore è veritiera e non abilita funzionalità incomplete.
- [ ] Picker e comparazione mantengono il comportamento originale; zero MIDI TX.
- [ ] Report e manifest in `coordination/results/PC1X-051/` con test reali, commit e limiti; `submitted` dopo consegna, review coordinatore prima dell'accettazione.

**Vincoli:** PC1X OS1.01, 0/56 writable. Nessun dump proprietario, nessun test hardware o invio SysEx. Non sovrapporsi al task PC1X-044 in_progress.
