# C-PC1X-032 — Identità canonica e collisioni di patch JSON

Obiettivo: rendere verificabile la regola fail-closed per modifiche che puntano allo stesso campo, senza dipendere da valori artistici o accesso hardware.

## Identità di destinazione
Una destinazione è la tupla tipizzata `(deviceModel, osVersion, programId, layerIndex, algorithmId, parameterId)`. Ogni componente è obbligatorio e confrontato esattamente, senza trim, case folding, conversioni stringa-numero o alias PC2→PC1X. `layerIndex=0` è diverso da campo assente e da `"0"`. Se l'algoritmo non è pertinente, la sua assenza deve essere prevista esplicitamente dallo schema locale; il client non deve inventarne uno.

## Preflight deterministico
1. Parse JSON strict con rifiuto chiavi duplicate a qualunque profondità e limiti di dimensione/profondità.
2. Validare schema e tipi di ogni elemento; costruire la tupla solo dopo la validazione dei tipi.
3. Verificare che tutte le operazioni condividano il contesto atteso dello snapshot locale e che l'hash di baseline corrisponda.
4. Rifiutare l'intera patch se due operazioni hanno la stessa tupla, **anche quando propongono lo stesso valore**: evita ambiguità su ordine, undo e audit.
5. Confrontare ciascuna tupla con il registro locale e la allowlist contestuale; nessuna capability del JSON importato ha valore probatorio.
6. Solo dopo validazione completa creare una bozza reversibile. In assenza di campi PC1X autorizzati, l'esito resta preview-only.

## Vettori astratti (non SysEx)
- A: due target identici e valori 10/11 → reject DUPLICATE_TARGET.
- B: due target identici e valori 10/10 → reject DUPLICATE_TARGET.
- C: target layerIndex numerico 0 e stringa "0" → reject TYPE_MISMATCH (mai normalizzare).
- D: target layerIndex 0 e 1 → nessuna collisione, ma verificare separatamente capability e baseline.
- E: parametro noto con algorithmId diverso → reject CONTEXT_MISMATCH, non rimappare.
- F: patch con primo campo valido e secondo sconosciuto → reject atomicamente, bozza immutata.
- G: patch con writable=true dichiarato dall'AI → nessuna promozione della capability.
- H: due chiavi `parameterId` nello stesso oggetto JSON → reject DUPLICATE_JSON_KEY prima del preflight.

## Gate per Android
I test devono controllare codice diagnostico, numero di draft prima/dopo, assenza di output MIDI e che nessun campo candidato diventi scrivibile. Non eseguire scrittura Program né test su PC1X fisica.

## Risultato
Contratto e vettori di conformità proposti; **nessun test Android eseguito**. Compatibile con missione V3 e con C-PC1X-031; non attribuisce nuovi permessi di scrittura.
