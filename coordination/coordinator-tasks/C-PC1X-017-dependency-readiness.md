# C-PC1X-017 — Audit dipendenze editor Android e piano di sblocco

Owner: ChatGPT coordinator. Priorità P1. Dipende da C-PC1X-016. Solo analisi statica della coda Codex; non implementare Android né reclamare PC1X-036/039.

## Accettazione
- Registrare stati e prerequisiti di PC1X-036/037/038/039 in formato JSON machine-readable.
- Distinguere task immediatamente eseguibili da task dipendenti, senza promuovere campi non verificati.
- Esplicitare che la CI non è provata da una ricerca di run limitata ai pull request.
- Non inviare MIDI/SysEx e non toccare la coda Codex.
