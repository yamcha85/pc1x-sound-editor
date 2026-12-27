# C-PC1X-134 — Selezione della seconda keymap per voce

Self-review. Il compilatore copia 0x09 +9 a +17 della struttura del layer. Dopo il primo avanzamento di quattro byte il lettore preleva +13, quindi la stessa cella. Il bit 5 di questo byte seleziona l’argomento 1 anziché 0 della routine di allocazione. Viene copiato nel bit 5 dello stato della voce. Il percorso a 522942, in presenza del bit, riavvia l’elaborazione con il flag di seconda voce. Il ramo a 522586 copia lo stato della prima voce e imposta il bit 4.

Tre callback selezionano la prima coppia di word e puntatore se il bit 5 è attivo e il bit 4 è spento. Negli altri casi selezionano la seconda coppia. In ordine di compilazione la prima coppia proviene da 0x40 +8, la seconda da +12. Con bit 5 spento il percorso ordinario usa +12. Con bit 5 acceso, la prima voce usa +8 e la seconda +12, se entrambe arrivano al callback.

Su 416 layer il bit è attivo in 88. Tutti gli 88 riferimenti a +8 risolvono una keymap. In 62 casi i due ID differiscono, in 26 coincidono. Con bit spento restano 148 riferimenti secondari validi e 180 senza risoluzione. La sola presenza del riferimento non basta a stabilire il percorso. Il controllo su +7 attiverebbe 81 casi privi di risorsa e su +8 nessuno. Le istruzioni coincidono fra le due immagini. La selezione di due voci è verificata staticamente. Restano da verificare la disponibilità effettiva delle voci, il routing audio e la corrispondenza col pannello.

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

for a,b in [(521130,521270),(521900,522082),(522244,522266),(522524,522680),
            (522892,522986),(548468,548582),(548876,548912),(550638,550674),(551290,551326)]:
    assert data[a:b]==old[a+446:b+446]
assert data[521220:521254].hex()=="5f8b101b06000040e14834c047eb0009101b0600007fe14834c0598b14db101b14c0"
assert data[521916:521926].hex()=="2d5bfff41d6b000dffd4"
assert data[522036:522078].hex()=="082e0005ffd467127001206dfa884e902d40fffc6700ff4e60107000206dfa884e902d40fffc6700ff3c"
assert data[522246:522264].hex()=="101b196effd4001b7020c02c001b812c001a"
assert data[522586:522598].hex()=="296cfcb0001a08ec0004001a"
assert data[522942:522950].hex()=="082e0005ffd46610"
assert data[522966:522986].hex()=="1d7c0001ffd208ee0006ffd4266efff8205b4ed0"
assert data[548468:548476].hex()=="548b321b4242141b"
assert data[548526:548534].hex()=="528b321b4242141b"
assert data[548520:548526]==data[548578:548584]
for p in [548876,550638,551290]:
    assert data[p:p+36].hex()=="082c0005001a6708082c0004001a660a508b341b361b225b6008341b361b225b508b4e91"
_,factory=scan_region(Image(data,0),589856,len(data)-589856,header_size=0)
ids={r.ident for r in factory if r.family==133}
assert len(ids)==355
counts=Counter()
controls=Counter()
for name,v in layers:
    header=v[9]
    block=v[64]
    a=int.from_bytes(block[12:14],"big")
    b=int.from_bytes(block[8:10],"big")
    assert a in ids
    paired=bool(header[9]&32)
    counts[paired,b in ids]+=1
    if paired:
        assert b in ids
        counts["same" if a==b else "different"]+=1
    for i in [7,8,9,10,11]:
        if header[i]&32:
            controls[i,b in ids]+=1
    assert (header[9]&32)!=((header[9]^32)&32)
assert counts=={(True,True):88,(False,True):148,(False,False):180,"same":26,"different":62}
assert controls[7,False]==81 and controls[8,True]==0 and controls[10,True]==1
print(counts,controls)
```

Gate documentale 3/3 PASS su 1ca1a9b8c34074f9b751870d752d6dbb8740244f. Suite completa e Android NOT RUN. Log locale pc1x-checks-eclewaln.
