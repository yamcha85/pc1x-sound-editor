# C-PC1X-187 — Correzione indirizzamento PC indicizzato nel replay

Self-review, nessuna revisione indipendente. L'interprete CPU32 gestisce ora il caso diretto PC-relative con estensione completa che Capstone rappresenta come base-displacement con base PC. La correzione controlla opcode e bit dell'estensione, usa come base l'indirizzo della word di estensione e conserva il rifiuto delle forme indirette non supportate. Le fixture sintetiche verificano spostamento negativo, indice word con segno e scala 2, registro ignoto e rifiuto dell'indirezione.

Le tre continuazioni del report C-PC1X-186 con flag sintetico 0, 1, 2 superano l'istruzione a 546438 e si arrestano tutte a 522904 su una word scratch non inizializzata `PROGRAM+0x11c`. Non è stata osservata una lettura ancorata della word FUN. Gli stessi inizializzatori e flag ipotetici del report precedente restano espliciti; non indicano lo stato della tastiera. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

## Replica

Eseguire `python -m unittest tests.test_pc1x_note_on_consumer` e il replay riportato in [C-PC1X-186](../C-PC1X-186/REPORT.md) usando gli input locali e il codice aggiornato. In ciascuno scenario il writer a 546336 rimane associato alla lettura del callback, ma il prossimo arresto è `uninitialized scratch read`, sito 522904, target GLOBALS+12572. Gli input proprietari restano locali.

## Verifica

Gate completo PASS 12/12 su `8aba7414a40a95e358e503973b4e5222a8be8aab`: 617 test Python eseguiti con 2 skip, controlli di catalogo e coordinamento e test/build Android PASS. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-b1sg0l5w`. Nessuna installazione o prova fisica.
