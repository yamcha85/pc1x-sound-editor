# C-PC1X-149 — Conversione del candidato Resonance

Self-review. Il selettore 19 del blocco DSP2 richiama la routine shape. La lettura del byte +2 indicizza una tabella di 256 word. Le due immagini concordano. Nei 19 layer Primary con questo selettore i valori letti sono 14 distinti. Nel primo layer del Program 81 il byte 490 della cattura corrisponde a +2. Il contrasto storico 236 → 237 cambia la word da 3850 a 3900 e il ripristino coincide con la baseline.

Il campo è candidato Resonance. Il valore della word e il nome del modulo lasciano aperti l'unità fisica, la risposta acustica e il dominio ammesso. La verifica riguarda il percorso successivo alla registrazione del modulo e non esegue il firmware.

## Replica locale

```python
from pathlib import Path
import os,json,hashlib
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
data=(root/'PC1X-153/firmware.bin').read_bytes()
old=(root/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(data).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(old).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert data[575352:576312]==old[575798:576758]
assert data[575384:575404].hex()=='41fa009824c84240101b34fb03b000029586528b'
assert data[575390:575400].hex()=='4240101b34fb03b00002'
p=0x29586-65536
assert data[p:p+512]==old[p:p+512]
table=[int.from_bytes(data[p+2*i:p+2*i+2],'big',signed=True) for i in range(256)]
assert table[236]==3850 and table[237]==3900
assert all(a<=b for a,b in zip(table,table[1:]))
reader=PrimaryLayerDecoder(data,(root/'PC1X-064/object-provenance-final.json').read_bytes())
layers=[l[81] for program in reader.programs for l in program if l[81][1]==19]
assert len(layers)==19
assert reader.programs[80][0][81][2]==236
audit=(root/'PC1X-152/audit-final.json').read_bytes()
assert hashlib.sha256(audit).hexdigest()=='b8e6f00302db5e7d986e2dae531786de85143cd46aa756a6e7d1bd01976fe1c1'
matches=[c for c in json.loads(audit)['comparisons'] if [x['offset'] for x in c.get('body_changes',[])]==[490]]
assert len(matches)==1 and matches[0]['status']=='restore_exact'
assert matches[0]['hashes'][0]==matches[0]['hashes'][2]
assert [(x['before'],x['after']) for x in matches[0]['body_changes']]==[(236,237)]
print(len(layers),len(set(table[b[2]] for b in layers)),table[236],table[237])

```

Gate documentale 3/3 PASS su 8174837bff24094c21cc09b54249097b16d70fc0. Suite completa e Android NOT RUN.
