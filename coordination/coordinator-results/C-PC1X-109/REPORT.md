# C-PC1X-109 — Reverb Time in Sax Chamber

**GO per la conversione statica OS 1.01.** Il codice 16 in ingresso al formatter del parametro Rvrb Time di FX-B 18 produce 2,2 s. Self-review. Ho ripetuto l’analisi sull’immagine verificata PC1X-153, con la base CPU di C-PC1X-107 e la routine individuata in C-PC1X-108.

1. Il percorso di selezione per il secondo gruppo usa la famiglia 152 e sottrae 4 all’indice del controllo. La ricerca per famiglia e ID fornisce l’oggetto. Il puntatore ai dati è l’inizio dell’oggetto più 4 più la word a +4. La lista parte a +20 da quel puntatore, con il conteggio a +18. Ogni voce avanza della dimensione indicata dalla prima word. La chiave a +2 vale 0 per Rvrb Time. L’etichetta si trova a +14 più il doppio della word a +12.
2. La word a +10 della voce seleziona il formatter 61. La tabella di dispatch ha passo 12 e puntatore di formattazione a +4. La chiamata passa il valore del controllo e il puntatore al testo di destinazione. In entrambe le famiglie 151 e 152, per tutti gli ID 17–21, il controllo 0 seleziona 61 e il controllo 1 seleziona 2. Gli indici di dispatch adiacenti danno funzioni diverse.
3. Per 16 il ramo speciale per 44 e quello per valori negativi sono esclusi. La funzione passa al formatter numerico il codice, la routine indicizzata, il divisore 10 e il formato in secondi con una cifra decimale. L’accesso word con indice raddoppiato restituisce 22. Le divisioni producono quoziente 2 e resto 2. I punti 5, 14, 20 e 27 restituiscono rispettivamente 1,0, 1,9, 3,0 e 5,0 s, concordi con PC1X-159. Traslando l’indice di una voce in entrambe le direzioni falliscono tutti e quattro i confronti.

Il risultato riguarda l’argomento del formatter. L’associazione con Program+60 proviene dal confronto storico PC1X-159 e dal readback C-PC1X-095. Il percorso completo dalla memoria del Program, il display fisico e l’audio restano fuori dalla prova. Campo in sola lettura. Nessuna esecuzione del firmware, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Capstone e immagine PC1X-153. Il controllo estrae solo i valori richiesti e verifica la struttura. Output atteso `10 61 2.2`.

```python
from pathlib import Path
import hashlib, os, re
from tools.pc1x_discovery.cpu32_trace import Image
src=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch/PC1X-153/firmware.bin'
d=src.read_bytes()
pin='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(d).hexdigest()==pin
base=65536
image=Image(d,base)
def u(i,w=2):
    return int.from_bytes(d[i:i+w],'big')
def instruction(i):
    ins=image.decode(i+base)
    assert ins is not None
    return ins
def step(i):
    return i+instruction(i).size
def call(i):
    ins=instruction(i)
    assert ins.mnemonic.startswith('bsr')
    if ins.size==2: return i+2+int.from_bytes(d[i+1:i+2],'big',signed=True)
    return i+2+int.from_bytes(d[i+2:i+ins.size],'big',signed=True)
def desc(p):
    q=p+4+u(p+4)
    assert u(q+18)==5
    k=q+20
    rows={}
    for _ in range(5):
        end=k+u(k)
        label=k+14+2*u(k+12)
        assert k+14<=label<end<=p+u(p+2)
        assert u(k+2) not in rows
        rows[u(k+2)]=(u(k+10),d[label:end].split(b'\0')[0])
        k=end
    return rows
# FX-B selection, object payload, descriptor count and traversal
assert call(324266)==244722 and u(244732)==152
assert call(244754)==202468 and instruction(202484).op_str.startswith('$4(')
assert call(231320)==231154 and call(231348)==231198
assert instruction(231158).op_str.startswith('$12(')
assert instruction(231202).op_str.startswith('(')
assert instruction(231332).op_str.startswith('$2(')
assert call(324372)==231696 and call(231710)==231304
assert instruction(231722).op_str.startswith('$a(')
assert instruction(324382).mnemonic=='muls.w' and u(324384)==12
dispatch=u(324388,4)-base
assert instruction(324394).op_str.startswith('$4(')
assert instruction(324422).mnemonic=='jsr'
records={}
for m in re.finditer(b'Brass Chamber',d):
    p=m.start()-6
    for j in range(17,22):
        f=96+(u(p)>>10)
        assert u(p)&1023==j
        rows=desc(p)
        assert rows[0]==(61,b'Rvrb Time') and rows[1][0]!=61
        records[f,j]=p
        p+=(u(p+2)+1)&~1
assert len(records)==10
p=records[152,18]
assert d[p+6:p+17]==b'Sax Chamber'
selector=desc(p)[0][0]
formatter=u(dispatch+selector*12+4,4)-base
assert formatter==250474
assert all(u(dispatch+12*(selector+j)+4,4)-base!=formatter for j in (-1,1))
assert instruction(formatter).mnemonic=='movem.l'
assert instruction(250482).op_str.startswith('$14(')
assert u(250532,4)==u(250568,4)
lookup=u(250532,4)-base
assert instruction(250486).mnemonic=='moveq'
assert instruction(250488).op_str=='d0, d7'
assert instruction(250490).mnemonic=='bne.b'
assert instruction(250510).op_str=='d7'
assert instruction(250580).op_str.startswith('a4,')
assert instruction(288230).op_str.endswith(', d7')
assert instruction(288234).op_str.endswith(', a2')
assert instruction(288238).op_str.endswith(', d6')
assert instruction(288246).op_str.startswith('d7,')
assert instruction(288252).op_str=='d0, d7'
assert instruction(288412).op_str.startswith('a4,')
assert instruction(250530).mnemonic=='pea.l' and instruction(250536).mnemonic=='move.l'
assert instruction(250538).mnemonic=='pea.l' and instruction(250544).mnemonic=='bra.b'
assert u(250520)==10 and u(250556)==100
assert call(250582)==288218
assert instruction(288248).mnemonic=='jsr'
assert instruction(288386).mnemonic=='move.l' and instruction(288392).mnemonic=='divs.l'
assert instruction(288396).op_str=='d2, d0'
assert instruction(288406).mnemonic=='divs.l' and call(288416)==call(250500)
assert instruction(lookup).op_str.startswith('$4(')
idx=step(lookup)
assert instruction(idx).mnemonic=='move.w' and instruction(step(idx)).mnemonic=='rts'
assert u(idx+2)==0x0330
table=idx+2+u(idx+4,4)
assert table==408832
assert call(324338)==324222 and call(324320)==324834
assert instruction(324324).op_str=='d0, d4'
assert instruction(324326).op_str=='d4'
assert instruction(324344).op_str=='d0, d7'
assert instruction(324368).op_str.startswith('d7,')
assert instruction(324378).op_str=='d0, d6'
assert instruction(324238).op_str.startswith('#$4') and instruction(324262).op_str.startswith('$8(')
assert instruction(324276).op_str.startswith('#$fc') and instruction(324278).mnemonic=='add.w'
assert instruction(324398).op_str.startswith('d4,') and instruction(324414).op_str.startswith('$8(')
assert instruction(250486).op_str.startswith('#$2c')
assert instruction(250512).mnemonic=='blt.b'
assert instruction(250514).op_str.startswith('#$0') and instruction(250522).op_str.startswith('#$0') and instruction(250526).op_str.startswith('#$0')
assert instruction(288310).op_str=='d7, d0'
assert instruction(288324).op_str=='d7, d0'
assert u(288394)==0x802 and u(288408)==0x800
assert d[u(250540,4)-base:].split(b'\0',1)[0].endswith(b's')
def seconds(code):
    assert 0<=code<=28
    value=u(table+2*code)
    whole,frac=divmod(value,u(250520))
    return f'{whole}.{frac}'
points={5:'1.0',14:'1.9',20:'3.0',27:'5.0'}
assert all(seconds(i)==s for i,s in points.items())
assert all(seconds(i+1)!=s for i,s in points.items())
assert all(seconds(i-1)!=s for i,s in points.items())
assert seconds(16)=='2.2'
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
print(len(records),selector,seconds(16))
```

Gate documentale 3/3 PASS su b04b95bf9412fbb1cfc45eab3481309241766c09. Suite completa e Android NOT RUN. Log locale pc1x-checks-m161lawi.
