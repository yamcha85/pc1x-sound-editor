# C-PC1X-150 — Coefficiente del modulo shape

Self-review. Il callback limita la word dopo la modulazione fra 0 e 4000, moltiplica per 16 e usa TBLS.W sulla tabella a 0x1e5c6. Il manuale CPU32 descrive l'indice, la frazione e l'arrotondamento. Le due immagini restituiscono lo stesso risultato su 4001 ingressi. I 19 valori base dei layer producono 14 coefficienti distinti a modulazione nulla. [Manuale CPU32](https://www.inf.pucrs.br/calazans/undergrad/orgcomp_EC/mat_microproc/ProgManual_68000_1.pdf#page=260)

Per il contrasto storico al byte 490, le word 3850 e 3900 producono rispettivamente 26547 e 26572 quando i contributi di modulazione sono zero. Il callback copia il coefficiente in due word. La risposta acustica e l'unità del parametro restano aperte.

## Replica locale

```python
from pathlib import Path
import os,hashlib
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
data=(root/'PC1X-153/firmware.bin').read_bytes()
old=(root/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(data).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(old).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert data[575688:575728].hex()=='d2c0b2fc0fa06f06327c0fa0600ab2fc00006c04327c0000d2fc00003209e949f83919400001e5c6'
assert data[575688:575728]==old[576134:576174]
p=0x1e5c6-65536
assert data[p:p+512]==old[p:p+512]
def coefficient(d,x):
 x=max(0,min(4000,x))
 idx,frac=divmod(x*16,256)
 a=int.from_bytes(d[p+2*idx:p+2*idx+2],'big',signed=True)
 b=int.from_bytes(d[p+2*idx+2:p+2*idx+4],'big',signed=True)
 n=(b-a)*frac
 return a+(-1 if n<0 else 1)*((abs(n)+128)//256)
values=[coefficient(data,x) for x in range(4001)]
assert values==[coefficient(old,x) for x in range(4001)]
assert coefficient(data,-1)==coefficient(data,0)
assert coefficient(data,4001)==coefficient(data,4000)
assert [coefficient(data,x) for x in [0,3849,3850,3900,4000]]==[0,26547,26547,26572,26624]
reader=PrimaryLayerDecoder(data,(root/'PC1X-064/object-provenance-final.json').read_bytes())
values19=[reader.decode(p,l)['dsp_candidates']['shape_base_word'] for p,program in enumerate(reader.programs,1) for l in range(1,len(program)+1)]
values19=[x for x in values19 if x is not None]
assert len(values19)==19
print(len(set(values)),len(set(coefficient(data,x) for x in values19)))

```

Gate documentale 3/3 PASS su f1a39dc3b8e24d83633ae5ee8ec79aadb6d75788. Suite completa e Android NOT RUN.
