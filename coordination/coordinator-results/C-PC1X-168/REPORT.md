# C-PC1X-168 — Continuazioni della funzione 61

Self-review. La risorsa FUN 61 contiene due continuazioni. La prima, qui detta **bassa**, confronta signed la word del primo puntatore con 20480: se è almeno 20480 seleziona la seconda continuazione e copia una long dal secondo puntatore. Altrimenti conserva la continuazione e non esegue quella copia. La seconda, detta **alta**, torna alla prima quando la word del primo puntatore è al massimo 12288; altrimenti resta attiva. In entrambi i casi della seconda continuazione non viene eseguita la copia suddetta. I limiti sono inclusivi: 20480 attiva il passaggio basso→alto, 12288 quello alto→basso.

Il ramo iniziale di C-PC1X-167 sceglie la continuazione alta a partire da 16384, altrimenti la bassa. Le due soglie successive sono distinte: il modello statico conserva lo stato tra esse. La copia è una long, ma la semantica della metà bassa, la provenienza e la vita dei puntatori, la chiamata effettiva di una determinata istanza e la risposta sonora restano da verificare. In particolare non si assume che la costante della diversa tabella di aggiornamento coincida con il valore del puntatore mantenuto da questa continuazione. Nessuna prova fisica o scrittura.

La risorsa completa coincide nelle due immagini. Sono verificati i bersagli di salto e i confronti signed per tutte le 65.536 word a entrambe le soglie. Il controllo con gli ingressi scambiati distingue la condizione dal valore copiato.

## Replica locale

```python
from pathlib import Path
import hashlib,os
from tools.pc1x_discovery.cpu32_trace import Image
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert d[532964:533132] == o[533410:533578]
assert d[533084:533132].hex() == '205b0c5050006d1a41fa00082748fff86016205b0c5030006e0841faffe42748fff8508b205b4ed0205b26d0205b4ed0'
im = Image(d,65536)
for site,target in [(533090,533118),(533100,533124),(533108,533118)]:
    ins = im.decode(65536+site)
    assert int(ins.op_str[1:],16)-65536 == target
for site,target in [(532994,533084),(533034,533102),(533092,533102),(533110,533084)]:
    ins = im.decode(65536+site)
    assert ins.mnemonic == 'lea.l'
    assert int(ins.op_str.split('(')[0].strip()[1:],16)-65536 == target
assert im.decode(65536+533086).op_str == '#$5000, (a0)'
assert im.decode(65536+533104).op_str == '#$3000, (a0)'
assert im.decode(65536+533126).op_str == '(a0), (a3)+'
for value in range(65536):
    signed = value if value < 32768 else value-65536
    for threshold in (0x3000,0x5000):
        result = (value-threshold)&65535
        n = bool(result&32768)
        v = bool((value^threshold)&(value^result)&32768)
        z = result == 0
        assert (n != v) == (signed < threshold)
        assert (not z and n == v) == (signed > threshold)
def step(state,a,b):
    if state == 'low' and a >= 20480:
        return 'high',b
    if state == 'high' and a <= 12288:
        return 'low',None
    return state,None
assert step('low',20479,20480) == ('low',None)
assert step('low',20480,20479) == ('high',20479)
assert step('high',12288,1) == ('low',None)
assert step('high',12289,1) == ('high',None)
print('signed inputs',65536,'thresholds',2)
```

Gate documentale 3/3 PASS su 0061e9bccc37c320b73859cd0a596f38200af562. Suite completa e Android NOT RUN.
