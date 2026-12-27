# C-PC1X-146 — Controlli comuni dal firmware ai dump PC1X

Self-review. Ricalcolati 142 hash. Il controllo di identità ammette 72 frame, 30 digest distinti. Restano esclusi 48 frame con selettore non attestato e 22 risposte brevi. I 69 frame Solar Lead e i tre Piano & Strings coincidono con il blocco factory 0x08 completo all’inizio del corpo. I sette valori Timbre corrispondono agli offset 9…15. Il blocco 0x41 inizia a 40. Le due sorgenti comuni +6 e +10 coincidono agli offset 46 e 50. Spostare la base di un byte o scambiare i due Program invalida il confronto.

In 46 frame il solo scarto nel blocco 0x41 è a +15, cioè 55 nel corpo. Il gestore 179098 salta +15 insieme a +12…+31. Altri percorsi possono leggerlo. Il campo varia in acquisizioni storiche, quindi resta aperto il suo significato. Nei 26 frame rimanenti differiscono anche altre posizioni. Le prove riguardano due Program, con ripetizioni, senza attribuzione universale del formato o autorizzazione di scrittura.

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

from tools.pc1x_discovery.preset_alignment import primary_records
from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags
from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance
loader=verify_provenance((root/"PC1X-064/object-provenance-final.json").read_bytes())["details"]["native_loader"]
sizes={int(k):v for k,v in loader["initialized_tag_sizes"].items()}
assert sizes[8]==16
def programs(f):
 result=[]
 for name,rec in primary_records(f).items():
    tags,end=walk_program_tags(rec,4+int.from_bytes(rec[4:6],"big"),sizes)
    assert end is not None
    result.append([rec[p:p+sizes[t]] for p,t in tags if t==8])
 return result
programs1=programs(data)


import json
from tools.pc1x_discovery.engine import decode_observed_program
inventory=(root/"PC1X-151/archive-inventory.json").read_bytes()
assert hashlib.sha256(inventory).hexdigest()=="9ddb860d962302d91895c6a38142d10d88be500660b02259ddf3067936ed60e7"
rows=json.loads(inventory)

folder=Path("../Kurz/research/captures")
from tools.pc1x_discovery.firmware import REFERENCE_101_SHA256
from tools.pc1x_discovery.preset_alignment import PIANO_SHA256

from collections import Counter
from tools.audit_historical_captures import classify
assert len(rows)==142
verified=set()
checked=Counter()
diffs=Counter()
controls=Counter()
for row in rows:
    frame=(folder/row['path']).read_bytes()
    assert hashlib.sha256(frame).hexdigest()==row['sha256']
    category,_=classify(frame)
    checked[category]+=1
    if category!="program_verified":continue
    verified.add(row["sha256"])
    name,body=decode_observed_program(frame,allow_attested_selector=True)
    p=list(primary_records(data)).index(name.encode())
    b=reader.program_controls[p]
    assert body[0]==8 and body[40]==65
    d8=tuple(i for i,v in enumerate(b[8]) if body[i]!=v)
    d41=tuple(i for i,v in enumerate(b[65]) if body[40+i]!=v)
    diffs[name,8,d8]+=1
    diffs[name,65,d41]+=1
    controls[name,tuple(body[9:16]),body[46],body[50]]+=1
    if row["sha256"] in (REFERENCE_101_SHA256,PIANO_SHA256):
        assert d8==() and d41==(15,)
        assert body[55]==(2 if name=="Solar Lead" else 1)
    assert d8==() and 15 in d41
    assert body[9:16]==b[8][9:16] and body[46]==b[65][6] and body[50]==b[65][10]
    assert body[1:17]!=b[8] and body[39:71]!=b[65]
    other=reader.program_controls[15 if p==80 else 80]
    assert body[9:16]!=other[8][9:16] and body[46]!=other[65][6] and body[50]!=other[65][10]
assert checked==dict(program_verified=72,unattested_selector=48,short_response=22)
assert data[179238:179250]==old[179238:179250]==bytes.fromhex("101b1940010947eb00144e75")
assert sum(n for (name,t,d),n in diffs.items() if t==65 and d==(15,))==46
print(checked,len(verified))
```

Gate documentale 3/3 PASS su 87cf102af910dbbb32592255e0de7a780f83fb5d. Suite completa e Android NOT RUN.
