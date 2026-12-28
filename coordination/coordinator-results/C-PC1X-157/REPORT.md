# C-PC1X-157 — Curva dinamica della configurazione factory

Self-review. Il consumer della configurazione cerca l'oggetto famiglia 100, ID 16, ne ricava il corpo e passa la word a offset +4 alla routine che seleziona la curva per la tabella `a5+0x838`. Nell'oggetto factory verificato la word vale **1** in entrambe le immagini. Il replay dei 128 valori della curva factory 1 è identico agli ingressi 0…127: quando questa configurazione e questa curva sono effettivamente in uso, il valore non nullo di dinamica che arriva a questo consumer mantiene il proprio valore e la classe è `valore >> 4`.

La directory utilizzata dal firmware è una struttura runtime: la presenza dell'oggetto factory non dimostra quale configurazione sia attualmente caricata sulla tastiera, né che l'evento sia arrivato invariato dalla porta MIDI o dalla tastiera. Altre impostazioni o curve possono modificare il percorso; zero segue il ramo Note Off. Le altre guardie del layer e l'udibilità rimangono non dimostrate. Gli oggetti della stessa famiglia con ID 1 e 33 sono controlli negativi, non sono il selettore qui verificato. Nessuna prova fisica o scrittura.

## Replica locale

```python
from pathlib import Path
import hashlib, os
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_rom_loader import scan_region
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
_,rs = scan_region(Image(d,0),514938,69130)
_,ro = scan_region(Image(o,0),515384,69130)
def rec(rows, ident):
    a = [z for z in rows if z.family == 100 and z.ident == ident]
    assert len(a) == 1
    return a[0]
def word(buf,z):
    p = z.address+4+int.from_bytes(buf[z.address+4:z.address+6],'big')
    assert z.address+6 <= p and p+6 <= z.address+z.size
    return int.from_bytes(buf[p+4:p+6],'big')
assert [word(d,rec(rs,i)) for i in (1,16,33)] == [96,1,1024]
assert [word(o,rec(ro,i)) for i in (1,16,33)] == [96,1,1024]
for a,b,off in [(167862,167912,0),(217106,217118,98),(217126,217134,98),
                (217142,217148,98),(217730,217780,98),
                (221892,221914,98),(221950,221966,98)]:
    assert d[a:b] == o[a+off:b+off]
for site,target in [(217118,167862),(217134,202468),(217754,221892),(221958,221758)]:
    if d[site:site+2] == b'\x61\xff':
        assert site+2+int.from_bytes(d[site+2:site+6],'big',signed=True) == target
    else:
        assert d[site:site+2] == b'\x61\x00'
        assert site+2+int.from_bytes(d[site+2:site+4],'big',signed=True) == target
p = (r/'PC1X-064/object-provenance-final.json').read_bytes()
v = PrimaryLayerDecoder(d,p).velocity_curves[1]
assert v == list(range(128))
print('factory curve',word(d,rec(rs,16)), 'identity entries',len(v))
```

Gate documentale 3/3 PASS su da88e51b2259b312c3ace0503493b98fa3238dd4. Suite completa e Android NOT RUN.
