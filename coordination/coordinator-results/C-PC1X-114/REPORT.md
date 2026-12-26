# C-PC1X-114 — Controlli FX-A OS 1.01

Self-review. I 162 record della famiglia 151 contengono 703 descrittori oltre a Clear. Le chiavi ordinarie sono consecutive e univoche. 646 voci usano le chiavi 0–3, altre 6 le chiavi 4–6 e 51 una chiave speciale negativa. I limiti sono signed salvo il ramo con massimo signed inferiore al minimo, che usa byte unsigned. Tutti i valori iniziali sono nei limiti. I controlli con chiavi ruotate falliscono.

Tra 30 selettori, sette hanno conversioni verificate per 465 descrittori. I tre di C-PC1X-111 coprono 205 voci. I selettori 0 e 1 passano il numero direttamente al formato del descrittore. Il 53 mostra System a zero e BPM per i valori positivi. Il 49 mostra Off a −128, il codice più 48 dB da −127 a −96, quindi metà del codice in dB. Il controllo inverso è univoco nei domini interessati. Resta da verificare la conversione di 238 voci con altri 23 selettori.

Per Basic Chorus Delay (200), Mix Chorus è una percentuale signed da −100 a 100. I punti storici 0, 50 e 100 coincidono. Il valore iniziale 100 è distinto dalla baseline storica 50. I controlli ordinari di 4-Tap Delay (102) usano 53 e 1. Quelli di Synth Distortion (335) usano 49. Le tre selezioni sono presenti nei frame verificati PC1X-152. Questa è una prova di conversione di pannello, senza generalizzare la posizione nel frame o l’effetto audio. Nessuna esecuzione firmware, prova fisica o scrittura.

## Replica locale

Dalla radice del progetto con PC1X-153 e PC1X-152. Output atteso `703 465`.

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
            fields.append((u(k+2),name,*map(lambda v:v-256 if v>127 else v,d[k+4:k+7]),u(k+10)))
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
    if d[at]>>2==55: effects[u(at)&1023]=at
    at+=(u(at+2)+1)&~1
assert at==end and len(primary)==128 and len(effects)==162
def fields(s):
    return descriptor(effects[s])
from collections import Counter
def limit(row):
    lo,hi,initial=row[2:5]
    if lo>hi:return lo,hi%256,initial%256
    return lo,hi,initial
assert ins(324720).mnemonic=='cmp.b' and ins(324724).mnemonic=='bge.b'
assert ins(324726).mnemonic=='clr.w' and ins(324732).mnemonic=='clr.w'
assert ins(324742).mnemonic=='ext.w' and ins(324746).mnemonic=='ext.w'
rows=[r for s in effects for r in fields(s)]
for s in effects:
    keys=[r[0] for r in fields(s)]
    assert len(keys)==len(set(keys))
    assert keys!=keys[1:]+keys[:1]
    assert [i for i in keys if i<32768]==list(range(sum(i<32768 for i in keys)))
for row in rows:
    a,b,v=limit(row)
    assert a<=v<=b
assert len(rows)==703
assert len([r for r in rows if r[0]<4])==646
counts=Counter(r[5] for r in rows)
assert len(counts)==30
def fmt(s):
    return u(500704+12*s,4)-65536
assert [fmt(i) for i in (0,1,2,12,49,53,61)]==[290790,290790,288836,255546,249096,249496,250474]
assert call(290808)==call(249540)
assert ins(249502).mnemonic=='tst.l' and ins(249506).mnemonic=='bne.b'
assert d[u(249510,4)-65536:].startswith(b'System')
assert d[u(500708+53*12,4)-65536:].startswith(b'%ldBPM')
assert ins(249108).op_str.startswith('#$80') and ins(249134).op_str.startswith('#$a0')
assert d[u(249116,4)-65536:].startswith(b'Off')
assert u(249142,4)==48 and u(249184,4)==2**32-480
assert ins(249172).op_str.startswith('#$60') and ins(249176).op_str.startswith('#$5')
assert ins(249196).op_str.startswith('#$a') and ins(249232).op_str.startswith('#$a')
assert d[u(249222,4)-65536:].startswith(b'%ld.%01lddB')
assert d[u(249260,4)-65536:].startswith(b'-%ld.%01lddB')
def db(code):
    if code==-128:return 'Off'
    return code+48 if code<=-96 else code/2
assert all(len({db(i) for i in range(a,b+1)})==b-a+1 for r in rows if r[5]==49 for a,b,v in [limit(r)])
assert [r[5] for r in fields(200) if r[0]<4]==[0,0,0,53]
assert [r[5] for r in fields(102) if r[0]<4]==[53,1,1,1]
assert [r[5] for r in fields(335) if r[0]<4]==[49]*4
assert [r[1] for r in fields(200) if r[0]==0]==[b'Mix Chorus']
from tools.audit_historical_captures import decode_observed_program
records=json.loads((root/'PC1X-152/audit-final.json').read_text('utf8'))['records']
mix=set()
ids=set()
for r in records:
    if r['category']!='program_verified':continue
    fr=(Path('../Kurz/research/captures')/r['path']).read_bytes()
    assert hashlib.sha256(fr).hexdigest()==r['sha256']
    b=decode_observed_program(fr,allow_attested_selector=True)[1]
    sel=int.from_bytes(b[44:46],'big')
    ids.add(sel)
    if sel==200:mix.add(b[56])
assert {0,50,100}<=mix and {102,200,335}<=ids
assert all(limit(r)[:2]==(-100,100) for r in fields(200) if r[0]==0)
print(len(rows),sum(counts[s] for s in (0,1,2,12,49,53,61)))
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
```

Gate documentale 3/3 PASS su 3275e474814a2a9f990cca0a36f4a4d5a136d755. Suite completa e Android NOT RUN. Log locale pc1x-checks-dpgd__5e.
