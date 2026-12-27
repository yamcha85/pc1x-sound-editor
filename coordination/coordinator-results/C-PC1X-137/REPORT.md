# C-PC1X-137 — Coefficienti del filtro f2plp

Self-review. Il ramo a 570216 riceve il valore dopo la modulazione. Limita la prima copia a −3137…7370 e la seconda a −3137…7846. Aggiunge 4177 e moltiplica per quattro. L’istruzione CPU32 TBLS.W su D1 usa il byte alto come indice e quello basso come frazione fra due word con segno. L’arrotondamento è al più vicino, a metà lontano da zero. [Manuale Motorola, pp. 7-6–7-10](https://www.inf.pucrs.br/calazans/undergrad/orgcomp_EC/mat_microproc/ProgManual_68000_1.pdf#page=260)

Le immagini 1.01 e 2.02 concordano su 10984 ingressi interi e 10794 coppie distinte. Con contributi di modulazione nulli, le 51 basi dei 99 layer producono 44 coppie. Ventuno layer raggiungono il limite inferiore e uno supera entrambi i limiti superiori. Questi limiti appartengono al calcolo interno. Il dominio ammesso dal pannello resta aperto.

| Caso | Ingresso | Coefficiente 1 | Coefficiente 2 |
|---|---:|---:|---:|
| Program 81, layer 1 | −1200 | −2945 | 11426 |
| Prima variante storica | −1100 | −3045 | 11571 |
| Seconda variante storica | 0 | −4144 | 13474 |
| Controllo sintetico sul byte adiacente | −1199 | −2946 | 11427 |

La replica calcola i coefficienti a modulazione nulla usando le variazioni documentate in C-PC1X-135. Per ricavare gli Hz occorrono la funzione di trasferimento e la frequenza di campionamento del percorso effettivo, oppure una misura indipendente della risposta. Nessuna esecuzione del dispositivo.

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
```

Gate documentale 3/3 PASS su 9bbb17cd6b7ea6b389f79d1c09c4c3dfbe6e017a. Suite completa e Android NOT RUN nel gate documentale. Il primo tentativo con SHA abbreviato ha avviato il gate completo, 11/12 con SDK Android assente dal processo.
