# PC1X-211 — Tabella alternativa dei tempi inviluppo

Per i codici di tempo 1, 2, 3 e 4 il callback usa una seconda tabella. Il lettore restituisce rispettivamente le word −3600, −2400, −1200 e 0. I codici a zero saltano il calcolo e il ramo che non copia i segmenti resta distinto. La conversione finale in secondi resta aperta.

Le istruzioni e le word coincidono fra le due immagini. Verificati 38 casi osservati nei 416 layer, compresi 4, 2, 8 e 24 casi per i quattro codici. Tutto il resto dell'output coincide con la versione precedente. Gate completo su 93fffbf, 12/12, 603 test Python con due skip, test JVM e build Android PASS. Nessuna prova hardware.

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
assert data[542216:542230].hex()=='323b03b0000282bc6e04323b0240'
assert data[542216:542230]==old[542662:542676]
assert data[542292:542302].hex()=='ed40f1f0f6a0fb500000'
assert data[542292:542302]==old[542738:542748]
table=[int.from_bytes(data[542292+2*i:542294+2*i],'big',signed=True) for i in range(5)]
assert table==[-4800,-3600,-2400,-1200,0]
reader=PrimaryLayerDecoder(data,(root/'PC1X-064/object-provenance-final.json').read_bytes())
counts={i:0 for i in range(1,5)}
for p,program in enumerate(reader.programs,1):
 for l,tags in enumerate(program,1):
  env=reader.decode(p,l)['envelope']
  if env['copies_segments']:
   for item in env['segments']:
    i=item['time_code']
    if 1<=i<=4:
     assert item['time_path']=='alternate_lookup'
     assert item['time_word']==table[i]
     counts[i]+=1
assert counts=={1:4,2:2,3:8,4:24}
print(table,counts)
import subprocess,types
prior=types.ModuleType('prior')
exec(subprocess.check_output(['git','show','88d3adc:tools/decode_pc1x_layer_firmware.py']),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,(root/'PC1X-064/object-provenance-final.json').read_bytes())
changes=0
for p,program in enumerate(reader.programs,1):
 for l,tags in enumerate(program,1):
  now=reader.decode(p,l)
  before=baseline.decode(p,l)
  for a,b in zip(now['envelope']['segments'],before['envelope']['segments']):
   if b['time_path']=='alternate_lookup':
    assert a['time_word']==table[b['time_code']]
    a['time_word']=None
    changes+=1
  assert now==before
assert changes==38
print('416 layers, 38 resolved words and remaining output unchanged')

```
