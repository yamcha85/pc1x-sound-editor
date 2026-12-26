# PC1X-193 — Decodificatore locale FX OS 1.01

Usare `python -m tools.decode_pc1x_fx_firmware B 18 0 16` dalla radice. L'input è il codice logico del pannello. L'output riporta 2.2 s, nome, limiti, valore iniziale e provenienza statica. Il lettore usa l'immagine locale PC1X-153 verificata tramite hash e rifiuta input fuori dominio. Nessun dato grezzo incluso. La conversione non autorizza modifiche né certifica il contesto di un dump.

Verificati 192 effetti, 823 descrittori e 121715 combinazioni ammesse (111665 FX-A, 10050 FX-B). Respinti 1646 valori immediatamente esterni ai limiti. Sei controlli di intonazione hanno 98 rappresentazioni distinte per 109 codici ciascuno, segnalati come ambigui. I punti storici di tempo, frequenza, scala, densità e Mix Chorus concordano. Gate completo su 1322b11, 12/12, 584 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

## Replica locale

```python
from tools.decode_pc1x_fx_firmware import FxDecoder
from pathlib import Path
import os,hashlib
from collections import Counter
p=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch/PC1X-153/firmware.bin'
d=p.read_bytes()
dec=FxDecoder(d)
count=Counter()
ambiguities=[]
for k,v in dec.parameters.items():
    values=[dec.decode(*k,i) for i in range(v.minimum,v.maximum+1)]
    count[k[0]]+=len(values)
    assert all(not x['editing_authorized'] for x in values)
    labels=set(x['value'] for x in values)
    if len(labels)!=len(values):
        ambiguities.append(k)
        assert v.formatter==43 and len(labels)==98
    for invalid in [v.minimum-1,v.maximum+1]:
        try:dec.decode(*k,invalid)
        except ValueError:pass
        else:raise AssertionError
assert len(ambiguities)==6
assert len(dec.parameters)==823
assert len({k[:2] for k in dec.parameters})==192
for s in range(1,31):
    for i,val in [(5,'1.0'),(14,'1.9'),(16,'2.2'),(20,'3.0'),(27,'5.0'),(44,'Inf')]:
        assert dec.decode('B',s,0,i)['value']==val
    for i,val in ((57,'440'),(69,'880'),(71,'988'),(99,'4978'),(119,'15804')):
        assert dec.decode('B',s,1,i)['value']==val
    for j in (2,3):
        for i,val in ((10,'0.50'),(20,'1.00'),(30,'1.50')):
            assert dec.decode('B',s,j,i)['value']==val
assert all(dec.decode('A',200,0,i)['value']==str(i) for i in (0,50,100))
assert p.read_bytes()==d
print(count,len(ambiguities))
```
