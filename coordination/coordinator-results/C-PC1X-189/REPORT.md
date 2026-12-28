# C-PC1X-189 — Collegamento della prima voce alla tabella

Self-review, nessuna revisione indipendente. Eseguendo isolatamente il tratto firmware 203642–203658 con indice voce zero, il modello scrive in VOICE+0x2c un puntatore a GLOBALS+0x49a. Nei tre scenari la lettura a 522910 è associata per tutti i quattro byte a quello stesso writer. I tre replay proseguono e si fermano a 522580 su una lettura scratch non inizializzata a VOICE+0x58; non è stata trovata una lettura ancorata della word FUN.

L'istruzione a 522580 copia un byte da un'altra posizione relativa alla voce corrente. La provenienza del byte e il contesto della voce corrente richiedono verifica; un writer firmware a 171070 esiste in una routine distinta ma non è ancora provato come inizializzazione applicabile. Flag e contatore sono sintetici e le inizializzazioni sono selezionate isolatamente: nessun valore è attribuito al dispositivo. Nessun MIDI outbound, scrittura o prova fisica.

## Replica

Usare dalla radice del progetto con dipendenze Python e input locali; firmware e dump rimangono locali. Ogni continuazione si arresta a primo dato ignoto o lettura ancorata.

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
 return state,reads,end
config,=[z for z in regions if z.family==100 and z.ident==16]
body=config.address+4+int.from_bytes(image.read(config.address+4,2),'big')
assert config.address+6<=body and body+14<=config.address+config.size
assert d[217608:217618]==o[217706:217716]
init=tail.fork(registers={machine.A4:body,machine.A5:n.GLOBALS,machine.D0:0,machine.SP:n.STACK})
init.accesses.clear()
assert init.run(65536+217608,lambda run,site:site==65536+217618)==65536+217618
source_reads=[z for z in init.accesses if z.kind=='read' and z.site==65536+217608]
assert len(source_reads)==1 and source_reads[0].address==body+13 and source_reads[0].width==1
initwrite=init.last_writer[n.GLOBALS+0x2f6]
assert initwrite is not None and initwrite.site==65536+217614 and initwrite.width==2
assert init.last_writer[n.GLOBALS+0x2f7] is initwrite
print('factory_initializer_word',initwrite.value,'writer',initwrite.site-65536,flush=True)
assert d[217800:217812]==o[217898:217910]
assert init.run(65536+217800,lambda run,site:site==65536+217812)==65536+217812
source_byte=[z for z in init.accesses if z.kind=='read' and z.site==65536+217800]
assert len(source_byte)==1 and source_byte[0].address==body+10 and source_byte[0].width==1
bytewrite=init.last_writer[n.GLOBALS+0x51c]
assert bytewrite is not None and bytewrite.site==65536+217800 and bytewrite.width==1
print('factory_initializer_byte',bytewrite.value,'writer',bytewrite.site-65536,flush=True)
tuning_id=int.from_bytes(image.read(body+8,2),'big')
tunings=sorted((z for z in regions if z.family==103 and z.ident==tuning_id),key=lambda z:z.address)
assert tuning_id==1 and len(tunings)==2
bodies=[z.address+4+int.from_bytes(image.read(z.address+4,2),'big') for z in tunings]
assert all(z.address+6<=p and p+24<=z.address+z.size for z,p in zip(tunings,bodies))
assert image.read(bodies[0],24)==image.read(bodies[1],24)
tuning,tbody=tunings[0],bodies[0]
assert d[222482:222492]==o[222580:222590]
assert d[222498:222552]==o[222596:222650]
for f,site in ((d,222492),(o,222590)):
 assert f[site:site+2]==b'\x61\xff' and site+2+int.from_bytes(f[site+2:site+6],'big',signed=True)==202468
regs={machine.A5:n.GLOBALS,machine.SP:n.STACK,machine.D0+5:0,machine.D0+6:0,machine.D0+7:0,machine.A3:0,machine.A4:0}
init2=init.fork(registers=regs)
init2.store(n.STACK,4,n.RETURN);init2.store(n.STACK+4,4,tuning.address)
init2.accesses.clear()
assert init2.run(65536+222482,lambda run,site:site==n.RETURN,limit=2000)==n.RETURN
source_words=[z for z in init2.accesses if z.kind=='read' and z.site==65536+222526]
table_writes=[z for z in init2.accesses if z.kind=='write' and z.site==65536+222526]
assert len(source_words)==len(table_writes)==192
assert source_words[0].address==tbody and source_words[0].width==2
assert table_writes[0].address==n.GLOBALS+0x51e and table_writes[0].width==2
assert table_writes[0].value==source_words[0].value
assert init2.last_writer[n.GLOBALS+0x51e] is table_writes[0]
assert init2.last_writer[n.GLOBALS+0x51f] is table_writes[0]
tablewrite=table_writes[0]
print('factory_table_words',len(table_writes),'first_word',tablewrite.value,flush=True)
assert d[553176:553230]==o[553622:553676]
assert -0x4e0 not in pointers
regs={machine.A5:n.GLOBALS,machine.SP:n.STACK,machine.A0:0,machine.A1:0,machine.D0:0}
init3=init2.fork(registers=regs)
init3.store(n.STACK,4,n.RETURN)
init3.accesses.clear()
assert init3.run(65536+553176,lambda run,site:site==n.RETURN,limit=2000)==n.RETURN
ptrwrite=init3.last_writer[n.GLOBALS-0x4e0]
assert ptrwrite is not None and ptrwrite.site==65536+553206 and ptrwrite.width==4
assert all(init3.last_writer[n.GLOBALS-0x4e0+i] is ptrwrite for i in range(4))
assert image.decode(ptrwrite.value) is not None
print('native_pointer_writer',ptrwrite.site-65536,'points_to_code',True,flush=True)
voice_resources=[z for z in regions if z.family==100 and z.ident==1]
assert len(voice_resources)==1
resource=voice_resources[0]
resource_body=resource.address+4+int.from_bytes(image.read(resource.address+4,2),'big')
assert resource.address+6<=resource_body and resource_body+8<=resource.address+resource.size
regs={machine.A5:n.GLOBALS,machine.A4:n.VOICE,machine.A6:0,machine.SP:n.STACK,machine.D0:0}
init4=init3.fork(registers=regs)
init4.store(n.STACK,4,n.RETURN);init4.store(n.STACK+4,4,resource.address)
init4.accesses.clear()
assert init4.run(65536+202468,lambda run,site:site==n.RETURN)==n.RETURN
assert init4.read_register(machine.D0)==resource_body
assert init4.run(65536+202818,lambda run,site:site==65536+202836)==65536+202836
assert init4.read_register(machine.A6)==resource_body+4
assert init4.run(65536+203582,lambda run,site:site==65536+203586)==65536+203586
voiceptr=init4.last_writer[n.VOICE+0x48]
assert voiceptr.site==65536+203582 and voiceptr.width==4 and voiceptr.value==resource_body+4
assert all(init4.last_writer[n.VOICE+0x48+i] is voiceptr for i in range(4))
print('voice_resource_body',resource_body-65536,'first_voice_writer',voiceptr.site-65536,flush=True)
assert -0x584 not in pointers
regs={machine.A5:n.GLOBALS,machine.A0:0,machine.SP:n.STACK}
init5=init4.fork(registers=regs)
init5.accesses.clear()
assert init5.run(65536+546332,lambda state,site:site==65536+546340)==65536+546340
callbackwrite=init5.last_writer[n.GLOBALS-0x584]
assert callbackwrite.site==65536+546336 and callbackwrite.width==4
assert all(init5.last_writer[n.GLOBALS-0x584+i] is callbackwrite for i in range(4))
assert callbackwrite.value==65536+546350 and image.decode(callbackwrite.value) is not None
print('callback_pointer_writer',callbackwrite.site-65536,'target',callbackwrite.value-65536,flush=True)
regs={machine.A5:n.GLOBALS,machine.A4:n.VOICE,machine.A0:0,machine.D0:0,machine.D0+7:0,machine.SP:n.STACK}
init6=init5.fork(registers=regs)
init6.accesses.clear()
assert init6.run(65536+203642,lambda state,site:site==65536+203658)==65536+203658
slotwrite=init6.last_writer[n.VOICE+0x2c]
assert slotwrite.site==65536+203654 and slotwrite.width==4 and slotwrite.value==n.GLOBALS+0x49a
assert all(init6.last_writer[n.VOICE+0x2c+i] is slotwrite for i in range(4))
print('voice_slot_writer',slotwrite.site-65536,'points_global',hex(slotwrite.value-n.GLOBALS),flush=True)
for controller,target in ((67,213050),):
 regs={machine.A5:n.GLOBALS,machine.SP:n.STACK,machine.D0+5:0,machine.D0+6:0,machine.D0+7:0,machine.A3:0,machine.A4:0}
 state=init6.fork(registers=regs)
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
 voice,reads,end=note_with_preserved_b(state)
 assert n.word_consumed(voice,reads,word,e)
 events=[z for z in voice.accesses if z.kind=='read' and z.site==65536+533022]
 assert len(events)==1
 z=events[0]
 assert z.address==n.PROGRAM+0xa8 and z.width==2 and z.known_bits==0xffff
 expected=0x1234 if controller==67 else 0
 assert z.value==expected
 target_writer=wrote if controller==67 else initial
 assert len(z.last_writers)==2 and all(w is target_writer for w in z.last_writers)
 aevents=[q for q in voice.accesses if q.kind=='read' and q.site==65536+533012]
 assert len(aevents)==1 and aevents[0].address==n.VOICE+0x94 and aevents[0].value==0x7fff
 assert len(aevents[0].last_writers)==2 and all(w is not None and w.site==65536+522282 for w in aevents[0].last_writers)
 writes=[q for q in voice.accesses if q.kind=='write' and q.site==65536+533044]
 assert len(writes)==1
 output=writes[0]
 assert output.width==4 and (output.known_bits&0xffff0000)==0xffff0000
 assert (output.value>>16)==expected
 print('output_voice_offset',output.address-n.VOICE,'upper_word',output.value>>16,'controller',controller,flush=True)
 assert d[522416:522426]==o[522862:522872]
 assert d[522416:522426].hex()=='226c000c3969011a0050'
 assert end==65536+548850
 base=voice.read_register(machine.A4)
 field=base+0x50
 known=all(field+i in voice.memory for i in range(2))
 roots={n.VOICE:'VOICE',n.VOICE+0x36a:'VOICE2',n.PROGRAM:'PROGRAM'}
 print('resume_site',end-65536,'a4_root',roots.get(base,'other'),'field_initialized',known,flush=True)
 candidates=[w for w in voice.accesses if w.kind=='write' and w.site==65536+522420]
 print('candidate_writer_count',len(candidates),'same_field',sum(w.address==field for w in candidates),flush=True)
 def anchored_reads():
  idx=next(i for i,event in enumerate(voice.accesses) if event is output)
  found=[]
  for read in voice.accesses[idx+1:]:
   if read.kind!='read' or not (read.address<=output.address and output.address+2<=read.address+read.width):continue
   offset=output.address-read.address
   if len(read.last_writers)>=offset+2 and all(read.last_writers[offset+i] is output for i in (0,1)):
    found.append(read)
  return found
 matches=anchored_reads()
 outcome='read_before_stop' if matches else 'pending'
 if not matches:
  try:
   stopped=voice.run(end,lambda run,site: site==n.RETURN or bool(anchored_reads()),limit=2000)
   matches=anchored_reads()
   outcome='read_after_continuation' if matches else 'returned'
  except machine.ReplayStop as exc:
   matches=anchored_reads()
   outcome='read_after_continuation' if matches else 'STOP_'+exc.reason
   print('exception_site',exc.site-65536,'target_relative_GLOBALS',None if exc.target is None else exc.target-n.GLOBALS,flush=True)
 assert outcome=='STOP_uninitialized scratch read'
 for flag in (0,1,2):
  run=voice.fork(resume=True)
  run.store(n.PROGRAM+0x2c,1,flag)
  run.store(n.PROGRAM+0x11c,2,0) # explicitly hypothetical counter
  def find_output():
   return [q for q in run.accesses if q.kind=='read' and q.address<=output.address and output.address+2<=q.address+q.width and all(q.last_writers[output.address-q.address+i] is output for i in (0,1))]
  try:
   stopped=run.run(65536+549220,lambda state,site:site==n.RETURN or bool(find_output()),limit=2000)
   res='anchored_read' if find_output() else 'return'
   print('scenario',flag,res,'site',stopped-65536,'steps_accesses',len(run.accesses),flush=True)
  except machine.ReplayStop as exc:
   print('scenario',flag,'STOP',exc.reason,'site',None if exc.site is None else exc.site-65536,'target_global',None if exc.target is None else exc.target-n.GLOBALS,'steps_accesses',len(run.accesses),flush=True)
  slotreads=[q for q in run.accesses if q.kind=='read' and q.site==65536+522910]
  assert len(slotreads)==1 and slotreads[0].address==n.VOICE+0x2c and slotreads[0].value==slotwrite.value
  assert all(w is slotwrite for w in slotreads[0].last_writers)
  print('voice_slot_writer_preserved',flag,True,flush=True)
  counterwrites=[q for q in run.accesses if q.kind=='write' and q.site==65536+522904]
  assert len(counterwrites)==1 and counterwrites[0].address==n.PROGRAM+0x11c and counterwrites[0].value==0x1ff
  print('counter_increment',flag,counterwrites[0].value,flush=True)
  callbackreads=[q for q in run.accesses if q.kind=='read' and q.site==65536+549592]
  assert len(callbackreads)==1 and callbackreads[0].address==n.GLOBALS-0x584
  assert callbackreads[0].value==callbackwrite.value and all(w is callbackwrite for w in callbackreads[0].last_writers)
  print('callback_writer_preserved',flag,True,flush=True)
  flagreads=[q for q in run.accesses if q.kind=='read' and q.address==n.PROGRAM+0x2c]
  print('flag_read_sites',flag,[(q.site-65536,q.value) for q in flagreads], 'anchored',[(q.site-65536,q.width) for q in find_output()],flush=True)
 globalreads=[q for q in voice.accesses if q.kind=='read' and q.site==65536+549056]
 assert len(globalreads)==1
 globalread=globalreads[0]
 assert globalread.address==n.GLOBALS+0x2f6 and globalread.width==2
 assert globalread.value==initwrite.value and len(globalread.last_writers)==2
 assert all(w is initwrite for w in globalread.last_writers)
 print('global_read_writer_preserved',True,'word',globalread.value,flush=True)
 bytereads=[q for q in voice.accesses if q.kind=='read' and q.site==65536+549064]
 assert len(bytereads)==1
 byteread=bytereads[0]
 assert byteread.address==n.GLOBALS+0x51c and byteread.width==1
 assert byteread.value==bytewrite.value and len(byteread.last_writers)==1
 assert byteread.last_writers[0] is bytewrite
 print('global_byte_writer_preserved',True,'byte',byteread.value,flush=True)
 tablereads=[q for q in voice.accesses if q.kind=='read' and q.site==65536+549088]
 assert len(tablereads)==1
 tableread=tablereads[0]
 assert tableread.address==n.GLOBALS+0x51e and tableread.width==2
 assert tableread.value==tablewrite.value and len(tableread.last_writers)==2
 assert all(w is tablewrite for w in tableread.last_writers)
 print('factory_table_writer_preserved',True,'word',tableread.value,flush=True)
 ptrreads=[q for q in voice.accesses if q.kind=='read' and q.site==65536+549136]
 assert len(ptrreads)==1
 ptrread=ptrreads[0]
 assert ptrread.address==n.GLOBALS-0x4e0 and ptrread.width==4 and ptrread.value==ptrwrite.value
 assert len(ptrread.last_writers)==4 and all(w is ptrwrite for w in ptrread.last_writers)
 print('native_pointer_writer_preserved',True,flush=True)
 vreads=[q for q in voice.accesses if q.kind=='read' and q.site==65536+549146]
 assert len(vreads)==1
 vr=vreads[0]
 assert vr.address==n.VOICE+0x48 and vr.value==voiceptr.value and all(w is voiceptr for w in vr.last_writers)
 print('voice_pointer_writer_preserved',True,flush=True)
 if matches:
  read=matches[0]
  print('consumer',controller,outcome,'site',read.site-65536,'width',read.width,'value_from_writer',True,flush=True)
 else:
  print('consumer',controller,outcome,'no_anchored_read',flush=True)
 print('controller',controller,'word',z.value,'writer_carried',controller==67,'PASS',flush=True)

```

## Verifica

Gate metadata-only PASS 3/3 su `8bacdc480b39853ac2a2deeab67e498ffda3d4f7`; full suite e Android non eseguiti nel gate mirato. Log locali `%LOCALAPPDATA%/Temp/pc1x-checks-36is1zgk`. Tre scenari simulati, nessuna prova dispositivo.
