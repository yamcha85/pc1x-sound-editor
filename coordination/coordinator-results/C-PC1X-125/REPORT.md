# C-PC1X-125 — Directory degli algoritmi

Self-review. La prima regione del loader PC1X-064 inizia prima del punto di scansione di C-PC1X-124. Usando il confine del loader e la traslazione fra immagini, entrambe le versioni restituiscono 40 sezioni e 173 record. La famiglia 102 contiene i quattro ID 1, 2, 3 e 4. Il payload inizia con la word 4 in tutti i casi, come richiesto dal lettore. Lo spostamento di un byte fallisce. La famiglia 114 conserva i 45 record attesi. La famiglia 103 in questa regione contiene solo l’ID 1.

I 416 selettori dei layer risolvono un record 102, con ID 1, 2 o 4. Solar Lead usa 1 in tutti e quattro i layer. I quattro payload coincidono tra le immagini. Il valore 3 esiste in directory pur essendo assente dai Primary. Resta da dimostrare la relazione fra la configurazione selezionata e il trattamento dei parametri del blocco 0x50.

## Replica locale

```python
from pathlib import Path
import hashlib, os
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_rom_loader import scan_region, walk_program_tags
from tools.pc1x_discovery.preset_alignment import primary_records
from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance

root = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
loader = verify_provenance((root/"PC1X-064/object-provenance-final.json").read_bytes())["details"]["native_loader"]
sizes = {int(k):v for k,v in loader["initialized_tag_sizes"].items()}
writes = {v[0]:v[-1] for m in loader["native_registrations"] for v in m["writes"] if v[0] in (24,25,26,27)}
from collections import Counter, defaultdict
data=(root/'PC1X-153/firmware.bin').read_bytes()
old=(root/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(data).hexdigest()=="be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
assert hashlib.sha256(old).hexdigest()=="36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
def getlayers(data):
    for name,rec in primary_records(data).items():
        tags,end=walk_program_tags(rec,4+int.from_bytes(rec[4:6],"big"),sizes)
        assert end is not None
        row=None
        for p,t in tags:
            if t==9:
                row={}
                yield name,row
            if row is not None:row[t]=rec[p:p+sizes[t]]
layers=list(getlayers(data))
assert len(layers)==416 and layers==list(getlayers(old))
def verify(f,shift):
    image=Image(f,65536)
    descriptor=loader["region_descriptors"][1][1][0]
    start=descriptor["pointer"]+shift
    chunks,records=scan_region(image,start,descriptor["length"])
    assert len(chunks)==40 and len(records)==173
    alg={r.ident:r for r in records if r.family==102}
    assert sorted(alg)==[1,2,3,4]
    assert len([r for r in records if r.family==114])==45
    assert {r.ident for r in records if r.family==103}=={1}
    def payload(r):
        pos=r.address+4+int.from_bytes(image.read(r.address+4,2),"big")
        assert pos<r.address+r.size
        return image.read(pos,r.address+r.size-pos)
    for r in alg.values():
        raw=payload(r)
        assert int.from_bytes(raw[:2],"big")==4
        assert int.from_bytes(raw[1:3],"big")!=4
    assert all(v[64][30] in alg for _,v in layers)
    assert len([v for _,v in layers if v[64][30]==1])==219
    assert all(v[64][30]==1 for name,v in layers if name==b'Solar Lead')
    print(len(alg),len(records),len(layers))
    return {i:payload(r) for i,r in alg.items()}
a=verify(data,-446)
b=verify(old,0)
assert a==b
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su 085985085279b079b9fdc2c911b1cfc5fe03ef21. Suite completa e Android NOT RUN. Log locale pc1x-checks-olmlpio2.
