# C-PC1X-126 — Configurazione DSP e consumo dei selettori

Self-review. I quattro record della famiglia 102 contengono quattro gruppi di sei byte dopo il conteggio. Le prime due posizioni coincidono in tutti i record. I due gruppi finali variano, con identità integrale tra 2 e 4. Il gestore 0x40 copia il primo gruppo, combina l’ultima word con quella del layer e salva il cursore per le successive letture. Torna indietro a +11, legge +11 e +15 e finisce a +32. Il byte adiacente di controllo distingue la word precedente dal selettore in 416/416 layer.

I quattro blocchi 0x40, 0x50, 0x51 e 0x52 sono consecutivi in tutti i layer. Il gestore comune dei tre ultimi blocchi, verificato nel modello di avvio 2.02 e identico nel sito corrispondente 1.01, avanza di 15 byte dopo il tag e ritorna. Il percorso qui verificato non consuma il selettore 0x50 +1 o il candidato +2. Sono necessari un altro lettore o una prova indipendente per attribuire il comportamento del filtro. Il gestore 0x40 contiene invece lookup e trasformazioni dirette su altri parametri del layer.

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
    _,records=scan_region(image,580920-446+shift,69130)
    def ins(off):
        return image.decode(65536+off+shift)
    ids={}
    for r in records:
        if r.family==102:
            p=r.address+4+int.from_bytes(image.read(r.address+4,2),"big")
            raw=image.read(p,r.address+r.size-p)
            assert int.from_bytes(raw[:2],"big")==4 and len(raw)==26
            ids[r.ident]=[raw[i:i+6] for i in range(2,26,6)]
    assert len({v[0] for v in ids.values()})==1
    assert len({v[1] for v in ids.values()})==1
    assert len({v[2] for v in ids.values()})==2
    assert len({v[3] for v in ids.values()})==2
    assert ids[2]==ids[4] and ids[1]!=ids[2]!=ids[3]
    assert ins(548742).op_str=="a1, -$8(a6)"
    assert ins(548750).op_str=="(a0)+, (a2)+"
    assert ins(548752).op_str=="(a0)+, d0"
    assert ins(548754).op_str=="d1, d0"
    assert ins(548758).op_str=="a0, -$8(a6)"
    assert ins(548762).op_str=="-$14(a3), a3"
    assert ins(548768).op_str=="(a3)+, d0"
    assert ins(548772).op_str=="#$3, a3"
    assert ins(548776).op_str=="(a3)+, d0"
    assert ins(548782).op_str=="$10(a3), a3"
    assert ins(548786).mnemonic=="rts"
    assert 31-20==11 and 11+1+3==15 and 15+1+16==32
    assert all(list(v)[-4:]==[64,80,81,82] for _,v in layers)
    assert all(v[80][1]==2 for name,v in layers if name==b'Solar Lead')
    n=loader["cursor_only_handlers"]["80"]-65536
    assert loader["cursor_only_handlers"]["81"]==loader["cursor_only_handlers"]["82"]==n+65536
    assert ins(n-shift).op_str=='$f(a3), a3' and ins(n-shift+4).mnemonic=='rts'
    assert sum(v[64][28:30]!=v[64][29:31] for _,v in layers)==416
    print(len(ids),len(layers))
    return ids
assert verify(data,0)==verify(old,446)
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su c67266eb2259e440c395e397b80a238ba355bb3e. Suite completa e Android NOT RUN. Log locale pc1x-checks-0pyjp4ey.
