# C-PC1X-141 — Manopola C e selettore 6 del filtro

> **Rettifica:** il ramo controller 6 raggiunge la scrittura diretta quando il byte a4+0x30 è diverso da 3 e 12. Il paragrafo storico seguente è superato su questo punto. La prova corretta e i suoi limiti sono in [C-PC1X-159](../C-PC1X-159/REPORT.md).

Self-review. Il manuale PC1X associa al Program 080 Solar Lead la manopola C, assegnata di default a MIDI 6, per la frequenza di taglio del filtro passa-basso. Nel lettore Primary il Program è numerato 81. [Manuale PC1X, capitolo 5](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf#page=50)

Nel blocco 0x50 +8 i quattro layer riportano 6, 6, 100, 100. Il compilatore f2plp moltiplica il selettore per otto. Il callback usa il segnale così selezionato per modulare la profondità. La sorgente 6 punta alla cella +0x6e. Nel dispatcher a 211822 il controller 6 raggiunge 212540, salva il valore in una tabella per canale e distingue gli stati 3, 12 e gli altri. I primi due chiamano routine separate. Il terzo esce dopo aver azzerato la voce di tabella. Tutti e tre saltano la scrittura diretta a 212640 nella cella +0x6e. Il controller 38 raggiunge invece un ramo che può leggere e aggiornare quella cella. I controlli 1 e 7 scrivono direttamente a +0x64 e +0x70. Le due immagini concordano.

La corrispondenza fra MIDI 6 e sorgente 6 resta aperta. Serve seguire il percorso della manopola locale e le due routine condizionali. Nessuna prova hardware o trasmissione MIDI.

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

assert data[211796:212032]==old[211894:212130]
assert data[212540:212670]==old[212638:212768]
assert data[211796:211866].hex()=="558f3a2f001a3e2f001e3c2f002041ed03522870540047ed02d0302f001c54400c4000816200011c207c0000008372375288b03b88fe53c9fff866000106323b1a064efb1002"
thresholds=data[211978:212034]
assert len(thresholds)==56 and list(thresholds)==sorted(thresholds)
def branch(code):
    value=code+2
    for i,threshold in enumerate(thresholds):
        if value<=threshold:
            if value!=threshold:
                return 212118
            p=211866+2*(55-i)
            return 211866+int.from_bytes(data[p:p+2],"big",signed=True)
    return 212118
assert [branch(i) for i in [1,5,6,7,38]]==[212326,212438,212540,212692,212482]
assert data[212540:212640].hex()=="0c6f0006001c660841ed07f631875200102c00300c00000367080c00000c671e604241ed07f63f3052002f0c6100fbba5c8f0c6f0006001c670004b6601a41ed07f63f3052002f0c6100fb5c5c8f0c6f0006001c6700049a41ed07f6427052006000048e"
assert data[212640:212644].hex()=="3947006e"
assert data[173302:173310].hex()=="204c41e8006e4e75"
assert data[175350:175358].hex()=="206e00084efaf7fc"
assert data[173302:173310]==old[173302:173310]
assert data[175350:175358]==old[175350:175358]
assert data[569920:569928].hex()=="4240101be74834c0"
assert data[569920:569928]==old[570366:570374]
assert [layer[80][8] for layer in reader.programs[80]]==[6,6,100,100]
assert all(layer[80][1]==2 for layer in reader.programs[80])
assert data[570192:570214].hex()=="205a3010c1dad0804840d05a205ac1d0d0804840d2c0"
print([branch(i) for i in [1,5,6,7,38]])
assert data[212482:212540].hex()=="102c00300c00000367080c00000c67026018303cff0041ed07f6c07052003207ee418041318052006010303cff00c06c006e3207ee4180413e00"
assert data[212482:212540]==old[212580:212638]
assert data[212326:212330].hex()=="39470064"
assert data[212704:212708].hex()=="39470070"
assert data[212636:212640].hex()=="6000048e"
assert 212638+0x48e==213804
assert data[212596:212600].hex()=="670004b6"
assert data[212624:212628].hex()=="6700049a"
```

Gate documentale 3/3 PASS su 50cd0c2fc06f659b53a005d7ef54c963b650294a. Suite completa e Android NOT RUN.
