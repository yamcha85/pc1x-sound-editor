# C-PC1X-094 — Origine OS 1.01 del selettore candidato verso la lookup famiglia 133

Owner ChatGPT coordinator · Priorità P1. Base/task start `b7e48e598af9bf2b26bebd6c98e3d7808ea23e43`; branch `codex/c-pc1x-094-keymap-source-os101`.

## Domanda e fatti distinti

Determinare se, nell’immagine ufficiale PC1X OS 1.01, la parola BE16 del campo Program-common **candidato** body `+162/+163` entra staticamente come indice nella lookup nativa di famiglia 133 già ancorata. Un GO stabilirebbe solo una relazione strutturale statica per la traccia limitata, non che il campo sia musicalmente una keymap o che il dispositivo/OS installato lo usi.

- PC1X-108 collega in OS 2.02 il campo BE16 candidato alla lookup famiglia 133 nel modello statico per tre testimoni. La famiglia non è semanticamente identificata come keymap.
- PC1X-153 fissa l’immagine ufficiale OS 1.01 (`be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`) e ancora un reader indicizzato di famiglia 133, con corrispondenze strutturali del reader tra le immagini. Non collega il Program al reader.
- PC1X-106 è NO-GO per il tipo nativo keymap in OS 2.02. C-PC1X-091 ha chiuso con NO-GO e budget sul root tag 0x20: non riaprirlo. Non riprendere la milestone Solar Lead, PC1X-098/099/070, né attività hardware.

## Preregistrazione e input

La preregistrazione congelata prima dell’ispezione degli artefatti `local_only` è in `coordination/coordinator-results/C-PC1X-094/preregistration.md`.

Riutilizzare soltanto fonti già fissate:

- PC1X-153: immagine firmware ufficiale OS 1.01 e ancoraggio famiglia 133, già in `%LOCALAPPDATA%/Pc1xResearch/PC1X-153/`.
- PC1X-108: immagine PC1 2.02, catena di replay e tre testimoni già fissati, in `%LOCALAPPDATA%/Pc1xResearch/PC1X-108/`.
- Report/manifest Git di PC1X-108, PC1X-153 e PC1X-106 per contesto e limiti.

Verificare pin/hash prima e dopo. Non cercare nuovi Program, firmware, ID, famiglie, pattern o radici; non pubblicare firme, byte, indirizzi, disassembly, frame o trace.

## Metodo e criterio d’arresto

1. Partire esclusivamente dal reader famiglia 133 già ancorato per OS 1.01 e dagli archi di chiamata delimitati pertinenti. Seguire al massimo una catena chiamante/root fino alla provenienza dell’indice. Nessuna scansione cieca del firmware, callgraph generale o ricerca di pattern alternativi.
2. Verificare che entrambe le componenti del candidato `+162/+163` siano provenienti dal Program, combinate BE16 e usate nell’indice/lookup con controllo di limite. Confrontare i tre testimoni esistenti solo se la catena locale li rende riproducibili.
3. Controlli preregistrati: byte order invertito; campo adiacente `+160/+164`; selettore distinto candidato `+158/+159`; testimone/layer errato; indice di controllo fuori limite, se esprimibile nello stesso modello. Non introdurre controlli o testimoni alternativi.
4. Budget nuovo massimo **80 istruzioni statiche distinte aggregate**, finestra massima **256 byte**, un solo root/call chain e una conferma. Se il chiamante non è univoco, una chiamata indiretta resta opaca, la provenienza si perde o si esaurisce il budget, STOP immediato e NO-GO circoscritto: non cercare un altro root.

## Esiti, sicurezza e consegna

GO solo se l’input è fissato, il reader OS 1.01 è univoco, il data-flow BE16→lookup è completo, i tre testimoni sono coerenti e tutti i controlli discriminano. Altrimenti riportare NO-GO e il primo arco mancante. Anche con GO restano UNKNOWN: semantica keymap/campioni, identità musicale della famiglia 133, comportamento runtime, modello/OS installato, dominio e scrivibilità.

Nessun firmware eseguito/replay, Program modificato, payload, codice applicativo, catalogo, allowlist, codec, writer, serializer, UI, MIDI/SysEx, installazione, emulator/device o prova fisica. Dettagli proprietari solo `local_only`; in Git solo report aggregato e manifest.

Deliverable: preregistrazione, `coordination/coordinator-results/C-PC1X-094/REPORT.md` e `manifest.json`; gate `python tools/run_task_checks.py --base b7e48e598af9bf2b26bebd6c98e3d7808ea23e43`. Registrare SHA, esito/skip e limiti. Review self/non-indipendente esplicita.
