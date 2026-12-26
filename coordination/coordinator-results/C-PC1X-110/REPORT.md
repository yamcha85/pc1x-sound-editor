# C-PC1X-110 — Origine dei controlli FX-B

Self-review. In OS 1.01, nel ramo ordinario di lettura, gli indici 0–3 usano la famiglia 151 e il selettore a +4. Gli indici 4–7 usano la famiglia 152 e il selettore word a +8. Per la scelta del descrittore si sottrae 4. Per il valore, l’indice originale passa invece al lettore con aggiunta di 9. Il salto indicizzato risolve una lettura a byte signed a +16…+19 per FX-A e +20…+23 per FX-B. Il primo parametro FX-B è dunque a +20 rispetto alla base in memoria. I percorsi speciali di editing sono esclusi.

Confronto fra Solar Lead factory e la terna C-PC1X-095. Nel corpo osservato la base coerente è +40, con selettori a +44 e +48 e valori a +56…+63. Nel record factory, a partire dal puntatore ai dati dell’oggetto, la finestra corrispondente inizia a +16. Coincidono 23/24 byte, compresi entrambi i selettori e gli otto controlli, con sola differenza a body+55. I controlli spostati di un byte falliscono. Il readback differisce solo a +60 e il ripristino è identico.

**Limite.** La base restituita dall’editor dipende dallo stato. Tra i rami c’è un puntatore a dati di un oggetto più 40, che applicato direttamente al record factory non restituisce il selettore 18. Non è lecito equiparare le due strutture. La corrispondenza relativa tra selettori e controlli è verificata, il passaggio dalla serializzazione al buffer attivo resta aperto. Nessuna esecuzione firmware o hardware.

## Replica locale

Dalla radice del progetto, con le acquisizioni storiche PC1X-152 e PC1X-153. Output atteso `OK [60, 61, 62, 63]`.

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
assert call(324320)==324834 and call(324840)==315048
assert call(324860)==324222 and call(324890)==361938
assert call(361954)==291420 and call(291436)==290826
assert call(290898)==315048
assert ins(324262).op_str.startswith('$8(') and call(324266)==244722
assert ins(324244).op_str.startswith('$4(') and call(324248)==244678
assert u(244732)==152 and u(244688)==151
assert ins(324276).op_str.startswith('#$fc') and ins(324278).mnemonic=='add.w'
assert ins(361938).op_str.startswith('#$9') and ins(361940).op_str.startswith('$7(')
assert ins(290910).mnemonic=='subq.b'
assert ins(290922).mnemonic=='move.w' and ins(290926).mnemonic=='jmp'
assert u(290924)==0x0206 and u(290928)==2
def offset(control):
    number=control+9
    entry=290930+2*(number-1)
    target=290930+u(entry)
    assert ins(target).mnemonic=='moveq' and ins(target+2).op_str=='a4, d0'
    assert ins(target+4).mnemonic=='bra.w'
    assert 65536+291324==int(ins(target+4).op_str[1:],16)
    return u(target+1,1)
assert [offset(i) for i in range(8)]==list(range(16,24))
assert ins(291488).op_str=='(a4), d0' and ins(291490).mnemonic=='extb.l'
assert ins(315162).op_str.startswith('#$28') and ins(315164).op_str=='a4, d0'
assert ins(315104).op_str.startswith('#$6c')
p=d.index(b'Solar Lead')-6
q=p+4+u(p+4)
assert u(q+20)==200 and u(q+24)==18
assert u(q+40+8)!=18
records=json.loads((root/'PC1X-152/audit-final.json').read_text('utf8'))['records']
captures=Path('../Kurz/research/captures')
rows=[r for r in records if '2026-11-11-generated-fx-proof' in r['path'] and r['bytes']==1419]
def frames():
    for row in rows:
        frame=(captures/row['path']).read_bytes()
        assert hashlib.sha256(frame).hexdigest()==row['sha256']
        yield frame
a,b,c=frames()
assert a==c
x,y=[decode_observed_program(frame,allow_attested_selector=True)[1] for frame in (a,b)]
assert [i for i in range(len(x)) if x[i]!=y[i]]==[60]
assert (x[60],y[60])==(14,16)
assert x[40:55]==d[q+16:q+31] and x[56:64]==d[q+32:q+40]
assert x[55]!=d[q+31]
assert all(x[40:55]!=d[q+k:q+k+15] for k in (15,17,40))
assert list(frames())==[a,b,c]
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
print('OK', [40+offset(i) for i in range(4,8)])
```

Gate documentale 3/3 PASS su e65f4ef20528056b450a6e1f786cfdebb164706b. Suite completa e Android NOT RUN. Log locale pc1x-checks-kcld53cw.
