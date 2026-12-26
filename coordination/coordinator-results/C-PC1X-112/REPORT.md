# C-PC1X-112 — Verifica incrociata Program FX

Self-review. Il ramo di selezione FX-B ottiene il descrittore della famiglia 152 e passa il buffer attivo all’inizializzatore. Questo copia il selettore a +8 e, nel ramo ordinario, i valori iniziali dei descrittori a +20…+23. Un altro percorso copia quattro byte tra buffer alla stessa posizione relativa. Non è stato identificato un ponte completo dal frame serializzato alla memoria attiva.

Tra 128 Primary, l’allineamento +16 sul payload individua due casi con selettore 18 e controlli validi. Solar Lead coincide con i quattro valori iniziali. A +15 nessun caso, a +17 due casi entrambi fuori limite. Il controllo +40 ha due casi validi ma non restituisce Sax Chamber per Solar Lead. Il conteggio da solo è ambiguo.

Sui 30 frame Program distinti verificati di PC1X-152, 18 catene con differenze a +60…+63 hanno ripristino identico. Dodici varianti distinte di singoli controlli rientrano nei limiti del descrittore 18. Le due selezioni 17 e 21 riproducono esattamente tutti i valori iniziali dei rispettivi descrittori. Cambiano solo +49, +60 e +61 rispetto alla baseline. Il selettore nel frame è coerente con una word a +48, il byte alto resta zero nei casi osservati. Prova circoscritta a questi Program e contesti. Nessuna estensione di scrittura, prova fisica o esecuzione firmware.

## Replica locale

Dalla radice del progetto con PC1X-153 e archivio storico PC1X-152.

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
assert call(245416)==315048 and call(245436)==244722
assert call(245494)==245054
assert ins(245236).op_str.endswith('$8(a3)')
assert call(245262)==231572 and ins(231598).op_str.startswith('$6(')
assert ins(245270).op_str.endswith('$14(a3, d7.w)')
assert ins(245038).op_str=='$14(a0, d1.w), $14(a1, d1.w)'
assert ins(245046).op_str.startswith('#$4')
from tools.audit_historical_captures import decode_observed_program, classify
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
def defaults(s):
    return [r[4] for r in fields(s)]
def valid(s,values):
    return all(r[2]<=v<=r[3] for r,v in zip(fields(s),values))
def factory(t,k):
    q=t+4+u(t+4)+k
    return u(q+8),list(d[q+20:q+24])
for k in (15,16,17,40):
    targets=[v for t in primary for s,v in [factory(t,k)] if s==18]
    print('factory',k,len(targets),sum(valid(18,v) for v in targets))
assert factory(p,16)==(18,defaults(18))
records=json.loads((root/'PC1X-152/audit-final.json').read_text('utf8'))
captures=Path('../Kurz/research/captures')
def read(row):
    frame=(captures/row['path']).read_bytes()
    assert hashlib.sha256(frame).hexdigest()==row['sha256']
    assert classify(frame)[0]=='program_verified'
    return frame
rows=[r for r in records['records'] if r['category']=='program_verified']
frames={r['path']:read(r) for r in rows}
assert len(set(frames.values()))==30
def body(path):
    return decode_observed_program(frames[path],allow_attested_selector=True)[1]
series=[r['context'] for r in records['comparisons'] if any(60<=i['offset']<=63 for i in r['body_changes'])]
assert len(series)==18
seen=set()
selections=set()
for c in series:
    a,b,z=[c[k] for k in ('baseline','variant','restore')]
    assert frames[a]==frames[z]
    x,y=body(a),body(b)
    assert x[48:50]==bytes((0,18)) and list(x[60:64])==defaults(18)
    s=int.from_bytes(y[48:50],'big')
    assert s in (17,18,21) and valid(s,y[60:64])
    diff=[i for i in range(len(x)) if x[i]!=y[i]]
    if s!=18:
        assert diff==[49,60,61] and list(y[60:64])==defaults(s)
        selections.add(s)
    else:
        assert len(diff)==1 and 60<=diff[0]<=63
        seen.add((diff[0],y[diff[0]]))
assert selections=={17,21}
print('variants',len(seen),sorted(seen))
assert all(read(r)==frames[r['path']] for r in rows)
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
```

Gate documentale 3/3 PASS su 5cb9f487eab55bde5e65f7706bbb8cccb9611bbf. Suite completa e Android NOT RUN. Log locale pc1x-checks-co05dh8a.
