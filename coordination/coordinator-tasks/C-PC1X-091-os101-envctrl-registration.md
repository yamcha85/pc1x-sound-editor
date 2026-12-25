# C-PC1X-091 — Ancorare strutturale del consumer ENVCTRL 0x20 in OS 1.01

## Obiettivo e contesto

Verificare se il codice OS 1.01 contiene una corrispondenza strutturale univoca con il gestore nativo tag 0x20 già delimitato in OS 2.02. PC1X-140 ha esaminato il gestore 2.02; PC1X-153/154 hanno ancorato in 1.01 il writer AmpEnv 0x21, non 0x20. PC1X-166/172 localizzano i byte 0x20 per record ma lasciano esplicitamente non verificato il consumer 1.01.

Il risultato utile è circoscritto alla presenza, registrazione e corrispondenza di codice nel firmware ufficiale. Non dimostra che la routine venga eseguita sullo strumento, semantica, unità, effetto audio, compatibilità completa o scrivibilità.

## Prerequisiti e fonti fissate

- Base task: `7fbbb5e62b50e8cdb9c5a2b42cdf579edbcf6e20`.
- Dipendenze: PC1X-140, PC1X-153, PC1X-154 accepted; C-PC1X-090 done.
- Immagine OS 1.01 PC1X-153: `%LOCALAPPDATA%/Pc1xResearch/PC1X-153/firmware.bin`, SHA-256 `be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`.
- Immagine OS 2.02 PC1X-063: SHA-256 `36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725`.
- Archivio OS 2.02 PC1X-061 usato dal loader verificato: SHA-256 `648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd`.
- Provenance PC1X-064: SHA-256 `58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318`.
- Trace OS 2.02 PC1X-140 `env_native.json`: local-only, SHA-256 `ba4b023bf5faf886671efe06e0b52179e58605e065ac1df07093678e8b80d5a4`; verificatore `env_reader.py`: SHA-256 `8ab07968d788ba63ec50761ed10540cb9d1bbed01a5430921a64e27adcecd8c6`.
- Metodo di ancoraggio OS 1.01 PC1X-153: `verify-anchors.py`, SHA-256 `7e9e03f6193fcbcbbb65982fa5bf09c5ae835e103ee14ea1aa5fe1b0b8adf1f3`.

Tutti i file locali restano `local_only`; il repository conterrà solo script non proprietario e aggregati. Nessun input ulteriore o hardware è necessario.

## Metodo e budget

1. Verificare hash e dimensioni delle fonti fissate prima di analizzare i byte.
2. Dal trace OS 2.02 PC1X-140, ricavare con la progressione del cursore già documentata in PC1X-140 le due istruzioni `move.b (a3)+, d0` che consumano gli offset di tag +3 e +12. Fissare due finestre da 48 byte, 15 istruzioni, una a partire da ciascuna lettura. Dal binding nativo PC1X-064, fissare inoltre una finestra di registrazione da 16 byte/5 istruzioni a partire dalla scrittura del tag 0x20. Confermare le tre firme univoche in OS 2.02 e fissarne localmente lunghezza e hash prima di cercare nell'immagine 1.01; non includere firma, indirizzi o disassembly nei risultati Git.
3. Cercare esclusivamente le tre firme fissate in OS 1.01. Richiedere unicità e allineamento; i controlli di offset +2 e word invertite devono respingere ogni finestra. Le tre corrispondenze devono condividere lo stesso spostamento fra immagini. Da questo ricavare una sola entry candidata e seguirla con il tracer CPU32 già esistente, bound di 256 byte e massimo 80 posizioni statiche distinte, contando l'unione del trace root e delle tre finestre di ancoraggio. Verificare che la progressione del cursore colleghi le letture ai due offset di tag +3/+12 e all'indicizzazione signed osservata nel trace 2.02.
4. Se la firma 2.02 non può essere isolata senza ambiguità, la corrispondenza 1.01 è multipla, manca il legame registrazione→target, la root è ambigua o il trace supera il budget: STOP/NO-GO. Non cercare pattern alternativi, non inferire dalla sola somiglianza o dal tag 0x21.

## Criteri e limiti

- `GO_STRUCTURAL_OS101_MATCH` solo se le due letture candidate e la registrazione del tag sono ancorate univocamente, condividono la stessa traslazione, e la root candidata 1.01 ripete il collegamento statico cursor→offset→lookup entro il budget e con controlli negativi discriminanti.
- Anche con GO: riportare solo corrispondenza strutturale di codice/registrazione. PC1X-158 non ha ancorato il boot entry 1.01; non dichiarare esecuzione o consumer runtime attivo.
- Il codice PC1X-140 è OS 2.02. Non trasferire semantica PC2/OS2.02, unità, dominio o scrivibilità a OS 1.01.
- Nessun replay, disassembly esteso, modifica firmware, raw in Git, hardware, MIDI, audio, installazione o allowlist.
- Budget: una sola selezione firme dal trace già verificato, una ricerca delimitata, un passaggio di correzione. Nessun filone successivo.

## Consegna

`coordination/coordinator-results/C-PC1X-091/{audit_envctrl_os101.py,REPORT.md,manifest.json}`. Lo script deve fallire chiuso su hash, unicità, bounds o controlli negativi; emettere solo conteggi aggregati. Eseguire i test sintetici mirati e il gate `python tools/run_task_checks.py --base 7fbbb5e62b50e8cdb9c5a2b42cdf579edbcf6e20` dopo il commit sorgente. Dichiarare self-review, non indipendente, e ogni controllo non eseguito.
