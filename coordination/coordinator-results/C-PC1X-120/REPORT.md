# C-PC1X-120 — Tabella di velocità

Self-review. La voce 18 della sequenza di puntatori contiene l’inizio della tabella LFO1 e il limite superiore escluso, a distanza di 374 byte. La lunghezza effettiva è quindi 187 word per entrambi i firmware. Questo risolve il limite della tabella in C-PC1X-119. Le word ripetute oltre quell’intervallo non vanno contate come codici di velocità validi. Il limite di pannello resta da provare.

La base della sequenza ha due riferimenti assoluti per versione, traslati di 98 byte. Il primo moltiplica un indice per otto e memorizza inizio e lunghezza in byte. Il secondo sottrae due indirizzi e usa scale di indicizzazione differenti per le due letture. I controlli +1 e PC-relative non danno corrispondenze. Nessun collegamento dimostrato a una conversione in Hz. Nessuna esecuzione o nuova prova hardware.

## Replica locale

```python
import os,hashlib,re
from pathlib import Path
src=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch/PC1X-153/firmware.bin'
d=src.read_bytes()
pin='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(d).hexdigest()==pin
def n(i,w=4):return int.from_bytes(d[i:i+w],'big')
def refs(x):return [m.start() for m in re.finditer(re.escape(x.to_bytes(4,'big')),d) if m.start()%2==0]
families={}
for hit in re.finditer(b'Brass Chamber',d):
 p=hit.start()-6
 f=96+(n(p,2)>>10)
 a=[]
 for i in range(17,22):
  assert n(p,2)==(f-96)*1024+i
  a.append(p)
  p+=(n(p+2,2)+1)&~1
 families[f]=a
def size(i):return (n(i+2,2)+1)&~1
def chunks():
 for i in range(0,len(d)-10,2):
  if d[i]!=255 or d[i+4]<96:continue
  end=i+n(i,4)*-1+2**32
  if not i+10<=end<=len(d):continue
  p=i+4
  a=[]
  while p+6<=end and d[p]>=96 and size(p)>=6:
   a.append(p)
   p+=size(p)
  if p==end and len(a)>=5:yield i,a
import capstone as cs
base=65536
md=cs.Cs(cs.CS_ARCH_M68K,cs.CS_MODE_BIG_ENDIAN|cs.CS_MODE_M68K_020)
def dis(p,k=32):
 for i in md.disasm(d[p:p+256],p+base,k):
  print(i.address-base,i.mnemonic,i.op_str)
  if i.mnemonic=='rts':break
def relative(buf):
 for i in range(0,len(buf)-8,2):
  if buf[i+1]&63 not in (58,59):continue
  ext=i+2
  if buf[i+1]&63==58:
   target=ext+int.from_bytes(buf[ext:ext+2],'big',signed=True)
  elif buf[ext]&1==0:
   target=ext+int.from_bytes(buf[ext+1:ext+2],'big',signed=True)
  else:
   mode=buf[ext+1]
   if mode&128 or mode&48 not in (32,48):continue
   w=2 if mode&48==32 else 4
   target=ext+int.from_bytes(buf[ext+2:ext+2+w],'big',signed=True)
  yield i,target
from collections import Counter
rr=Counter(t for _,t in relative(d))
old=(src.parent.parent/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(old).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
for d in (src.read_bytes(),old):
 shift=98 if d is old else 0
 p=188496
 assert n(p+18*8)==base+97468
 assert n(p+18*8+4)-n(p+18*8)==374
 assert n(p+17*8)!=n(p+18*8)!=n(p+19*8)
 assert all(base<=n(p+8*i)<n(p+8*i+4)<base+len(d) for i in range(1,41))
 assert n(p)==n(p+4)==0 and n(p+8*41)>len(d)+base
 assert refs(p+base)==[262592+shift,264326+shift] and not refs(p+base+1)
 assert not any(t in (p,p+1) for i,t in relative(d))
 assert n(262586+shift,2)==0xe788
 assert n(262596+shift,2)==0x2973 and n(262602+shift,2)==0x2033 and n(262606+shift,2)==0x90b3
 assert n(264332+shift,2)==0x7604 and n(264336+shift,2)==0x7600
 print(len(refs(p+base)),(n(p+18*8+4)-n(p+18*8))//2)
assert hashlib.sha256(src.read_bytes()).hexdigest()==pin
assert hashlib.sha256((src.parent.parent/'PC1X-063/firmware.bin').read_bytes()).hexdigest()==hashlib.sha256(old).hexdigest()
```

Gate documentale 3/3 PASS su b6d94c0b1bb5673487666a634346bb336fcc9aed. Suite completa e Android NOT RUN. Log locale pc1x-checks-u7j_ykk4.
