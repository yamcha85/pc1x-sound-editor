# C-PC1X-174 — Controller 67 e ingresso B FUN 61

Self-review. Il ramo interno del controller 67 scrive la word ricevuta nella cella `+0xa8` della struttura selezionata; lo slot Note On della sorgente 67 restituisce lo stesso offset rispetto al puntatore Program/canale passato al wrapper. Le istruzioni confrontate coincidono nelle immagini PC1X OS 1.01 e 2.02. Questo non dimostra l'origine da una manopola né una corrispondenza diretta con un byte MIDI ricevuto prima delle trasformazioni.

Nel modello OS 1.01, per Program 2 layer 1 FUN1, è stato eseguito un evento interno **ipotetico** di controller 67 con word 4660. Il dispatcher scrive quella word in `PROGRAM+0xa8`; il replay Note On successivo la legge come ingresso B della funzione 61 con lo stesso writer firmware. Il controllo con controller 68 scrive invece la cella vicina `+0xaa` e lascia l'ingresso B al valore sintetico iniziale zero. Il controllo di origine della word del layer è passato in entrambi i casi.

Per rendere verificabile il passaggio, il replay Note On è stato adattato **solo nella memoria scratch** per conservare `PROGRAM+0xa8`: il replay standard lo inizializzava artificialmente a zero. La continuità del campo tra i due eventi è quindi un'ipotesi esplicita, non un comportamento dimostrato sulla PC1X reale. I valori del dispatcher e il contesto sono sintetici; il risultato sonoro, la configurazione effettiva, la persistenza e l'editing restano aperti. Nessun MIDI outbound, prova fisica o scrittura dispositivo.

## Replica locale

Eseguire dalla radice del progetto con Python, Capstone e gli input locali indicati; se il file è salvato altrove, includere la radice del repository in `PYTHONPATH`. I file firmware rimangono locali. Il comando esegue due dispatcher e due replay Note On in scratch, con il caso 68 come controllo negativo.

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
oldcases=list(n.layer_cases(oldimg,details,e0));oldcase,=[c for c in oldcases if c['program']==2]
newrecords=alignment.primary_records(d);oldrecords=alignment.primary_records(o);assert list(newrecords.items())==list(oldrecords.items())
raw=list(newrecords.values())[1];pos=d.find(raw);assert pos>=0 and d.count(raw)==1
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
reader=PrimaryLayerDecoder(d,prov);item=reader.decode(2,1)['fun1']
assert item['function_code']==61 and item['input_codes']==[96,67]
assert d[173790:173798].hex()=='204c41e800a84e75'
assert d[175838:175846].hex()=='206e00084efaf7fc'
assert d[213046:213050].hex()=='394700a8'
assert d[213076:213080].hex()=='394700aa'
assert d[211796:211822]==o[211894:211920]
assert d[213046:213080]==o[213144:213178]
assert d[173790:173798]==o[173790:173798] and d[175838:175846]==o[175838:175846]
assert d[211822:212034]==o[211920:212132]
thresholds=d[211978:212034]
def branch(code):
 for i,v in enumerate(thresholds):
  if code+2<=v:
   if code+2!=v:return 212118
   pos=211866+2*(55-i)
   return 211866+int.from_bytes(d[pos:pos+2],'big',signed=True)
 return 212118
assert branch(67)==213046 and branch(68)==213076
assert 175842+2+int.from_bytes(d[175844:175846],'big',signed=True)==173792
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
  if off!=0xa8:state.store(n.PROGRAM+off,2,0)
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
 end=state.run(binding['runtime_reader'],lambda run,site: run.site==use or site in {n.RETURN,skip})
 if end==skip:raise machine.ReplayStop('layer rejected',end)
 reads=[a for a in state.accesses if a.kind=='read' and a.site==callback['word_read']]
 return state,reads
for controller,target in ((67,213050),(68,213080)):
 regs={machine.A5:n.GLOBALS,machine.SP:n.STACK,machine.D0+5:0,machine.D0+6:0,machine.D0+7:0,machine.A3:0,machine.A4:0}
 state=tail.fork(registers=regs)
 state.store(n.GLOBALS+0x352,4,n.PROGRAM)
 state.store(n.STACK,4,n.RETURN)
 for off,val in ((4,0),(6,controller),(8,0x1234),(10,0x24)):state.store(n.STACK+off,2,val)
 initial=state.store(n.PROGRAM+0xa8,2,0)
 state.store(n.PROGRAM+0xaa,2,0)
 state.accesses.clear()
 stop=state.run(65536+211792,lambda run,site:site in (65536+target,n.RETURN))
 assert stop==65536+target
 wrote=state.last_writer[n.PROGRAM+(0xa8 if controller==67 else 0xaa)]
 assert wrote.site==65536+(213046 if controller==67 else 213076) and wrote.value==0x1234
 if controller==67:assert state.last_writer[n.PROGRAM+0xa8] is wrote
 else:assert state.last_writer[n.PROGRAM+0xa8] is initial
 voice,reads=note_with_preserved_b(state)
 assert n.word_consumed(voice,reads,word,e)
 events=[z for z in voice.accesses if z.kind=='read' and z.site==65536+533022]
 assert len(events)==1
 z=events[0]
 assert z.address==n.PROGRAM+0xa8 and z.width==2 and z.known_bits==0xffff
 expected=0x1234 if controller==67 else 0
 assert z.value==expected
 target_writer=wrote if controller==67 else initial
 assert len(z.last_writers)==2 and all(w is target_writer for w in z.last_writers)
 print('controller',controller,'word',z.value,'writer_carried',controller==67,'PASS',flush=True)
```

Gate documentale 3/3 PASS su 7ef252d481a778bc5ce2a1f61e90642b75e02d80. Suite completa e Android NOT RUN.
