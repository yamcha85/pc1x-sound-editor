# PC1X-206 — Lettura FX da dump Program PC1X

Il comando `python -m tools.decode_pc1x_fx_firmware --program-file percorso.syx` legge il routing e gli otto controlli FX da un frame locale supportato, usando i descrittori OS 1.01. Per il riferimento Solar Lead risulta FX-B, effetto 18, Rvrb Time 1.9 s, HF Damping 15804 Hz, Size Scale 1.00 e Density 1.00. Il lettore mostra anche i valori del blocco escluso dal routing. Il controllo di identità riguarda il formato e l’integrità. La versione installata resta da attestare.

Verificati 72 frame con 30 digest distinti, 576 letture, 70 esclusioni e 72 checksum alterati respinti. Gate completo su a664c5f, 12/12, 601 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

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

from tools.decode_pc1x_fx_firmware import FxDecoder,decode_program_fx
decoder=FxDecoder(data)
routing=Counter()
for row in rows:
    raw=(folder/row["path"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==row["sha256"]
    category,_=classify(raw)
    if category!="program_verified":
        try:decode_program_fx(decoder,raw)
        except ValueError:
            checked["rejected"]+=1
            continue
        raise AssertionError("Unexpected frame")
    result=decode_program_fx(decoder,raw)
    assert not result["editing_authorized"]
    name,body=decode_observed_program(raw,allow_attested_selector=True)
    assert result["program"]==name and result["routing_code"]==body[55]
    routing[body[55]]+=1
    for i,bank in enumerate("AB"):
        item=result["banks"][bank]
        assert item["routed"]==(body[47+4*i]==0)
        assert item["effect"]==int.from_bytes(body[44+4*i:46+4*i],"big")
        assert len(item["parameters"])==4
        for key,param in enumerate(item["parameters"]):
            assert param["code"]%256==body[56+4*i+key]
            assert not param["editing_authorized"]
    invalid=bytearray(raw)
    invalid[-2]^=1
    try:decode_program_fx(decoder,bytes(invalid))
    except ValueError:checked["corrupted"]+=1
    else:raise AssertionError("Invalid checksum")
assert checked==dict(rejected=70,corrupted=72)
assert routing=={1:4,2:67,3:1}
print(checked,routing)
```
