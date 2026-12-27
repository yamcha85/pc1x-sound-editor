# C-PC1X-142 — Percorsi condizionali del controller 6

Self-review. Il ramo 3 chiama 211492. In base al selettore a +0x32/+0x33 scrive a +0xea, +0xec o +0xee, oppure esce. Il ramo 12 chiama 211426 e può scrivere a +0xe8. Entrambi leggono il valore del controller e usano due gruppi di sette bit. Nessuno dei due scrive alla cella +0x6e. Il terzo ramo azzera la voce temporanea. Il messaggio 38 può invece combinare la parte alta di +0x6e con la parte bassa ricevuta, quando il modo è diverso da 3 e 12.

Cinque chiamate dirette al dispatcher nelle due immagini. Due usano selettori speciali −2 e −1. Le altre passano un selettore variabile. Il controllo a 565684 legge +0x6e per un confronto e scrive tramite un puntatore. Il destinatario del puntatore richiede una prova separata. Il manuale documenta l’uso della manopola C, mentre l’origine del valore letto dal filtro resta da legare al percorso locale. Nessuna prova fisica.

## Replica locale

```python
from pathlib import Path
import os,hashlib
root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
data=(root/"PC1X-153/firmware.bin").read_bytes()
old=(root/"PC1X-063/firmware.bin").read_bytes()
assert hashlib.sha256(data).hexdigest()=="be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
assert hashlib.sha256(old).hexdigest()=="36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
import json
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
from collections import Counter
blocks=[tags[82] for pr in reader.programs for tags in pr]


for f,p,calls in [(data,211792,[214852,214900,214946,342292,402204]),
                  (old,211890,[214950,214998,215044,342506,402610])]:
    assert [i for i in range(0,510000,2) if f[i:i+2]==b"aÿ" and
            i+2+int.from_bytes(f[i+2:i+6],"big",signed=True)==p]==calls
    assert f[calls[1]-6:calls[1]]==bytes.fromhex("3f3cfffe3f07")
    assert f[calls[2]-6:calls[2]]==bytes.fromhex("3f3cffff3f07")
    assert f[calls[0]-8:calls[0]]==bytes.fromhex("204f3f2800183f07")
    assert f[p-366:p-180]==data[211426:211612]
assert data[211426:211612].hex()=="48e70300226f000c7c7f302f0010e040cc407e7f302f0010e240ce40102900324880e14812290033488180414a406702600a7064c0c6d047334000e84cdf00c04e7548e70300226f000c7c7f302f0010e040cc407e7f302f0010e240ce40102900324880e14812290033488180410c40010167140c40010267240c40010367140c4001046724602c7064c0c6d047334000ea60207064c0c6d047334000ea7064c0c6d047334000ec600a7064c0c6d047334000ee4cdf00c04e75"
assert data[212584:212588].hex()=="6100fbba"
assert data[212612:212616].hex()=="6100fb5c"
assert 212586-0x446==211492 and 212614-0x4a4==211426
assert data[212482:212540].hex()=="102c00300c00000367080c00000c67026018303cff0041ed07f6c07052003207ee418041318052006010303cff00c06c006e3207ee4180413e00"
assert data[212540:212670]==old[212638:212768]
assert data[212640:212644].hex()=="3947006e"
assert data[212482:212540]==old[212580:212638]
assert data[565680:565694]==old[566126:566140]==bytes.fromhex("225b2059302c006eb05167023091")
assert [layer[80][8] for layer in reader.programs[80]]==[6,6,100,100]
print("OK")
```

Gate documentale 3/3 PASS su 646dbfeee0d84906a9adbb1aeae3e8b85fc87587. Suite completa e Android NOT RUN.
