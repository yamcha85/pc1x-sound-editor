# C-PC1X-131 — Selezione principale, secondaria e stereo

Self-review. Il compilatore produce due blocchi da otto byte a partire dalle word +8 e +12 di 0x40. Le due vie usano lo stesso lettore per gli ID ordinari, con selezione nel callback da due bit del byte di stato della voce. Il lettore ordinario consulta la famiglia 133. Il caso esteso ha una destinazione differente. Tutti i 416 selettori principali sono nel dominio ordinario e risolvono una risorsa, contro zero con endian invertito. Per il secondario risolvono 236; gli altri 180 non risolvono nella directory considerata.

Rettifica C-PC1X-132. La prima analisi aveva attribuito la scomposizione al byte +7. Il cursore legge +6, che contiene due valori di tre bit, il secondo invertito. Le 15 coppie a +7 erano un controllo esplorativo. A +6 risultano 12 coppie. Nessun singolo bit predice la risoluzione della word secondaria. Il test di selezione nel callback legge un byte di stato distinto. Manca la prova che un bit del tag attivi lo stereo. Non è attribuita una funzione acustica alle risorse.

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
def resources(data,shift):
    families=defaultdict(dict)
    for start in [524710+shift,589856]:
        _,records=scan_region(Image(data,0),start,len(data)-start,header_size=0)
        for r in records:
            families[r.family][r.ident]=data[r.address:r.address+r.size]
    return families
families=resources(data,0)
def codes(t,off):
    return {v[t][off] for _,v in layers if t in v}
def check(f,shift):
    image=Image(f,65536)
    def ins(off):
        return image.decode(65536+off+shift)
    def target(off):
        a=off+2+shift
        return a+int.from_bytes(f[a:a+2],"big",signed=True)-shift
    assert target(548506)==target(548564)==552260
    assert target(548512)==target(548570)==552106
    assert ins(552106).op_str=="$2d8(a5), a1"
    assert ins(552120).op_str=="(a1, d2.w), d2"
    assert ins(548470).op_str==ins(548528).op_str=="(a3)+, d1"
    assert ins(548520).op_str==ins(548578).op_str=="d1, (a2)+"
    assert ins(548524).op_str==ins(548582).op_str=="a0, (a2)+"
    assert ins(548876).op_str=="#$5, $1a(a4)"
    assert ins(548884).op_str=="#$4, $1a(a4)"
    assert ins(548892).op_str==ins(548908).op_str=="#$8, a3"
    assert ins(548894).op_str==ins(548902).op_str=="(a3)+, d2"
    assert ins(548910).op_str=="(a1)"
    assert ins(521158).op_str=="#$3, a3"
    assert ins(521192).op_str=="(a3)+, d0"
    assert ins(521196).op_str=="#$3, d1"
    assert ins(521198).op_str=="#$7, d1" and ins(521206).op_str=="#$7, d0"
    assert ins(521204).mnemonic=="not.b"
    family=resources(f,shift)[133]
    def selector(row,i,order="big"):
        return int.from_bytes(row[64][i:i+2],order)
    assert all(selector(v,12) in family for _,v in layers)
    assert sum(selector(v,8) in family for _,v in layers)==236
    assert all(selector(v,12)<1024 and selector(v,8)<1024 for _,v in layers)
    assert sum(selector(v,12,"little") not in family for _,v in layers)>0
    assert all(any(bool(v[9][7]&(1<<i))!=(selector(v,8) in family) for _,v in layers) for i in range(8))
    groups=[((v[9][6]>>3)&7,(~v[9][6])&7) for _,v in layers]
    assert len(set(groups))==12
    print(len(groups),len(set(groups)),sum(selector(v,12,"little") in family for _,v in layers))
    return groups
assert check(data,0)==check(old,446)
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su e677b9c5c2fedc8ab37f28e9e8b8f051f2c380e1. Suite completa e Android NOT RUN. Log locale pc1x-checks-x28wfbye.
