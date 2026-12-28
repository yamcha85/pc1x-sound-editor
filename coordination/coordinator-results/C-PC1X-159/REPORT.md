# C-PC1X-159 — Scrittura condizionale della sorgente 6

Self-review. **Correzione di C-PC1X-141:** il riepilogo precedente dice che tutti e tre i casi saltano la scrittura diretta; il salto a 212572 porta invece a 212640. Per i rami controller 6 e 38, se il byte di stato `a4+0x30` è diverso da 3 e 12, il dispatcher raggiunge `move.w d7,$6e(a4)`. La sorgente 6 usa la cella `+0x6e` nella tabella di aggiornamento; l'altra tabella usa il relativo percorso Note On già verificato. Con stato 3 o 12 i due rami chiamano altre routine ed escono dal tratto senza passare dalla scrittura diretta a 212640. Questa conclusione non esclude altre scritture all'interno delle routine chiamate.

Il controller 38, nel ramo diretto, combina una parte della word precedente della cella con il valore in ingresso prima della scrittura. Il controller 6 passa anche per una tabella per canale. La semplice coincidenza non dimostra l'origine da una manopola, il valore effettivo, l'attivazione sonora, il dominio MIDI completo o la scrivibilità di un Program. I byte dei rami e i salti confrontati coincidono nelle due immagini.

Nei 416 layer il selettore 6 compare in 145 posizioni dei gruppi effettivamente decodificati: 5 pitch, 70 amplificatore, 40 filtro, 1 LFO e 29 ingressi FUN. Sono posizioni, non prove indipendenti né valori misurati sul dispositivo. Nessuna prova fisica o scrittura.

## Replica locale

```python
from pathlib import Path
import hashlib,os
from collections import Counter
from tools.pc1x_discovery.cpu32_trace import Image
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert d[212482:212652] == o[212580:212750]
assert d[173302:173310].hex() == '204c41e8006e4e75'
assert d[175350:175358].hex() == '206e00084efaf7fc'
assert d[173302:173310] == o[173302:173310]
assert d[175350:175358] == o[175350:175358]
thresholds = d[211978:212034]
def branch(code):
    for i,threshold in enumerate(thresholds):
        if code+2 <= threshold:
            if code+2 != threshold:
                return 212118
            pos = 211866 + 2*(55-i)
            return 211866 + int.from_bytes(d[pos:pos+2],'big',signed=True)
    return 212118
assert branch(6) == 212540 and branch(38) == 212482
assert d[211822:212034] == o[211920:212132]
im = Image(d,65536)
expect = {212490:212500,212496:212500,212498:212524,212546:212556,
          212564:212574,212570:212602,212572:212640,212596:213804,
          212624:213804,212636:213804}
for pos,target in expect.items():
    ins = im.decode(65536+pos)
    assert int(ins.op_str[1:],16)-65536 == target
assert im.decode(65536+212640).op_str == 'd7, $6e(a4)'
p = (r/'PC1X-064/object-provenance-final.json').read_bytes()
reader = PrimaryLayerDecoder(d,p)
c = Counter()
for program,rows in enumerate(reader.programs,1):
    for layer,_ in enumerate(rows,1):
        x = reader.decode(program,layer)
        for name,obj in [('pitch',x['pitch']),('amplifier',x['amplifier']),
                         ('filter',x['dsp_candidates']['filter_modulation']),
                         ('shape',x['dsp_candidates']['shape_modulation'])]:
            if obj:
                c[name] += sum(obj[k]['code'] == 6 for k in ('source1','depth_source','source2'))
        for name in ('lfo1','lfo2'):
            c['lfo'] += x[name].get('source_code') == 6
        for name in ('fun1','fun2','fun3','fun4'):
            c['fun'] += sum(v == 6 for v in x[name].get('input_codes',[]))
assert dict(c) == {'pitch':5,'amplifier':70,'fun':29,'filter':40,'shape':0,'lfo':1}
print(dict(c))
```

Gate documentale 3/3 PASS su 38fb98b6b5908360a758d3e6040671fff0c4bb25. Suite completa e Android NOT RUN.
