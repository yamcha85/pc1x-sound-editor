# C-PC1X-113 — Decodifica FX-B OS 1.01

Self-review. Tutti i 30 ID della famiglia 152 hanno le stesse quattro chiavi, etichette, limiti e funzioni di conversione di Sax Chamber. Le 120 voci hanno valori iniziali nei limiti. Le 30 combinazioni iniziali sono distinte. Il confronto con le chiavi ruotate fallisce. Con le conversioni di C-PC1X-111 ogni valore del dominio ha rappresentazione univoca e tutti i valori iniziali ritornano al codice di partenza. Nessun nuovo selettore.

| Controllo | Effetti | Codici per effetto | Valori iniziali distinti |
|---|---:|---:|---:|
| Rvrb Time | 30 | 45 | 17 |
| HF Damping | 30 | 128 | 21 |
| Size Scale | 30 | 81 | 6 |
| Density | 30 | 81 | 6 |

La copertura riguarda i descrittori e le conversioni del pannello. I confronti storici del corpo Program restano limitati a 17, 18 e 21. Nessuna estensione automatica dell’editor o della scrittura. Nessuna esecuzione firmware o hardware.

## Replica locale

Dalla radice del progetto con immagine PC1X-153.

```python
import hashlib, json, os
from pathlib import Path
from tools.pc1x_discovery.cpu32_trace import Image
from tools.audit_historical_captures import decode_observed_program
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
src=root/'PC1X-153/firmware.bin'
d=src.read_bytes()
pin='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(d).hexdigest()==pin
image=Image(d,65536)
def u(i,w=2):
    return int.from_bytes(d[i:i+w],'big')
def ins(i):
    return image.decode(65536+i)
def call(i):
    s=ins(i)
    assert s.mnemonic.startswith('bsr')
    return i+2+int.from_bytes(d[i+2:i+s.size],'big',signed=True)
def descriptor(p):
    q=p+4+u(p+4)
    k=q+20
    fields=[]
    for j in range(u(q+18)):
        label=k+14+2*u(k+12)
        name=d[label:k+u(k)].split(b'\0')[0]
        if u(k+2)!=65535:
            fields.append((u(k+2),name,d[k+4],d[k+5],d[k+6],u(k+10)))
        k+=u(k)
    return fields
p=d.index(b'Solar Lead')-6
start=589856
end=start+int.from_bytes(d[start:start+4],'big',signed=True)*-1
at=start+4
primary=[]
effects={}
while at<end:
    if d[at]==d[p]: primary.append(at)
    if d[at]>>2==56: effects[u(at)&1023]=at
    at+=(u(at+2)+1)&~1
assert at==end and len(primary)==128 and len(effects)==30
def fields(s):
    return descriptor(effects[s])
assert sorted(effects)==list(range(1,31))
sample=fields(18)
assert len(sample)==4
assert [r[5] for r in sample]==[61,2,12,12]
assert [r[1] for r in sample]==[b'Rvrb Time',b'HF Damping',b'Size Scale',b'Density']
assert [r[2:4] for r in sample]==[(0,44),(0,127),(0,80),(0,80)]
def schema(rows):
    return [r[:4]+r[5:] for r in rows]
codes=[]
for s in sorted(effects):
    rows=fields(s)
    assert schema(rows)==schema(sample)
    assert [r[0] for r in rows]==[0,1,2,3]
    assert all(r[2]<=r[4]<=r[3] for r in rows)
    assert schema(rows[1:]+rows[:1])!=schema(sample)
    codes.append(tuple(r[4] for r in rows))
assert [u(500704+12*r[5],4)-65536 for r in sample]==[250474,288836,255546,255546]
time=402808+u(402810,4)
hz=u(402320,4)-65536
def convert(i,v):
    if i==0:return 'Inf' if v==44 else u(time+2*v)/10
    if i==1:return u(hz+2*v)
    return v*5/100
for i,r in enumerate(sample):
    domain=list(range(r[2],r[3]+1))
    output=[convert(i,v) for v in domain]
    assert len(set(output))==len(domain)
    assert all(output.index(convert(i,row[i]))==row[i] for row in codes)
    print(i,len(domain),len(set(row[i] for row in codes)))
print('groups',len(set(codes)))
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
```

Gate documentale 3/3 PASS su 84fab13dc582e487bbd13f805a1fb38f7fa7f3a6. Suite completa e Android NOT RUN. Log locale pc1x-checks-c9n31msn.
