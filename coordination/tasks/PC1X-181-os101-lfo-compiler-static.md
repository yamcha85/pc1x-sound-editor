# PC1X-181 — Audit statico del compilatore LFO1 in PC1X OS 1.01

Owner PC1X Next · Priorità P1. Base/task start `52066e78403ade1c340223d01c143a38b05c535f`; branch `codex/pc1x-181-os101-lfo-compiler-static`. Dipendenze già accepted: PC1X-128 (compilatore LFO OS 2.02), PC1X-153 (immagine ufficiale OS 1.01 e ancore statiche), PC1X-169 (modello numerico delimitato LFO/FUN). La scheda non riapre PC1X-098/099 né la milestone Solar Lead.

## Obiettivo e ipotesi preregistrate

Verificare, con sola analisi statica di immagini firmware ufficiali già pinned, se il percorso LFO1 Phase→Shape 20 provato nel compilatore PC1X OS 2.02 abbia un corrispondente univoco nell’immagine OS 1.01. Impatto atteso: ridurre l’incertezza sul compilatore per due ID raw già presenti nei report PC1X-164; non prova l’effetto sonoro, il runtime, la compatibilità dello strumento o la scrivibilità. Shape 21 e gli altri codici restano fuori ambito.

- **H1:** un percorso statico univoco legge Phase e Shape dai byte `+5/+6` del tag compatto `0x14`; per Shape 20, applica la trasformazione di Phase e invia i risultati a celle compilate distinguibili, coerenti con il grafo OS 2.02 di PC1X-128.
- **H0:** il percorso è assente, ambiguo o strutturalmente diverso; oppure l’evidenza non collega tutti gli archi. Il risultato è NO-GO/UNKNOWN, non una conferma per analogia.

## Input e metodo delimitato

- Riutilizzare esclusivamente gli input locali PC1X-153 (immagine OS 1.01, SHA `be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`; archivio ufficiale già verificato), PC1X-063 (immagine OS 2.02, SHA `36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725`) e PC1X-128 (evidenza OS 2.02, manifest/hash già fissati). Nessun download o nuovo Program.
- Verificare hash e dimensioni prima e dopo l’analisi. Usare il decoder statico 68k già disponibile; cercare prima gli anchor OS 2.02 e poi confrontare istruzioni, riferimenti, branch e data-flow nell’immagine 1.01. Una sequenza byte uguale da sola non basta.
- Tracciare solo due radici pertinenti: handler LFO1 e routine selezionata per Shape 20. Verificare gli accessi ai due byte del tag `0x14`, la trasformazione di Phase, il dispatch del codice raw 20 e le destinazioni compilate. Registrare controlli negativi per offset adiacenti e ricerca spostata/invertita, senza attribuire significato ad altri tag o campi.
- Budget: una sola ricerca mirata, massimo due radici candidate e 80 istruzioni decodificate totali per immagine; nessun tracing oltre le destinazioni pertinenti, nessun replay o esecuzione del firmware. Fermarsi appena un arco è ambiguo o il budget termina. Un risultato negativo è una consegna valida.

## Gate e limiti

GO statico solo per Phase e Shape raw 20 se input pinned, anchor univoci, data-flow completo e controlli negativi passano entro budget. Anche con GO: riportare soltanto compilazione statica OS 1.01 per questo contesto; Shape 21/altri codici, predizioni runtime, resa sonora, unità, dominio legale, PC1X installata e capability di editing restano UNKNOWN. Nessuna modifica all’allowlist, inspector o UI, nessun writer/serializer, payload installabile, replay dinamico, emulator/device, MIDI/SysEx, installazione o prova fisica. PC1X-054 resta separato e blocked.

Conservare trace, indirizzi, byte e dati derivati dettagliati solo in `%LOCALAPPDATA%/Pc1xResearch/PC1X-181`. Git contiene report aggregato non reversibile, eventuale validatore con fixture sintetiche e manifest; mai immagini firmware, trace raw, Program, firme o dump proprietari. Eseguire `python tools/run_task_checks.py --base 52066e78403ade1c340223d01c143a38b05c535f`; registrare SHA, gate, skip e limiti. Self-review distinta da review indipendente.
