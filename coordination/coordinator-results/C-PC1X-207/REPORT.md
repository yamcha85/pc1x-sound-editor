# C-PC1X-207 — Aggiornamenti con stato FUN 61, 63 e 69

Self-review, nessuna revisione indipendente. I callback OS 1.01 hanno due continuazioni, indicate qui come stato basso 0 e alto 1. Per tutti e tre i codici, da basso si passa ad alto quando A ≥20480; da alto si passa a basso quando A ≤12288; altrimenti lo stato resta invariato. La copia dell'intera longword della sorgente B dipende dal codice e dallo stato precedente:

- FUN 61 copia B solo sul passaggio da basso ad alto; negli altri casi conserva l'uscita precedente.
- FUN 63 copia B se lo stato precedente è alto oppure se avviene il passaggio da basso ad alto; altrimenti conserva l'uscita.
- FUN 69 copia B se lo stato precedente è basso oppure se avviene il passaggio da alto a basso; altrimenti conserva l'uscita.

Otto casi sintetici per funzione coprono entrambi gli stati, i due valori di soglia, i vicini e gli estremi. I writer scratch di A, B, del puntatore di continuazione e dell'uscita sono verificati nei rami che li usano. Le istruzioni confrontate coincidono nell'immagine OS 2.02 ma il replay è eseguito solo per OS 1.01. Stati, input e layout dei puntatori sono ipotesi esplicite; l'attivazione, il comportamento complessivo, le unità fisiche e lo stato della tastiera restano ignoti. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire i callback isolati di OS 1.01; firmware e dump restano locali.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
family={z.ident:z for z in records if z.family==115};assert len(family)==52
entries={61:(533084,533102),63:(533426,533444),69:(533600,533618)}
cases=((0,20479,0x12345678,0x87654321,0),(0,20480,0x87654321,0x12345678,1),(0,-32768,0x80000001,0x7fff1234,0),(0,32767,0x7fff5678,0x8000abcd,1),(1,12288,0xffff1234,0x0000abcd,0),(1,12289,0x11112222,0x33334444,1),(1,-32768,0xaaaa5555,0x5555aaaa,0),(1,32767,0xdeadbeef,0x12345678,1))
for code in (61,63,69):
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);low,high=entries[code];assert callback==65536+low and image.decode(65536+high) is not None
 for mode,a,b,held,newmode in cases:
  old_callback=65536+(low if mode==0 else high);new_callback=65536+(low if newmode==0 else high)
  state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM+4})
  pointer=state.store(n.STREAM,4,old_callback);wa=state.store(n.PROGRAM+0x200,2,a & 0xffff);wb=state.store(n.PROGRAM+0x204,4,b)
  state.store(n.STREAM+4,4,n.PROGRAM+0x200);state.store(n.STREAM+8,4,n.PROGRAM+0x204);previous=state.store(n.STREAM+12,4,held);state.store(n.STREAM+16,4,n.RETURN);state.accesses.clear()
  assert state.run(old_callback,lambda run,site:site==n.RETURN,limit=30)==n.RETURN
  ar=[x for x in state.accesses if x.kind=='read' and x.address==n.PROGRAM+0x200];assert len(ar)==1 and all(w is wa for w in ar[0].last_writers)
  assert state.load(n.STREAM,4)==new_callback
  pointer_writes=[x for x in state.accesses if x.kind=='write' and x.address==n.STREAM]
  if newmode!=mode:assert len(pointer_writes)==1 and all(state.last_writer[n.STREAM+i] is pointer_writes[0] for i in range(4))
  else:assert not pointer_writes and all(state.last_writer[n.STREAM+i] is pointer for i in range(4))
  copied=(mode==0 and a>=20480) if code==61 else ((mode==1) or (a>=20480)) if code==63 else ((mode==0) or (a<=12288))
  br=[x for x in state.accesses if x.kind=='read' and x.address==n.PROGRAM+0x204];out=[x for x in state.accesses if x.kind=='write' and x.address==n.STREAM+12]
  if copied:
   assert len(br)==1 and br[0].width==4 and all(w is wb for w in br[0].last_writers)
   assert len(out)==1 and out[0].value==b and all(state.last_writer[n.STREAM+12+i] is out[0] for i in range(4))
  else:assert not br and not out and all(state.last_writer[n.STREAM+12+i] is previous for i in range(4))
  assert state.load(n.STREAM+12,4)==(b if copied else held)
  print('function',code,'mode',mode,'A',a,'newmode',newmode,'copied',copied,flush=True)
 print('os202_same',code,d[low:high+30]==o[low+446:high+30+446],flush=True)
print('PASS cases',len(entries)*len(cases))

```

## Verifica

Gate metadata-only PASS 3/3 su `78537496e79542dcca90324c71418cc8892ae201`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-eiqk36oe`. Ventiquattro casi sintetici PASS; dispositivo non provato.
