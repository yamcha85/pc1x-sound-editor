# PC1X-241 — Simulazione FUN con stato e soglie

Il comando `--fun-gate-step FUN MODE A B BLOW HELD` simula un aggiornamento delle FUN 61, 63 e 69 con stato precedente, ingressi e word bassa di B esplicitamente ipotetici. Restituisce la transizione, l'eventuale copia dell'intera longword B e il risultato, secondo C-PC1X-207. Le opzioni precedenti restano disponibili. La simulazione non prova attivazione, comportamento successivo, frequenza, suono o modificabilità. Self-review, non indipendente. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

Il confronto su 416 layer factory comprende **tutti i 1.029 blocchi FUN censiti per un singolo aggiornamento ipotetico**: 389 sono codice 70 denominato NONE, 640 sono altri codici supportati. Di questi, 89 blocchi FUN 61/63/69 richiedono il comando con stato e word bassa B espliciti; gli altri usano `--fun-update`. Il conteggio non rappresenta parametri modificabili o la percentuale del macro-task. Test mirati 46 PASS, tre casi CLI e due rifiuti PASS, confronto con il firmware 24 casi PASS.

Esempio: `python -m tools.decode_pc1x_layer_firmware 1 1 --fun-gate-step 2 0 20480 1 2 305419896` simula il passaggio allo stato alto e copia il valore ipotetico 65538. Ingressi, puntatori e stato reali rimangono sconosciuti.

## Replica

Con gli input locali PC1X-153 e PC1X-064, eseguire dalla radice. Le immagini restano locali. Il primo script confronta 24 casi con il firmware; il secondo controlla il corpus factory.

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=object.__new__(PrimaryLayerDecoder)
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
  b_high=b>>16;b_high=b_high-65536 if b_high>=32768 else b_high
  sim=reader.simulate_fun_gate_step({'fun1':{'function_code':code}},1,mode,a,b_high,b & 0xffff,held)
  assert (sim['new_state'],sim['copied_second_input'],sim['result_accumulator'])==(newmode,copied,b if copied else held)
  print('function',code,'mode',mode,'A',a,'newmode',newmode,'copied',copied,flush=True)
 print('os202_same',code,d[low:high+30]==o[low+446:high+30+446],flush=True)
print('PASS cases',len(entries)*len(cases))

```

```python
import os
from pathlib import Path
from collections import Counter
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
from tools.pc1x_discovery.pc1x_fun_update_simulator import SUPPORTED
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';a=PrimaryLayerDecoder((r/'PC1X-153/firmware.bin').read_bytes(),(r/'PC1X-064/object-provenance-final.json').read_bytes());c=Counter();n=0
for program,parts in enumerate(a.programs,1):
 for layer,_ in enumerate(parts,1):
  x=a.decode(program,layer);n+=1
  for number in range(1,5):
   code=x[f'fun{number}'].get('function_code')
   if code is None:continue
   if code in (61,63,69):
    y=a.simulate_fun_gate_step(x,number,0,20480,1,2,0x12345678)
    assert (y['new_state'],y['copied_second_input'],y['result_accumulator'])==(1,True,0x10002)
   else:
    assert code in SUPPORTED or code in (20,22),code
    y=a.simulate_fun_update(x,number,-1,1,0x12345678)
   assert y['function_code']==code and y['input_origin']=='hypothetical' and y['runtime_value']=='unknown'
   c[code]+=1
assert n==416 and sum(c.values())==1029 and c[70]==389 and sum(c[k] for k in (61,63,69))==89
print('layers',n,'combined_update_blocks',sum(c.values()),'including_none',c[70],'stateful_gate_blocks',sum(c[k] for k in (61,63,69)))
print('distribution',dict(sorted(c.items())))

```

## Verifica

Gate completo PASS 12/12 sul commit `02ec8139ade0560ce06cf20e6065b2e447ebd792`: 632 test Python, 2 saltati, Android PASS. Log locali: `C:\Users\Giuseppe\AppData\Local\Temp\pc1x-checks-lhdcce8e`. Nessuna prova fisica.
