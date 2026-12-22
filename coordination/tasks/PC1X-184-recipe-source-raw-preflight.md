# PC1X-184 — Riferimento raw locale nella preview di ricette `research_only`

Owner PC1X Next · Priorità P1. Base/task start `21a05a2a3aa0d799e09a62f563a0287feeef6ad2`; branch `codex/pc1x-184-recipe-source-raw-preflight`.

## Obiettivo e contesto verificato

Collegare la preview locale di una ricetta `research_only` alle osservazioni raw candidate dello snapshot locale scelto dall’utente, **solo come riferimento separato e non associato alla sorgente della ricetta**. Serve a rendere visibili nello stesso passaggio i dati che già esistono nell’app senza simulare un confronto o un codec.

- PC1X-183 accetta solo ricette `research_only`, mostra i valori come dichiarazioni e non calcola diff.
- PC1X-179/PC1X-176 forniscono lo snapshot raw e letture ai soli offset candidati del catalogo, in sola lettura.
- La ricetta non dichiara un hash della sorgente Program né uno scope layer per parametro. Il suo `target.os_version` è una dichiarazione non verificata; anche OS, identità e applicabilità dello snapshot restano UNKNOWN.

## Risultato richiesto

Con una ricetta valida e uno snapshot locale già caricato nella sezione JSON, mostrare per ogni ID catalogato le osservazioni raw candidate con numero layer, body offset e byte esadecimali. Dichiarare visibilmente che:

- lo snapshot è un **riferimento locale separato**, non è autenticato come Program sorgente della ricetta;
- l’ID è l’unico collegamento strutturale e resta candidato; se la ricetta non specifica il layer, elencare i layer presenti senza sceglierne uno;
- il valore dichiarato dalla ricetta **non viene confrontato** con i byte raw; semantica, codec, unità, dominio e compatibilità restano UNKNOWN;
- nessun diff, staging, modifica o apply è prodotto. `canApply` resta sempre `false`.

Senza snapshot, mantenere la preview attuale e dichiarare che non è disponibile un riferimento raw. Gli ID sconosciuti restano visibili e unmapped, senza lookup raw inventato. Snapshot assente/cambiato/azzerato non deve lasciare risultati o byte UI obsoleti.

## Procedura, scope e criteri

1. Riutilizzare `ExternalPatchPreview.Snapshot` e `OfflineEditSession.candidateRawBytes`; non introdurre parser, decoder, coordinate o formati paralleli. Restituire solo copie immutabili delle osservazioni pertinenti all’ID.
2. Estendere il modello e la UI della preview recipe per ricevere lo snapshot già selezionato. Etichettare ogni osservazione `candidate raw reference only`, separando richiesta recipe, frame hash e raw. Non chiamarla “current value” né “source Program”.
3. Lasciare invariati schema recipe, catalogo, allowlist, preview patch, `ExternalPatchPreview.registryText`, export raw esplicito, checksum/frame codec e sessione di editing.
4. Test JVM con fixture sintetiche: ID noto su frame a 1 e più layer con offset/byte attesi; ID sconosciuto; snapshot assente; claim OS discordante senza inferenza; cambio/clear snapshot senza stato obsoleto; `canApply=false`, nessun confronto e frame/sessione immutati. La preview patch e gli export esistenti non devono regredire.
5. Budget: un punto dati in `Snapshot`, modello/preview recipe e UI relativa, test mirati. Fermarsi e mantenere il piano bloccato se non si può distinguere senza ambiguità il riferimento snapshot dalla sorgente recipe o se gli offset non coincidono con il catalogo.

## Sicurezza e consegna

Solo dati sintetici nei test; nessun Program reale, dump privato o nuovo raw in Git. Nessun campo viene promosso. Vietati confronto numerico/raw, serializer, staging, export di recipe joinata, installazione, MIDI/SysEx, emulator, dispositivo o prova fisica. PC1X-098/099/070 e i task hardware restano chiusi/sospesi.

Deliverable: codice Android, test JVM, `coordination/results/PC1X-184/REPORT.md` e `manifest.json`; gate completo `python tools/run_task_checks.py --base 21a05a2a3aa0d799e09a62f563a0287feeef6ad2` sul diff applicativo. Nessuna review indipendente è disponibile in questa sessione: registrare l’eventuale self-review come tale e riportare esattamente gate, skip e limiti. Nessun install/runtime device claim.

## Criterio di accettazione

La UI mostra raw locale solo per ID candidati e con snapshot valido, separa ogni layer senza inventare uno scope, espone esplicitamente l’assenza di relazione recipe↔snapshot e non calcola alcun confronto. Senza snapshot o con ID ignoto non appaiono byte attribuiti. Tutte le funzionalità restano read-only.
