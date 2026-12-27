# C-PC1X-124 — Origine dei selettori DSP del layer

Self-review. Il gestore del tag 0x40 coincide fra le due versioni. Il cursore entra dopo il tag e avanza di 29 byte prima della lettura a +30. La word precedente viene conservata separatamente. La lettura a +30 indicizza la directory preparata per la famiglia 102, con verifica dei limiti e accesso al record. Il percorso ordinario confronta il primo valore del payload con 4. La famiglia 102 è assente nelle 23 famiglie ricostruite dalle due regioni. Il riscontro numerico 1, 2, 4 della famiglia 103 non identifica la risorsa cercata.

Per i selettori +1 di 0x50 e 0x51, tutti i 20 e 13 codici risolvono soltanto nella famiglia 138, che contiene Program. Questo controllo non attribuisce una funzione DSP. Il byte +2 del blocco 0x50 ha 94 valori e nessuna famiglia li copre. Il controllo positivo LFO1 risolve univocamente la famiglia 114. I quattro layer di Solar Lead riportano 2 al primo selettore DSP. Il lettore del tag 0x40 termina senza leggere tale selettore. Il riscontro permette di cercare il produttore della directory 102 e di distinguere l’algoritmo dal controllo del filtro.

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
assert codes(64,30)=={1,2,4}
assert len(codes(80,1))==20 and len(codes(81,1))==13 and codes(82,1)=={1}
assert len(codes(80,2))==94
assert all(v[t][1]==2 for name,v in layers if name==b'Solar Lead' for t in (80,))
for firmware,shift in [(data,0),(old,446)]:
    directory=resources(firmware,shift)
    def candidates(t,off):
        return {k for k,v in directory.items() if codes(t,off)<=v.keys()}
    assert candidates(80,1)==candidates(81,1)=={138}
    assert candidates(80,2)==set() and candidates(20,6)=={114}
    assert 102 not in directory and 103 in directory
    image=Image(firmware,65536)
    def ins(off):
        return image.decode(65536+off)
    def u(off):
        return int.from_bytes(firmware[off:off+2],"big")
    for s in (202766,204094):
        assert u(s-40)==102 and ins(s-32).op_str=="(a4)"
        assert ins(s-30).op_str=="d0, $2d4(a5)"
        assert u(s-24)==133 and ins(s-20).op_str=="d0, $2d8(a5)"
        assert u(s-4)==114 and ins(s).op_str=="d0, $2e0(a5)"
    h=548420+shift
    assert ins(h-18).mnemonic=="lea.l" and u(h-16)==16
    assert ins(h-14).op_str=="a0, -$1d8(a5)"
    assert ins(h+284).op_str=="$2d4(a5), a1"
    assert ins(h+290).op_str=="(a3)+, d0"
    assert ins(h+302).op_str=="(a1, d0.w * 4), d0"
    assert ins(h+314).op_str=="(a1), a1"
    assert ins(h+316).op_str=="#$4, (a1)+"
    assert ins(h+342).op_str=="-$14(a3), a3"
    assert ins(h+362).op_str=="$10(a3), a3"
    assert ins(h+366).mnemonic=="rts"
    assert ins(h+6).op_str=="#$1, a3"
    assert ins(h+48).op_str=="#$2, a3"
    assert ins(h+106).op_str=="#$1, a3"
    assert ins(h+164).op_str=="#$3, a3"
    assert ins(h+282).op_str=="(a3)+, d1"
    assert 1+1+4+2+3+1+3+3+4+5+1+2==30
    print(len(directory),len(candidates(80,1)),len(candidates(80,2)))
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su 0baa20a47368c577ff507b21e1cf6cd4cbbdd616. Suite completa e Android NOT RUN. Log locale pc1x-checks-nj5q9tb5.
