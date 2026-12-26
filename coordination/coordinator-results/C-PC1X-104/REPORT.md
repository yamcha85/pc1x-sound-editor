# C-PC1X-104 — Tabella diretta di Reverb Time

Self-review. Nei dieci record delimitati in C-PC1X-103 ho cercato tabelle contigue con indice pari al codice e valori in decimi, centesimi o millisecondi, unsigned big endian. Sette combinazioni di scala e larghezza sono rappresentabili. Nessuna base nei dieci record riproduce i primi tre punti 5, 14, 20. Il quarto punto 27 resta riservato. La tabella sintetica ha prodotto un unico match, confermato al quarto punto e respinto con l'indice spostato.

Il risultato riguarda soltanto queste rappresentazioni nei dieci record. Il passo discriminante successivo è identificare l'origine dei due riferimenti a 152/18 e cercare una conversione condivisa esterna ai record. Tempo per 16 ignoto. Nessuna esecuzione firmware o prova fisica.

Riproduzione locale con l'immagine PC1X-153.

```python
import re,hashlib,os
from pathlib import Path
src=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch/PC1X-153/firmware.bin'
image=src.read_bytes()
pin='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(image).hexdigest()==pin
def search(data):
    matches=[]
    for width in (1,2,4):
        for factor in (1,10,100):
            values=[a*factor for a in (10,19,30,50)]
            if max(values)>=256**width:continue
            for pos in range(len(data)-28*width+1):
                def read(i):
                    a=pos+i*width
                    return int.from_bytes(data[a:a+width],'big')
                if [read(i) for i in (5,14,20)]==values[:3]:
                    matches.append((read(27)==values[3],pos+29*width<=len(data) and [read(i+1) for i in (5,14,20,27)]==values))
    return matches
control=bytearray(29)
for i,v in zip((5,14,20,27),(10,19,30,50)): control[i]=v
assert search(control)==[(True,False)]
records=[]
for hit in re.finditer(b'Brass Chamber',image):
    pos=hit.start()-6
    for ix in range(5):
        size=(int.from_bytes(image[pos+2:pos+4],'big')+1)&~1
        assert int.from_bytes(image[pos:pos+2],'big')&1023==ix+17
        records.append(image[pos:pos+size])
        pos+=size
assert len(records)==10
matches=[m for record in records for m in search(record)]
print('records',len(records),'matches',len(matches),'holdout',sum(m[0] for m in matches),'shifted',sum(m[1] for m in matches))
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
```

Gate documentale 3/3 PASS su d447fb06c454021150efb578a67b5035a71dd3df. Suite completa e Android NOT RUN. Log locale pc1x-checks-czgqks7_.
