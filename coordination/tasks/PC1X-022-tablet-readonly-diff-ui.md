# PC1X-022 — UI tablet: confronta due acquisizioni SysEx in sola lettura

**Priorità 1 · pending · dipendenze PC1X-017, PC1X-020, PC1X-021.** Esecutore: PC1X Next, quando avviato esplicitamente dall'utente.

## Obiettivo

Integrare il motore `ResearchProgramDiff` nell'app Android **canonica** `android/`, con una schermata Compose touch-first, landscape adattivo, per selezionare due file/acquisizioni locali dello stesso Program e vedere differenze raw per layer. Nessuna modifica Program e nessun invio MIDI.

## Criteri di accettazione

1. Picker Android SAF per due file locali `.syx` (non copiarli nel repo, né caricarli online), lettura con limiti dimensionali e gestione permessi, annullamento e errori senza crash. Il confronto avviene solo in memoria; nessuna persistenza dei dump in log o analytics.
2. Usare `ResearchProgramDiff.compare` senza duplicare codec. Mostrare nome, hash abbreviati, numero layer, contatore delta e lista scrollabile per offset/valori prima-dopo e layer candidato. Etichette chiare: `RAW / ipotesi strutturale`, non parametri audio convalidati.
3. Messaggi distinti per checksum invalido, header/Program diverso, dimensione incompatibile e nessun delta; non presentare errore come risultato di successo.
4. UI adattiva a landscape tablet e portrait, controlli touch leggibili, accessibilità; non sostituire o rompere schermate esistenti.
5. Test JVM per view-model/stati ed errori, test Compose strumentali **compilati** con fixture sintetiche e risultato documentato. Se emulator/tablet non disponibile, dichiarare test strumentali non eseguiti, non accettare come verifica UX hardware.
6. CI Android verde e APK artefatto; report/manifest con prove, limiti e screenshot solo se davvero acquisiti. Nessun MIDI output, patch, backup/export SysEx o modifica di PC1X fisica.

**Nota:** non confondere questo task read-only con PC1X-018 editing, che resta blocked.
