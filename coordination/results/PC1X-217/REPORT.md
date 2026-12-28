# PC1X-217 — Valori iniziali delle sorgenti Program

Il lettore collega i selettori 10–13 di pitch, amplificatore, filtro, shape, LFO e FUN alle word iniziali del Program già ricavate in C-PC1X-140. Ogni valore aggiunto è condizionato all'assenza di sostituzione esterna e mantiene sconosciuto il valore runtime; non prova l'attivazione del ramo o il suono. La funzione usa i controlli del Program letto, anche per i frame supportati.

Nel corpus factory dei 416 layer sono state collegate 172 posizioni: 58 LFO, 36 ingressi FUN, 39 pitch, 35 amplificatore, 3 shape e 1 filtro. Verificati anche 288 layer dei 72 frame storici classificati, inclusi i controlli Program propri del frame. Rimuovendo solo i dati aggiunti, i risultati coincidono con la versione precedente; i selettori fuori 10–13 restano invariati. Nessuna prova fisica o scrittura. Self-review, non indipendente.

## Replica locale, corpus factory

```python
from pathlib import Path
import os,subprocess,types
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
p = (r/'PC1X-064/object-provenance-final.json').read_bytes()
a = PrimaryLayerDecoder(d,p)
old = types.ModuleType('old')
exec(subprocess.check_output(['git','show','c082193:tools/decode_pc1x_layer_firmware.py']),old.__dict__)
b = old.PrimaryLayerDecoder(d,p)
counts = Counter()
for pi,program in enumerate(a.programs,1):
    for li,_ in enumerate(program,1):
        x,y = a.decode(pi,li),b.decode(pi,li)
        words = x['program_sources']['words_without_external_override']
        sources = []
        for name in ('pitch','amplifier'):
            sources.extend((name,x[name][k]) for k in ('source1','depth_source','source2'))
        for name in ('filter_modulation','shape_modulation'):
            group = x['dsp_candidates'][name]
            if group:
                sources.extend((name,group[k]) for k in ('source1','depth_source','source2'))
        for name in ('lfo1','lfo2'):
            if 'source_detail' in x[name]:
                sources.append(('lfo',x[name]['source_detail']))
        for name in ('fun1','fun2','fun3','fun4'):
            sources.extend(('fun',s) for s in x[name].get('input_details',[]))
        for name,s in sources:
            value = s.pop('program_initial',None)
            code = str(s['code'])
            if code in words:
                assert value == {'word':words[code], 'condition':'without_external_override', 'runtime_value':'unknown'}
                counts[name] += 1
            else:
                assert value is None
        assert x == y
assert dict(counts) == {'lfo':58,'amplifier':35,'pitch':39,'shape_modulation':3,'fun':36,'filter_modulation':1}
print(dict(counts))
```

La verifica dei frame riusa l'inventario locale e la classificazione di C-PC1X-148, includendo i soli frame `program_verified` e tutti e quattro i layer; ogni file è verificato rispetto allo SHA locale prima della lettura. I frame e l'inventario restano locali.

## Replica locale, frame storici

Nella stessa sessione Python della replica precedente:

```python
import hashlib,json
from tools.audit_historical_captures import classify
rows = json.loads((r/'PC1X-151/archive-inventory.json').read_bytes())
folder = Path('../Kurz/research/captures')
count = 0
for row in rows:
    frame = (folder/row['path']).read_bytes()
    assert hashlib.sha256(frame).hexdigest() == row['sha256']
    if classify(frame)[0] != 'program_verified':
        continue
    for layer in range(1,5):
        x,y = a.decode_frame(frame,layer),b.decode_frame(frame,layer)
        words = x['program_sources']['words_without_external_override']
        sources = []
        for name in ('pitch','amplifier'):
            sources.extend(x[name][k] for k in ('source1','depth_source','source2'))
        for name in ('filter_modulation','shape_modulation'):
            group = x['dsp_candidates'][name]
            if group:
                sources.extend(group[k] for k in ('source1','depth_source','source2'))
        for name in ('lfo1','lfo2'):
            if 'source_detail' in x[name]:
                sources.append(x[name]['source_detail'])
        for name in ('fun1','fun2','fun3','fun4'):
            sources.extend(x[name].get('input_details',[]))
        for source in sources:
            value = source.pop('program_initial',None)
            code = str(source['code'])
            assert (value is not None) == (code in words)
            if value is not None:
                assert value == {'word':words[code], 'condition':'without_external_override', 'runtime_value':'unknown'}
        assert x == y
        count += 1
assert count == 288
print(count)
```

Gate completo 12/12 PASS su a439613ee17f0cad831b5974b51242dc1c62aa88: 609 test Python, 2 skip, test JVM e build Android PASS.
