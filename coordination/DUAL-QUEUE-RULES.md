# PC1X — governance con due code esclusive (v2, 15/11/2026)

**Missione vincolante v3:** [editor parametrico completo PC1X](../docs/SOUND-DESIGN-MISSION.md); la configurazione artistica dei suoni è delegata a ChatGPT o AI esterne. MCP è un'opzione successiva, NON uno sviluppo richiesto ora. Campi non verificati restano read-only. Il coordinatore ChatGPT decide priorità, task e review; il proprietario mantiene tutte le autorizzazioni sul dispositivo fisico.

| Proprietà | PC1X Next (agente Codex) | ChatGPT coordinatore |
|---|---|---|
| **Coda esclusiva da eseguire** | `coordination/queue.json` | `coordination/coordinator-queue.json` |
| Prefisso task | `PC1X-###` | `C-PC1X-###` |
| Schede task | `coordination/tasks/` | `coordination/coordinator-tasks/` |
| Report | `coordination/results/` | `coordination/coordinator-results/` |
| Stati | Codex solo propri in_progress/submitted/blocked, review/accepted solo coordinatore | Solo coordinatore |
| Piano | Il coordinatore assegna, Codex può proporre | Il coordinatore decide ed esegue |

**Divieto esplicito:** PC1X Next **non deve eseguire, reclamare, modificare, aggiornare, spostare o approvare alcun task in `coordination/coordinator-queue.json`**, né modificare `coordinator-tasks/` o `coordinator-results/`. Può leggerli esclusivamente come contesto. ChatGPT non deve duplicare task Codex già `in_progress`.

### Chi fa cosa

Il **coordinatore** svolge direttamente ricerche documentali e pubbliche, audit dei report GitHub, protocolli, mappature concettuali timbriche, schemi, test statici/Python, revisioni, roadmap e codice realizzabile tramite strumenti che possiede. Registra ogni lavoro **solo** nella propria coda.

**PC1X Next** svolge attività che richiedono Codex desktop, GUI PC2 Manager, file autorizzati presenti solo sul suo computer, codice Android/Kotlin, Gradle, emulator/tablet strumentale o strumenti di analisi audio locale. Gli si assegnano soltanto incarichi nella sua `coordination/queue.json`.

Qualunque prova con **PC1X fisica**, invio MIDI/SysEx, scrittura/restore di Program o firmware e registrazione hardware richiede **nuova autorizzazione specifica**; avere un task non la sostituisce. Non pubblicare file proprietari, firmware, dump o audio commerciale.

### Come opera PC1X Next

1. Sincronizza `main` con `git fetch` e `git pull --ff-only`. Legge nell'ordine `AGENTS.md`, `docs/SOUND-DESIGN-MISSION.md`, questo documento, `coordination/PROTOCOL.md`, poi **solo la coda esecutiva `coordination/queue.json`**.
2. Se esiste un task proprio `in_progress`, lo riprende. Alla data di adozione è `PC1X-032`; non abbandonarlo. Poi prende il primo `pending` per priorità e dipendenze soddisfatte.
3. Fa commit di claim `in_progress`, sviluppa il task con test e prove, scrive `coordination/results/<id>/REPORT.md` e `manifest.json`; distingue EDITOR_PC2, DEVICE_PC1X, SYNTHETIC, descrizione e audio realmente misurato.
4. Pubblica `submitted` oppure `blocked` motivato. **Mai `accepted`**, che è decisione del coordinatore. Nuove idee solo in `coordination/proposals/`.
5. Prima del push ricontrolla HEAD e modifiche altrui; no force-push/reset distruttivi, no modifiche alla coda del coordinatore, no promesse di lavoro asincrono.

### Come opera ChatGPT

Prima legge missione e **entrambe** le code; assegna a Codex solo lavori per cui Codex/desktop/strumenti locali sono necessari. Esegue in proprio gli incarichi C-PC1X con report e prove, aggiorna solo la coda coordinator, controlla le consegne Codex e approva/contesta. Nessuna interazione con hardware reale senza consenso.

### Criterio di valore

Prima **conoscere e creare suoni migliori con il motore interno PC1X**, poi gli strumenti necessari a realizzarli, infine funzioni di interfaccia non essenziali. Un risultato `accepted` non significa automaticamente che il suono sia stato ascoltato o installato sulla PC1X. La ricerca PC2 è candidata, non conferma PC1X.
