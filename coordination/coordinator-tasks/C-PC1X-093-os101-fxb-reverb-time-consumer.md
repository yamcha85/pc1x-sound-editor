# C-PC1X-093 — Consumer statico OS 1.01 del candidato Reverb Time `body+60`

Owner ChatGPT coordinator · Priorità P1. Base/task start `dbd71c3c3590390d248c2291c43afa82482013a9`; branch `coordinator/c-pc1x-093-os101-fxb-reverb-time-consumer`. Dipendenze accepted: PC1X-153 (immagine ufficiale OS 1.01 e ancore strutturali circoscritte), PC1X-159 (punti Reverb Time dichiarati nel solo contesto FX-B 18) e C-PC1X-091 done (NO-GO per il consumer ENVCTRL 0x20; la radice irrisolta non va riaperta).

## Domanda, impatto e ipotesi

Determinare se nell’immagine ufficiale PC1X OS 1.01 esista un percorso statico **univoco e indipendentemente ancorato** dal byte Program-common candidato `body+60` a un consumer specifico del parametro nel contesto FX-B 18, con conversione/lookup verificabile. Un GO potrebbe restringere il gap read-only del Reverb Time; non dimostrerebbe esecuzione runtime, OS installato, unità sonore o scrivibilità.

- **H1:** un root distinto e fissato da un riferimento strutturale indipendente collega la base del Program-common al load di `+60`, al contesto FX-B 18 e a un consumer/conversione univoci; i controlli negativi passano entro budget.
- **H0:** nessun root pertinente, link indiretto non risolto, consumer non specifico, più candidati equivalenti o budget raggiunto. Terminare con NO-GO/UNKNOWN, senza estendere la ricerca.

I valori 5/14/20/27 e le unità 1.0/1.9/3.0/5.0 s provengono dal singolo contesto dichiarato PC1X-159: sono puntatori di ricerca, non holdout indipendenti né prova automatica del consumer.

## Input e limiti di provenienza

- Riutilizzare l’immagine ufficiale PC1X OS 1.01 locale fissata da PC1X-153 (`firmware.bin`, SHA-256 `be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`, 1.769.472 byte) e il suo verificatore di ancore. Hash/dimensioni prima e dopo; nessun download.
- Usare soltanto la descrizione e i riferimenti in `coordination/results/PC1X-159/REPORT.md` e `evidence/pc1x-program-common-fx-observed.json`. Non leggere né processare catture locali PC1X-159/152.
- PC1X-153 prova ancore per famiglia 133 e writer tag 0x21, non per il consumer FX: non trattarle come link già dimostrato. Non riusare o ampliare il root fallito di C-PC1X-091, né la radice LFO di PC1X-181/182.
- Dati dettagliati (indirizzi, byte, disassembly, firme, mappe) esclusivamente `%LOCALAPPDATA%/Pc1xResearch/C-PC1X-093/`. Git contiene solo esiti aggregati non reversibili e manifest.

## Metodo preregistrato e budget

1. Verificare hash/size dell’immagine e disponibilità del Capstone già configurato; registrare solo PASS/FAIL aggregati.
2. Eseguire una sola scansione di triage per forme d’accesso diretto compatibili con displacement `+60`. Non disassemblare l’intera immagine. Conservare i dettagli solo localmente.
3. Considerare al massimo due root, e solo se ciascuno ha un legame statico indipendente con la base del Program-common. Tracciare solo gli archi necessari: base/dato → load `+60` → selezione o guardia FX-B 18 → consumer/lookup. La costante 60 isolata, un pattern di byte o il solo ID 18 non sono un ancoraggio.
4. Limite massimo: 80 istruzioni statiche distinte aggregate sui due root per l’immagine OS 1.01, finestra locale massima 256 byte per root e un solo passaggio di conferma. Fermarsi appena il root è ambiguo, il data-flow indiretto non è risolto o i controlli non distinguono il consumer.
5. Controlli negativi preregistrati: displacement adiacenti `+59` e `+61`, base/puntatore traslato di due byte e percorso FX-B non corrispondente a 18 se disponibile nello stesso root. Nessuna ricerca di pattern alternativi dopo il primo STOP.

## Accettazione, arresto e sicurezza

- GO soltanto per la relazione statica precisa che soddisfa H1; distinguere accesso al dato, branch di contesto e consumo/conversione. Non derivare un dominio generale dai quattro punti PC1X-159.
- NO-GO è consegna valida se manca un root indipendente o l’arco è ambiguo. Non aumentare budget, cambiare parametro, cercare altre tabelle o attribuire semantica per analogia PC2/OS 2.02.
- Nessun firmware eseguito/replay, Program modificato, payload, allowlist, UI, codec, writer, SysEx/MIDI, installazione, emulator/device o prova fisica. PC1X-054 resta blocked e PC1X-098/099/070 sospesi.
- Report e manifest in `coordination/coordinator-results/C-PC1X-093/`; distinguere prova ripetuta, esito gate e dettagli local-only. Validare gli input hash prima/dopo e fare il gate locale sul diff effettivo. Accettazione come self-review, non indipendente, salvo revisore separato.

## Gap residuo

Anche un GO statico non attesta firmware eseguito sullo strumento, contesto Program autenticato, comportamento acustico, unità/scala oltre le associazioni dichiarate, scrivibilità o capability. L’editing rimane disabilitato.
