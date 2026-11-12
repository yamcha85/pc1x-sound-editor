# Hardware PC1X — mappa preliminare

Dagli schemi Engine Board PC1X (vedi sources.md):

| Componente | Identificativo | Funzione/questione aperta |
|---|---|---|
| Motorola MC68331 | U1 | CPU e firmware |
| SRAM 256K x 16 | U4 | RAM di lavoro |
| MABEL-2 (x2) | U7 / U8 | Elaborazione/sintesi sonora, logica interna da chiarire |
| LISA | U13 | Blocco digitale per la catena audio, funzioni da confermare |
| PC2ROM (x4) | U21 / U22 / U24 / U25 | Dati sonori in ROM |
| ROM OPTION | J7 | Connessione per espansione sound ROM |
| AK4382 | U28 | Convertitore audio digitale/analogico |

### Ipotesi di architettura

Tastiera/MIDI → MC68331 → MABEL-2/LISA con dati da PC2ROM → AK4382 → uscite audio.

È una rappresentazione concettuale, **non una mappa bus verificata**.

### Punto decisivo

Aggiornare la Flash del sistema operativo e aggiungere nuove forme d'onda in Sound ROM sono problemi distinti. Per aggiungere nuovi campioni va compreso il formato della ROM (e potenzialmente va modificato l'hardware), non soltanto il file OS.
