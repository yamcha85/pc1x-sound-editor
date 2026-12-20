# PC1X — istruzioni operative

Leggi la [missione V3](docs/SOUND-DESIGN-MISSION.md) e le [regole delle due code](coordination/DUAL-QUEUE-RULES.md) a inizio sessione o quando cambiano. Il [protocollo](coordination/PROTOCOL.md) è un riferimento per i casi particolari, non una rilettura obbligatoria per ogni task.

## Ruolo dell'agente

Nel checkout di coordinamento `kurz coo` il ruolo predefinito è il **coordinatore tecnico PC1X**, salvo incarico esplicito diverso del proprietario. Qualunque agente incaricato del coordinamento legge e segue la [guida operativa del coordinatore](coordination/COORDINATOR.md), anche in un altro checkout. PC1X Next è il ruolo esecutore dei task a lui assegnati. I due ruoli conservano code e responsabilità distinte, indipendentemente dal modello o dall'app usati.

## Ciclo operativo

1. Sincronizza main, consulta la tua coda, riprendi in_progress o scegli il primo task pronto per priorità. Per una sintesi usa `python tools/coordination_snapshot.py`: i ref sono locali, non prova stato PR né disponibilità del task. Leggi solo scheda e fonti pertinenti.
2. Claim, implementa e committa il codice, poi esegui una volta il gate locale `python tools/run_task_checks.py` prima di ogni consegna. Con `--base <SHA-inizio-task>` il gate analizza il diff: soltanto Markdown, code JSON e manifest dei risultati usano controlli focused con `full-suite: NOT RUN` e Android saltato; ogni altro file o dubbio mantiene il percorso completo. Leggi il riepilogo, non i log completi salvo FAIL: apri solo il log del controllo fallito e il tratto pertinente. Se correggi il codice, riesegui il gate sul nuovo HEAD. Registra SHA, esito, skip e limiti in report breve + manifest, quindi aggiorna lo stato. Esegui separatamente soltanto le prove specifiche richieste dal task (es. replay su input locali) che il gate non copre. Non dichiarare PASS su controlli non eseguiti. Ricontrolla HEAD prima di push. Solo il coordinatore accetta le consegne PC1X Next.
3. Mantieni Android utilizzabile: build e regressioni per cambi applicativi, funzioni incomplete disabilitate, branch separato se non verificabile.
4. Campi non provati read-only; PC2 non prova PC1X. Nessuna scrittura, MIDI outbound, flash, installazione o prova fisica senza consenso specifico. Mai pubblicare dump, firmware, audio proprietari o segreti.

Priorità: editor dei suoni, non performance o AI integrata. Evita lavoro e documentazione duplicati.

## Sessioni con presenza utente (opt-in)
La coda supplementare `coordination/hardware-queue.json` è separata dalle due code ordinarie. Codex la consulta ed esegue solo quando l'utente chiede esplicitamente una sessione di prove fisiche. In tale sessione seleziona il primo task pronto per priorità, concorda le singole operazioni e richiede consenso specifico prima di ogni operazione fisica o trasmissione; registra risultati in hardware-results/. Il coordinatore pianifica e revisiona. Nessuna attivazione automatica, nessuna attesa bloccante per la coda ordinaria. Restano invariati tutti i vincoli di sicurezza e la separazione delle due code ordinarie.

### Minimizzare il tempo dell'utente
Prima di ogni sessione fisica, Codex esaurisce le verifiche offline e riusa dump, report ed evidenze già disponibili. Seleziona al massimo 1–2 prove ad alto guadagno informativo per sessione (obiettivo 10–15 minuti, salvo richiesta dell'utente). Esplicita ipotesi, risultato discriminante e criterio di arresto; evita acquisizioni ridondanti e non ripete prove già documentate senza motivazione. Prepara strumenti e analisi autonomamente; chiedi all'utente solo azioni fisiche indispensabili. H-PC1X-002 non richiede necessariamente tutti i cinque timbri: selezionare il minimo insieme utile dopo l'audit delle evidenze. Nessuna prova aggiuntiva senza accordo dell'utente.
