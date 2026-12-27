# C-PC1X-130 — Identità delle sorgenti di modulazione

Self-review. Il codice 0 restituisce in entrambe le tabelle il puntatore a una word costante zero. Nei rami alternativi della compilazione, i selettori 112 e 118 corrispondono agli spostamenti di FUN2 e FUN4, il 115 a quello di LFO2. Il confronto con il codice precedente fallisce in tutti e tre i casi. La tabella di aggiornamento fa coincidere 112 con 113 e 118 con 119. La tabella Note On li distingue. Questo rende rischioso attribuire nomi basandosi sulla sola destinazione.

Queste sono corrispondenze di posizione condizionali. Non dimostrano che nell’esecuzione corrente il segnale sia attivo o che il codice abbia un’identità universale. Le altre associazioni restano aperte. Nessuna esecuzione firmware o hardware.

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
    def ins(off):
        return image.decode(65536+off)
    def u(pos):
        return int.from_bytes(f[pos:pos+2],"big")
    a=158666+u(158666)
    b=158674+u(158674)
    assert b-a==2048
    for table in (a,b):
        assert ins(table).mnemonic=="lea.l" and ins(table+4).mnemonic=="rts"
        assert u(table+6)==0
        assert ins(table+8).mnemonic!="lea.l"
    assert ins(178202).op_str=="$13a(a4), a2"
    assert ins(b+8*115).op_str=="$13a(a4), a0"
    assert ins(b+8*114).op_str!="$13a(a4), a0"
    for off,code in [(524640,115),(528422,112),(528454,118)]:
        slot=off+shift
        assert ins(slot).mnemonic in ("move.w","move.l")
        target=u(slot+2) if off==524640 else int.from_bytes(f[slot+2:slot+6],"big")
        assert ins(a+8*code).op_str=="a4, a0"
        assert u(a+8*code+4)==target
        assert u(a+8*(code-1)+4)!=target
    assert ins(528370+shift).op_str=="-$36a(a2), (a2)+"
    assert ins(524584+shift).op_str=="-$36a(a2), (a2)+"
    assert ins(528392+shift).op_str=="-$36a(a3), (a3)+"
    assert ins(524610+shift).op_str=="-$36a(a3), (a3)+"
    assert u(a+8*112+4)==u(a+8*113+4)
    assert u(a+8*118+4)==u(a+8*119+4)
    assert u(b+8*112+2)!=u(b+8*113+2)
    assert u(b+8*118+2)!=u(b+8*119+2)
    print("constant zero, 3 conditional slot matches")
    return f[a:b+2048]
assert verify(data,0)==verify(old,446)
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su 00ccc6d67316dc289ea436da2113254ea8403c59. Suite completa e Android NOT RUN. Log locale pc1x-checks-oaszbhyc.
