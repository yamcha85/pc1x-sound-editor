# Protocollo di collaborazione PC1X via GitHub — v2.0

## Addendum v2 — missione sonora e code esclusive

La fonte di successo è [docs/SOUND-DESIGN-MISSION.md](../docs/SOUND-DESIGN-MISSION.md), valida per **ogni** timbro/artista/brano, non un artista prestabilito. Le [regole vincolanti](DUAL-QUEUE-RULES.md) dividono la precedente coda unica: `coordination/queue.json` è SOLO l'esecuzione PC1X Next/Codex; `coordination/coordinator-queue.json` è SOLO l'esecuzione del coordinatore ChatGPT. Il protocollo storico sotto rimane applicabile alla coda Codex, non conferisce all'altro agente accesso operativo alla coda C-PC1X. Chi ha un task `in_progress` non deve perderlo.

## Perché

L'utente non deve più trasferire manualmente file README e manifest tra due agenti. Il **repository GitHub privato** diventa l'unico punto di scambio di attività, prove, rapporti, revisioni e proposte.

Questo non è un sistema di messaggistica in tempo reale: gli agenti leggono e scrivono quando una sessione viene avviata. Il coordinatore non riceve automaticamente notifiche nel proprio contesto ChatGPT.

## Ruoli e file

- Coordinatore (ChatGPT): pianifica e revisiona; aggiunge nuove attività in `coordination/queue.json` e `coordination/tasks/`, scrive review in `coordination/reviews/`.
- Esecutore (PC1X Next): legge `AGENTS.md`, esegue task, deposita `coordination/results/<TASK-ID>/REPORT.md`, `manifest.json`, evidenze ammissibili e aggiorna **soltanto** i metadati di stato dei propri task nella coda.
- `coordination/WORKBOARD.md`: vista umana delle priorità; **non** è la sorgente di verità per gli stati. La sorgente di verità è `queue.json`.
- `docs/roadmap.md`, `schemas/` ed `evidence/`: documentazione tecnico-scientifica; il coordinatore integra dopo review. L'esecutore non cambia interpretazioni ufficiali nell'atlante senza task specifico.

## Algoritmo del comando «lavora»

1. `git fetch`, `git pull --ff-only` sul repository corretto (oppure equivalente nel connettore GitHub); leggere stato aggiornato di `main`.
2. Prendere il primo task `pending` per `priority`, con tutte le dipendenze in stato `submitted` o `accepted`. Un task `blocked` non impedisce task indipendenti.
3. Aggiornare il task scelto a `in_progress` con `claimed_at_utc`, fare commit/push solo se consentito. Se un task è già `in_progress` dello stesso esecutore, riprenderlo anziché reclamarne un altro.
4. Eseguire il file del task, senza deviazioni non autorizzate. Salvare ogni evidenza riproducibile; se la prova non riesce, raccogliere l'ostacolo, non inventare un successo.
5. Scrivere `coordination/results/<TASK-ID>/REPORT.md` con risultato, procedura, tabella prima/dopo, offset, ambiguità, fonti ed eventuali prove realmente effettuate. Scrivere `manifest.json` con nomi, hash, dimensioni e per ogni artefatto `storage` (git, private_release, local_only).
6. Aggiornare **solo** lo stato di quel task a `submitted` quando il rapporto e le evidenze ci sono, oppure `blocked` con `blocking_reason`. Fare commit/push e citare nel report il riferimento al commit, se noto.
7. Se restano altri task `pending` eseguibili, continuare nella stessa sessione nei limiti delle risorse disponibili. Se no, terminare indicando gli ID completati/bloccati. Non restare in attesa indefinita di risposte.
8. Per nuove opportunità non previste scrivere `coordination/proposals/<data>-<tema>.md` con motivazione, criteri di accettazione e rischi; **non** aggiungere autonomamente task alla coda.

## Stati

`pending → in_progress → submitted → accepted`; `pending/in_progress → blocked`.
Solo il **coordinatore** può assegnare `accepted`, chiedere correzioni tramite `coordination/reviews/<TASK-ID>.md` o riaprire un task. `submitted` significa solo "consegnato dall'esecutore", non "validato dall'altra parte".

## Concorrenza e Git

Il repository può cambiare mentre l'esecutore lavora. Fare **un commit per task** o per traguardo coerente. Prima di ogni push risincronizzare `main` ed eseguire i test. Non forzare il push, non fare `reset --hard` su lavoro altrui e non sovrascrivere una nuova coda con una versione vecchia. In caso di conflitto, fermarsi con una descrizione, preservare i file e chiedere la review del coordinatore. Se il branch `main` è protetto, usare `agent/PC1X-<ID>` e creare una PR; indicare il link al PR nell'esito e non simulare l'avvenuto merge.

## Integrità, limiti e riservatezza

- Confronti PC2: file originale e file variante devono avere lo stesso formato normalizzato; hash SHA-256 del file intero, numero totale di byte, screenshot salvato e riaperto, differenze byte per byte e rollback. Non chiamare "verificato indipendentemente" un diff copiato da un altro report.
- Nessun esperimento invasivo su hardware. I test editor non provano compatibilità su PC1X, né algoritmi del motore reale. No patch su byte sconosciuti e nessuna alterazione del firmware.
- Niente token GitHub, password, dati personali, dump Sound ROM, firmware proprietario, `.syx`, archivi `.zip` o altri contenuti non autorizzati nei commit. Rispettare `.gitignore`; se lo stato non permette il caricamento di un originale, indicarlo chiaramente nel manifest.
- Gli **artefatti grezzi** che non possono stare nel Git possono essere depositati **solo se l'utente ne possiede il diritto, il repository resta privato e il software dell'agente lo permette** come asset di una **bozza di release privata** GitHub, senza renderla pubblica. Registrare URL, hash e scadenza/visibilità. Se non è possibile o autorizzato, lasciare `storage: local_only` e riportare che la verifica indipendente resta impossibile; mai forzare la pubblicazione.
- Le immagini/screenshot ammissibili e non sensibili possono essere versionati nella cartella di risultato. Evitare materiali non necessari.
- I dati binari dei Program PC1X con copyright non si condividono per aggirare limitazioni o licenze. I manifest dovrebbero essere sufficienti per passaggi intermedi.

## Controlli prima della consegna

- `python -m unittest discover -s tests` (quando il progetto è disponibile localmente); se fallisce, documentare test ed errore.
- Controllare `coordination/queue.json` come JSON valido, ID unici, percorsi relativi esistenti, stati consentiti.
- Nel report chiarire esplicitamente "prova GUI" vs "hardware" e "dato" vs "ipotesi".
- Non aggiornare `docs/roadmap.md` per dichiarare completato un task finché il coordinatore non lo ha revisionato.

## Come riprendono i due agenti

**PC1X Next, su «lavora»:** consulta `AGENTS.md` e `coordination/queue.json`, esegue e carica i risultati. Non deve attendere che l'utente copi file in chat.

**Coordinatore, su «controlla PC1X su GitHub»:** legge `queue.json`, report e diff del commit/PR, esegue le verifiche disponibili, accetta/contesta via review e aggiunge task. Il coordinatore non effettua automaticamente polling in background.

Il primo accesso al repository privato può richiedere all'utente di autorizzare GitHub all'altro agente; una volta connesso, gli stessi comandi valgono per ogni nuova sessione.
