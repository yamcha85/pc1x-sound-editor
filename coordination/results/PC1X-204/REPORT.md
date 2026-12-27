# PC1X-204 — Sorgenti costanti nel lettore Primary

Il lettore OS 1.01 identifica 122 costanti comuni ai due percorsi. Espone i valori dei codici usati dal layer in `constant_source_words` e direttamente negli ingressi di pitch, amplificatore e filtro. Per il Program 81, layer 1, risultano 0 e 127 con valori 0 e 32767. Per i codici con percorsi diversi, come 121 e 252, la lettura rimane condizionale.

Verificati 256 codici e 416 layer, esclusione delle tabelle divergenti e parità degli altri valori. Gate completo su 4626ddb, 12/12, 599 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

## Replica locale

```python
from pathlib import Path
import os,hashlib
root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
data=(root/"PC1X-153/firmware.bin").read_bytes()
old=(root/"PC1X-063/firmware.bin").read_bytes()
assert hashlib.sha256(data).hexdigest()=="be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
assert hashlib.sha256(old).hexdigest()=="36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
import json
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
from collections import Counter
blocks=[tags[82] for pr in reader.programs for tags in pr]


assert data[173254:177350]==old[173254:177350]
def constants(base):
    result={}
    for code in range(256):
        pos=base+8*code
        if data[pos:pos+6]==bytes.fromhex("41fa00044e75"):
            result[code]=int.from_bytes(data[pos+6:pos+8],"big",signed=True)
    return result
update=constants(173254)
note=constants(175302)
fixed={i:v for i,v in update.items() if note.get(i)==v}
assert len(fixed)==122
assert fixed[127]==32767 and fixed[128]==-32767 and fixed[0]==0
assert update[252]==0 and 252 not in note
assert data[176318:176326]==data[174270:174278]
assert data[174222:174230].hex()=="41fafffc4e754e71"
assert data[176270:176278].hex()=="41ec01ec4e754e71"
assert data[174220:174222]==bytes(2)
for tag,offsets in [(64,[22,24,27]),(80,[6,8,11]),(82,[6,8,11])]:
    counts=Counter(layer[tag][i] for program in reader.programs for layer in program for i in offsets
                   if tag!=80 or layer[tag][1]==2)
    print(tag,sum(v for k,v in counts.items() if k in fixed),counts[127],counts[252],counts[121])
assert list(reader.programs[80][0][80][6:12:2])==[121,6,100]
assert reader.programs[80][0][80][11]==127
for c in [0,16384,32767]:
    result=reader.decode(81,1,filter_inputs=[0,0,0,c,fixed[127]])["filter_simulation"]
    print(c,result["word_before_clamp"],result["coefficients"])
    assert result["word_before_clamp"]==-1200+(((c*7200)>>15)*32767>>15)
assert reader.constant_sources==fixed
import subprocess,types
prior=types.ModuleType("prior")
exec(subprocess.check_output(["git","show","e649ee4:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        output=reader.decode(p,l)
        used=output.pop("constant_source_words")
        before=baseline.decode(p,l)
        groups=[output["pitch"],output["amplifier"],output["dsp_candidates"]["filter_modulation"]]
        for group in groups:
            if group is None:continue
            for key in ["source1","depth_source","source2"]:
                item=group[key]
                code=item["code"]
                if code in fixed:
                    assert item.pop("constant_word")==fixed[code]==used[str(code)]
                    item["meaning"]="constant_zero" if code==0 else "unknown"
                else:
                    assert "constant_word" not in item
        assert output==before
        assert all(fixed[int(k)]==v for k,v in used.items())
assert reader.decode(81,1)["dsp_candidates"]["filter_modulation"]["source2"]["constant_word"]==32767
print(reader.decode(81,1)["constant_source_words"])
```
