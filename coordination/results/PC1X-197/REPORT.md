# PC1X-197 — Inviluppi nel lettore Primary

`python -m tools.decode_pc1x_layer_firmware 81 1` restituisce anche i sette segmenti e il codice che seleziona il percorso. In questo esempio il codice 1 salta la copia dei segmenti. Il lettore conserva livello e tempo originali insieme al livello compilato. Per il percorso che copia i segmenti, espone i valori della tabella di livello e, dove applicabile, quelli della tabella di tempo. La scelta è statica. I secondi, l’uso effettivo della voce e l’etichetta del pannello restano aperti.

Verificati 416 layer e 2912 segmenti. Nei 138 layer con copia risultano 464 tempi zero, 464 letture positive e 38 passaggi alla tabella alternativa. Nei 278 layer con salto i 1946 segmenti conservano i codici senza attribuire loro word di runtime. Tutti gli altri risultati coincidono con PC1X-196. Gate completo su 8bf733e, 12/12, 592 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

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
exec(subprocess.check_output(["git","show","03cfd45:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(*data)
counts=Counter()
def word(address,code):
    offset=address-65536+2*code
    return int.from_bytes(data[0][offset:offset+2],"big",signed=True)

for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        output=reader.decode(p,l)
        envelope=output.pop("envelope")
        assert output==baseline.decode(p,l)
        assert not output["editing_authorized"]
        counts["layers"]+=1
        copied=tags[32][2]==0
        assert envelope["copies_segments"]==copied
        assert envelope["control_code"]==tags[32][2]
        raw=tags[33]
        levels=list(raw[2::2])
        times=raw[3::2]
        for i in [1,2,4,5]:
            if times[i]==0:
                levels[i]=100 if i==4 else levels[i-1]
        assert len(envelope["segments"])==7
        for i,segment in enumerate(envelope["segments"]):
            assert segment["level_code"]==raw[2+2*i]
            assert segment["compiled_level_code"]==levels[i]
            assert segment["time_code"]==times[i]
            assert segment["time_seconds"] is None
            expected="skipped"
            if copied:
                expected="zero" if not times[i] else "alternate_lookup" if times[i]<5 else "table"
            assert segment["time_path"]==expected
            assert segment["level_word"]==(word(0x284bc,levels[i]) if copied else None)
            assert segment["time_word"]==(word(0x282bc,times[i]) if expected=="table" else None)
            counts[expected]+=1
assert counts==dict(layers=416,skipped=1946,zero=464,alternate_lookup=38,table=464)
assert [p.read_bytes() for p in paths]==data
print(counts)
```
