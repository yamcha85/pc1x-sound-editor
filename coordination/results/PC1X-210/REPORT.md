# PC1X-210 — Modulazione shape nel lettore

Il lettore espone word di tracking, profondità e tre sorgenti per DSP2 selettore 19. Il Program 81, layer 1, usa la sorgente 13 con profondità 280. La sorgente può variare in base allo stato del Program. I valori sono interni e l'unità fisica resta aperta.

Verificati 19 layer compatibili e 397 esclusi, due immagini e i tre frame del contrasto storico. Gate completo su 3e1364d, 12/12, 603 test Python con due skip, test JVM e build Android PASS. Nessuna prova hardware.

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
assert data[575384:575528]==old[575830:575974]
assert data[575384:575528].hex()=='41fa009824c84240101b34fb03b000029586528b101b4880c1fc000134c01f2b000a301f420034c0101b488034fb03b0000298864240101be74834c0101b488034fb03b0000298864240101be74834c0101b4880303b03b000029886121b4881323b13b000029886924034c134c04240101be74834c0301bc078001000400006206efff824d880582d48fff834c0548b'
rootp=0x29886-65536
assert data[rootp-256:rootp+256]==old[rootp-256:rootp+256]
def signed(n):return (n+128)%256-128
def depth(n):
 pos=rootp+2*signed(n)
 return int.from_bytes(data[pos:pos+2],'big',signed=True)
reader=PrimaryLayerDecoder(data,(root/'PC1X-064/object-provenance-final.json').read_bytes())
counts=0
for p,program in enumerate(reader.programs,1):
 for l,tags in enumerate(program,1):
  result=reader.decode(p,l)['dsp_candidates']
  m=result['shape_modulation'];block=tags[81]
  if block[1]!=19:
   assert m is None
   continue
  counts+=1
  assert m['tracking_word']==signed(block[4])
  assert m['tracking_aux_word']==block[15]*256
  assert m['velocity_word']==depth(block[5])
  assert m['source1_depth_word']==depth(block[7])
  assert m['depth_words']==[depth(block[9]),depth(block[10])]
  assert m['depth_difference_word']==(depth(block[10])-depth(block[9])+32768)%65536-32768
  for k,i in [('source1',6),('depth_source',8),('source2',11)]:
   assert m[k]['code']==block[i] and m[k]['compiled_selector']==block[i]*8
assert counts==19
print(reader.decode(81,1)['dsp_candidates']['shape_modulation'])
print('19 matched and 397 excluded')

import json
audit=json.loads((root/'PC1X-152/audit-final.json').read_text('utf8'))
c=next(c for c in audit['comparisons'] if [x['offset'] for x in c.get('body_changes',[])]==[490])
folder=Path('../Kurz/research/captures')
for role,expected in [('baseline',3850),('variant',3900),('restore',3850)]:
 raw=(folder/c['context'][role]).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==c['hashes'][['baseline','variant','restore'].index(role)]
 result=reader.decode_frame(raw,1)['dsp_candidates']
 assert result['shape_base_word']==expected
 assert result['shape_modulation']['source1']['code']==13
print('historical contrast matched')

```
