# PC1X-006 — DSP2, Clipping e terza funzione

Esperimento EDITOR_PC2: PC2 Manager 1.1, Wine con rete `none`, MIDI simulato, Solar Lead layer 1, Single Layer Edit, Natural ON, Algorithm 2. Nessuna prova sulla PC1X né modifica diretta dei byte. I file `.pc2` rimangono locali; screenshot, metadati e diff sono pubblicati.

La base normalizzata e riaperta mostra **DSP2 SHAPER**, pagina `Amount (SHAPER)`, `Adjust 3.850 x`, `Key Start C -1 Unipolar`, `Key Track 0.000 x/key`, `Vel Track 0.00 x`, `Source 1 MIDI13`, `Depth 2.40 x`, `Source 2 OFF`, selettore `Depth OFF`, Min/Max `0.00 x`, `Clipping Medium` ([base](base-reopen.png)).

Ripetendo nella GUI `SHAPER → DIST → SHAPER`, DIST mostra `Quality Normal` al posto del controllo Clipping ([istantanea DIST](dist-edit.png)); tornando a SHAPER la GUI mostra **Clipping None** ([istantanea del ritorno](shaper-return-edit.png)), prima del salvataggio. La prova precedente PC1X-002 aveva salvato e riaperto DIST: base→DIST cambia il solo byte relativo 199 `13→14`, mantenendo 227 `07`. Il nuovo file `cycle`, dopo il ritorno a SHAPER, è stato salvato e riaperto ([schermata](cycle-reopen.png)): rispetto a DIST il 199 ritorna `14→13` e il 227 diventa `07→0B`. La transizione visualizzata a None è quindi osservata al rientro in SHAPER; non si attribuisce un comportamento audio allo strumento.

Portando manualmente Clipping da `None` a `Medium`, salvando `restored`, chiudendo e riaprendo, SHAPER/Medium ricompare ([schermata](restored-reopen.png)) e il file è **identico alla base** su tutti gli 82752 byte.

Da `restored`, identico alla base, è stato selezionato solo il terzo DSP2 **SW+SHP** e salvato `third`: dopo chiusura e riapertura la GUI mostra `Pitch (SW+SHP)` ([schermata](third-reopen.png)). Rispetto alla base cambiano due byte: relativo 199 `13→1B` e relativo 227 `07→03`. `1B` è associato a questa funzione nel contesto dell'editor PC2 testato; non è stabilita una tabella DSP globale.

## Differenze complete

Offset zero-based; corpo Solar Lead a 50374 nel file, layer 1 a 194 nel corpo. Tutti i file misurano 82752 byte.

| Confronto | File | Corpo | Relativo layer | Prima → dopo |
|---|---:|---:|---:|---|
| base → DIST (PC1X-002) | 50767 | 393 | 199 | `13 → 14` |
| DIST → cycle | 50767 | 393 | 199 | `14 → 13` |
| DIST → cycle | 50795 | 421 | 227 | `07 → 0B` |
| base → cycle | 50795 | 421 | 227 | `07 → 0B` |
| base → restored | — | — | — | nessuna differenza |
| base → SW+SHP | 50767 | 393 | 199 | `13 → 1B` |
| base → SW+SHP | 50795 | 421 | 227 | `07 → 03` |

SHA-256 base/restored `8c71fbd2cdb92cdacfe844857989dbb2063e44d873a20641eb91020fb0837f9b`; DIST `c88d40cc2bf2f25df5b4c0dd09b0d1d8229f7b1008b93fca27d98068ec561cec`; cycle `c3bb065c67a306d95399a9255967016aee4ca53b62e0b6c5a6628589e0eb4eaa`; SW+SHP `00e5075f022049f8640718d230e3ce8cf13afde1105c33b0362e55b1b121cc70`. Il [manifest](manifest.json) riporta hash, percorsi e diff completi; i file locali sono necessari per una ricomputazione indipendente.

Il cambio precedente Algorithm 1→2 ha coinvolto relativi 180, 183 e 227, come documentato in PC1X-002: non si assume una decodifica universale dal solo byte 180. Le osservazioni GUI non dimostrano comportamento DSP su PC1X o compatibilità OS 2.02.
