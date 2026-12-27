# C-PC1X-122 — Funzioni di modulazione FUN

Self-review. Le due inizializzazioni di C-PC1X-117 risolvono anche la famiglia 115. La chiamata successiva a quella per LFO usa il medesimo lettore della directory e salva il puntatore in uno slot distinto. Il compilatore usa il primo byte dopo il tag come selettore, calcola l’ingresso della funzione attraverso due spostamenti interni al record e moltiplica per otto ciascuno dei due codici sorgente. Queste word sono selettori compilati, non valori istantanei dei segnali. FUN1 e FUN3 condividono il gestore. FUN2 e FUN4 lo raggiungono sotto condizione di stato zero.

Nelle due immagini, 52 risorse con nomi e ingressi distinti. I codici 1 e 2 risolvono rispettivamente somma e differenza A meno B, in accordo con PC1X-139. I 128 Program Primary contengono 416 layer. Il conteggio parte dal primo tag di layer, escludendo il prefisso comune. I blocchi FUN1, FUN2, FUN3 e FUN4 sono rispettivamente 413, 127, 386 e 103. Tutti i 1029 selettori risolvono una risorsa, con 23 funzioni diverse nel corpus. Nomi e terne coincidono fra versioni.

La prova copre il percorso statico di selezione e la codifica dei due ingressi. Restano aperti il significato dei codici sorgente, lo stato dei rami condizionali e la risposta dei segnali. Nessuna esecuzione firmware o hardware, nessuna autorizzazione di modifica.

## Replica locale

Dalla radice del progetto con PC1X-064, PC1X-153 e PC1X-063. Output atteso per ciascuna immagine `416 52 [413, 127, 386, 103] 23`.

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
def check(folder, pin, shift):
    path = root/folder/"firmware.bin"
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==pin
    image = Image(data,65536)
    def u(pos, width=2):
        return int.from_bytes(data[pos:pos+width],"big")
    def ins(pos):
        return image.decode(65536+pos)
    h = writes[24]-65536-446+shift
    assert h==528240+shift and writes[24]==writes[26]
    _,records = scan_region(image,65536+528526+shift,len(data)-528526-shift,header_size=0)
    family = {r.ident:r for r in records if r.family==115}
    assert len(family)==52
    def describe(r):
        p=r.address-65536
        q=p+4+u(p+4)
        k=q+u(q)
        assert p+6<q<k<p+r.size and ins(k)
        return data[p+6:q].split(b"\0")[0],k
    for t in (25,27):
        p=writes[t]-65536-446+shift
        assert ins(p+4).mnemonic=="beq.w"
        assert p+6+int.from_bytes(data[p+6:p+8],"big",signed=True)==h
    assert ins(h+6).op_str=="$2e4(a5), a0"
    assert ins(h+12).op_str=="(a3)+, d0"
    assert ins(h+24).op_str=="(a0, d0.w * 4), d0"
    assert ins(h+34).op_str=="#$4, a0"
    assert ins(h+36).op_str==ins(h+38).op_str=="(a0), a0"
    for off in (44,52):
        assert ins(h+off).op_str=="(a3)+, d0"
        assert ins(h+off+2).mnemonic=="lsl.w" and ins(h+off+2).op_str=="#$3, d0"
    for s in (202766,204094):
        assert u(s+6)==115 and ins(s+8).op_str=="(a4)"
        assert ins(s+10).op_str=="d0, $2e4(a5)"
        assert u(s-36,4)==65536+167742 and ins(s-38).op_str.endswith("a4")
        assert u(s-4)==114 and ins(s).op_str=="d0, $2e0(a5)"
    assert ins(167742).op_str=="$19e(a5), a0"
    assert ins(167760).op_str=="(a0, d0.w * 4), d0"
    names={i:describe(r)[0] for i,r in family.items()}
    assert len(set(names.values()))==len({describe(r)[1] for r in family.values()})==52
    for i,op in [(1,"add.w"),(2,"sub.w")]:
        _,k=describe(family[i])
        assert ins(k+18).op_str=="(a0), d0" and ins(k+28).mnemonic==op
        assert ins(k+28).op_str=="(a0), d0"
        assert u(k+36)==0x8001 and u(k+42)==0x7fff
    blocks={t:[] for t in (24,25,26,27)}
    layers=0
    for rec in primary_records(data).values():
        tags,end=walk_program_tags(rec,4+int.from_bytes(rec[4:6],"big"),sizes)
        assert end is not None
        seen=None
        for pos,tag in tags:
            if tag==9:
                layers+=1
                seen=set()
            if seen is not None and tag in blocks:
                assert tag not in seen and sizes[tag]==4
                seen.add(tag)
                code,a,b=rec[pos+1:pos+4]
                assert code in family
                blocks[tag].append((code,a,b))
    assert layers==416
    assert [len(v) for v in blocks.values()]==[413,127,386,103]
    assert [len({x[0] for x in v}) for v in blocks.values()]==[14,14,16,12]
    assert all(0<=word<2048 for v in blocks.values() for x in v for word in (x[1]<<3,x[2]<<3))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==pin
    print(layers,len(family),[len(v) for v in blocks.values()],len({x[0] for v in blocks.values() for x in v}))
    return names,blocks
a=check("PC1X-153","be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630",0)
b=check("PC1X-063","36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725",446)
assert a==b
```

Gate documentale 3/3 PASS su dd33387baea73b1660b8bc0ebbb172a58ea885e7. Suite completa e Android NOT RUN. Log locale pc1x-checks-xmbqub13.
