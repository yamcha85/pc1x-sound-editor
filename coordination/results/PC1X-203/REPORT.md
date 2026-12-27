# PC1X-203 — Simulazione della modulazione f2plp

Il lettore OS 1.01 espone i selettori e le profondità. Il comando `python -m tools.decode_pc1x_layer_firmware 81 1 --filter-inputs 0 0 0 16384 16384` restituisce 600 prima dei limiti e coefficienti −4744 e 14498. Gli ingressi sono word interne di tracking, velocità, primo segnale, controllo profondità e secondo segnale. La simulazione è condizionale e non assume la posizione della manopola o una frequenza in Hz.

Verificati 495 casi su 99 layer, 317 esclusioni e parità degli altri valori. Gate completo su e649ee4, 12/12, 598 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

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


assert data[569858:569958]==old[570304:570404]
assert data[570114:570216]==old[570560:570662]
assert data[569858:569958].hex()=="41fa00f024c8101b4880c1fc0064121b4881d04134c0101b4880d04034c043fb01f000025dbc101b488034f102004240101be74834c0101b488034f102004240101be74834c0101b488030310200121b488132311200924034c134c04240101be74834c0"
assert data[570114:570216].hex()=="305b302c00a4c1dbe080d1c0302c00a6c1dbd0804840d0c024c8305bd1eefff04e9024c834db305bd1eefff04e9024c824db305bd1eefff04e9024c845eaffea225a205a3010c1dad0804840d2c0205a3010c1dad0804840d05a205ac1d0d0804840d2c02409"
assert data[89276:89788]==old[89276:89788]
def signed(n):
    return (n+128)%256-128
def depth(n):
    p=89532+2*signed(n)
    return int.from_bytes(data[p:p+2],"big",signed=True)
def compile_filter(b):
    return (100*signed(b[2])+signed(b[3]),2*signed(b[4]),depth(b[5]),8*b[6],
            depth(b[7]),8*b[8],depth(b[10])-depth(b[9]),depth(b[9]),8*b[11])
def word(n):
    return (n+32768)%65536-32768
def modulate(params,key,velocity,signal,control,second):
    base,k,v,_,d,_,diff,first,_=params
    scaled=word(first+word((diff*control)>>15))
    return base+((key*k)>>8)+word((velocity*v)>>15)+word((signal*d)>>15)+word((second*scaled)>>15)
values=[compile_filter(layer[80]) for program in reader.programs for layer in program if layer[80][1]==2]
assert len(values)==99
assert all(modulate(v,0,0,0,0,0)==v[0] for v in values)
assert all(abs(v[6])<=32767 for v in values)
solar=compile_filter(reader.programs[80][0][80])
print(solar)
print([modulate(solar,0,0,0,c,s) for c,s in [(0,0),(0,16384),(16384,16384),(32767,32767)]])
print([modulate(solar,0,0,0,c,0) for c in [0,16384,32767]])
print([modulate(solar,0,0,s,0,0) for s in [0,16384,32767]])
print([len(set(v[i] for v in values)) for i in [3,5,8]])
assert solar==(-1200,0,5000,968,-1700,48,7200,0,1016)
assert [modulate(solar,0,0,0,c,s) for c,s in [(0,0),(0,16384),(16384,16384),(32767,32767)]]==[-1200,-1200,600,5998]
assert all(modulate(solar,0,0,0,c,0)==-1200 for c in [0,16384,32767])
assert modulate(solar,0,0,16384,0,0)==-2050
assert modulate(solar,0,16384,0,0,0)==1300
assert modulate(solar,0,0,0,16384,-16384)==-3000
assert modulate(solar,0,0,0,32767,-32768)==-8399
print([sum(v[i]==0 for v in values) for i in [3,5,8]])
print([sum(v[i]!=0 for v in values) for i in [4,6,7]])
import subprocess,types
prior=types.ModuleType("prior")
exec(subprocess.check_output(["git","show","1fb14e3:tools/decode_pc1x_layer_firmware.py"]),prior.__dict__)
baseline=prior.PrimaryLayerDecoder(data,(root/"PC1X-064/object-provenance-final.json").read_bytes())
counts=Counter()
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        output=reader.decode(p,l)
        params=output["dsp_candidates"].pop("filter_modulation")
        assert output==baseline.decode(p,l)
        assert not output["editing_authorized"]
        if tags[80][1]!=2:
            assert params is None
            try:
                reader.decode(p,l,filter_inputs=[0]*5)
            except ValueError:
                counts["excluded"]+=1
                continue
            raise AssertionError("Wrong filter context")
        ref=compile_filter(tags[80])
        assert (output["dsp_candidates"]["filter_base_word"],*params["tracking_words"],
                params["source1"]["compiled_selector"],params["source1_depth_word"],
                params["depth_source"]["compiled_selector"],params["depth_difference_word"],
                params["depth_words"][0],params["source2"]["compiled_selector"])==ref
        for inputs in ([0]*5,[0,0,0,16384,16384],[-32768]*5,[32767]*5,[17,-4000,8000,16000,-24000]):
            result=reader.decode(p,l,filter_inputs=inputs)["filter_simulation"]
            x=modulate(ref,*inputs)
            assert result["word_before_clamp"]==x
            assert result["coefficients"]==[prior._filter_coefficient(x,t,u) for t,u in zip(reader.filter_tables,[7370,7846])]
        counts["matched"]+=1
assert counts==dict(matched=99,excluded=317)
print(counts)
```
