# C-PC1X-115 — Conversioni residue FX-A

Self-review. Esaminati i 23 selettori residui di C-PC1X-114 per 238 descrittori. Le regole riguardano il formatter e i domini della famiglia 151 OS 1.01.

| Selettori | Regola |
|---|---|
| 8, 13, 23, 42, 72 | Moltiplicare il codice rispettivamente per 0,5, 0,2, 1,5, 0,01 e 20. |
| 19, 36, 45, 47, 58, 60, 78, 96 | Lettura indicizzata di una word signed, con divisori rispettivamente 1, 10, 10, 100, 1, 100, 10, 100. Il 36 rende 9999 come Inf. Il 47 ha una tabella simmetrica per gli indici negativi. Il 96 esprime secondi. |
| 50 | Zero seleziona Out, uno In. |
| 62, 64, 81, 87, 95, 101, 102 | Etichette discrete. Per 81 indice aumentato di 2. Per 95 e 102 indice diminuito di 1, caso separato per zero. Tutte le etichette dei rispettivi domini sono distinte. |
| 90 | Frazioni in ventiquattresimi. Ai codici 0, 24, 120, 168, 228 e 254 corrispondono 0, 1, 5, 9, 19 e 32. Passi rispettivi di 1, 1, 2, 4 e 12 ventiquattresimi fra le soglie, ultimo codice speciale 32. |
| 43 | Nota tramite resto modulo 12 e ottava mediante divisione signed di codice meno 12 per 12, troncata verso zero. 98 rappresentazioni per 109 codici. Ad esempio 1 e 13 hanno la stessa rappresentazione. Conservare il codice raw per disambiguare. |

Risultato cumulativo con C-PC1X-114. I 703 descrittori hanno un percorso di formattazione identificato. Per 697 la conversione è univoca nel dominio; sei controlli di pitch con selettore 43 richiedono disambiguazione. Il riscontro è strutturale e aritmetico. Non determina la validità di tutte le combinazioni in un Program. Nessuna esecuzione firmware o hardware.

## Replica locale

Dalla radice del progetto con immagine PC1X-153. Output atteso `23 238 6`.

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
sel=set(counts)-{0,1,2,12,49,53,61}
def decode(i):
    addr=fmt(i)
    for _ in range(96):
        v=ins(addr)
        if not v:break
        yield addr,v
        addr+=v.size
        if v.mnemonic=='rts':break
def domain(s):
    return {i for r in rows if r[5]==s for i in range(limit(r)[0],limit(r)[1]+1)}
def text(p):
    return d[p:p+24].split(b'\0')[0]
def addr(i):
    return u(i+2,4)-65536
def unique(s,convert):
    outputs=[convert(i) for i in domain(s)]
    assert len(set(outputs))==len(outputs)
for s,p,m,div in [(8,255318,5,10),(13,255792,2,10),(23,246736,15,10),(42,248476,1,100)]:
    assert p==fmt(s)+(4 if s==42 else 6)
    if s==13:assert ins(p).op_str=='d7, d7'
    elif s!=42:assert ins(p).mnemonic=='mulu.l' and u(p+6)==m
    divisions=[v for _,v in decode(s) if v.mnemonic=='divs.l']
    assert len(divisions)>=2 and all(v.op_str.startswith('#$'+format(div,'x')) for v in divisions)
    unique(s,lambda i:i*m/div)
assert u(251438)==20 and ins(251440).mnemonic=='clr.l'
assert call(251460)==288218
unique(72,lambda i:i*20)
assert ins(249338).mnemonic=='beq.b'
assert text(addr(249340))==b'In' and text(addr(249348))==b'Out'
for s,k,div in [(19,89532,1),(36,405204,10),(45,405384,10),(47,406662,100),
                (58,407256,1),(60,408262,100),(78,408920,10),(96,410686,100)]:
    if s==36:
        fn=call(248042)
        assert u(248056,4)==9999 and text(addr(248062))==b'Inf'
    else:
        peas=[i for i,v in decode(s) if v.mnemonic=='pea.l' and v.op_str.startswith('$72')]
        fn=addr(peas[0])
        assert u(peas[0]-10)==(0 if div==1 else div)
        assert any(call(i)==288218 for i,v in decode(s) if v.mnemonic.startswith('bsr'))
    assert ins(fn).op_str.startswith('$4(') and ins(fn+4).mnemonic=='move.w'
    assert u(fn+6) in (0x03b0,0x0330)
    assert u(fn+8,4)+(fn+6 if u(fn+6)==0x0330 else -65536)==k
    def output(i):
        raw=int.from_bytes(d[k+2*i:k+2*i+2],'big',signed=True)
        return 'Inf' if s==36 and raw==9999 else raw/div
    unique(s,output)
    assert all(output(i)!=output(i+1) for i in domain(s) if i+1 in domain(s))
assert all(u(406662-2*i)==(65536-u(406662+2*i))%65536 for i in range(1,128))
for s,table,shift in [(62,250662,0),(64,250964,0),(81,252110,2),(95,254174,-1),(102,255220,-1)]:
    assert ins(table-4).mnemonic=='jmp' and u(table-6)==0x0206
    def label(i):
        j=i+shift
        target=table+u(table+2*j) if j>=0 else int(ins(table-10).op_str[1:],16)-65536
        assert ins(target).mnemonic=='movea.l'
        return text(addr(target))
    unique(s,label)
for s,positions in [(87,[252472,252480,252488,252496]),(101,[255164,255172])]:
    assert domain(s)==set(range(len(positions)))
    unique(s,lambda i:text(addr(positions[i])))
assert call(248550)==288138 and u(288158)==12 and u(288172)==12
assert u(288188,4)-65536==0x7a12a
assert len(set(d[0x7a12a+i*3:0x7a12a+i*3+2] for i in range(12)))==12
assert ins(288140).op_str.startswith('#$f4') and ins(288150).op_str.startswith('#$f4')
pitch=lambda i:(i%12,int((i-12)/12))
assert len({pitch(i) for i in domain(43)})==98
assert pitch(1)==pitch(13)
assert [(u(i),u(j,4)) for i,j in [(252738,252740),(252816,252818),(252898,252900)]]==[(0xc87,168),(0xc87,228),(0xc87,254)]
assert [u(i,4) for i in (252756,252838,252920)]==[12,6,2]
assert [u(i,4) for i in (252826,252908)]==[2**32-168,2**32-228]
assert text(addr(252988))==b'32'
assert ins(252982).mnemonic=='clr.b'
def tempo(i):
    if i<120:return i
    if i<168:return 120+2*(i-120)
    if i<228:return 216+4*(i-168)
    if i<254:return 456+12*(i-228)
    return 768
unique(90,tempo)
assert [tempo(i) for i in (0,24,120,168,228,254)]==[0,24,120,216,456,768]
print(len(sel),sum(counts[s] for s in sel),counts[43])
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
```

Gate documentale 3/3 PASS su 4db8df17e54b8db0f0401ab4cd616afbd5b6a0ed. Suite completa e Android NOT RUN. Log locale pc1x-checks-sld0htpk.
