# C-PC1X-080 — Differenze strutturali delle risorse 241/242

**GO limitato alla classificazione delle regioni nei due file ufficiali fissati.** Sui 355 record comuni della famiglia 133, 353 sono identici e solo 241/242 differiscono, come in PC1X-163. Il nome delimitato è identico fra le versioni per entrambi i record.

| Risorsa | Differenze nell'intero record | Regione | Payload |
|---|---|---|---|
| 241 | offset 21 | residuo dell'intestazione | identico |
| 242 | offset 23 e 330 | residuo dell'intestazione; payload | un byte diverso a offset relativo 306 |

I payload iniziano rispettivamente agli offset 22 e 24 in entrambe le versioni. Le due differenze di intestazione cadono immediatamente prima del payload; la funzione di quei byte non è dimostrata. La differenza nel payload 242 non ha semantica, unità o effetto sonoro attribuiti. Il riferimento del Program Tripkit/Trashkit alla risorsa 241 è un'associazione strutturale candidata, non una prova dell'utilizzo effettivo o di equivalenza sonora.

Il confronto usa i confini propri di ciascun record, senza normalizzazione; include tutti i byte. ID 174 e 274 confermano i controlli nominali PC1X-109 e sono record identici fra immagini. Controlli sintetici coprono confine spostato/fuori limite, terminatore mancante, record troncato, byte non stampabile e ID duplicato. Non è stato avviato il confronto documentale dei nomi: la preregistrazione lo richiedeva solo se i nomi fossero cambiati.

## Riproduzione e verifiche

- `tools/inspect_pc1_resource.py`: splitter read-only con controlli su dimensione dichiarata, confine e nome; nessun output di nomi proprietari.
- `coordination/coordinator-results/C-PC1X-080/analyze_resources.py`: confronto dei record nelle immagini e verifica indipendente della directory 2.02. Eseguito con output locale in `%LOCALAPPDATA%/Pc1xResearch/C-PC1X-080-final-check`; output dettagliato e nomi restano locali. Per ripetere, usare un nuovo percorso fuori Git tramite `--output`; non sovrascrive output esistenti.
- Test mirati: `python -m unittest discover -s tests -p test_inspect_pc1_resource.py -v`: **5/5 PASS**.
- Gate su `c5cdb59e3d2e018ed971b125838adfb60441f3b8`: **12/12 PASS**, 503 test Python raccolti, 501 passati e 2 saltati; `testDebugUnitTest`, `assembleDebug` e `assembleDebugAndroidTest` PASS. Log locali `%LOCALAPPDATA%/Temp/opencode/pc1x-checks-29clngxq`. I due artefatti storici PC1X-047 rigenerati dai test sono stati ripristinati.

## Limiti

Non è stata eseguita alcuna nuova prova hardware, MIDI, audio, emulatore, installazione, replay o disassembly. La build strumentale non equivale a esecuzione su dispositivo; CI non verificata. Le immagini non attestano il firmware installato. Nessuna scrittura o promozione dell'allowlist. Per comprendere il byte del payload 242 servirebbe un ancoraggio indipendente del suo consumer e del contesto, da pianificare separatamente; non è stato tentato qui.
