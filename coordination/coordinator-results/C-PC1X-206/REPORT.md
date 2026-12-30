# C-PC1X-206 — Aggiornamenti FUN 31, 32 e 55

Self-review, nessuna revisione indipendente. I callback di aggiornamento OS 1.01 per FUN 31 e 32 sono stati confrontati con le regole iniziali C-PC1X-199 su otto coppie sintetiche ciascuno; i risultati a 32 bit coincidono e le letture degli ingressi sono ancorate ai writer scratch nei casi provati.

Il callback FUN 55 usa ingressi signed 16-bit A e B e la word alta signed H dello stato precedente S. Calcola `P = (2×A×H) mod 2^32`, somma B alla word alta di P con wrap a 16 bit e conserva la word bassa di P. Otto casi sintetici verificano segni, estremi e stato precedente con word bassa non zero; le letture di A, B e H sono ancorate ai writer scratch e la scrittura aggiorna la stessa cella S. Le istruzioni confrontate per 55 coincidono nell'immagine OS 2.02 ma il replay è eseguito solo per OS 1.01.

Si tratta di chiamate isolate con input, stato e puntatori ipotetici: attivazione, comportamento complessivo, unità fisiche e stato della tastiera restano da verificare. Nessun MIDI outbound, scrittura o prova fisica.

## Replica locale

Dalla radice del progetto con Python, Capstone e input firmware locali. Eseguire i callback isolati di OS 1.01; firmware e dump restano locali.

```python
import hashlib,os
from collections import Counter
from pathlib import Path
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
from tools.pc1x_discovery import cpu32_layer_replay as machine,cpu32_trace as cpu,pc1x_rom_loader as rom,pc1x_note_on_consumer as n
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch';d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
image=cpu.Image(d,65536,());_,records=rom.scan_region(image,65536+528526,len(d)-528526,header_size=0)
family={z.ident:z for z in records if z.family==115};assert len(family)==52
reader=object.__new__(PrimaryLayerDecoder)
codes=(31,32)
pairs=((0,0),(1,0),(-1,0),(16383,16384),(16384,16384),(32767,-32768),(-32768,32767),(32767,32767))
for code in codes:
 z=family[code];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);assert callback is not None
 for a,b in pairs:
  layer={'fun1':{'function_code':code}};want=reader.simulate_fun_initial(layer,1,a,b)
  state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM,machine.D0:0,machine.D0+1:0})
  source_a=state.store(n.PROGRAM+0x200,2,a & 0xffff);source_b=state.store(n.PROGRAM+0x204,2,b & 0xffff)
  state.store(n.STREAM,4,n.PROGRAM+0x200);state.store(n.STREAM+4,4,n.PROGRAM+0x204);state.store(n.STREAM+8,4,0x12345678);state.accesses.clear()
  def writes():return [x for x in state.accesses if x.kind=='write' and x.address==n.STREAM+8]
  try:state.run(callback,lambda run,site:bool(writes()),limit=60)
  except machine.ReplayStop as exc:
   print('STOP',code,a,b,exc.reason,'site',None if exc.site is None else exc.site-65536,flush=True);raise
  out=writes();assert len(out)==1 and out[0].width==4
  assert not any(x.kind=='read' and x.address==n.STREAM+8 for x in state.accesses)
  for address,source in ((n.PROGRAM+0x200,source_a),(n.PROGRAM+0x204,source_b)):
   reads=[x for x in state.accesses if x.kind=='read' and x.address==address]
   skipped=(code==70 or (address==n.PROGRAM+0x204 and ((code==41 and a<16384) or (code==42 and a>=16384))))
   if skipped:assert not reads
   else:assert len(reads)==1 and all(w is source for w in reads[0].last_writers)
  high=(out[0].value>>16)&0xffff;high=high-65536 if high>=32768 else high
  assert high==want['initial_high_word_signed'],(code,a,b,want,high)
  if want['initial_low_word'] is not None:assert out[0].value & 0xffff==want['initial_low_word']
 print('function',code,'callback',callback-65536,'pairs',len(pairs),'PASS',flush=True)
print('PASS callbacks',len(codes),'pairs',len(codes)*len(pairs))

z=family[55];p=z.address-65536;q=p+4+int.from_bytes(d[p+4:p+6],'big');entry=q+int.from_bytes(d[q:q+2],'big');ins=image.decode(65536+entry);callback=cpu.absolute_operand(ins,ins.operands[0]);assert callback==65536+531554
cases=((0,0,0,0),(16384,16384,0,0x40000000),(32767,32767,0x7fff0000,0xfffd0002),(32767,-32768,0x80000000,0x00010000),(-32768,32767,0xffff1234,0x80000000),(12345,-23456,0x12345678,0xab3b9b28),(1,-1,0x10000,0xffff0002),(-1,1,0xffff0000,0x10002))
for a,b,initial,want in cases:
 state=machine.Replay(image,n.REGIONS,{machine.A3:n.STREAM,machine.D0:0,machine.D0+1:0})
 wa=state.store(n.PROGRAM+0x200,2,a & 0xffff);wb=state.store(n.PROGRAM+0x204,2,b & 0xffff)
 state.store(n.STREAM,4,n.PROGRAM+0x200);state.store(n.STREAM+4,4,n.PROGRAM+0x204);previous=state.store(n.STREAM+8,4,initial);state.accesses.clear()
 assert state.run(callback,lambda run,site:site==65536+531574,limit=20)==65536+531574
 for address,source in ((n.PROGRAM+0x200,wa),(n.PROGRAM+0x204,wb),(n.STREAM+8,previous)):
  reads=[x for x in state.accesses if x.kind=='read' and x.address==address];assert len(reads)==1 and all(w is source for w in reads[0].last_writers)
 writes=[x for x in state.accesses if x.kind=='write' and x.site==65536+531572];assert len(writes)==1 and writes[0].address==n.STREAM+8
 assert writes[0].value==want and writes[0].known_bits==0xffffffff,(a,b,hex(initial),hex(want),hex(writes[0].value))
 print('function 55','A',a,'B',b,'previous',hex(initial),'result',hex(want),flush=True)
print('os202_same',d[531554:531574]==o[532000:532020])

```

## Verifica

Gate metadata-only PASS 3/3 su `23efdbbe37e617d5466de62209093a35c5874365`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-sdn8i6sz`. Ventiquattro casi sintetici PASS; dispositivo non provato.
