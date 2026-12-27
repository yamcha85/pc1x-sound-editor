# PC1X-196 — Lettura di un layer Primary

`python -m tools.decode_pc1x_layer_firmware 81 1` restituisce in JSON il primo layer del Program 81. Il risultato include note 12…108, classi dinamiche interne 0…7, keymap 174, algoritmo 1, LFO1 Triangle e FUN1 a+b. Il candidato Filter Coarse conserva il codice 244 con unità ignota. Il lettore espone i selettori e le word pitch del compilatore. L’attivazione stereo, le sorgenti diverse da zero e le unità fisiche restano da verificare.

Su 128 Program e 416 layer sono risolti 416 riferimenti principali e 236 secondari della famiglia 133. Altri 159 secondari valgono zero e 21 conservano un ID senza nome in questa famiglia. Gli algoritmi osservati sono 1, 2 e 4. Le soglie sono ordinate in tutti i layer, con 12 intervalli dinamici distinti. Tutti gli output precedenti LFO e FUN coincidono. Gate completo su 03cfd45, 12/12, 591 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.

## Replica locale

```python
from pathlib import Path
import os, subprocess
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder

root=Path(os.environ["LOCALAPPDATA"])/"Pc1xResearch"
paths=[root/"PC1X-153/firmware.bin",root/"PC1X-064/object-provenance-final.json"]
data=[p.read_bytes() for p in paths]
reader=PrimaryLayerDecoder(*data)
old={}
exec(subprocess.check_output(["git","show","63e2f42:tools/decode_pc1x_lfo_firmware.py"]),old)
baseline=old["LfoDecoder"](*data)
counts=Counter()
algorithms=set()
classes=Counter()
for p,program in enumerate(reader.programs,1):
    for l,tags in enumerate(program,1):
        result=reader.decode(p,l)
        prior=baseline.decode(p,l,include_fun=True)
        assert all(result[k]==v for k,v in prior.items())
        counts["layers"]+=1
        block=tags[64]
        assert result["algorithm_id"]==block[30]
        algorithms.add(block[30])
        for role,pos in (("primary",12),("secondary",8)):
            key=result["keymaps"][role]
            assert key["id"]==256*block[pos]+block[pos+1]
            if key["id"] and not key["resource_name"]:
                counts[(role,key["id"])]+=1
            counts[role]+=bool(key["resource_name"])
        assert result["limits"]["note"]==list(tags[9][4:6])
        packed=tags[9][6]
        limits=tuple(result["limits"]["velocity_class"])
        assert limits==((packed//8)%8,7-packed%8)
        classes[limits]+=1
        pitch=result["pitch"]
        signed=lambda x: (x+128)%256-128
        assert pitch["base_word"]==100*signed(block[18])+signed(block[19])
        for i,k in ((22,"source1"),(24,"depth_source"),(27,"source2")):
            assert pitch[k]["compiled_selector"]==block[i]<<3
        words=[]
        for i in [23,25,26]:
            offset=0x269bc-65536+signed(block[i])*2
            words.append(int.from_bytes(data[0][offset:offset+2],"big",signed=True))
        assert [pitch["source1_depth_word"],*pitch["depth_words"]]==words
        assert pitch["depth_difference_word"]==words[2]-words[1]
        assert result["dsp_candidates"]["filter_coarse_raw"]==tags[80][2]
        assert result["dsp_candidates"]["filter_coarse_unit"] is None
        assert not result["editing_authorized"]
assert counts==dict(layers=416,primary=416,secondary=236) | {("secondary",399):19,("secondary",583):2}
assert algorithms=={1,2,4} and classes[0,7]==400 and len(classes)==12
assert [p.read_bytes() for p in paths]==data
print(counts,algorithms,classes)
```
