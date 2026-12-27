# C-PC1X-147 — Routing FX del byte 55

Self-review. Il controllo 17 risolve +15 del blocco attivo. I controlli 3 e 6 risolvono +7 e +11. I due lettori a 362312 e 362684 controllano rispettivamente i bit 0 e 1. I due aggiornamenti conservano l’altro bit e aggiornano anche il controllo 3 o 6. Nei 72 frame verificati il bit 0 è attivo quando il byte 47 vale zero, il bit 1 quando il byte 51 vale zero.

Le annotazioni della sessione 9 novembre collegano 2 a FX-B, 3 a entrambi e 1 a FX-A. La prima variazione modifica insieme 47 e 55. La seconda modifica 47, 51 e 55. Entrambe tornano al riferimento esatto. La semantica è di routing nel contesto osservato. Il manuale descrive un bypass globale separato. Il valore zero del blocco factory richiede una verifica del caricamento prima di attribuirgli un routing. [Manuale PC1X, capitolo 3](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf#page=30)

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

    assert body[55] in (1,2,3)
    assert body[55] & 1 == (body[47]==0)
    assert (body[55]>>1)&1 == (body[51]==0)
print(checked,len(verified))

assert checked==dict(program_verified=72,unattested_selector=48,short_response=22)
assert len(verified)==30
def target(p):
    assert data[p:p+2]==bytes.fromhex("61ff")
    return p+2+int.from_bytes(data[p+2:p+6],"big",signed=True)
assert data[290910:290930].hex()=="53000c000010620001944880303b02064efb0002"
def offset(n):
    pos=290930+2*(n-1)
    addr=290930+int.from_bytes(data[pos:pos+2],"big")
    assert data[addr]==0x70 and data[addr+2:addr+4]==bytes.fromhex("d08c")
    return data[addr+1]
assert [offset(i) for i in [3,6,17]]==[7,11,15]
assert data[291380:291420].hex()=="0c00000367120c00000467120c00000565100c000011620a200b18806004200b38804cdf18004e75"
assert data[291482:291492].hex()=="0c000011620c101449c0"
for bit,delta in enumerate([0,372]):
    read=362312+delta
    assert data[read:read+6].hex()=="3f3c00113f07" and target(read+6)==291420
    assert data[read+16:read+20]==bytes([8,7,0,bit])
    assert data[read+24:read+28]==bytes([63,60,0,3+3*bit])
    assert target(read+30)==291420
    write=362398+delta
    assert target(write+6)==291420
    assert data[write+16:write+20]==bytes([8,135,0,bit])
    assert data[write+24:write+28]==bytes([8,199,0,bit])
    assert data[write+42:write+46]==bytes([63,60,0,3+3*bit])
    assert target(write+48)==291330 and target(write+66)==291330
    assert data[write+60:write+66].hex()=="3f3c00113f06"
print("OK")
audit=(root/"PC1X-152/audit-final.json").read_bytes()
assert hashlib.sha256(audit).hexdigest()=="b8e6f00302db5e7d986e2dae531786de85143cd46aa756a6e7d1bd01976fe1c1"
for i,expected in [(29,[(47,1,0),(55,2,3)]),(30,[(47,1,0),(51,0,1),(55,2,1)])]:
    entry=json.loads(audit)["comparisons"][i]
    assert entry["status"]=="restore_exact"
    assert entry["hashes"][0]==entry["hashes"][2]
    assert [(b["offset"],b["before"],b["after"]) for b in entry["body_changes"]]==expected
    print(entry["context"]["variant"].split("/")[-1].split("-")[1])
    print(entry["context"]["restore"].split("/")[-1].split("-")[1])
print(Counter((k[0],k[2]) for k in diffs if k[1]==65))
notes=(folder/"2026-11-09-fx/README.md").read_bytes()
assert hashlib.sha256(notes).hexdigest()=="06b1c11285a4d5fe8a5bd21d2317d7ce0c7cda1d14d13a37cfc9b27778c9a071"
assert all(text in notes for text in [b"1794249546191 | FX routing Both",b"1794249567044 | FX routing FXA",b"1794249583141 | ritorno FX routing FXB"])
```

Gate documentale 3/3 PASS su 8b3f5bf8175bb0c55a02c742beec971968e421ce. Suite completa e Android NOT RUN.
