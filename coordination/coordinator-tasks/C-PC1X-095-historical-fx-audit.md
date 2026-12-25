# C-PC1X-095 — Audit circoscritto readback FX storico

Owner ChatGPT coordinator, P1; base `0a42ea6360acf7d9d4e36ea08aa4c794f099bdde`. Dipendenze PC1X-152/159 accepted. Esiste una prova già documentata nella sorgente locale `2026-11-11-generated-fx-proof/README.md`, non una nuova prova hardware.

Verificare offline la catena baseline/readback/restore dichiarata nella sorgente: confronto SHA e dimensioni delle tre catture ai pin dichiarati, differenze integrali dei frame e identità del restore. Riutilizzare l'audit PC1X-152 e le sue validazioni sul corpo; non inferire valore sul display, risposta acustica, indipendenza della baseline o scrivibilità generale. Controllo negativo: readback non identico a baseline e restore identico. Nessuna nuova cattura, MIDI, scrittura o payload. Dati grezzi e percorsi privati local_only.

Budget una sola catena e un controllo dei pin, stop se input mancanti o non corrispondenti. Report e manifest in `coordination/coordinator-results/C-PC1X-095/`; self-review esplicita, gate `python tools/run_task_checks.py --base 0a42ea6360acf7d9d4e36ea08aa4c794f099bdde`. Registrare esiti e limiti e mantenere zero promozioni.
