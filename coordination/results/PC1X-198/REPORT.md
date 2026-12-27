# PC1X-198 — Selezione delle keymap nel lettore Primary

`python -m tools.decode_pc1x_layer_firmware 1 1` restituisce in `keymap_selection` la coppia 6, 5 in ordine di voce. Il percorso ordinario seleziona un solo ID in 328 layer e due in 88. In 62 coppie gli ID sono diversi. Altri 148 riferimenti secondari validi restano fuori dal percorso. La previsione riguarda le voci che raggiungono il callback. Il routing audio e l’allocazione effettiva restano aperti.

Verificati 416 layer, tutti i riferimenti selezionati e la parità degli altri risultati PC1X-197. Test sintetico con riferimento ignoto accettato se inattivo e respinto se selezionato. Gate completo su 01f76c4, 12/12, 593 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

## Replica locale

```python
from pathlib import Path
import os, subprocess
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder

root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
paths=[root/"PC1X-153/firmware.bin",root/"PC1X-064/object-provenance-final.json"]
data=[p.read_bytes() for p in paths]
reader=PrimaryLayerDecoder(*data)
import types
prior=types.ModuleType("prior")
exec(subprocess.check_output(["git","show","8bf733e:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(*data)
counts=Counter()
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        output=reader.decode(p,l)
        selection=output.pop("keymap_selection")
        assert output==baseline.decode(p,l)
        assert not output["editing_authorized"]
        paired=tags[9][9] & 32 != 0
        assert selection["paired"]==paired
        block=tags[64]
        ids=[int.from_bytes(block[i:i+2],"big") for i in ([8,12] if paired else [12])]
        assert selection["voice_keymap_ids"]==ids
        assert all(i in reader.resources for i in ids)
        counts["pair" if paired else "single"]+=1
        if paired:
            counts["same" if ids[0]==ids[1] else "different"]+=1
        elif output["keymaps"]["secondary"]["resource_name"]:
            counts["unused"]+=1
assert counts==dict(single=328,pair=88,same=26,different=62,unused=148)
assert [p.read_bytes() for p in paths]==data
print(counts)
```
