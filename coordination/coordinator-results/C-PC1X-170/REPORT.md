# C-PC1X-170 — Provenienza della cella Note On 96

Self-review. Nel replay locale già ancorato di **un layer factory**, Program 2, su immagine PC1X OS 2.02, lo slot 96 viene chiamato una volta e la lettura del primo ingresso FUN 61 usa la word a `VOICE+0x94`, non la cella omonima di `PROGRAM`. Gli ultimi writer dei due byte sono la stessa istruzione firmware a offset 522728 dell'immagine 2.02. Nel controllo, un valore sintetico diverso inserito prima dell'esecuzione viene sovrascritto e la lettura restituisce 32767; la scrittura osservata rimane la stessa. La soglia iniziale documentata in C-PC1X-167 è quindi superata in questo replay controllato.

La routine del simulatore inizializza anche altri campi con valori scelti e usa una velocity interna fissata. Questa è una prova della provenienza nel modello e nel percorso esercitato, non una lettura della tastiera. La sequenza di inizializzazione, lo slot 96 e le istruzioni FUN confrontate coincidono nell'immagine OS 1.01, ma non è stata eseguita una traccia radicata OS 1.01: non si estende automaticamente a quella versione o ad altri Program. L'ingresso B, la destinazione effettiva del risultato e l'udibilità restano aperti. Il controllo si ferma dopo due replay come previsto; nessuna prova fisica o scrittura.

## Replica locale

```python
import hashlib,os
from pathlib import Path
from tools.pc1x_discovery import pc1x_note_on_consumer as note
r = Path(os.environ['LOCALAPPDATA'])/'Pc1xResearch'
prov = (r/'PC1X-064/object-provenance-final.json').read_bytes()
mem = (r/'PC1X-065/memory-edges-v2.json').read_bytes()
archive = r/'PC1X-061/PC1X_COMB202.zip'
assert hashlib.sha256(prov).hexdigest() == '58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318'
assert hashlib.sha256(mem).hexdigest() == 'b103449e73fa1ff02a01e113c85d9fde40009eab3b574a0609119390b9b7aa7f'
assert hashlib.sha256(archive.read_bytes()).hexdigest() == '648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd'
d = (r/'PC1X-153/firmware.bin').read_bytes()
o = (r/'PC1X-063/firmware.bin').read_bytes()
assert hashlib.sha256(d).hexdigest() == 'be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630'
assert hashlib.sha256(o).hexdigest() == '36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725'
assert d[522270:522288] == o[522716:522734] == bytes.fromhex('45ec0090203c7fff7fff24c024c034c0429a')
assert d[533004:533024] == o[533450:533470]
assert d[176070:176078] == o[176070:176078] == bytes.fromhex('41ec00944e754e71')
details = note.board.verify_provenance(prov)['details']
memmap = note.probe.verify_memory_map(mem)
_,evidence = note.probe.investigate(archive,prov,mem)
image = note.load_image(archive,details)
cases = list(note.layer_cases(image,details,evidence))
case, = [c for c in cases if c['program'] == 2]
seed,_ = note.directory_storage(image,details,sorted({c['rom'] for c in cases}))
first = memmap['slot_table'][0]-memmap['startup']['a5']
handlers = note.installed_handlers(details)
pointers = note.boot_pointers(image,details)
skip = note.layer_skip_site(image,evidence)
compiled,word = note.compile_prefix(image,handlers,first,case,evidence,seed)
tail,_,onlytags = note.compile_dsp_tail(image,compiled,case,evidence)
assert onlytags
key = (tail.load(note.PROGRAM+0x35,1)+tail.load(note.PROGRAM+0x36,1))//2
for patches in ((),((note.VOICE+0x94,0x12345678),)):
    state,reads = note.note_replay(image,tail,evidence,key,0x4000,pointers,skip,patch_cells=patches)
    assert note.word_consumed(state,reads,word,evidence)
    assert sum(t[2] == 65536+175302+8*96 for t in state.transfers) == 1
    site = 65536+533012+446
    events = [z for z in state.accesses if z.kind == 'read' and z.site == site]
    assert len(events) == 1
    event = events[0]
    assert event.address == note.VOICE+0x94 and event.width == 2
    assert event.address != note.PROGRAM+0x96 and event.address != note.VOICE+0x96
    assert len(event.last_writers) == 2
    assert all(w is not None and w.site == 65536+522728 for w in event.last_writers)
    if patches:
        assert event.value == 0x7fff
print('two bounded replays; synthetic seed overwritten by firmware writer')
```

Gate documentale 3/3 PASS su 54125153171511315d7c998e48846caf356f5f69. Suite completa e Android NOT RUN.
