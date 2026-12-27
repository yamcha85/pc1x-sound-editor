# C-PC1X-128 — Origine dei selettori di modulazione

Self-review. Le tre chiamate del blocco pitch e la chiamata LFO usano una word compilata come spostamento rispetto a una base sul frame locale. I due ingressi FUN usano la stessa base con indirizzamento indicizzato. I siti coincidono fra le immagini. Nei 416 layer i tre campi pitch coprono 23 codici, inclusi 130 e 253. I selettori moltiplicati per otto sono allineati, quelli spostati di un byte no.

La scansione della regione nativa non identifica un’assegnazione diretta alla cella locale nella forma cercata. La tabella di nomi di controller individuata in un altro percorso è selezionata da un indice diverso e non è collegata al frame. Mancano origine della base e associazione dei nomi ai selettori. Il passo successivo è ricostruire il frame del chiamante con una radice di esecuzione documentata.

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
    for pos in [549098,549110,549122,524516]:
        assert ins(pos).op_str=="(a3)+, a0"
        assert ins(pos+2).op_str=="-$10(a6), a0"
        assert ins(pos+6).mnemonic=="jsr" and ins(pos+6).op_str=="(a0)"
    for pos in (528550,528686):
        assert ins(pos+6).op_str=="-$10(a6), a1"
        assert ins(pos+12).op_str==ins(pos+22).op_str=="(a1, a0.w)"
    for i in range(510000+shift,590000+shift,2):
        assert not (f[i] in (0x1d,0x2d,0x3d) and f[i+2:i+4]==bytes([255,240]))
    values={v[64][i] for _,v in layers for i in (22,24,27)}
    assert len(values)==23
    assert {130,253}=={x for x in values if x>127}
    assert all((x*8)%8==0 and (x*8+1)%8!=0 for x in values)
    print(len(values),max(values))
    return values
assert verify(data,0)==verify(old,446)
assert (root/'PC1X-153/firmware.bin').read_bytes()==data
assert (root/'PC1X-063/firmware.bin').read_bytes()==old
```

Gate documentale 3/3 PASS su 33c9b7614c860e8d6fab4d2dcda602060ace3ad4. Suite completa e Android NOT RUN. Log locale pc1x-checks-_d6wt7sy.
