# C-PC1X-132 — Limiti di nota e dinamica del layer

Self-review. Il tag 0x09 fornisce i limiti di nota ai byte +4 e +5. La dinamica usa +6, con limite inferiore (byte >> 3) & 7 e limite superiore (~byte) & 7. Il chiamante ricava il livello interno dai tre bit del byte alto della velocità dopo lo shift di quattro posizioni. Le due coppie di confronti ammettono gli estremi e scartano i valori esterni. Altre guardie possono escludere la voce.

I 416 layer hanno intervalli ordinati. Per la dinamica risultano 12 coppie, di cui 400 casi con l’intero intervallo 0…7. Usando +5 o +7 si otterrebbero rispettivamente 382 e 284 intervalli invertiti. Corretto il rapporto C-PC1X-131, dove la formula era attribuita a +7. Le due immagini concordano. Il risultato riguarda i valori interni e non stabilisce un’equivalenza con la velocity MIDI né l’udibilità del layer.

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
        return image.decode(65536+off+shift)
    assert ins(521158).op_str=="#$3, a3"
    assert ins(521164).op_str==ins(521178).op_str==ins(521192).op_str=="(a3)+, d0"
    assert ins(521196).op_str=="#$3, d1"
    assert ins(521198).op_str=="#$7, d1"
    assert ins(521204).mnemonic=="not.b" and ins(521206).op_str=="#$7, d0"
    assert ins(521964).op_str=="$c(a6), d0" and ins(521976).op_str=="-$25(a6), d0"
    for pos in (521968,521972,521980,521984):
        assert ins(pos).op_str=="(a3)+, d0"
    for pos in (521970,521982):
        assert ins(pos).mnemonic=="blt.b"
        assert ins(pos+4).mnemonic=="bgt.b"
        assert ins(pos).op_str==ins(pos+4).op_str
    assert image.decode(65536+178360).op_str=="$e(a6), d0"
    assert image.decode(65536+178364).op_str=="#$4, d0"
    assert image.decode(65536+178366).op_str=="#$7, d0"
    assert image.decode(65536+178370).op_str=="d0, -$26(a6)"
    def range_for(byte):
        return (byte>>3)&7,(~byte)&7
    pairs=[range_for(v[9][6]) for _,v in layers]
    assert all(v[9][4]<=v[9][5] for _,v in layers)
    assert all(a<=b for a,b in pairs)
    assert sum(a>b for a,b in [range_for(v[9][7]) for _,v in layers])==284
    assert sum(a>b for a,b in [range_for(v[9][5]) for _,v in layers])==382
    assert len(set(pairs))==12 and pairs.count((0,7))==400
    assert all(((i<<12)>>8>>4)&7==i for i in range(8))
    def accepts(n,lo,hi):
        return not(n<lo or n>hi)
    for lo,hi in pairs+[(v[9][4],v[9][5]) for _,v in layers]:
        assert accepts(lo,lo,hi) and accepts(hi,lo,hi)
        assert not accepts(lo-1,lo,hi) and not accepts(hi+1,lo,hi)
    print(len(pairs),len(set(pairs)),pairs.count((0,7)))
    return pairs
assert verify(data,0)==verify(old,446)
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su 1df6484648cab4f377d5561efa9651f7e63dbc90. Suite completa e Android NOT RUN. Log locale pc1x-checks-pjs2nvd_.
