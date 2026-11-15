# PRIORITÀ MASSIMA PER TUTTI GLI AGENTI — PC1X SOUND CREATOR

**Leggere subito [la missione ufficiale](docs/SOUND-DESIGN-MISSION.md) e [la governance delle due code](coordination/DUAL-QUEUE-RULES.md).** L'utente vuole creare **qualunque tipo di suono** a partire da un riferimento musicale, artistico o testuale arbitrario (Rudess era solo un esempio), sfruttando **i parametri del motore sonoro interno PC1X** e verificando l'effetto musicale. Un editor generico e un controller MIDI sono mezzi, non il risultato.

**PC1X Next / Codex** lavora ESCLUSIVAMENTE su `coordination/queue.json`; non può eseguire, reclamare, modificare o aggiornare la coda `coordination/coordinator-queue.json` né task/report `C-PC1X-*`. Può leggerli per contesto. **ChatGPT coordinatore** lavora autonomamente sulla coda separata e assegna a Codex i soli lavori che richiedono desktop, codice locale, GUI PC2, emulator o fixture autorizzate. Il coordinatore revisiona i risultati Codex.

Nessuna promessa di suoni impossibili; 56 campi **candidati** non sono 56 parametri editabili. Nessun MIDI/SysEx outbound o prova hardware senza autorizzazione specifica.

---

# PC1X — istruzioni per gli agenti

Questo file è il punto di ingresso per **PC1X Next** e per qualunque agente che apra questo repository. È pensato per essere letto automaticamente da agenti di coding compatibili con `AGENTS.md`, oppure esplicitamente su richiesta.

**Comando operativo dell'utente: «lavora»** (o «continua su PC1X»).

**Obiettivo finale vincolante:** app per TABLET ANDROID, non Windows. Viewer Python/Tkinter solo laboratorio temporaneo. Leggere docs/android-tablet-target.md e il task PC1X-010 per UX touch e architettura Android autonoma.

**App Android canonica:** `android/` contiene il progetto PC1X Next dell'utente, package `it.giuseppe.pc1xcontrol`, installato sul tablet. È l'unica app Android mantenuta qui; il precedente prototipo sintetico resta consultabile nella cronologia Git. Tutte le nuove funzioni devono preservare l'app esistente. I dump e le fixture SysEx reali restano locali, esclusi da Git; i test che ne dipendono sono esplicitamente saltati quando non disponibili. Verificare prima di ogni installazione il dispositivo e non inviare MIDI/SysEx senza autorizzazione specifica.


1. Apri il repository `yamcha85/kurzweil-pc1x-research` e sincronizza il ramo `main`.
2. Leggi **[coordination/PROTOCOL.md](coordination/PROTOCOL.md)** e **[coordination/queue.json](coordination/queue.json)**, poi il file `task_file` del primo task eseguibile per priorità.
3. Se sei **PC1X Next** e disponi di accesso in scrittura: dichiara `in_progress`, esegui il task offline, carica report ed evidenze nelle cartelle indicate, imposta `submitted` o `blocked` e fai commit/push. Ripeti con il task pronto successivo, nei limiti della sessione corrente.
4. Se un'attività è **submitted**, non riscriverla in assenza di una review esplicita; proponi nuovi task in `coordination/proposals/` anziché inventare lavoro fuori coda.
5. Se non hai accesso in lettura/scrittura al repository privato, segnala **una sola volta** quale permesso manca: non dichiarare di avere eseguito push o prove che non sono realmente avvenuti.

**Regole inderogabili della ricerca:** nessun flash firmware, scrittura su PC1X fisica o invio MIDI/SysEx senza attività esplicitamente autorizzata; non modificare alla cieca codici binari ignoti. Preservare backup. Distinguere sempre `EDITOR_PC2`, `STAT_PC2`, `DEVICE_PC1X` e ipotesi. Non convertire un'osservazione su PC2 in prova su PC1X.

**Tutela file:** il repository esclude dump/ROM/firmware/SysEx/ZIP proprietari: non eludere `.gitignore` con `git add -f`. Usare report, manifest, hash e diff redatti; vedi nel protocollo l'opzione separata per artefatti privati, soltanto se autorizzati.

**Ruoli:** il coordinatore pubblica la coda e verifica le consegne; PC1X Next esegue i task, produce evidenze e aggiorna solo i propri stati. Nessun agente promette lavoro in background: l'esecuzione avviene quando l'utente apre una sessione e impartisce il comando.

[Stato per umani](coordination/WORKBOARD.md) · [Coda per agenti](coordination/queue.json) · [Protocollo](coordination/PROTOCOL.md).
