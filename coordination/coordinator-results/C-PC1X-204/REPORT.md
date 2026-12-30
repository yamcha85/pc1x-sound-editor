# C-PC1X-204 — Confronto aggiornamenti FUN senza stato

Self-review, nessuna revisione indipendente. I callback di aggiornamento OS 1.01 per i codici FUN 1, 2, 3, 4, 6, 9, 18, 37, 39, 41, 42, 43, 64, 68 e 70 sono stati ricavati dalle rispettive risorse e confrontati con le regole iniziali già implementate. Per otto coppie sintetiche per codice, la word alta e la word bassa quando nota coincidono; la scrittura avviene sulla cella prevista e non legge lo stato precedente nel tratto eseguito. Le letture degli ingressi, quando presenti, sono ancorate ai writer scratch.

Nei casi verificati i codici 41 e 42 possono evitare la lettura del secondo ingresso quando il primo determina già il risultato. Il codice 70 non dereferenzia i due valori. La prima esecuzione assumeva erroneamente che il secondo ingresso venisse sempre letto: corretta la verifica per i rami a cortocircuito, tutti i 120 casi sono passati. Si tratta di chiamate isolate con input e puntatori ipotetici: attivazione, comportamento complessivo, unità fisiche e stato della tastiera restano da verificare. Nessun MIDI outbound, scrittura o prova fisica.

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
codes=(1,2,3,4,6,9,18,37,39,41,42,43,64,68,70)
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

```

## Verifica

Gate metadata-only PASS 3/3 su `569100d1a6c679ece1ed67f5dab2c1291a0fa8a6`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-zshryry2`. Centoventi casi sintetici PASS; dispositivo non provato.
