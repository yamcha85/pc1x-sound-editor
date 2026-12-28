# C-PC1X-173 — Provenienza dell’ingresso B FUN 61

Self-review. Nei due replay OS 1.01 delimitati, Program 2 layer 1 FUN1 e Program 3 layer 1 FUN3, l'ingresso B della funzione 61 usa il selettore 67 e legge una word a `PROGRAM+0xa8`. Nei due casi il valore osservato nel modello è zero, ma gli ultimi writer dei byte non appartengono alle scritture eseguite nella traccia: il replay inizializza esplicitamente quella regione a zero prima dell'esecuzione. **Questo zero è un dato scelto dal simulatore, non un valore dimostrato del firmware o della tastiera.**

Il controllo di origine conferma la radice e il consumo della word di controllo e verifica che la cella non sia una delle 18 ambigue della directory ricostruita. In accordo con la scheda, l'analisi si ferma dopo i due replay base: una variazione del seed non dimostrerebbe la provenienza reale. Il prossimo passo è seguire i writer firmware del campo della struttura Program/canale e la loro attivazione, conservando distinta la voce. Nessuna prova fisica, invio o scrittura.

## Replica locale

Eseguire dalla radice del progetto con Python, Capstone e gli input locali indicati; se il file è salvato altrove, includere la radice del repository in `PYTHONPATH`. I file firmware rimangono locali. Il comando esegue i due replay delimitati e si arresta per ciascuno al writer sintetico o precedente alla traccia.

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
for program,fun in ((2,1),(3,3)):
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
  events=[z for z in state.accesses if z.kind=='read' and z.site==65536+533022]
  if not events:
   print('case',program,fun,'B_NOT_REACHED',flush=True)
   continue
  assert len(events)==1
  z=events[0]
  assert z.address==n.PROGRAM+0xa8 and z.width==2 and z.known_bits==0xffff
  assert sum(t[2]==65536+175302+8*67 for t in state.transfers)==1
  assert not any(access.kind=='read' and any(access.address < cell+4 and cell < access.address+access.width for cell in unresolved) for run in (compiled,tail,state) for access in run.accesses)
  writers=list(z.last_writers)
  in_trace=[w is not None and any(w is a and a.kind=='write' for a in state.accesses) for w in writers]
  print('case',program,fun,'B_PROGRAM_PLUS_A8','word',z.value,'writer_in_trace',in_trace,flush=True)
  assert z.value==0 and in_trace==[False,False]
  if not all(in_trace):
   print('case',program,'STOP_SYNTHETIC_OR_PRETRACE',flush=True)
   continue
  state2,reads2=n.note_replay(image,tail,e,key,0x4000,pointers,skip,patch_cells=((z.address,0x12345678),))
  assert n.word_consumed(state2,reads2,word,e)
  events2=[q for q in state2.accesses if q.kind=='read' and q.site==65536+533022]
  assert len(events2)==1 and events2[0].address==z.address
  print('case',program,'control_word',events2[0].value,flush=True)
 except machine.ReplayStop as exc:
  print('case',program,fun,'STOP',str(exc),flush=True)
```

Gate documentale 3/3 PASS su 97e0d5eb549d239ef2ed184a42fc198632cdfa73. Suite completa e Android NOT RUN.
