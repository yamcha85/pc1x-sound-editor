# PC1X-081 — Confronto FRQ con pin corretto (P0)

Owner PC1X Next. Dipendenza: PC1X-080 accepted. Riprendere esclusivamente i confronti non eseguiti del task 080. Il coordinatore ha corretto un proprio refuso nel manifest C-PC1X-067 (d071→d271), verificando il file tramite fetch_file e tutte e cinque le voci dell'albero pubblico Orkid `a8490457e7adaa45a7b7dc976ef63d8abde909f7`. Nessun cambio di versione. Il report 080 resta storico e immutato.

## Input e verifica
Riutilizzare i due file già acquisiti in %LOCALAPPDATA%/Pc1xResearch/PC1X-080. Git blob attesi: krznames.cpp dd3eceb8908f88224c0490e0f500c9a8cde14ca3, krzio_fparam.cpp dc32516d7d9149960e77e7700f58c371d271d084. Entrambi coincidono con gli hash effettivi documentati nel manifest 080. Controllare nuovamente i due hash e, se diverso, stop. Nessun nuovo download necessario. Ledger 060 SHA-256 e9b246faf69668b987731435dd3cbba0167a1542e9a01d443480a8dfdc5bc151 già verificato in 080 (13 Source1 +15 Source2 Max). Riutilizzarlo e le cinque coppie Coarse fissate.

## Obiettivo e criteri
Applicare direttamente le conversioni FRQ dei due sorgenti verificati alle 28 coppie del ledger e alle cinque coppie Coarse, senza rifit e distinguendo i contesti. Contare match/mismatch/UNKNOWN e almeno un controllo negativo code-shift. Se un dato o una conversione non è applicabile, documentare la ragione; non attribuire compatibilità PC1X. Nessun replay geometrico, nuova acquisizione, ricerca di altri modelli, hardware, MIDI, scrittura, promozione, app o serializer. Non copiare sorgenti/tabelle nel repository; eventuale script originale parametrico rispetto ai file locali, report solo aggregato. Nessun nuovo task autonomo.

REPORT.md + manifest.json in coordination/results/PC1X-081, hash e conteggi per contesto, controllo negativo, singolo limite residuo. Eseguire i controlli strettamente pertinenti e il gate unico `python tools/run_task_checks.py --base <SHA-inizio-task>`. NO-GO valido. Stop.