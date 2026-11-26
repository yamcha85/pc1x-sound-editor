# Seguito offline — conversione del blocco `0x40` su OS 2.02

Il gestore nativo di layer `0x09` controlla il tag `0x40` e usa la cella SRAM corrispondente per chiamare il decodificatore. Il codice installato legge i due byte a `+2` e `+3` dal tag, li estende con segno, calcola `100 × signed8(byte[+2]) + signed8(byte[+3])` e scrive una word a 16 bit. Scrive nella struttura elaborata prima l’indirizzo della routine successiva e subito dopo la word. Una continuazione emessa nello stesso flusso legge il prossimo puntatore e vi salta. Il destinatario legge dal cursore una word signed e la usa nella propria aritmetica.

Il modello ricostruisce i confini del blocco davanti al DSP in **416 layer** dei 128 Program Primary e applica la formula a tutti i casi. Otto finestre sono di riferimento, 329 di scoperta e 79 riservate. Il replay produce **38 valori distinti**, di cui 15 negativi. Sono conteggi del corpus di fabbrica, senza attribuzione di unità, range o nome di parametro.

Il ramo `0x09` ha anche tre confronti espliciti con `0x50`, `0x51` e `0x52` e carica le rispettive celle SRAM. In presenza delle associazioni inizializzate ricostruite in PC1X-064, quei gestori avanzano il cursore di 16 byte incluso il tag. La nuova word proviene dal blocco precedente. Il byte candidato a **Filter Coarse** resta senza una lettura verificata e l’allowlist è invariata.

## Collegamento all’ingresso Note On

Il compilatore prepara nell’oggetto Program la cella che riceve il puntatore al primo layer. Il gestore `0x09` salva lì l’indirizzo del blocco compilato e scrive all’inizio del blocco il puntatore alla routine del layer. I layer successivi si concatenano attraverso la cella preparata dal gestore. Il ramo MIDI **Note On** recupera un oggetto dalla stessa tabella indicizzata usata per la compilazione, legge la cella del primo layer e chiama la routine indicata nel blocco. Il tracciatore valida anche che il caricamento dell’oggetto preceda ciascuna delle due chiamate. [Resolver dell’ingresso](../../tools/pc1x_discovery/pc1x_runtime_layer.py)

Questa è una prova statica del collegamento fra l’oggetto Program, il layer compilato e il suo ingresso Note On. Le guardie del layer possono saltarlo in base allo stato e alla nota. La sequenza completa dei callback fino all’uso della word, il significato del valore e il collegamento a Filter Coarse restano da verificare.

## Riproduzione

Usare il pacchetto OS 2.02 e i due JSON locali identificati nei manifest dei task precedenti. Il comando verifica gli hash completi dei file e l’identità dell’immagine, decodifica guardie e operandi ed emette un riepilogo aggregato. Il file privato contiene le posizioni dei testimoni e i valori derivati. [PC1X-064](../results/PC1X-064/REPORT.md) · [PC1X-065](../results/PC1X-065/REPORT.md)

```sh
python -m tools.pc1x_discovery.pc1x_threaded_parameter_probe /local/PC1X_COMB202.zip /local/object-provenance-final.json /local/memory-edges-v2.json --local-output /local/new-word-probe.json
python -m unittest tests.test_pc1x_threaded_parameter_probe tests.test_pc1x_memory_edges tests.test_pc1x_cpu32_audit tests.test_pc1x_cpu32_loader tests.test_pc1x_object_provenance tests.test_coordination_queue tests.test_coordinator_queue -q
python -m unittest discover -s tests -q
```

Passano **56/56 test mirati** e **398/398** nella suite completa con i validatori corretti di PC1X-056. I sei test sintetici della sonda coprono integrità della mappa, segno, registro sorgente, cursore, pubblicazione del layer, variante della chiamata e scala dell’indice. [Tracciatore](../../tools/pc1x_discovery/pc1x_threaded_parameter_probe.py) · [Test](../../tests/test_pc1x_threaded_parameter_probe.py)
