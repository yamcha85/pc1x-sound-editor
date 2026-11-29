# Hardware PC1X — mappa preliminare

Dagli schemi Engine Board PC1X (vedi sources.md):

| Componente | Identificativo | Funzione/questione aperta |
|---|---|---|
| Motorola MC68331 | U1 | CPU e firmware |
| SRAM 256K x 16 | U3 | RAM di lavoro |
| Flash AM29F160 | U4 | Firmware e oggetti del sistema |
| MABEL-2 (x2) | U7 / U8 | Elaborazione/sintesi sonora, logica interna da chiarire |
| LISA | U13 | Blocco digitale per la catena audio, funzioni da confermare |
| PC2ROM (x4) | U21 / U22 / U24 / U25 | Dati sonori in ROM |
| ROM OPTION | J7 | Connessione per espansione sound ROM |
| AK4382 | U28 | Convertitore audio digitale/analogico |

### Ipotesi di architettura

La CPU MC68331 accede a MABEL-2 e LISA tramite una finestra di chip-select; i MABEL condividono il bus verso PC2ROM. Il MABEL master è collegato anche alle linee digitali del DAC AK4382. Il dettaglio dei registri e della funzione interna dei chip resta da ricostruire.

È una rappresentazione concettuale, **non una mappa bus verificata**.

### Punto decisivo

Aggiornare la Flash del sistema operativo e aggiungere nuove forme d'onda in Sound ROM sono problemi distinti. Per aggiungere nuovi campioni va compreso il formato della ROM (e potenzialmente va modificato l'hardware), non soltanto il file OS.
