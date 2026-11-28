# PC1X-099 — Handoff digitale del primo timbro originale (3/3, P0)

Owner PC1X Next. Dipendenza 098 accepted; fissare HEAD effettivo. Baseline piano a1fdf21f022967bd9b447e28a39074c63154e9b3. Obiettivo utente: ricevere un nuovo Program creato dal progetto e suonarlo realmente sulla PC1X. Non usare regolazioni manuali native come scorciatoia. Il risultato finale non è garantito entro tre task: i gate di 071 e le regole AGENTS.md restano obbligatori.

## Precondizioni e passi
1. Esaminare 097/098 e decisione esplicita del coordinatore su evidenze same-OS/Program/layer/algoritmo, relazione sonora, codici ammessi, codec, identità e diff. Se manca anche un solo prerequisito o autorizzazione di generazione, STOP: NO-GO, indicare il singolo blocco o la sessione esplicita H004 necessaria. Non creare un file apparentemente installabile, non sostituire un preset factory e non allargare allowlist.
2. Solo dopo un successivo GO esplicito, con perimetro limitato definito dal coordinatore e backup reale disponibile, preparare localmente un candidato digitale originale secondo la ricetta approvata; verificare frame completo, checksum, diff integrale, tutti i byte fuori perimetro invariati, roundtrip e ripristino. Conservare file, hash e dettagli local_only, mai pubblicarli in Git/release. Nessuna riscrittura del firmware. Non presumere slot disponibile; nessuna sovrascrittura User001 o altri Program importanti. Se il GO non arriva, questo passo non si esegue.
3. Preparare handoff breve per trasferimento tramite percorso già esistente e verificato (PC1X Next o strumento di ricerca solo se espressamente approvato; nessun bypass). Nessuna trasmissione, installazione, salvataggio o prova fisica automatica. Sessione soltanto su richiesta esplicita; confermare modello/OS/device, payload preciso e destinazione sicura, backup e readback; consenso specifico prima di ogni operazione. Volume confortevole. Una sola prova A/B/A' o al massimo due concordate, stop su anomalie, ripristino con consenso. 
4. Successo finale solo quando l'utente ha suonato il candidato digitale e conferma differenza chiaramente udibile e novità per lui; readback/rollback da documentare. Una scheda, un file sintetico o un echo non sono successo musicale. Se non si può consegnare il file reale, dichiarare milestone non raggiunta e non mascherarla con editing manuale. Consegnare lo stato offline e attendere decisione dell'utente senza bloccare la coda.

## Consegna
REPORT.md + manifest.json e DIGITAL-HANDOFF.md in coordination/results/PC1X-099, stato reale READY/PENDING_USER/NO-GO e motivazione. Eventuali file proprietari local_only esclusivamente. Gate unico `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.

## Sospensione
Incarico sospeso su decisione dell'utente del 28 novembre 2026: non perseguire una variante incrementale di Solar Lead. Non eseguire fino a nuova decisione esplicita del coordinatore. Nessun test fisico o trasmissione autorizzati.
