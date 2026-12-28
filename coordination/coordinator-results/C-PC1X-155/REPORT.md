# C-PC1X-155 — Evento nota e dinamica

Self-review. Il consumer a 214194 divide il byte di stato in nibble e usa una tabella di sette destinazioni per gli stati 0x80…0xE0. Il ramo 0x90 porta a 214458, il ramo 0x80 a 214710. Nel formato del messaggio trattato, il terzo byte porta la nota e il quarto il valore usato come indice nella tabella della dinamica a `a5+0x838`. Questo collega la simulazione di PC1X-214 al byte dati della dinamica di un evento Note On nel consumer MIDI. Non dimostra che l'evento sia arrivato invariato da una porta fisica: prima del consumer può avere un'altra origine o essere stato trasformato.

Il risultato della tabella, se diverso da zero, passa alla conversione in word e alla routine Note On 210432. Se zero, il ramo chiama invece la routine Note Off 210920 con valore interno derivato da 64. Il ramo 0x80 chiama la stessa routine Note Off usando il proprio byte dinamico. La verifica riguarda il flusso di controllo, non l'udibilità né la curva effettivamente selezionata. Le due immagini coincidono sui tratti confrontati. La condizione di rilascio risulta coerente per i valori di ingresso 0…127 delle dieci curve factory, dove il replay C-PC1X-154 produce zero solo per ingresso zero.

## Replica locale

```python
from pathlib import Path
import hashlib,os
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
for a,b in [(214194,214240),(214254,214322),(214458,214532),
            (214666,214750),(223930,223944)]:
    assert d[a:b] == o[a+98:b+98]
assert d[214286:214308].hex() == '3006e85851400c400006620002a4303b02064efb0002'
targets = [214308+int.from_bytes(d[214308+2*i:214310+2*i], 'big', signed=True) for i in range(7)]
assert targets == [214710,214458,214974,214764,214322,214864,214916]
for site,target in [(214504,215624),(214524,210432),(214670,215624),
                    (214690,210920),(214724,215624),(214744,210920),
                    (223956,214194)]:
    assert d[site:site+2] == b'\x61\xff'
    assert site+2+int.from_bytes(d[site+2:site+6],'big',signed=True) == target
print('seven event branches and seven calls verified')
```

Gate documentale 3/3 PASS su c9cdc98dc2f011405514e45b09aad04211d1af83. Suite completa e Android NOT RUN.
