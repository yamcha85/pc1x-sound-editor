# C-PC1X-129 — Base del risolutore delle modulazioni

Self-review. Il sito Note On nelle tracce PC1X-066 coincide con la chiamata del wrapper che carica la seconda base. Il wrapper di aggiornamento del layer usa la prima. Entrambe sono inizializzate con indirizzi relativi al PC e distano 2048 byte, pari a 256 posizioni da otto byte. Le due finestre coincidono nelle immagini. La selezione dipende dal chiamante.

Nel primo percorso i 23 codici sorgente osservati nei campi pitch risolvono 19 destinazioni distinte. I codici 1 e 6 differiscono, 112 e 113 condividono la destinazione. Nella seconda tabella 10 dei 23 ingressi iniziano con un trasferimento di indirizzo anziché un caricamento diretto. Va verificata la corrispondenza delle destinazioni con le celle dei segnali. Nessun nome assegnato per analogia, nessuna nuova esecuzione firmware.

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
import json
evidence=json.loads((root/'PC1X-066/consumer-evidence-final.json').read_text('utf8'))
assert any(w.get('runtime_transfers') and w['runtime_transfers'][0][0]==65536+178380 for w in evidence['witnesses'])
def check(f):
    image=Image(f,65536)
    def ins(off):
        return image.decode(65536+off)
    def table(off):
        assert ins(off).mnemonic=="lea.l"
        return off+2+int.from_bytes(f[off+2:off+4],"big",signed=True)
    assert ins(158668).op_str=="a0, $f0(a5)"
    assert ins(158676).op_str=="a0, $f4(a5)"
    assert ins(178184).op_str=="$f0(a5), -$10(a6)"
    assert ins(178298).op_str=="$f4(a5), -$10(a6)"
    assert ins(178374).op_str=="$5e(a4), a3"
    assert ins(178378).op_str=="(a3)+, a0" and ins(178380).op_str=="(a0)"
    a,b=table(158664),table(158672)
    assert b-a==256*8
    codes={v[64][i] for _,v in layers for i in (22,24,27)}
    assert len(codes)==23
    def resolve(i):
        start=a+8*i
        first=ins(start)
        if first.mnemonic=="lea.l":
            assert ins(start+4).mnemonic=="rts"
            return first.op_str
        assert first.op_str=="a4, a0" and ins(start+2).mnemonic=="lea.l"
        assert ins(start+6).mnemonic=="rts"
        return ins(start+2).op_str
    locations={i:resolve(i) for i in codes}
    assert locations[1]!=locations[6] and locations[112]==locations[113]
    assert all(ins(b+8*i).mnemonic in ("movea.l","lea.l") for i in codes)
    print(len(codes),len(set(locations.values())),sum(ins(b+8*i).mnemonic=="movea.l" for i in codes))
    return f[a:b+2048],locations
assert check(data)==check(old)
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su be10752ea5c563c1de23596966b5299df37d5ee3. Suite completa e Android NOT RUN. Log locale pc1x-checks-yyuekaix.
