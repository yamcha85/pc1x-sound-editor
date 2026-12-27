# C-PC1X-148 — Lettura dei layer nei dump PC1X

Self-review. Nei 72 frame verificati di due Program, ciascuno con quattro layer, la base del layer è 290 + 232 × indice a partire da zero. I primi 14 byte corrispondono a 0x09 da +2 a +15 in tutti i 288 casi. Il byte +1 del blocco compatto resta fuori dalla corrispondenza. Le soglie di nota sono a +2 e +3 del layer espanso, la classe dinamica a +4 e il selettore di coppia a +7. Le prove con spostamento di un byte falliscono.

| Blocco | Offset relativo |
|---|---|
| FUN1, FUN2 | 38, 42 |
| LFO1, LFO2 | 46, 54 |
| FUN3, FUN4 | 62, 66 |
| Env Control, AmpEnv | 70, 102 |
| Pitch e keymap | 150 |
| DSP1, DSP2, amplificatore | 182, 198, 214 |

I 18 blocchi assenti nel formato compatto compaiono nel dump con il tag e il resto a zero. La sola presenza del tag espanso non basta per stabilire l’attivazione. I blocchi presenti coincidono con il factory eccetto otto variazioni di blocco. Le differenze interessano 0x40 +13, 0x50 +2, +3, +4, +5, +7, +9, +10, 0x51 +2 e 0x52 +2. La prova copre due Program con ripetizioni, senza generalizzazione ai formati più corti.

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

    for i,layer in enumerate(reader.programs[p]):
        start=290+232*i
        buf=body[start:start+232]
        assert buf[:14]==layer[9][2:]
        assert buf[2:8]==layer[9][4:10]
        assert buf[2:8]!=layer[9][3:9]
        assert buf[2:8]!=layer[9][5:11]
        assert len(buf)==232
        controls[9]+=1
        for tag,pos in [(24,38),(25,42),(20,46),(21,54),(26,62),(27,66),(32,70),(33,102),(64,150),(80,182),(81,198),(82,214)]:
            if tag not in layer:
                assert buf[pos]==tag
                assert buf[pos+1:pos+sizes[tag]]==bytes(sizes[tag]-1)
                controls["empty",tag]+=1
                continue
            block=layer[tag]
            raw=buf[pos:pos+len(block)]
            assert raw[0]==tag and buf[pos-1]!=tag and buf[pos+1]!=tag
            mismatch=tuple(j for j,(a,b) in enumerate(zip(raw,block)) if a!=b)
            if mismatch:
                diffs[tag,mismatch]+=1
            controls[tag]+=1
assert checked==dict(program_verified=72,unattested_selector=48,short_response=22)
assert len(verified)==30
assert controls[9]==288
assert sum(controls["empty",k] for k in (21,25,27))==18
assert controls["empty",21]==controls["empty",25]==3 and controls["empty",27]==12
print(checked,len(verified))
print([(k,v) for k,v in diffs.items() if isinstance(k[0],int)])
print([(k,v) for k,v in controls.items() if isinstance(k,int)])
```

Gate documentale 3/3 PASS su 173dda774fe6df9fc782290d17ee881de996cc99. Suite completa e Android NOT RUN.
