# C-PC1X-144 — Sorgenti costanti e filtro

Self-review. Le tabelle Note On e aggiornamento coincidono fra le due immagini. In 122 dei 256 codici entrambe restituiscono una word costante con la stessa sequenza di caricamento e lo stesso valore. Il codice 127 restituisce 32767, il 128 restituisce −32767. Il codice 252 vale zero solo nella tabella di aggiornamento. Il codice 121 punta a zero in aggiornamento e alla cella +0x1ec in Note On.

Fra i selettori pitch, filtro f2plp e amplificatore si contano rispettivamente 671, 81 e 463 riferimenti alle costanti comuni, compreso zero. Il primo layer del Program 81 usa 121, 6 e 127. In aggiornamento il primo segnale è zero e il secondo è 32767. Con entrambi gli ingressi di tracking nulli, il controllo di profondità a 0, 16384 e 32767 produce rispettivamente −1200, 2399 e 5998. Il valore 2399 produce i coefficienti −6537 e 17567. La prova riguarda lo stato sintetico dichiarato. Il valore fisico della manopola e la frequenza in Hz restano aperti.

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
```

Gate documentale 3/3 PASS su 61eb7b135acb3545471f5209e9f3b5952d26854e. Suite completa e Android NOT RUN.
