# Seguito offline — conversione del blocco `0x40` su OS 2.02

Il gestore nativo di layer `0x09` controlla il tag `0x40` e usa la cella SRAM corrispondente per chiamare il decodificatore. Il codice installato legge i due byte a `+2` e `+3` dal tag, li estende con segno, calcola `100 × signed8(byte[+2]) + signed8(byte[+3])` e scrive una word a 16 bit. Scrive nella struttura elaborata prima l’indirizzo della routine successiva e subito dopo la word. Una continuazione emessa nello stesso flusso legge il prossimo puntatore e vi salta. Il destinatario legge dal cursore una word signed e la usa nella propria aritmetica. Il collegamento fra l’entrata effettiva del runtime e questa struttura elaborata resta da provare.

Il modello ricostruisce i confini del blocco davanti al DSP in **416 layer** dei 128 Program Primary e applica la formula a tutti i casi. Otto finestre sono di riferimento, 329 di scoperta e 79 riservate. Il replay produce **38 valori distinti**, di cui 15 negativi. Sono conteggi del corpus di fabbrica, senza attribuzione di unità, range o nome di parametro.

Il ramo `0x09` ha anche tre confronti espliciti con `0x50`, `0x51` e `0x52` e carica le rispettive celle SRAM. In presenza delle associazioni inizializzate ricostruite in PC1X-064, quei gestori avanzano il cursore di 16 byte incluso il tag. La nuova word proviene dal blocco precedente. Il byte candidato a **Filter Coarse** resta senza una lettura verificata e l’allowlist è invariata.

## Riproduzione

Usare il pacchetto OS 2.02 e i due JSON locali dei task precedenti. Il comando confronta l’hash dell’immagine, decodifica guardie e operandi ed emette un riepilogo aggregato. Il file privato contiene le posizioni dei testimoni e i valori derivati. Due esecuzioni producono evidenze identiche. [PC1X-064](../results/PC1X-064/REPORT.md) · [PC1X-065](../results/PC1X-065/REPORT.md)

```sh
python -m tools.pc1x_discovery.pc1x_threaded_parameter_probe /local/PC1X_COMB202.zip /local/object-provenance-final.json /local/memory-edges-v1.json --local-output /local/new-word-probe.json
python -m unittest tests.test_pc1x_threaded_parameter_probe tests.test_pc1x_memory_edges tests.test_pc1x_cpu32_audit tests.test_pc1x_cpu32_loader tests.test_pc1x_object_provenance -q
python -m unittest discover -s tests -q
```

Passano **42/42 test mirati** e **389/390** nella suite completa. L’unico errore è il controllo preesistente sulle dipendenze tra code. I tre nuovi test usano valori e istruzioni sintetici per verificare il segno, il registro che entra nell’addizione e il cursore che alimenta la lettura. [Tracciatore](../../tools/pc1x_discovery/pc1x_threaded_parameter_probe.py) · [Test](../../tests/test_pc1x_threaded_parameter_probe.py)
