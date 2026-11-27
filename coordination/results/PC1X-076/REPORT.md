# PC1X-076 — Ancoraggio DSP dal firmware PC2

**NO-GO per il collegamento semantico.** Il pacchetto ufficiale PC2 4.00 è decodificabile e contiene i due nomi di Program documentati. Nella ricerca delimitata non è stata ricostruita una routine che colleghi un selettore del descrittore all’etichetta visualizzata. La funzione DSP del layer Solar Lead su PC1X OS 1.01 rimane **UNKNOWN**. [Download ufficiale PC2](https://kurzweil.com/pc2/) · [Manuale PC2, pagina 5-2](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf#page=82)

| Ingresso | Trasformazione e lookup | Significato documentato | Riscontro PC1 OS 2.02 | Limite OS 1.01 |
| --- | --- | --- | --- | --- |
| Classic E Piano, primo layer PC2 | Record candidato delimitato, tre gruppi di marcatori ordinati. Associazione fra selector e visualizzazione non trovata. | Il manuale descrive due passa-basso distinti. | Non confrontato semanticamente, manca il mapping PC2. | Nessuna identificazione indipendente del layer storico. |
| Retro Roto, layer PC2 | Record candidato delimitato, tre gruppi di marcatori ordinati. Associazione fra selector e visualizzazione non trovata. | Il manuale descrive un passa-basso a due poli con risonanza per ciascun layer. | Non confrontato semanticamente, manca il mapping PC2. | Nessuna compatibilità semantica dimostrata. |

Il file ufficiale principale contiene OS e oggetti preset. I 31 blocchi hanno indirizzi sequenziali e ricodifica esatta. Nell’immagine ricostruita si trovano 128 record consecutivi e univoci con forma compatibile con il banco Primary. Per i due nomi sono stati trovati tre gruppi candidati ciascuno. Il limite successivo del banco differisce dalla guardia del parser PC1, quindi è stato verificato separatamente. Le occorrenze testuali e i gruppi ordinati sono indizi strutturali. La ricerca delimitata dei riferimenti assoluti alle occorrenze LOWPASS rileva una word coincidente e zero riferimenti in istruzioni del grafo recuperato. Riferimenti indiretti, relativi e percorsi fuori dal grafo restano aperti. [Verificatore](../../../tools/pc1x_discovery/pc2_firmware_probe.py)

## Calibrazione CPU32

Ghidra **12.2**, release ufficiale con hash verificato, contiene il language ID **68000:BE:32:CPU32** e richiede Java 25. L’analisi ha usato Temurin 25 locale. Due progetti distinti fuori dal repository hanno importato le immagini come binari raw a base candidata 0x10000, con analisi automatica disattivata. PC1 usa un punto della guardia già ricostruita in PC1X-064. Per PC2 il punto di calibrazione è un ingresso con prologo individuato autonomamente nella sua immagine. I due mnemonici iniziali concordano con Capstone su ciascun punto e Ghidra completa entrambe le decompilazioni. Questo calibra il sottoinsieme esaminato. La mappa PC2, i vettori, le aree dati ed eventuali overlay restano da verificare prima di attribuire ruoli a routine. Il confronto fra le mappe candidate favorisce la base del pacchetto ma non completa la verifica architetturale. [Script di calibrazione](../../../tools/pc1x_discovery/Pc2Calibrate.java) · [Release Ghidra](https://github.com/NationalSecurityAgency/ghidra/releases)

Il mapping richiesto non ha superato il primo gate. Nessuna funzione candidata PC2 è stata identificata con input selector e uscita semantica verificati. La decompilazione si limita pertanto ai due punti di calibrazione. Un confronto di funzione PC1 e una controprova selector restano non eseguiti, così come il trasferimento al descrittore OS 1.01. H-PC1X-004 resta NOT READY. Le conclusioni PC2 Manager di PC1X-060 sono contestuali e non stabiliscono la semantica firmware PC1X. [PC1X-060](../PC1X-060/REPORT.md) · [PC1X-075](../PC1X-075/REPORT.md)

~~~sh
python -m tools.pc1x_discovery.pc2_firmware_probe "$PC2_ARCHIVE" --local-image "$SCRATCH/pc2-image.bin"
analyzeHeadless "$SCRATCH/ghidra-pc1" pc1 -process firmware.bin -noanalysis -scriptPath "$REPO/tools/pc1x_discovery" -postScript Pc2Calibrate.java "$PC1_ENTRY" "$PC1_NEXT" "$SCRATCH/pc1-summary.json"
analyzeHeadless "$SCRATCH/ghidra-pc2" pc2 -process pc2-image.bin -noanalysis -scriptPath "$REPO/tools/pc1x_discovery" -postScript Pc2Calibrate.java "$PC2_ENTRY" "$PC2_NEXT" "$SCRATCH/pc2-summary.json"
python tools/run_task_checks.py
~~~

I progetti headless sono stati creati con `-import`, `-loader BinaryLoader`, `-loader-baseAddr 0x10000`, `-processor 68000:BE:32:CPU32` e `-noanalysis`. Le coppie di indirizzi di calibrazione e gli output dettagliati sono locali. Gli input usati per riprodurre il probe sono identificati nel manifest. L’immagine ricostruita resta fuori dal checkout.

Il probe aggregato è stato ripetuto con risultato identico. Il gate locale passa **12/12 controlli**, incluse le build Android e i test JVM. In Python passano 440 test e due sono saltati per i symlink su Windows. [Manifest](manifest.json)
