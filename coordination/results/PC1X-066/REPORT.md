# PC1X-066 — Prima lettura ancorata nel percorso Note On

Su OS 2.02 il replay collega i due byte del blocco `0x40` alla word usata dal codice Note On in **257 layer di 119 Program Primary**, di cui **49 layer riservati**. Il compilatore legge i due byte con segno, calcola `100 × primo byte + secondo byte` e salva il risultato a 16 bit. Il callback di Note On legge la stessa cella, estende il segno e aggiunge `4800` al valore. La catena dimostra l’uso aritmetico della word. Il suo significato sonoro e l’unità restano da attribuire.

## Provenienza e copertura

PC1X-064 delimita i record in ROM e le associazioni dei tag. PC1X-065 verifica il supporto SRAM della tabella. La sonda sul Program compilato identifica la cella che collega l’oggetto e il suo primo layer all’ingresso Note On. Il replay riusa tali prove e verifica sei associazioni del caricatore fra tipo di oggetto ROM e cella della tabella. Le letture seguono le istruzioni decodificate. Impostazioni scelte per il replay sono controller neutri, due voci inizialmente libere, nota interna all’intervallo del layer e velocity interna `0x4000`. Il motore interrompe i percorsi che richiedono dati sconosciuti o istruzioni fuori dal suo sottoinsieme. [Prova di partenza](../../proposals/2026-11-26-dispatch-layer-os202.md) · [Riepilogo](summary.json)

| Verifica | Risultato |
| --- | --- |
| Compilazione e scrittura della word | 386 su 416 layer. In 28 casi il directory offre più oggetti ROM per lo stesso tipo e ID. In due casi resta da risolvere una cella relativa ad `A5`. |
| Lettura e uso della stessa word nel percorso Note On | 257 layer su 386 compilati, distribuiti su 92 lunghezze di record. I testimoni comprendono 4 layer di riferimento, 204 di scoperta e 49 riservati. |
| Altri esiti Note On | 117 layer seguono la continuazione di rifiuto con la nota, la velocity e lo stato scelti. Dieci percorsi si fermano su una lettura senza origine inizializzata e due su un’istruzione fuori dal sottoinsieme del replay. |
| Varianti del callback | Il salto ordinario consuma quattro byte di puntatore. Le due varianti `−4` e `−8` consumano anch’esse quattro byte da `A3` e applicano l’aggiustamento alla destinazione del salto. La lettura ancorata è verificata sul percorso ordinario. |
| Controlli negativi | Tre testimoni, inclusi due record di diversa lunghezza e un Program riservato. Per ciascuno il replay respinge input spostato, radice spostata, layer escluso e callback senza destinazione decodificabile. **12/12 respinti.** |

## Confine per Filter Coarse

Dopo la conversione `0x40`, il replay completo del compilatore di **386 layer** legge i tre tag `0x50`, `0x51` e `0x52`. I rispettivi gestori avanzano il cursore e il trace delle letture dentro i tre blocchi registra esclusivamente i tag. Nei 257 percorsi Note On verificati, fino all’uso della word, il callback legge dal buffer compilato. La scansione delle routine CPU32 raggiunte e dei gestori installati ritrova tre confronti espliciti con quei tag tramite `A3`, tutti già attribuiti al compilatore del layer.

Il limite è il salto del payload da parte dei gestori installati. Il byte candidato nel descrittore resta privo di una lettura ancorata. Un controllo offline discriminante è cercare scritture che cambiano le tre destinazioni del dispatch dopo l’avvio, usando il flusso degli indirizzi per includere gli alias della tabella. Le evidenze supportano zero promozioni semantiche e l’allowlist resta invariata. [Tracciatore](../../../tools/pc1x_discovery/pc1x_note_on_consumer.py)

## Riproduzione

Usare Python 3.12, Capstone 5.0.7 e gli artefatti locali esatti indicati nel manifest. Il comando ricalcola le evidenze di partenza. Verifica gli hash completi e usa un’immagine in sola lettura. Le scritture del replay restano in una memoria Python delimitata. Due esecuzioni riproducono lo stesso riepilogo e lo stesso file locale di testimoni. [Motore di replay](../../../tools/pc1x_discovery/cpu32_layer_replay.py) · [Manifest](manifest.json)

```sh
python -m tools.pc1x_discovery.pc1x_note_on_consumer /local/PC1X_COMB202.zip /local/object-provenance-final.json /local/memory-edges-v2.json --local-output /local/new-note-on-consumer.json
python -m unittest tests.test_pc1x_note_on_consumer tests.test_pc1x_threaded_parameter_probe tests.test_pc1x_memory_edges tests.test_pc1x_cpu32_audit tests.test_pc1x_cpu32_loader tests.test_pc1x_object_provenance tests.test_coordination_queue tests.test_coordinator_queue -q
python -m unittest discover -s tests -q
```

Passano **63/63 test mirati** e **405/405 nella suite completa**. I sette test sintetici coprono la lettura dalla cella esatta, le guardie signed, la memoria fuori limite, il salto irrisolto, l’ordine delle scritture, l’indicizzazione relativa al PC e le varianti della continuazione. [Test](../../../tests/test_pc1x_note_on_consumer.py)
