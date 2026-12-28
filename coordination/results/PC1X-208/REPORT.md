# PC1X-208 — Lettura del candidato Resonance

Il lettore mostra la word del modulo shape per DSP2 selettore 19. Per il primo layer del Program 81 restituisce 3850. La variante storica restituisce 3900 e il ripristino 3850. Il risultato è nullo per gli altri selettori. Restano aperte la scala fisica e la semantica Resonance.

Verificati 19 layer Primary e tre frame storici. Gate completo 12/12 su c3267f8, 602 test Python con due skip, test JVM e build Android PASS. Nessuna prova hardware.

## Replica locale

```python
from pathlib import Path
import os,json,hashlib
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
from tools.pc1x_discovery.engine import decode_observed_program
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
data=(root/'PC1X-153/firmware.bin').read_bytes()
reader=PrimaryLayerDecoder(data,(root/'PC1X-064/object-provenance-final.json').read_bytes())
count=0
for p,program in enumerate(reader.programs,1):
 for l,tags in enumerate(program,1):
  result=reader.decode(p,l)['dsp_candidates']
  code=tags[81][2]
  expected=int.from_bytes(data[0x29586-65536+2*code:0x29588-65536+2*code],'big',signed=True)
  assert result['shape_base_word']==(expected if tags[81][1]==19 else None)
  count+=tags[81][1]==19
assert count==19
audit=json.loads((root/'PC1X-152/audit-final.json').read_text('utf8'))
c=next(c for c in audit['comparisons'] if [x['offset'] for x in c.get('body_changes',[])]==[490])
paths=c['context']; folder=Path('../Kurz/research/captures')
for role,expected in [('baseline',3850),('variant',3900),('restore',3850)]:
 raw=(folder/paths[role]).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==c['hashes'][['baseline','variant','restore'].index(role)]
 assert reader.decode_frame(raw,1)['dsp_candidates']['shape_base_word']==expected
print('19 layer, historical 3850 -> 3900 -> 3850')

```
