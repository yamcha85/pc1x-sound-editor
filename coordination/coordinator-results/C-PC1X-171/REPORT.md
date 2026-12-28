# C-PC1X-171 — Replay Note On OS 1.01

Self-review. È stato riprodotto offline, sul firmware PC1X OS 1.01, il percorso Note On di **un solo layer factory**, Program 2 layer 1. Nel modello, FUN 1 usa la funzione 61 con sorgente 96 come primo ingresso. La lettura raggiunge `VOICE+0x94` e trova la word **32767**, con entrambi i byte attribuiti all'istruzione firmware a offset 522282. Un controllo inserisce un valore sintetico diverso prima dell'esecuzione: l'istruzione lo sovrascrive e la lettura restituisce ancora 32767. Per questo caso la word supera la soglia iniziale della funzione 61. Non è stato misurato il secondo ingresso né il risultato sonoro.

Il replay esegue le istruzioni dell'immagine 1.01 in memoria di prova, con velocity interna e altri campi impostati dal modello. Il bootstrap e la directory sono ricostruiti offline: 128 puntatori dei gestori e 45 puntatori di avvio sono identificati tramite finestre di 24 byte identiche, richiedendo una sola corrispondenza tra quattro scostamenti candidati. I 128 record Primary sono identici fra le due immagini locali. La directory ricostruita contiene 18 celle ambigue; il controllo verifica che nessuna sia letta nel percorso eseguito. La compilazione del layer, la radice e il consumo della word di controllo sono verificati con le guardie del replay esistente.

Questa è una prova **nel modello con condizioni scelte**, non una lettura della PC1X reale o della versione installata. Non dimostra lo stesso valore per gli altri 75 casi con sorgente 96, né l'attivazione sonora, il dominio scrivibile o la modifica del Program. L'identità dei writer degli altri selettori e l'origine reale dei controlli restano aperte. Nessuna prova fisica, invio o scrittura.

## Replica locale

Eseguire dalla radice del progetto con Python, Capstone e gli input locali indicati; se il file è salvato altrove, includere la radice del repository in `PYTHONPATH`. I file firmware rimangono locali. Il comando esegue il caso base e un controllo con inizializzazione sintetica diversa.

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
first=mm['slot_table'][0]-mm['startup']['a5'];compiled,word=n.compile_prefix(image,slots,first,case,e,scratch.memory);print('compile_prefix PASS',flush=True)
tail,_,only=n.compile_dsp_tail(image,compiled,case,e);assert only;print('dsp_tail PASS',flush=True)
key=(tail.load(n.PROGRAM+0x35,1)+tail.load(n.PROGRAM+0x36,1))//2;skip=n.layer_skip_site(image,e)
from tools.decode_pc1x_layer_firmware import PrimaryLayerDecoder
reader=PrimaryLayerDecoder(d,prov)
layer=reader.decode(2,1)
assert layer['fun1']['function_code']==61 and layer['fun1']['input_codes']==[96,67]
assert sum(layer['fun'+str(i)].get('function_code')==61 for i in range(1,5))==1
assert d[522270:522288].hex()=='45ec0090203c7fff7fff24c024c034c0429a'
for patches in ((),((n.VOICE+0x94,0x12345678),)):
 state,reads=n.note_replay(image,tail,e,key,0x4000,pointers,skip,patch_cells=patches)
 assert n.word_consumed(state,reads,word,e)
 assert sum(t[2]==65536+175302+8*96 for t in state.transfers)==1
 events=[z for z in state.accesses if z.kind=='read' and z.site==65536+533012]
 assert len(events)==1
 z=events[0]
 assert z.address==n.VOICE+0x94 and z.width==2 and z.value==0x7fff and z.known_bits==0xffff
 assert len(z.last_writers)==2 and all(w is not None and w.site==65536+522282 for w in z.last_writers)
 assert z.address!=n.PROGRAM+0x96 and z.address!=n.VOICE+0x96
 assert not any(access.kind=='read' and any(access.address < cell+4 and cell < access.address+access.width for cell in unresolved) for run in (compiled,tail,state) for access in run.accesses)
print('OS101 baseline and control: source96 voice+0x94 word=32767, firmware writer; no ambiguous directory cell read',flush=True)
```

Gate documentale 3/3 PASS su 203f85ce078ff4ee6c9ce4fbf506a68bde07178e; suite completa non richiesta dal diff documentale. Una prima esecuzione completa, avviata per errore con base errata, ha superato 11/12 controlli ma Android è fallito per SDK non configurato. Dopo aver impostato l’SDK, i test JVM e le build Android debug e strumentale sono stati ripetuti separatamente: PASS. Nessuna prova hardware.
