# PC1X-002 — selettore DSP2 osservato nell'editor PC2

Solo EDITOR_PC2: PC2 Manager 1.1, Wine isolato con rete `none`, MIDI simulato, Solar Lead layer 1, Single Layer Edit e Natural ON. Nessuna prova hardware PC1X. I `.pc2` restano locali; screenshot e manifest sono pubblicati.

L'algoritmo 1 di A1 presenta `PITCH → 2POLE LOWPASS → AMP` e non espone un blocco DSP2 separato. Nell'editor è stato selezionato **Algorithm 2**, creando un riferimento intermedio `base` salvato e riaperto, con `PITCH → LOPASS → SHAPER → AMP`. Il secondo blocco apre la pagina **Amount (SHAPER)**, contrassegnata `DSP2`; il menu espone `SHAPER` e `DIST`. [Riferimento riaperto](base-reopen.png) · [menu](DSP2-menu.png).

Cambiando soltanto il selettore GUI DSP2 da `SHAPER` a `DIST`, si ottiene `var`, salvato, chiuso e riaperto: la pagina mostra **Drive (DIST)** ([screenshot](variant-reopen.png)). Il confronto completo dei file normalizzati mostra un solo byte modificato, relativo layer **199: `13 → 14`**. Questa è una correlazione controllata di quei due valori nel contesto PC2 Solar Lead Algorithm 2; non implica un'enumerazione universale o compatibilità PC1X.

## Differenze complete

Tutti i file sono lunghi 82752 byte. Offset zero-based nel file / corpo PC2 / layer 1, rispettivamente; il corpo inizia a 50374, il layer a 194 nel corpo. Il [manifest](manifest.json) contiene tutti i byte prima/dopo e gli SHA-256.

| Confronto | File | Corpo | Relativo layer | Prima → dopo |
|---|---:|---:|---:|---|
| A1 → base (cambio Algorithm 1→2) | 50748 | 374 | 180 | `01 → 02` |
| A1 → base | 50751 | 377 | 183 | `02 → 0F` |
| A1 → base | 50795 | 421 | 227 | `05 → 07` |
| base → var (DSP2 SHAPER→DIST) | 50767 | 393 | 199 | `13 → 14` |
| var → ret (DIST→SHAPER) | 50767 | 393 | 199 | `14 → 13` |
| var → ret | 50795 | 421 | 227 | `07 → 0B` |
| base → ret | 50795 | 421 | 227 | `07 → 0B` |
| base → ret2 | — | — | — | nessuna differenza |

Il primo ritorno `ret` riaperto mostra SHAPER ma `Clipping None` invece del `Medium` iniziale ([screenshot](return-reopen.png)); non è byte-identico. Riportando manualmente Clipping a Medium e salvando `ret2`, il file è identico a `base` su tutti i byte; `ret2` è stato chiuso e riaperto ([screenshot](return-restored-reopen.png)). Il valore iniziale e quello restaurato del byte 227 sono `07`; la sua codifica completa non viene dedotta da questa prova.

Gli screenshot e gli hash dei file locali documentano la prova GUI. Un revisore privo dei `.pc2` può verificare indipendentemente screenshot e coerenza dei metadati, non ricalcolare i diff dei file originali. Le interpretazioni PC1X restano candidate strutturali e non testate.
