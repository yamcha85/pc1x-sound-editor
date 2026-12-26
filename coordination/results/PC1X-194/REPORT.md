# PC1X-194 — Decodificatore LFO dei Primary

Esempio `python -m tools.decode_pc1x_lfo_firmware 81 1`. Con PC1X-153 e PC1X-064 verificati, restituisce forma, fase, codici di velocità, word della tabella e differenza compilata. LFO2 è condizionale. La sorgente è riportata come codice e la frequenza in Hz resta ignota. Nessuna autorizzazione di modifica.

Verificati 128 Program, 416 layer, 400 tag LFO1 e 133 LFO2. La replica ha corretto il conteggio C-PC1X-121, escludendo 75 tag di Program che precedono il primo layer. Il primo gate ha fallito per un offset mancante nella fixture sintetica. Corretto il test, gate completo 12/12 su 2925a56, 587 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna esecuzione su dispositivo.

## Replica locale

```python
from pathlib import Path
import os
from collections import Counter
from tools.decode_pc1x_lfo_firmware import LfoDecoder
root=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
paths=[root/'PC1X-153/firmware.bin',root/'PC1X-064/object-provenance-final.json']
before=[p.read_bytes() for p in paths]
reader=LfoDecoder(*before)
assert len(reader.programs)==128
counts=Counter()
for number,program in enumerate(reader.programs,1):
    for index in range(1,len(program)+1):
        info=reader.decode(number,index)
        assert not info['editing_authorized']
        for field in ('lfo1','lfo2'):
            item=info[field]
            counts[field,item['status']]+=1
            if item['status']=='absent':continue
            assert item['frequency_hz'] is None
            assert item['phase_word']==item['phase_code']*16384
            a,b=item['rate_words_signed']
            assert item['compiled_difference_word']==(b-a+int(b>a))%65536
            assert item['shape_name']
assert counts=={('lfo1','static'):400,('lfo1','absent'):16,('lfo2','conditional'):133,('lfo2','absent'):283}
for p,l in [(0,1),(129,1),(True,1),(1,0),(1,5)]:
    try:reader.decode(p,l)
    except ValueError:pass
    else:raise AssertionError
assert [p.read_bytes() for p in paths]==before
print(counts)
```
