# C-PC1X-127 — Codifica del blocco 0x40

Self-review. La prima coppia signed è a +2/+3. La seconda è a +18/+19, dopo i salti del cursore, non a +16/+17 come ipotizzato inizialmente. Entrambe producono 100 × primo byte + secondo byte. Il controllo unsigned cambia la seconda word in 105/416 layer. Le due tabelle signed a 256 indici per +4/+20 e +5/+21 mostrano rispettivamente 241 e 247 risultati distinti. Una terza tabella è indicizzata da +31. Gli output coincidono fra le immagini.

Per i sei campi pitch dell’atlante, i selettori +22, +24, +27 sono moltiplicati per otto. La profondità +23 usa la seconda tabella signed. Le posizioni +25 e +26 vengono convertite dalla stessa tabella e il compilatore conserva la prima word e la differenza seconda meno prima. Nel corpus il risultato di +23 va da −5000 a 3400. Questo è un intervallo osservato delle word compilate. Il nome della sorgente, l’unità fisica e il limite accettato sul pannello richiedono prove ulteriori. Nessuna esecuzione firmware o hardware.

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
atlas=json.loads(Path('schemas/pc1x-layer-field-atlas-v0.14.json').read_text('utf8'))
assert sorted(r['relative_offset']-150 for r in atlas['fields'] if r['id'].startswith('pitch_'))==[22,23,24,25,26,27]
def signed(value):
    return value-256 if value>=128 else value
def check(f,shift):
    image=Image(f,65536)
    def ins(off):
        return image.decode(65536+off+shift)
    def table(site):
        origin=int.from_bytes(f[site+shift:site+shift+4],"big")-65536
        return {i:int.from_bytes(f[origin+2*i:origin+2*i+2],"big",signed=True) for i in range(-128,128)}
    scale=table(548452)
    depth=table(548464)
    other=table(548636)
    assert scale==table(548610) and depth==table(548622)==table(548644)
    assert [len(set(v.values())) for v in (scale,depth,other)]==[241,247,121]
    assert all(v[i]==-v[-i] for v in (scale,depth,other) for i in range(1,128))
    assert ins(548432).op_str==ins(548590).op_str=="#$64, d0"
    assert ins(548440).op_str==ins(548598).op_str=="d1, d0"
    assert ins(548626).op_str=="$9(a3), d0"
    for off in (548652,548668,548698):
        assert ins(off).op_str=="#$3, d0"
    for off in (548446,548458,548604,548616,548630,548658,548674,548682):
        assert ins(off).mnemonic=="ext.w"
    assert ins(548688).op_str=="d0, d1"
    outputs=[]
    for _,v in layers:
        p=v[64]
        def pair(i):
            return 100*signed(p[i])+signed(p[i+1])
        def word(i):
            return depth[signed(p[i])]
        outputs.append((pair(2),scale[signed(p[4])],word(5),pair(18),scale[signed(p[20])],
                        word(21),other[signed(p[31])],p[22]*8,word(23),p[24]*8,word(25),
                        word(26)-word(25),word(25),p[27]*8))
    assert ins(548468).op_str=="#$2, a3"
    assert ins(548526).op_str=="#$1, a3"
    assert ins(548584).op_str=="#$3, a3"
    assert sum([1,1,4,2,3,1,3,3])==18
    assert sum(x[3]!=100*v[64][18]+v[64][19] for x,(_,v) in zip(outputs,layers))==105
    assert all(x[7]==v[64][22]*8 and x[9]==v[64][24]*8 and x[13]==v[64][27]*8 for x,(_,v) in zip(outputs,layers))
    assert any(depth[signed(v[64][23])]!=depth[signed(v[64][24])] for _,v in layers)
    assert any(x[12]!=-x[12] for x in outputs)
    print(len(outputs),sum(x[3]!=100*v[64][18]+v[64][19] for x,(_,v) in zip(outputs,layers)))
    print('ranges',[(min(x),max(x)) for x in zip(*outputs)])
    return outputs
assert check(data,0)==check(old,446)
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su 20dd6b38eda51a046a05126174478e1804dd5ce6. Suite completa e Android NOT RUN. Log locale pc1x-checks-mcihvz87.
