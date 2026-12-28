# C-PC1X-172 — Casi indipendenti Note On OS 1.01

Self-review. Il replay OS 1.01 ricostruito in C-PC1X-171 è stato applicato a tre ulteriori layer factory: Program 1 layer 1 FUN2, Program 3 layer 1 FUN3 e Program 21 layer 1 FUN4. In tutti e tre la funzione 61 raggiunge lo slot della sorgente 96 e legge 32767 dalla cella della voce inizializzata dall'istruzione firmware a offset 522282. I due rami FUN2 e FUN4, condizionali nel compilatore, sono stati raggiunti nelle condizioni scelte dal modello, senza forzarli.

Per ciascun layer il controllo inserisce un valore sintetico diverso prima dell'esecuzione; il firmware lo sovrascrive e la lettura rimane 32767 con lo stesso writer. Sono sei replay, tre base e tre controlli. La radice, il consumo della word di controllo e l'assenza di letture dalle 18 celle ambigue della directory ricostruita sono verificati. Insieme al caso FUN1 di C-PC1X-171, questi sono quattro casi delimitati che coprono FUN1–4, non una dimostrazione per tutti i Program.

Il modello usa velocity interna e altri campi impostati artificialmente, con bootstrap ricostruito da evidenze precedenti e dall'immagine OS 1.01. Le prove non attestano la versione installata, il comportamento della tastiera fisica, la destinazione del risultato o l'udibilità. Non si generalizza ai casi non raggiunti né alla fase di aggiornamento. Nessuna prova fisica, invio o scrittura.

## Replica locale

Eseguire dalla radice del progetto con Python, Capstone e gli input locali indicati; se il file è salvato altrove, includere la radice del repository in `PYTHONPATH`. I file firmware rimangono locali. Il comando esegue un caso base e un controllo per ciascuno dei tre layer; se un percorso non è raggiunto lo segnala senza forzarlo.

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
oldcases=list(n.layer_cases(oldimg,details,e0))
newrecords=alignment.primary_records(d);oldrecords=alignment.primary_records(o);assert list(newrecords.items())==list(oldrecords.items())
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
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(d,prov)
first=mm['slot_table'][0]-mm['startup']['a5']
skip=n.layer_skip_site(image,e)
sizes={int(k):v for k,v in details['native_loader']['initialized_tag_sizes'].items()}
assert d[522270:522288].hex()=='45ec0090203c7fff7fff24c024c034c0429a'
for program,fun in ((1,2),(3,3),(21,4)):
 layer=reader.decode(program,1)
 item=layer['fun'+str(fun)]
 assert item['function_code']==61 and item['input_codes']==[96,67]
 assert sum(layer['fun'+str(i)].get('function_code')==61 for i in range(1,5))==1
 raw=list(newrecords.values())[program-1]
 tags,end=rom.walk_program_tags(raw,4+int.from_bytes(raw[4:6],'big'),sizes)
 starts=[p for p,t in tags if t==9]
 matches=[c for c in oldcases if c['program']==program and c['layer']==starts[0]]
 assert len(matches)==1
 pos=d.find(raw);assert pos>=0 and d.count(raw)==1
 case=copy.deepcopy(matches[0]);case['rom']=65536+pos;case['length']=len(raw)
 try:
  compiled,word=n.compile_prefix(image,slots,first,case,e,scratch.memory)
  tail,_,only=n.compile_dsp_tail(image,compiled,case,e)
  if not only:raise ValueError('DSP tail did not match')
  key=(tail.load(n.PROGRAM+0x35,1)+tail.load(n.PROGRAM+0x36,1))//2
  state,reads=n.note_replay(image,tail,e,key,0x4000,pointers,skip)
  if not n.word_consumed(state,reads,word,e):raise ValueError('anchored control word not consumed')
  events=[z for z in state.accesses if z.kind=='read' and z.site==65536+533012]
  if not events:
   print('case',program,fun,'NOT_REACHED',flush=True)
   continue
  assert len(events)==1
  z=events[0]
  assert z.address in (n.VOICE+0x94,n.VOICE+0x36a+0x94)
  assert z.width==2 and z.value==0x7fff and z.known_bits==0xffff
  assert len(z.last_writers)==2 and all(w is not None and w.site==65536+522282 for w in z.last_writers)
  assert sum(t[2]==65536+175302+8*96 for t in state.transfers)==1
  assert not any(access.kind=='read' and any(access.address < cell+4 and cell < access.address+access.width for cell in unresolved) for run in (compiled,tail,state) for access in run.accesses)
  state2,reads2=n.note_replay(image,tail,e,key,0x4000,pointers,skip,patch_cells=((z.address,0x12345678),))
  assert n.word_consumed(state2,reads2,word,e)
  events2=[q for q in state2.accesses if q.kind=='read' and q.site==65536+533012]
  assert len(events2)==1 and events2[0].address==z.address and events2[0].value==0x7fff and events2[0].known_bits==0xffff
  assert len(events2[0].last_writers)==2 and all(w is not None and w.site==65536+522282 for w in events2[0].last_writers)
  assert not any(access.kind=='read' and any(access.address < cell+4 and cell < access.address+access.width for cell in unresolved) for access in state2.accesses)
  print('case',program,fun,'PASS source96 firmware writer and seed control',flush=True)
 except machine.ReplayStop as exc:
  print('case',program,fun,'STOP',str(exc),flush=True)
```

Gate documentale 3/3 PASS su b5e13cb16f25ff9d7bedbe0f3d9cbf7ee2f22d9e. Suite completa e Android NOT RUN.
