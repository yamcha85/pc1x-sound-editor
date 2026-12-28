# PC1X-209 — Coefficiente shape nel lettore

Il lettore espone il coefficiente calcolato a modulazione nulla per DSP2 selettore 19. Il Program 81, layer 1, restituisce 26547. La variante storica porta la word a 3900 e il coefficiente a 26572. La semantica Resonance e l'unità fisica restano aperte.

Verificati 4003 ingressi, 416 layer e due immagini. Gate completo su e9c2702, 12/12, 602 test Python con due skip, test JVM e build Android PASS. Nessuna prova hardware.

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

from tools.decode_pc1x_layer_firmware import _shape_coefficient
for x in range(-1,4002):
 assert _shape_coefficient(x,reader.shape_coefficients)==coefficient(data,x)
for program_number,program in enumerate(reader.programs,1):
 for l,tags in enumerate(program,1):
  result=reader.decode(program_number,l)['dsp_candidates']
  base=result['shape_base_word']
  assert result['shape_coefficient_zero_modulation']==(coefficient(data,base) if base is not None else None)
print('4003 inputs and 416 layers')

```
