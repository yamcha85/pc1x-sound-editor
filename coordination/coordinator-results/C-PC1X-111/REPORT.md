# C-PC1X-111 — Domini dei controlli Sax Chamber

Self-review. La funzione di aggiornamento legge i due limiti ai byte +4 e +5 del descrittore e confronta il codice convertito prima della chiamata che lo applica. Il limite superiore è inclusivo. Il lettore a +6 fornisce il valore iniziale nel ramo di inizializzazione. I dieci record 151/152 ID 17–21 concordano su limiti e selettori. Di seguito i risultati per 152/18, OS 1.01, nel percorso ordinario.

| Controllo | Codici | Iniziale | Conversione di pannello |
|---|---:|---:|---|
| Rvrb Time | 0–44 | 14 | 0–43 corrispondono a 44 tempi distinti, da 0,5 a 30,0 s. 44 è il caso speciale Inf. |
| HF Damping | 0–127 | 119 | 128 frequenze distinte, da 16 a 25088 Hz. |
| Size Scale | 0–80 | 20 | Codice × 5 ÷ 100, due decimali. |
| Density | 0–80 | 20 | Codice × 5 ÷ 100, due decimali. |

La tabella di frequenze è letta con base PC soppressa, indirizzo assoluto e indice raddoppiato. I codici 71, 99 e 119 restituiscono 988, 4978 e 15804 Hz, in accordo con la sessione storica del 9 novembre. Il formato numerico per gli ultimi due controlli non fornisce una nuova prova di unità fisica. Per il riverbero, i quattro punti storici e il codice 16 sono coerenti. I controlli ±1 falliscono per tutti i punti. Le tabelle sono strettamente crescenti. I limiti riguardano il percorso di editing del pannello, non l’autorizzazione di scrittura da Android. Nessuna esecuzione firmware o hardware.

## Replica locale

Dalla radice del progetto con immagine PC1X-153. Output atteso `44 5 300` e `128 16 25088`.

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
rows=descriptor(d.index(b'Sax Chamber')-6)
assert [r[1] for r in rows]==[b'Rvrb Time',b'HF Damping',b'Size Scale',b'Density']
assert [r[2:] for r in rows]==[(0,44,14,61),(0,127,119,2),(0,80,20,12),(0,80,20,12)]
import re
count=0
for m in re.finditer(b'Brass Chamber',d):
    p=m.start()-6
    for j in range(17,22):
        assert u(p)&1023==j
        fields=descriptor(p)
        assert [x[:4]+x[5:] for x in fields]==[x[:4]+x[5:] for x in rows]
        assert all(x[2]<=x[4]<=x[3] for x in fields)
        count+=1
        p+=(u(p+2)+1)&~1
assert count==10
assert call(324694)==231496 and call(324708)==231534
assert ins(231522).op_str.startswith('$4(') and ins(231560).op_str.startswith('$5(')
assert call(245262)==231572 and ins(231598).op_str.startswith('$6(')
assert ins(324768).op_str=='d4, d7' and ins(324772).op_str=='d6, d7'
assert ins(324770).mnemonic=='blt.b' and ins(324774).mnemonic=='ble.b'
assert call(324804)==361964
assert u(324678)==12 and u(324686,4)-65536==500700
assert [u(500704+12*r[5],4)-65536 for r in rows]==[250474,288836,255546,255546]
assert ins(250486).op_str.startswith('#$2c')
assert d[u(250494,4)-65536:].startswith(b'Inf ')
assert ins(250490).mnemonic=='bne.b'
assert u(250532,4)-65536==402802 and u(250520)==10
assert u(402808)==0x0330
time=402808+u(402810,4)
assert call(288850)==402312 and u(402318)==0x03b0
hz=u(402320,4)-65536
assert ins(288858).op_str.startswith('d0,')
assert ins(255552).op_str.startswith('#$5') and ins(255566).op_str.startswith('#$64')
assert ins(255580).op_str.startswith('#$64')
assert d[u(255592,4)-65536:].startswith(b'%ld.%02ld')
for table,limit,points in [(time,44,{5:10,14:19,16:22,20:30,27:50}),
                           (hz,128,{71:988,99:4978,119:15804})]:
    values=[u(table+2*j) for j in range(limit)]
    assert all(a<b for a,b in zip(values,values[1:]))
    assert all(values[i]==v for i,v in points.items())
    assert all(values[i+t]!=v for i,v in points.items() for t in (-1,1))
    print(limit,values[0],values[-1])
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
```

Gate documentale 3/3 PASS su 53ddebce9f48ec9d1d124934277502ffbd126c20. Suite completa e Android NOT RUN. Log locale pc1x-checks-6tlaicel.
