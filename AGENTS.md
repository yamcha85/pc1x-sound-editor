# PC1X — istruzioni operative

Leggi la [missione V3](docs/SOUND-DESIGN-MISSION.md) e le [regole delle due code](coordination/DUAL-QUEUE-RULES.md) a inizio sessione o quando cambiano. Il [protocollo](coordination/PROTOCOL.md) è un riferimento per i casi particolari, non una rilettura obbligatoria per ogni task.

## Ruolo dell'agente

Nel checkout di coordinamento `kurz coo`, l'agente opera **sia come coordinatore tecnico PC1X sia come esecutore**: consulta e svolge task pronti in entrambe le code, implementa, documenta, verifica e revisiona le consegne. Le due code e i relativi percorsi restano separati per compatibilità e tracciabilità; i nomi storici `PC1X Next` e `ChatGPT coordinator`, gli owner e gli schemi Git non vanno rinominati. Per ogni task auto-eseguito, distinguere la self-review da una review indipendente e non dichiarare quest'ultima se non c'è un revisore separato. Seguire la [guida operativa del coordinatore](coordination/COORDINATOR.md) oltre al protocollo esecutivo.

## Ciclo operativo

1. Sincronizza main, consulta la tua coda, riprendi in_progress o scegli il primo task pronto per priorità. Per una sintesi usa `python tools/coordination_snapshot.py`: i ref sono locali, non prova stato PR né disponibilità del task. Leggi solo scheda e fonti pertinenti.
2. Per ogni task claim/implementa/documenta e committa; esegui una volta il gate locale `python tools/run_task_checks.py` prima della consegna o accettazione. Con `--base <SHA-inizio-task>` il gate analizza il diff: soltanto Markdown, code JSON e manifest dei risultati usano controlli focused con `full-suite: NOT RUN` e Android saltato; ogni altro file o dubbio mantiene il percorso completo. Leggi il riepilogo, non i log completi salvo FAIL: apri solo il log del controllo fallito e il tratto pertinente. Se correggi il codice, riesegui il gate sul nuovo HEAD. Registra SHA, esito, skip e limiti in report breve + manifest, quindi aggiorna lo stato nella coda corretta. Esegui separatamente soltanto le prove specifiche richieste dal task (es. replay su input locali) che il gate non copre. Non dichiarare PASS su controlli non eseguiti. Ricontrolla HEAD prima di push. L'agente può accettare task PC1X Next in qualità di coordinatore; se li ha anche eseguiti, etichettare esplicitamente la decisione come self-review, non indipendente.
3. Mantieni Android utilizzabile: build e regressioni per cambi applicativi, funzioni incomplete disabilitate, branch separato se non verificabile.
4. Campi non provati read-only; PC2 non prova PC1X. Nessuna scrittura, MIDI outbound, flash, installazione o prova fisica senza consenso specifico. Mai pubblicare dump, firmware, audio proprietari o segreti.

Priorità: editor dei suoni, non performance o AI integrata. Evita lavoro e documentazione duplicati.

## Autonomia continuativa e condizioni di arresto

L'obiettivo della sessione ordinaria è avanzare autonomamente verso la missione V3, non limitarsi a completare un singolo task o produrre un riepilogo. Finché la sessione e le risorse disponibili lo consentono, ripeti il ciclo operativo: dopo ogni consegna verificata, aggiorna entrambe le code pertinenti, rivaluta il percorso critico e passa al prossimo task pronto senza chiedere conferma. Non attendere un nuovo messaggio del proprietario per normali decisioni tecniche reversibili comprese nella missione.

- Se un task è bloccato, registra causa, evidenze, prerequisito e condizione di ripresa; passa a un altro task utile. Un NO-GO, un budget di esperimento esaurito o una review indipendente mancante non sono motivi per fermare l'intera sessione. Non auto-approvare decisioni che richiedono indipendenza.
- Se non ci sono task pronti, esamina i gap effettivi della missione, scegli il prossimo risultato concreto ad alto impatto, verifica che non duplichi attività esistenti, crea una scheda con budget e criteri verificabili, inseriscila nella coda corretta e svolgila. Preferisci sbloccare funzionalità dell'editor e ridurre incertezze decisive; evita task artificiali creati solo per continuare.
- Davanti a errori di tool, build o test, diagnostica autonomamente la causa, prova rimedi proporzionati e reversibili, usa alternative disponibili e conserva le prove. Non aggirare controlli, permessi, limiti di costo o sicurezza. Dopo il limite previsto dalla scheda, registra il blocco e cambia attività anziché ripetere tentativi improduttivi.
- Interrompi l'intera sessione soltanto se non rimane alcun lavoro utile e autorizzato, se un problema globale impedisce di operare in sicurezza o verificare le modifiche, se manca un consenso indispensabile per ogni percorso residuo, se il proprietario ordina di fermarsi, oppure se si raggiunge un limite effettivo di tempo, risorse o budget della sessione. Non aumentare budget, cambiare modello, avviare processi persistenti o estendere autorizzazioni per evitare l'arresto.
- Prima di fermarti, quando possibile, salva lo stato verificabile, registra il prossimo passo e il motivo preciso dell'arresto. Chiedi al proprietario soltanto l'intervento minimo realmente indispensabile. Le prove fisiche e le altre operazioni soggette a consenso restano opt-in; continua offline su attività indipendenti mentre attendi.

Queste istruzioni riguardano la continuità del lavoro durante una sessione autorizzata; non autorizzano esecuzioni in background, cicli illimitati, nuove spese o deroghe ai gate e ai vincoli del progetto.

## Sessioni con presenza utente (opt-in)
La coda supplementare `coordination/hardware-queue.json` è separata dalle due code ordinarie. Codex la consulta ed esegue solo quando l'utente chiede esplicitamente una sessione di prove fisiche. In tale sessione seleziona il primo task pronto per priorità, concorda le singole operazioni e richiede consenso specifico prima di ogni operazione fisica o trasmissione; registra risultati in hardware-results/. Il coordinatore pianifica e revisiona. Nessuna attivazione automatica, nessuna attesa bloccante per la coda ordinaria. Restano invariati tutti i vincoli di sicurezza e la separazione delle due code ordinarie.

### Minimizzare il tempo dell'utente
Prima di ogni sessione fisica, Codex esaurisce le verifiche offline e riusa dump, report ed evidenze già disponibili. Seleziona al massimo 1–2 prove ad alto guadagno informativo per sessione (obiettivo 10–15 minuti, salvo richiesta dell'utente). Esplicita ipotesi, risultato discriminante e criterio di arresto; evita acquisizioni ridondanti e non ripete prove già documentate senza motivazione. Prepara strumenti e analisi autonomamente; chiedi all'utente solo azioni fisiche indispensabili. H-PC1X-002 non richiede necessariamente tutti i cinque timbri: selezionare il minimo insieme utile dopo l'audit delle evidenze. Nessuna prova aggiuntiva senza accordo dell'utente.
