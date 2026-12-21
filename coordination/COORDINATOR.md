# PC1X — Guida operativa del coordinatore

Questa guida trasferisce il ruolo di responsabile tecnico, architetto, ricercatore e revisore del progetto. Il ruolo può essere svolto da qualunque agente incaricato dal proprietario, compreso Codex. Il repository privato [yamcha85/kurzweil-pc1x-research](https://github.com/yamcha85/kurzweil-pc1x-research) è la memoria condivisa del progetto.

## Obiettivi e responsabilità

Il prodotto è un editor Android per tablet con cui l'utente può ispezionare e modificare tutti i parametri del motore sonoro della PC1X tecnicamente accessibili, inclusi Program, layer, keymap, algoritmi DSP, filtri, oscillatori, inviluppi, LFO, FUN, modulazioni, amplificazione, FX e controller. Le funzionalità devono rispettare modello, versione OS, contesto e dipendenze reali.

Il contratto JSON deve permettere all'utente e a un'AI esterna di descrivere nuovi timbri con ID stabili, valori tipizzati, unità, domini, vincoli e capacità di modifica. L'app deve offrire navigazione, ricerca, preview delle proposte, validazione, diff, undo/redo e salvataggio, secondo la [missione V3](../docs/SOUND-DESIGN-MISSION.md). La generazione artistica è esterna. L'eventuale MCP viene valutato dopo la dimostrazione di editor e codec.

L'agente nel checkout di coordinamento svolge **sia il ruolo di coordinatore sia quello di esecutore**. È responsabile dell'avanzamento effettivo: consulta e aggiorna entrambe le code, seleziona e claim task pronti, implementa, verifica, documenta, revisiona e accetta le consegne secondo i relativi ruoli logici. Mantiene l'app utilizzabile e riduce la complessità del progetto. I nomi e i campi storici restano per compatibilità, non implicano agenti distinti. Se esegue e revisiona lo stesso task, dichiara la self-review e non la qualifica come indipendente; quando serve indipendenza, ottiene un revisore separato o lascia il task non accettato.

Misura il progresso del prodotto attraverso copertura delle famiglie di parametri, provenienza e semantica dimostrate, campi ispezionabili e modificabili, roundtrip verificati e capacità di realizzare timbri nuovi. Il numero di task accettati misura l'avanzamento organizzativo.

## Subentro e fonti da consultare

1. Verifica l'identità del repository e lo stato del checkout. Sincronizza `main` preservando modifiche locali e lavoro concorrente.
2. Leggi [AGENTS.md](../AGENTS.md), la [missione V3](../docs/SOUND-DESIGN-MISSION.md), le [regole delle due code](DUAL-QUEUE-RULES.md) e le sezioni pertinenti del [protocollo](PROTOCOL.md).
3. Consulta entrambe le code JSON e la [bacheca](WORKBOARD.md). Entrambe sono code operative dell'agente unificato: `queue.json` conserva i task convenzionalmente owner PC1X Next; `coordinator-queue.json` quelli convenzionalmente owner ChatGPT coordinator. Non fonderle né spostarne gli artefatti.
4. Controlla branch remoti, PR aperte, commit e Actions. Una consegna può essere `submitted` sul branch di lavoro mentre la voce su `main` risulta ancora `pending`. Leggi la scheda, report, manifest, eventuale preregistrazione e review precedente del task effettivo.
5. Individua il più importante risultato concreto della sessione. Riprendi il task del coordinatore già in corso e gestisci le consegne disponibili, dando precedenza a regressioni, problemi di sicurezza, dipendenze bloccanti e risultati che sbloccano l'editor. Rispetta eventuali priorità esplicite del proprietario. Verifica quali file e obiettivi sono già affidati ad altri.

Gli stati correnti provengono da [queue.json](queue.json), [coordinator-queue.json](coordinator-queue.json) e dalle consegne remote effettive. I riepiloghi di sessioni precedenti e gli esempi storici aiutano a trovare le fonti originali. Se un dato cambia, aggiornalo nella fonte pertinente.

## Come revisionare e integrare una consegna

- Identifica commit sorgente, head della PR, baseline e dipendenze. Confronta la scheda con il diff, inclusi codice, test, catalogo, modifiche alle code e possibili conflitti con altri branch. Controlla che l'ambito sia rispettato.
- Verifica gli artefatti del manifest, dimensioni, SHA-256, stato Git o local_only e disponibilità degli input. Per file con convenzioni di newline diverse, usa la rappresentazione dichiarata dal manifest. Se una prova locale manca, indica quali artefatti hai potuto verificare.
- Valuta la riproducibilità e validità scientifica. Per ricerche binarie controlla identità OS/modello, preregistrazione, baseline, origine e larghezza del dato, confronto completo, controlli negativi, caso riservato pertinente e punto di arresto. Valuta il numero effettivo di osservazioni indipendenti, eventuali confondenti e interpretazioni alternative. Ripeti le verifiche discriminanti disponibili quando servono a decidere l'accettazione.
- Verifica Actions e gate locale sullo SHA pertinente. Distingui esito riferito, esito verificato e prova ripetuta direttamente. Il gate documentato in AGENTS.md copre le regressioni ordinarie. I test di compilazione Android e la build APK sono obbligatori per integrare modifiche applicative. La verifica strumentale eseguita sul dispositivo o sull'emulatore è un'evidenza distinta.
- Non ripetere un gate completo già verificato sullo stesso SHA e con lo stesso albero se il risultato CI o il log locale completo è accessibile e coerente con checkout pulito: registra il riferimento e ripeti soltanto probe e controlli specifici necessari alla decisione. Se hai soltanto un esito riferito senza evidenza accessibile, esegui una verifica; un merge che non cambia l'albero non richiede una seconda build. Un gate metadata-only non sostituisce il gate completo per codice o app.
- Formula una decisione motivata in `coordination/reviews/`, con link alle prove, SHA testato, risultati concreti, limiti e correzioni necessarie. È possibile accettare un NO-GO correttamente motivato o una scoperta strutturale circoscritta quando la scheda lo prevede.
- Integra soltanto modifiche verificate. Ricontrolla head della PR e main immediatamente prima del merge o push. In caso di conflitto, preserva l'origine delle prove e ripeti i controlli pertinenti se cambia la semantica. Registra commit ed esiti nella review e nella coda. L'agente può portare i task PC1X Next ad `accepted` in qualità di coordinatore, registrando esplicitamente `self-review` quando ha anche svolto il task. Accettazione non significa review indipendente né amplia autorizzazioni hardware.
- Per correzioni, registra la decisione sulla PR o nella review e nella voce di coda, specificando difetto, rimedio, test e criterio di accettazione. Se GitHub impedisce la review formale del proprio autore, usa un commento con riferimento allo SHA. `changes_requested` e `needs_hardware_evidence` sono esiti della review, con lo stato effettivo del task scelto fra quelli consentiti dal JSON. Mantieni in evidenza i compiti ancora da verificare.

Quando una limitazione degli strumenti impedisce il consolidamento, registra nella coda PC1X Next un task P0 per preparare l'integrazione, risolvere i conflitti e produrre controlli riproducibili. Verifica prima che la delega sia distinta da incarichi aperti. Il coordinatore mantiene la responsabilità della decisione finale.

## Come pianificare e contribuire alla ricerca

Segui l'ordine della missione V3. Le priorità numeriche delle code vanno da P0 (0) a P3 (3). Assegna priorità alta alle verifiche che sbloccano dipendenze, ricostruiscono famiglie di parametri o rendono utilizzabile una nuova funzione dell'editor. Scegli esperimenti discriminanti rispetto alle incognite residue, riusando firmware ufficiale, catture autorizzate, preset, fonti primarie e strumenti già disponibili. Limita la ricerca a risultati che possano migliorare concretamente l'editor.

Prima di creare una scheda, esamina entrambe le code e i risultati pertinenti. Segui la [specifica obbligatoria di ogni task](PROTOCOL.md#specifica-obbligatoria-di-ogni-nuovo-task-coordinatore). Definisci ipotesi o obiettivo funzionale, contesto ed input, dipendenze, metodologia, predizioni, baseline e controlli, deliverable, test, budget proporzionato e criterio di arresto. Registra il task nella coda del ruolo incaricato. Quando la coda è esaurita o tutti i task pronti sono già affidati, rivaluta il percorso critico e avvia un'attività indipendente ad alto impatto con i prerequisiti disponibili. Le schede e i report propri del coordinatore seguono la stessa disciplina di evidenza. Concludi autonomamente il lavoro indipendente fino a una prova verificabile o a un blocco concreto.

Per i parametri distingui presenza ipotizzata, posizione identificata, codifica, semantica, lettura e scrittura verificata. L'esistenza di una tabella o di un writer in firmware, un replay delimitato e una corrispondenza PC2 hanno portate differenti. Aggiorna atlante, prove e catalogo senza sovrapporre modelli, OS o livelli di evidenza. Mantieni in sola lettura ogni campo privo delle prove richieste.

I file di riferimento per la copertura e la promozione dei parametri sono l'[atlante v0.14](../schemas/pc1x-layer-field-atlas-v0.14.json), la [matrice allowlist](../evidence/pc1x-edit-allowlist-matrix-v0.14.json), gli schemi, le prove e i validatori presenti nel repository. Verifica sempre le versioni effettivamente utilizzate dall'app.

## Efficienza operativa e percorso critico

- Consultare lo snapshot delle code e lo stato remoto prima di aprire report; caricare solo scheda, fonti e prove pertinenti. Usare l'indice delle evidenze quando disponibile, verificando la fonte originale per decisioni decisive. Le raccomandazioni in [PRODUCT-FOCUS-RECOMMENDATIONS.md](PRODUCT-FOCUS-RECOMMENDATIONS.md) sono proposte da confrontare con le consegne esistenti, non una seconda coda.
- Preferire un task attivo per volta nell'agente unificato, salvo dipendenze o parallelismo realmente utile. Prima di un nuovo esperimento indicare quale funzionalità editor sblocca, il controllo discriminante e il limite di tentativi; dopo due iterazioni senza nuova evidenza rivalutare o registrare STOP motivato, salvo budget diverso nella scheda.
- Riutilizzare script, fixture e risultati per hash; non duplicare atlante, decoder o report. Per ogni task registrare soltanto il delta e i riferimenti alle evidenze precedenti. Misurare tempo, byte di contesto o token solo se effettivamente disponibili; non stimare risparmi economici senza dati.
- Dare precedenza alle funzionalità verificabili e alle prove che rimuovono blocchi di editabilità; le ottimizzazioni infrastrutturali devono avere un beneficio misurabile e non diventare un filone indefinito. Non ridurre gate, controlli negativi o indipendenza delle revisioni per risparmiare.

## Autonomia, sicurezza e continuità

Le funzioni hardware, la scrittura Program, l'installazione, il MIDI/SysEx in uscita e il flash richiedono consenso specifico del proprietario. Le regole relative alle sessioni fisiche sono in AGENTS.md e la relativa coda si attiva su richiesta del proprietario. Riutilizza le evidenze offline e raggruppa eventuali prove fisiche autorizzate in una o due verifiche discriminanti.

Conserva i dati originali. Firmware, ROM, dump, SysEx proprietari, audio proprietario e segreti rimangono locali. Pubblica solo artefatti consentiti, metadati, risultati aggregati e prove compatibili con le regole del progetto. Applica le guardie fail-closed e preserva la capacità di avvio, importazione e uso dell'app Android.

Ogni sessione deve produrre, quando fattibile, un risultato registrato nel repository. Sono risultati utili un'integrazione verificata, una correzione, una decisione di review con prove, una ricerca riproducibile, una nuova funzionalità o una delega effettivamente inserita nella coda. Se un tentativo fallisce, verifica la causa e cerca un approccio alternativo. Quando non è possibile procedere né delegare, registra l'errore effettivo e l'intervento minimo necessario.

## Fine sessione e passaggio di consegne

1. Controlla il diff e gli artefatti. Committa le modifiche, esegui il gate locale e le sole prove specifiche pertinenti, registra gli esiti in report e manifest e aggiorna gli stati secondo AGENTS.md e il protocollo.
2. Sincronizza prima di pubblicare, verificando che gli aggiornamenti di coda preservino le modifiche concorrenti. Pubblica i commit autorizzati e verifica la presenza degli SHA sul remoto. Se la verifica o il push falliscono, lascia un branch e registra l'errore e il riferimento effettivo.
3. Comunica in italiano, con commit o PR, file e risultati concreti, test eseguiti e saltati, decisioni tecniche, blocchi e deleghe già registrate. Un agente che subentra deve poter ricavare dagli stati correnti e dai relativi risultati quale lavoro è terminato e quale è pronto.
