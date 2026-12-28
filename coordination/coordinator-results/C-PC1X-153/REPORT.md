# C-PC1X-153 — Dinamica e classi del layer

Self-review. Nel percorso esaminato il byte della dinamica viene prima usato come indice nella tabella modificabile a `a5+0x838`. Un risultato zero segue un altro ramo; per i risultati 1…127, la funzione 215624 legge una word dalla tabella a 215648. Il valore è passato come argomento a 210432 e quindi a 178290, che ne estrae i bit 12…14 per confrontarli con i limiti del layer già verificati in C-PC1X-132.

La verifica esaustiva delle 128 word mostra che la classe è `valore_trasformato >> 4`: classi 0…7 corrispondono rispettivamente agli intervalli 0…15, 16…31, …, 112…127 **dopo** la trasformazione. Nel percorso esaminato il valore trasformato zero non arriva a questo confronto, quindi la classe 0 vi riceve 1…15. L'indice della word usa scala 2, codificata nell'estensione CPU32 `0x020e`; la rappresentazione testuale del disassemblatore omette la scala.

Le due immagini locali coincidono sui tratti rilevanti e sulle 128 word. La tabella a `a5+0x838` può essere popolata anche in 221954 e 222112: il suo contenuto effettivo e la provenienza dell'evento non sono stabiliti qui. Non è quindi dimostrata un'equivalenza diretta tra velocity MIDI e classe, né l'udibilità di un layer. Nessuna prova fisica o scrittura.

## Replica locale

```python
from pathlib import Path
import os, hashlib
r = Path(os.environ['LOCALAPPDATA']) / 'Pc1xResearch'
d = (r / 'PC1X-153/firmware.bin').read_bytes()
o = (r / 'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
for a,b,off in [(178290,178386,0),(210432,210444,98),
                (214458,214532,98),(215624,215904,98),
                (221950,221966,98),(222104,222120,98)]:
    assert d[a:b] == o[a+off:b+off]
assert d[210648:210660].hex() == '3f043f3c00003f033f072f0c'
assert d[215624:215648].hex() == '102f000548806d06303b020e4e754640303b020644404e75'
values = [int.from_bytes(d[215648+2*i:215650+2*i], 'big') for i in range(128)]
assert all((v >> 12) == (i >> 4) for i,v in enumerate(values))
for j in range(8):
    inputs = [i for i,v in enumerate(values) if v >> 12 == j]
    print(j, min(inputs), max(inputs), len(inputs))
```

Gate documentale 3/3 PASS su 21372b65e22bd0858d15aa7dc66483edfca83fd1. Suite completa e Android NOT RUN.
