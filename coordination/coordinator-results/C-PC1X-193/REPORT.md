# C-PC1X-193 — Motivo esclusione layer nel replay FUN 9

Self-review, nessuna revisione indipendente. Nel modello del Program 25 layer 2, l'esclusione osservata in C-PC1X-192 segue il confronto della word `PROGRAM+0x120`: il replay la inizializzava artificialmente a zero, fuori dall'intervallo compilato `0x2e00..0x7200` nel caso esaminato. Il percorso legge la word a 521996, maschera il byte basso e usa condizioni successive che dipendono anche da un flag: il valore o il ruolo fisico del selettore non sono dimostrati.

Nel controllo opposto, una scrittura scratch esplicita a `PROGRAM+0x120 = 0x5000` conduce al callback e conserva l'ancoraggio alla word compilata del layer. Il replay raggiunge la FUN 9 e osserva una scrittura del risultato a 529386. L'istruzione immediatamente precedente esegue moltiplicazione signed e raddoppio; una regola numerica e i suoi estremi richiedono un test separato. Il valore 0x5000 è ipotetico, non uno stato osservato sulla tastiera. Nessuna prova fisica, MIDI outbound o scrittura dispositivo.

## Replica

Usare dalla radice con gli input locali indicati; le immagini restano locali. Il primo script stampa le istruzioni che portano allo skip; il secondo imposta in scratch il valore ipotetico e verifica l'ancoraggio alla word del layer.

```python
import copy,hashlib,os
from collections import defaultdict
from pathlib import Path
from tools.pc1x_discovery import pc1x_note_on_consumer as n, cpu32_layer_replay as machine, cpu32_trace as cpu, pc1x_rom_loader as rom, preset_alignment as alignment
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes();prov=(r/'PC1X-064/object-provenance-final.json').read_bytes();mem=(r/'PC1X-065/memory-edges-v2.json').read_bytes();archive=r/'PC1X-061/PC1X_COMB202.zip'
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert hashlib.sha256(prov).hexdigest()=='58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318'
assert hashlib.sha256(mem).hexdigest()=='b103449e73fa1ff02a01e113c85d9fde40009eab3b574a0609119390b9b7aa7f'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd'
details=n.board.verify_provenance(prov)['details'];mm=n.probe.verify_memory_map(mem);_,e0=n.probe.investigate(archive,prov,mem);oldimg=n.load_image(archive,details)
assert oldimg.data==o and oldimg.base==65536
def mapped(addr):
 p=addr-65536
 if p<0 or p+24>len(o):raise ValueError('address outside image')
 hits=[p-k for k in (0,98,406,446) if p-k>=0 and d[p-k:p-k+24]==o[p:p+24]]
 if len(hits)!=1:raise ValueError('ambiguous address mapping')
 return 65536+hits[0]
oldcases=list(n.layer_cases(oldimg,details,e0));oldcase,=[c for c in oldcases if c['program']==25 and c['block']==348]
newrecords=alignment.primary_records(d);oldrecords=alignment.primary_records(o);assert list(newrecords.items())==list(oldrecords.items())
raw=list(newrecords.values())[24];pos=d.find(raw);assert pos>=0 and d.count(raw)==1
case=copy.deepcopy(oldcase);case['rom']=65536+pos;case['length']=len(raw)
positions=[d.find(v) for v in newrecords.values()];ends=[p+len(v) for p,v in zip(positions,newrecords.values())]
assert all(p>=0 for p in positions);image=cpu.Image(d,65536,((65536+min(positions),65536+max(ends)),))
slots={tag:mapped(addr) for tag,addr in n.installed_handlers(details).items()};pointers={off:mapped(addr) for off,addr in n.boot_pointers(oldimg,details).items()}
e=copy.deepcopy(e0)
for key in ('compiler','compile_wrapper','publish','runtime_reader','runtime_dispatch','layer_entry','runtime_root_load','runtime_stream_fetch'):
 e['runtime_object_binding'][key]=mapped(e0['runtime_object_binding'][key])
for key in ('handler','callback','word_store'):
 e['conversion'][key]=mapped(e0['conversion'][key])
e['conversion']['input_reads']=tuple(mapped(v) for v in e0['conversion']['input_reads'])
e['callback']['word_read']=mapped(e0['callback']['word_read'])
for tag,entry in e0['layer_calls'].items():
 for key,v in entry.items():e['layer_calls'][tag][key]=mapped(v)
regions=[]
for base,size,header in ((514938,69130,32),(589856,len(d)-589856,0)):
 _,rs=rom.scan_region(image,65536+base,size,header_size=header);regions.extend(rs)
records=defaultdict(lambda:defaultdict(set))
for record in regions:records[record.family][record.ident].add(record.address)
scratch=machine.Replay(image,n.REGIONS);store=image.decode(mapped(details['directory_initializer']['store'])).operands[1];assert n.probe.runtime.relative(store,machine.A5)
scratch.store(n.GLOBALS+store.mem.disp,4,n.DIRECTORY);lo,hi=min(records),max(records);scratch.store(n.DIRECTORY+8,2,lo);scratch.store(n.DIRECTORY+10,2,hi-lo);cursor=n.DIRECTORY+12+4*(hi-lo+1);unresolved=set()
for family in range(lo,hi+1):
 ids=records.get(family);scratch.store(n.DIRECTORY+12+4*(family-lo),4,cursor if ids else 0)
 if family in n.RESOURCE_CACHE:scratch.store(n.GLOBALS+n.RESOURCE_CACHE[family],4,cursor if ids else 0)
 if not ids:continue
 start,end=min(ids),max(ids);scratch.store(cursor+8,2,start);scratch.store(cursor+10,2,end-start)
 for ident in range(start,end+1):
  choices=ids.get(ident,());cell=cursor+12+4*(ident-start)
  if len(choices)<=1:scratch.store(cell,4,next(iter(choices),0))
  else:unresolved.add(cell)
 cursor+=12+4*(end-start+1)
print('mapped_slots',len(slots),'boot_pointers',len(pointers),'directory_ambiguous',len(unresolved),flush=True)
first=mm['slot_table'][0]-mm['startup']['a5']
compiled,word=n.compile_prefix(image,slots,first,case,e,scratch.memory)
tail,_,only=n.compile_dsp_tail(image,compiled,case,e);assert only
key=(tail.load(n.PROGRAM+0x35,1)+tail.load(n.PROGRAM+0x36,1))//2
skip=n.layer_skip_site(image,e)
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(d,prov);item=reader.decode(25,2)['fun1']
assert item['function_code']==9 and item['input_codes']==[236,98]
assert d[173782:173790].hex()=='204c41e800a64e75'
assert d[175838:175846].hex()=='206e00084efaf7fc'
assert d[213046:213050].hex()=='394700a8'
assert d[213076:213080].hex()=='394700aa'
assert d[211796:211822]==o[211894:211920]
assert d[213046:213080]==o[213144:213178]
assert d[173782:173790]==o[173782:173790] and d[175838:175846]==o[175838:175846]
assert d[211822:212034]==o[211920:212132]
thresholds=d[211978:212034]
def branch(code):
 for i,v in enumerate(thresholds):
  if code+2<=v:
   if code+2!=v:return 212118
   pos=211866+2*(55-i)
   return 211866+int.from_bytes(d[pos:pos+2],'big',signed=True)
 return 212118
assert branch(66)==213022 and branch(67)==213046
assert d[213022:213026].hex()=='394700a6' and d[213022:213026]==o[213120:213124]
def note_with_preserved_b(prior):
 binding=e['runtime_object_binding'];callback=e['callback']
 state=prior.fork(registers={machine.A5:n.GLOBALS,machine.SP:n.STACK})
 for off,target in pointers.items():state.store(n.GLOBALS+off,4,target)
 for address,width,value in ((n.STACK,4,n.RETURN),(n.STACK+4,4,n.PROGRAM),
   (n.STACK+8,2,key<<8),(n.STACK+10,2,0x4000),(n.STACK+12,4,0),
   (n.PROGRAM+0x56,4,0),(n.GLOBALS+0x2fa,2,2)):
  state.store(address,width,value)
 for off in (0x20,0x21,0x2a,0x34,0x44):state.store(n.PROGRAM+off,1,0)
 for off in range(0x74,0x11a+2,2):
  if off!=0xa6:state.store(n.PROGRAM+off,2,0)
 for off in (0x64,0x66,0x6a,0x6e,0x11e,0x120,0x12a,0x12e,0x156,0x176):state.store(n.PROGRAM+off,2,0)
 for index in (0,1):
  voice=n.VOICE+index*0x36a
  for address,width,value in ((n.GLOBALS+0x39a+4*index,4,voice),
    (n.GLOBALS+0x49a+2*index,2,0),(voice+0x14,1,0xff),(voice+0x1a,1,index<<4),
    (voice+0x34,4,pointers[-0x580]),(voice+0x12,2,0),(voice+0x4c,1,0)):
   state.store(address,width,value)
  for off in (0xfc,0x112,0x122,0x13c,0x14c,0x162,0x172,0x1ec):state.store(voice+off,2,0)
 state.accesses.clear()
 use=callback['word_read']+image.decode(callback['word_read']).size
 steps=[]
 step_original=state.step
 def trace_step(insn):
  steps.append((insn.address,insn.mnemonic,insn.op_str,state.flags,state.flags_known))
  return step_original(insn)
 state.step=trace_step
 end=state.run(binding['runtime_reader'],lambda run,site: run.site==use or site in {n.RETURN,skip})
 if end==skip:
  print('SKIP last instructions',[(hex(site-65536),mnemonic,operands,flags,known) for site,mnemonic,operands,flags,known in steps[-15:]],flush=True)
  print('SKIP last accesses',[(q.kind,hex(q.site-65536),q.width,q.value) for q in state.accesses[-15:]],flush=True)
  return state,[]
 reads=[a for a in state.accesses if a.kind=='read' and a.site==callback['word_read']]
 return state,reads

voice,reads=note_with_preserved_b(tail)

```

```python
import copy,hashlib,os
from collections import defaultdict
from pathlib import Path
from tools.pc1x_discovery import pc1x_note_on_consumer as n, cpu32_layer_replay as machine, cpu32_trace as cpu, pc1x_rom_loader as rom, preset_alignment as alignment
r=Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
d=(r/'PC1X-153/firmware.bin').read_bytes();o=(r/'PC1X-063/firmware.bin').read_bytes();prov=(r/'PC1X-064/object-provenance-final.json').read_bytes();mem=(r/'PC1X-065/memory-edges-v2.json').read_bytes();archive=r/'PC1X-061/PC1X_COMB202.zip'
assert hashlib.sha256(d).hexdigest()=='be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest()=='36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert hashlib.sha256(prov).hexdigest()=='58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318'
assert hashlib.sha256(mem).hexdigest()=='b103449e73fa1ff02a01e113c85d9fde40009eab3b574a0609119390b9b7aa7f'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd'
details=n.board.verify_provenance(prov)['details'];mm=n.probe.verify_memory_map(mem);_,e0=n.probe.investigate(archive,prov,mem);oldimg=n.load_image(archive,details)
assert oldimg.data==o and oldimg.base==65536
def mapped(addr):
 p=addr-65536
 if p<0 or p+24>len(o):raise ValueError('address outside image')
 hits=[p-k for k in (0,98,406,446) if p-k>=0 and d[p-k:p-k+24]==o[p:p+24]]
 if len(hits)!=1:raise ValueError('ambiguous address mapping')
 return 65536+hits[0]
oldcases=list(n.layer_cases(oldimg,details,e0));oldcase,=[c for c in oldcases if c['program']==25 and c['block']==348]
newrecords=alignment.primary_records(d);oldrecords=alignment.primary_records(o);assert list(newrecords.items())==list(oldrecords.items())
raw=list(newrecords.values())[24];pos=d.find(raw);assert pos>=0 and d.count(raw)==1
case=copy.deepcopy(oldcase);case['rom']=65536+pos;case['length']=len(raw)
positions=[d.find(v) for v in newrecords.values()];ends=[p+len(v) for p,v in zip(positions,newrecords.values())]
assert all(p>=0 for p in positions);image=cpu.Image(d,65536,((65536+min(positions),65536+max(ends)),))
slots={tag:mapped(addr) for tag,addr in n.installed_handlers(details).items()};pointers={off:mapped(addr) for off,addr in n.boot_pointers(oldimg,details).items()}
e=copy.deepcopy(e0)
for key in ('compiler','compile_wrapper','publish','runtime_reader','runtime_dispatch','layer_entry','runtime_root_load','runtime_stream_fetch'):
 e['runtime_object_binding'][key]=mapped(e0['runtime_object_binding'][key])
for key in ('handler','callback','word_store'):
 e['conversion'][key]=mapped(e0['conversion'][key])
e['conversion']['input_reads']=tuple(mapped(v) for v in e0['conversion']['input_reads'])
e['callback']['word_read']=mapped(e0['callback']['word_read'])
for tag,entry in e0['layer_calls'].items():
 for key,v in entry.items():e['layer_calls'][tag][key]=mapped(v)
regions=[]
for base,size,header in ((514938,69130,32),(589856,len(d)-589856,0)):
 _,rs=rom.scan_region(image,65536+base,size,header_size=header);regions.extend(rs)
records=defaultdict(lambda:defaultdict(set))
for record in regions:records[record.family][record.ident].add(record.address)
scratch=machine.Replay(image,n.REGIONS);store=image.decode(mapped(details['directory_initializer']['store'])).operands[1];assert n.probe.runtime.relative(store,machine.A5)
scratch.store(n.GLOBALS+store.mem.disp,4,n.DIRECTORY);lo,hi=min(records),max(records);scratch.store(n.DIRECTORY+8,2,lo);scratch.store(n.DIRECTORY+10,2,hi-lo);cursor=n.DIRECTORY+12+4*(hi-lo+1);unresolved=set()
for family in range(lo,hi+1):
 ids=records.get(family);scratch.store(n.DIRECTORY+12+4*(family-lo),4,cursor if ids else 0)
 if family in n.RESOURCE_CACHE:scratch.store(n.GLOBALS+n.RESOURCE_CACHE[family],4,cursor if ids else 0)
 if not ids:continue
 start,end=min(ids),max(ids);scratch.store(cursor+8,2,start);scratch.store(cursor+10,2,end-start)
 for ident in range(start,end+1):
  choices=ids.get(ident,());cell=cursor+12+4*(ident-start)
  if len(choices)<=1:scratch.store(cell,4,next(iter(choices),0))
  else:unresolved.add(cell)
 cursor+=12+4*(end-start+1)
print('mapped_slots',len(slots),'boot_pointers',len(pointers),'directory_ambiguous',len(unresolved),flush=True)
first=mm['slot_table'][0]-mm['startup']['a5']
compiled,word=n.compile_prefix(image,slots,first,case,e,scratch.memory)
tail,_,only=n.compile_dsp_tail(image,compiled,case,e);assert only
key=(tail.load(n.PROGRAM+0x35,1)+tail.load(n.PROGRAM+0x36,1))//2
skip=n.layer_skip_site(image,e)
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(d,prov);item=reader.decode(25,2)['fun1']
assert item['function_code']==9 and item['input_codes']==[236,98]
assert d[173782:173790].hex()=='204c41e800a64e75'
assert d[175838:175846].hex()=='206e00084efaf7fc'
assert d[213046:213050].hex()=='394700a8'
assert d[213076:213080].hex()=='394700aa'
assert d[211796:211822]==o[211894:211920]
assert d[213046:213080]==o[213144:213178]
assert d[173782:173790]==o[173782:173790] and d[175838:175846]==o[175838:175846]
assert d[211822:212034]==o[211920:212132]
thresholds=d[211978:212034]
def branch(code):
 for i,v in enumerate(thresholds):
  if code+2<=v:
   if code+2!=v:return 212118
   pos=211866+2*(55-i)
   return 211866+int.from_bytes(d[pos:pos+2],'big',signed=True)
 return 212118
assert branch(66)==213022 and branch(67)==213046
assert d[213022:213026].hex()=='394700a6' and d[213022:213026]==o[213120:213124]
def note_with_preserved_b(prior):
 binding=e['runtime_object_binding'];callback=e['callback']
 state=prior.fork(registers={machine.A5:n.GLOBALS,machine.SP:n.STACK})
 for off,target in pointers.items():state.store(n.GLOBALS+off,4,target)
 for address,width,value in ((n.STACK,4,n.RETURN),(n.STACK+4,4,n.PROGRAM),
   (n.STACK+8,2,key<<8),(n.STACK+10,2,0x4000),(n.STACK+12,4,0),
   (n.PROGRAM+0x56,4,0),(n.GLOBALS+0x2fa,2,2)):
  state.store(address,width,value)
 for off in (0x20,0x21,0x2a,0x34,0x44):state.store(n.PROGRAM+off,1,0)
 for off in range(0x74,0x11a+2,2):
  if off!=0xa6:state.store(n.PROGRAM+off,2,0)
 for off in (0x64,0x66,0x6a,0x6e,0x11e,0x120,0x12a,0x12e,0x156,0x176):state.store(n.PROGRAM+off,2,0)
 state.store(n.PROGRAM+0x120,2,0x5000) # explicitly hypothetical switch value
 for index in (0,1):
  voice=n.VOICE+index*0x36a
  for address,width,value in ((n.GLOBALS+0x39a+4*index,4,voice),
    (n.GLOBALS+0x49a+2*index,2,0),(voice+0x14,1,0xff),(voice+0x1a,1,index<<4),
    (voice+0x34,4,pointers[-0x580]),(voice+0x12,2,0),(voice+0x4c,1,0)):
   state.store(address,width,value)
  for off in (0xfc,0x112,0x122,0x13c,0x14c,0x162,0x172,0x1ec):state.store(voice+off,2,0)
 state.accesses.clear()
 use=callback['word_read']+image.decode(callback['word_read']).size
 steps=[]
 step_original=state.step
 def trace_step(insn):
  steps.append((insn.address,insn.mnemonic,insn.op_str,state.flags,state.flags_known))
  return step_original(insn)
 state.step=trace_step
 end=state.run(binding['runtime_reader'],lambda run,site: run.site==use or site in {n.RETURN,skip})
 if end==skip:
  print('SKIP last instructions',[(hex(site-65536),mnemonic,operands,flags,known) for site,mnemonic,operands,flags,known in steps[-15:]],flush=True)
  print('SKIP last accesses',[(q.kind,hex(q.site-65536),q.width,q.value) for q in state.accesses[-15:]],flush=True)
  return state,[]
 reads=[a for a in state.accesses if a.kind=='read' and a.site==callback['word_read']]
 return state,reads

voice,reads=note_with_preserved_b(tail)
print('word_anchor',n.word_consumed(voice,reads,word,e),'callback_reads',len(reads),flush=True)
print('handler_pointer',[(z.site-65536,z.value-65536) for z in voice.accesses if z.kind=='write' and z.address==n.VOICE+0x106],flush=True)
print('initial_result',[(z.site-65536,z.value,z.width,z.known_bits) for z in voice.accesses if z.kind=='write' and z.address==n.VOICE+0x112],flush=True)

```

## Verifica

Gate metadata-only PASS 3/3 su `1a8b8f3356c1fa7b09effd2d17c504cf8cd9eae8`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-o7t02768`. Replay di esclusione e controllo PASS; dispositivo non provato.
