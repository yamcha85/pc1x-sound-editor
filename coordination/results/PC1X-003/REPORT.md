# PC1X-003 — quarta funzione DSP1: PARA MID

Prova EDITOR_PC2: PC2 Manager 1.1, Wine in contenitore isolato con rete `none` e MIDI simulato, Solar Lead layer 1, Single Layer Edit, Natural ON, Algorithm 1. Nessuna prova hardware PC1X e nessuna modifica diretta ai byte. I file `.pc2` restano locali; screenshot e manifest sono pubblicati.

Dal riferimento normalizzato A1, riaperto con `2POLE LOWPASS` e `Clipping Medium` ([schermata](A1-reopen.png)), è stato cambiato solo il selettore GUI DSP1 a **PARA MID**. Il file `var` è stato salvato, chiuso e riaperto: l'editor mostra **Frequency (PARA MID)** ([schermata](variant-reopen.png)). Il confronto completo dei file da 82752 byte rileva due differenze, relative al layer 183 `02 → 33` e 227 `05 → 00`. L'associazione `33` / PARA MID è osservata in questo contesto editor PC2; il secondo byte è variato automaticamente, e non è dimostrata un'enumerazione valida in altri contesti o sul PC1X.

È stato riportato il selettore a `2POLE LOWPASS` e `Clipping` a `Medium`, salvando `ret` e riaprendolo ([schermata](return-reopen.png)). **Il ritorno non è byte-identico ad A1**: resta il relativo 227 `05 → 01`. Il file `ret` è byte-identico al precedente C, già caratterizzato come LOWPASS / Medium con relativo 227 `01`. Non viene assegnato un significato non provato al bit residuo.

## Differenze complete

Offset zero-based; corpo Solar Lead a 50374 nel file, layer 1 a 194 nel corpo.

| Confronto | File | Corpo PC2 | Relativo layer | Prima → dopo |
|---|---:|---:|---:|---|
| A1 → var | 50751 | 377 | 183 | `02 → 33` |
| A1 → var | 50795 | 421 | 227 | `05 → 00` |
| var → ret | 50751 | 377 | 183 | `33 → 02` |
| var → ret | 50795 | 421 | 227 | `00 → 01` |
| A1 → ret | 50795 | 421 | 227 | `05 → 01` |

SHA-256: A1 `d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d`; var `e96df1eebd7ee30236e21eb51c5c1b778c6e9d8819e52a1c30c8e209b93dda85`; ret `ad0d036d43764eb93136832f3080a17c894e0985390b18f4b74cd178a0ba015f`. Il [manifest](manifest.json) contiene dimensioni, hash, percorsi locali e diff completi. Gli screenshot consentono la review GUI; senza i `.pc2` locali non è possibile ricalcolare indipendentemente i diff.
