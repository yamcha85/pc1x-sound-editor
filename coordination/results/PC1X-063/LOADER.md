# PC1X-063 — Lookup dei Program e lettura del payload

Il codice CPU32 ora si collega ai record di fabbrica attraverso il tipo di oggetto, l'ID, la lunghezza e l'inizio del payload. Il tracciamento raggiunge anche due scanner di blocchi a tag. La risoluzione del primo tag Primary è il confine aperto verso i descrittori DSP.

## Percorso verificato

1. **Directory a runtime.** Una routine allocatrice prepara il directory radice e ne scrive il puntatore in uno slot relativo ad `A5`. La chiamata di inizializzazione passa il range **96–159**. Il lookup confronta i limiti e legge puntatori da 4 byte in due tabelle successive, prima per tipo e poi per ID. Il modello riproduce **50 casi su 50** con tabelle sintetiche a limiti diversi, celle vuote e indici fuori range. Sono stati localizzati 104 siti di chiamata al lookup e 83 al lettore del puntatore relativo.
2. **Record di fabbrica.** Gli effettivi lettori CPU32 del tipo, dell'ID e della lunghezza e il calcolo del payload sono stati riprodotti sui file originali in sola lettura. Tutti i **521 record** concordano con i confini indipendenti, inclusi i 128 Primary e 393 record adiacenti. I **25 Primary riservati** concordano in tutti e quattro i controlli. Il tag serializzato viene normalizzato al **tipo 138**. L'ID deriva da due bit del tag e dal byte seguente. La word unsigned a offset 4, sommata al proprio indirizzo, punta al primo indirizzo pari dopo il nome terminato.
3. **Chiamanti Program.** Il tipo 138 compare come argomento esplicito del lookup in **11 siti**. Un chiamante passa il puntatore restituito al lettore del payload. Due siti passano poi il payload a uno scanner di tag. Questi collegamenti sono stati riprodotti con tre puntatori a record reali, inclusi due record di lunghezza diversa e un Program riservato. Il modello prova l'inoltro sotto l'ipotesi di un lookup riuscito. La popolazione effettiva di tutte le celle del directory a runtime rimane da ricostruire.

Il tag serializzato Primary, preso direttamente come indice del directory, è fuori dal range 96–159 in 128 casi su 128. La normalizzazione spiega la distinzione. Il lettore dell'inizio del payload non coincide con l'inizio del primo descrittore DSP in nessuno dei 128 record. Questi due controlli limitano le interpretazioni possibili dei puntatori.

## Scanner dei tag e inizializzazione

Due scanner cercano rispettivamente i tag `0x41` e `0x68`. Per avanzare, leggono il tag corrente e chiamano una routine che risolve un indice di **0–127** attraverso una tabella relativa ad `A5`. Due cicli precedenti all'inizializzazione di `A5` consentono di ricostruire i puntatori iniziali. I **128 slot** in questione portano tutti a istruzioni `ILLEGAL` in questa configurazione iniziale.

Due scritture esplicite osservabili collegano `0x04` a una routine che restituisce lunghezza **1** e `0x41` a una routine che restituisce **32**. Tutti i Program Primary iniziano con il tag **`0x08`**. La configurazione che installa il gestore di quel tag resta da trovare. Queste evidenze non dimostrano le lunghezze dei blocchi DSP o una conversione di Filter Coarse.

## Correzione dell'interpretazione della diagnostica

La routine raggiunta dalle chiamate con diagnostica di algoritmo legge il bit **15** di una parola fuori dall'immagine. L'altro helper associato modifica il bit **12** allo stesso indirizzo. Il messaggio è sul percorso che raggiunge il limite del contatore, pari a **1000**. Questo identifica un'attesa su una risorsa esterna all'immagine. L'attribuzione del registro a un componente specifico e il rapporto con i valori DSP rimangono aperti.

## Riproduzione

Il [comando](../../../tools/pc1x_discovery/cpu32_loader_audit.py) riusa la mappa CPU32 e il miner dei preset. Il [modello](../../../tools/pc1x_discovery/cpu32_loader_model.py) interpreta un sottoinsieme di istruzioni in sola lettura, con overlay sintetici per i controlli sui puntatori. Il [tracciatore dei tag](../../../tools/pc1x_discovery/cpu32_tag_frontier.py) segue le istruzioni di avvio e le scritture esplicite alla tabella. Il firmware, gli indirizzi e le tracce di dettaglio restano in locale. Il [riepilogo](loader-summary.json) espone i risultati aggregati.

```sh
python -m tools.pc1x_discovery.cpu32_loader_audit path/to/archive.zip path/to/solar.syx path/to/piano.syx
python -m tools.pc1x_discovery.cpu32_loader_audit path/to/archive.zip path/to/solar.syx path/to/piano.syx --local-output path/outside/git/loader-audit-v1.json
python -m unittest tests.test_pc1x_cpu32_loader tests.test_pc1x_cpu32_followup tests.test_pc1x_cpu32_audit tests.test_pc1x_factory_miner tests.test_pc1x_preset_alignment tests.test_pc1x_firmware_evidence tests.test_pc1x_discovery tests.test_pc1x_semantic tests.test_triage_firmware tests.test_analyze_firmware tests.test_disassemble_candidates -q
python -m unittest discover -s tests -q
```

Sono passati **79 test mirati su 79** e **366 su 367** nella suite completa. L'unico errore è la verifica preesistente delle dipendenze tra code. L'analisi è circoscritta all'OS 2.02 e alle funzioni decodificate. L'allowlist è invariata.
