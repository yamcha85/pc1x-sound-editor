# PC1X-200 — Simulazione dei coefficienti del filtro Primary

Il lettore OS 1.01 espone `filter_coefficients_zero_modulation` per algoritmo 1 e selettore 2. Il comando `python -m tools.decode_pc1x_layer_firmware 81 1` restituisce −2945 e 11426. Il calcolo usa le due tabelle e i limiti C-PC1X-137. Gli altri 317 layer restituiscono null. Il valore in Hz richiede il modello del filtro e la frequenza di campionamento effettiva.

Verificati 10984 ingressi, 416 layer, 99 coppie e la parità dei valori precedenti. Gate completo su 4395c32, 12/12, 595 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

## Replica locale

```python
from pathlib import Path
import os,hashlib
root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
data=(root/"PC1X-153/firmware.bin").read_bytes()
old=(root/"PC1X-063/firmware.bin").read_bytes()
assert hashlib.sha256(data).hexdigest()=="be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
assert hashlib.sha256(old).hexdigest()=="36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
def coefficient(f,x,base,limit):
    z=(min(limit,max(-3137,x))+4177)*4
    i,r=divmod(z,256)
    pos=base-65536+2*i
    a,b=[int.from_bytes(f[k:k+2],"big",signed=True) for k in (pos,pos+2)]
    diff=(b-a)*r
    return a+(-1 if diff<0 else 1)*((abs(diff)+128)//256)
def pair(f,x):
    return coefficient(f,x,0x1e98e,7370),coefficient(f,x,0x10588,7846)

assert data[570216:570296]==old[570662:570742]
assert data[570216:570296].hex()=="b2fc1cca6f06327c1cca600ab2fcf3bf6c04327cf3bfd2fc10513209e549f83919400001e98e34c12242b2fc1ea66f06327c1ea6600ab2fcf3bf6c04327cf3bfd2fc10513209e549f839194000010588"
assert pair(data,-3138)==pair(data,-3137)
assert pair(data,7847)==pair(data,7846)
assert pair(data,7371)[0]==pair(data,7370)[0]
assert pair(data,7371)[1]!=pair(data,7370)[1]
assert [pair(data,x) for x in (-1200,-1100,0,-1199)]==[(-2945,11426),(-3045,11571),(-4144,13474),(-2946,11427)]
pairs=[pair(data,x) for x in range(-3137,7847)]
assert pairs==[pair(old,x) for x in range(-3137,7847)]
assert all(a>=c and b<=d for (a,b),(c,d) in zip(pairs,pairs[1:]))
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
values=[reader.decode(p,l)["dsp_candidates"]["filter_base_word"]
        for p,program in enumerate(reader.programs,1) for l in range(1,len(program)+1)]
values=[v for v in values if v is not None]
assert len(values)==99
print(len(set(pairs)),len({pair(data,x) for x in values}),sum(x<-3137 for x in values),sum(x>7370 for x in values),sum(x>7846 for x in values))
print([pair(data,x) for x in (-3137,7370,7846)])
assert len(set(pairs))==10794 and len({pair(data,x) for x in values})==44
assert sum(x<-3137 for x in values)==21 and sum(x>7846 for x in values)==1
import subprocess,types
prior=types.ModuleType("prior")
exec(subprocess.check_output(["git","show","b37b31f:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
from tools.decode_pc1x_layer_firmware import _filter_coefficient
for x,expected in zip(range(-3137,7847),pairs):
    assert tuple(_filter_coefficient(x,t,u) for t,u in zip(reader.filter_tables,(7370,7846)))==expected
for p,program in enumerate(reader.programs,1):
    for l in range(1,len(program)+1):
        output=reader.decode(p,l)
        dsp=output["dsp_candidates"]
        actual=dsp.pop("filter_coefficients_zero_modulation")
        assert output==baseline.decode(p,l)
        x=dsp["filter_base_word"]
        assert actual==(list(pair(data,x)) if x is not None else None)
print(reader.decode(81,1)["dsp_candidates"])
```
