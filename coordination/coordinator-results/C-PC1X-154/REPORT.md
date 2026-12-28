# C-PC1X-154 — Curve di dinamica nel firmware

Self-review. Il ramo che prepara la tabella a `a5+0x838` cerca un oggetto di famiglia `0x68` e passa i suoi dati al costruttore 221758. Il lettore a 202468 trova i dati usando l'offset memorizzato nell'oggetto. Il costruttore prende otto byte, li associa a otto ordinate e li ordina per ascissa, aggiungendo i punti iniziale e finale. Il percorso a 218966 interpola i segmenti in aritmetica intera e scrive 128 byte. Per un ingresso diverso da zero, un risultato zero viene portato a uno.

Nell'area factory dell'immagine PC1X-153 si trovano 10 oggetti di famiglia 0x68, con ID 1…10, tutti presenti identici anche nella seconda immagine. Le otto ascisse di ciascuno sono distinte e ordinate, con valori 1…127. Il replay del calcolo produce 128 valori nell'intervallo 0…127 per ciascun oggetto; zero resta zero, gli altri sono positivi. Il risultato è monotono in tutti i dieci casi. Per la classe interna 4, la prima ascissa varia da 34 a 84 secondo l'oggetto. La scelta effettiva della curva, l'origine MIDI dell'input e l'attivazione sonora non sono dimostrate. Gli oggetti factory non stabiliscono tutte le curve configurabili. Nessuna prova fisica, scrittura o pubblicazione di dati proprietari.

I tratti del costruttore e dell'interpolatore coincidono nelle due immagini; il confronto statico e il replay non equivalgono a una traccia runtime del dispositivo.

## Replica locale

```python
from pathlib import Path
import hashlib, os
from tools.pc1x_discovery.cpu32_trace import Image
from tools.pc1x_discovery.pc1x_rom_loader import scan_region
r = Path(os.environ['LOCALAPPDATA']) / 'Pc1xResearch'
d = (r / 'PC1X-153/firmware.bin').read_bytes()
o = (r / 'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
for a,b,off in [(202468,202496,0),(218752,218862,98),
                (218966,219096,98),(221758,221812,98)]:
    assert d[a:b] == o[a+off:b+off]
_, records = scan_region(Image(d,0),589856,len(d)-589856,header_size=0)
def replay(v):
    points = sorted([(0,0)] + [(x,4095+4096*i) for i,x in enumerate(v)]) + [(128,32767)]
    result = [None]*128
    cur = acc = 0
    for end,y in points[1:]:
        if end <= cur:
            continue
        delta = (y << 16) - acc
        step = delta//(end-cur) if delta >= 0 else -((-delta)//(end-cur))
        while cur < end:
            val = acc >> 24
            result[cur] = max(1,val) if cur else val
            cur += 1
            acc += step
    return result
curves = [z for z in records if z.family == 104]
assert sorted(z.ident for z in curves) == list(range(1,11))
for z in curves:
    assert o.count(d[z.address:z.address+z.size]) == 1
    p = z.address+4+int.from_bytes(d[z.address+4:z.address+6],'big')
    assert p+8 <= z.address+z.size
    v = list(d[p:p+8])
    assert len(set(v+[0])) == 9 and all(0 < x < 128 for x in v)
    assert v == sorted(v)
    values = replay(v)
    assert all(x is not None and 0 <= x < 128 for x in values)
    assert values[0] == 0 and all(x > 0 for x in values[1:])
    assert all(values[i] <= values[i+1] for i in range(127))
    print(z.ident, next(i for i,x in enumerate(values) if x >> 4 == 4))
```

Gate documentale 3/3 PASS su 2e1754930a76bb86e37ff955d83ba2acf4980eeb. Suite completa e Android NOT RUN.
