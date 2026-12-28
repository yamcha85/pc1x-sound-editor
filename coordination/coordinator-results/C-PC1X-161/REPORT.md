# C-PC1X-161 — Origine dei valori di sostituzione Program

Self-review. Un percorso seleziona una struttura dall'array a `a5+0x352`, usando il byte a `a5+0x5ea0` meno uno, attiva il flag `a5+0x2ec` e copia i byte della struttura selezionata a `+0x106` e `+0x107` nelle celle `a5+0x5e9e` e `a5+0x5e9f`. Il gestore del Program usa quei byte al posto dei valori del Program quando il flag è attivo. Un ramo successivo può azzerare il flag. Le routine a 227120 e 227190 aggiornano le due celle della struttura e le quattro word derivate dalla tabella già identificata in C-PC1X-140.

Il controllo negativo conferma che con flag spento il gestore conserva il valore Program; con flag acceso, quando i due byte sono uguali il risultato resta uguale. Per gli ingressi validi 0…127, le coppie diretta e inversa sono `T[valore]` e `T[127-valore]`. Il confronto delle due immagini copre le istruzioni e le 128 word; il controllo tabellare considera 32.768 combinazioni di valore Program, valore sostitutivo e flag per ciascuna coppia simmetrica.

Il percorso è statico: la condizione che lo attiva, il contenuto attuale della struttura e l'origine da un controllo fisico non sono stabiliti. Non è un valore runtime né prova l'attivazione sonora, la modifica del Program o una scrittura. Nessuna prova fisica.

## Replica locale

```python
from pathlib import Path
import hashlib,os
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
for a,b,off in [(401458,401484,406),(401490,401500,406),(401508,401512,406),
                (401520,401526,406),(401622,401626,406),(227120,227150,98),
                (227160,227174,98),(227190,227220,98),(227230,227244,98),
                (227260,227280,98),(179098,179230,0),(182088,182344,0)]:
    assert d[a:b] == o[a+off:b+off]
for f,sites in [(d,[(401502,227260),(401514,227270)]),
                (o,[(401908,227358),(401920,227368)])]:
    for site,target in sites:
        assert f[site:site+2] == b'\x61\xff'
        assert site+2+int.from_bytes(f[site+2:site+6],'big',signed=True) == target
assert d[227260:227280].hex() == '206f0004102801064e75206f0004102801074e75'
T = [int.from_bytes(d[182088+2*i:182090+2*i],'big',signed=True) for i in range(128)]
n = 0
for program in range(128):
    for stored in range(128):
        for flag in (False,True):
            chosen = program
            if flag and stored != program:
                chosen = stored
            expected = stored if flag else program
            assert chosen == expected
            assert (T[127-chosen],T[chosen]) == (T[127-expected],T[expected])
            n += 1
assert n == 32768
print(n)
```

Gate documentale 3/3 PASS su 025394619fc5945990d5ccdf965cbebd1ea18695. Suite completa e Android NOT RUN.
