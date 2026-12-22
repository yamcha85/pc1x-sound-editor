# C-PC1X-094 — Origine OS 1.01 del selettore candidato

**Esito: NO-GO circoscritto.** Il controllo preregistrato non ha identificato, entro la finestra e i riferimenti ammessi, un chiamante univoco del reader famiglia 133. Non è una prova che altri percorsi o forme di chiamata non esistano.

## Evidenza ed arresto

- I pin degli input locali corrispondono prima e dopo. Il reader OS 1.01 già ancorato è stato riprodotto univocamente; la finestra fissata contiene 15 istruzioni del reader coerenti con l’ancora precedente.
- Nel controllo di riferimenti limitato a 256 byte non sono emersi riferimenti diretti `JSR` assoluti né `BSR` a displacement breve o word riconosciuti dal probe. Sono controlli locali e parziali, non un callgraph esaustivo.
- Non è stato identificato un root/chiamante da cui seguire il data-flow. Per il criterio di arresto non sono state cercate altre finestre, forme di chiamata, radici o pattern. Budget di istruzioni tracciate da un nuovo root: 0.
- Di conseguenza il collegamento del candidato Program-common `+162/+163` alla lookup, la provenienza dei byte, i tre testimoni e i controlli negativi semantici restano **NON VERIFICATI / NOT RUN**. Nessun campo è stato promosso; famiglia 133 non significa “keymap”.

Dettagli del probe e dati proprietari restano `local_only` in `%LOCALAPPDATA%/Pc1xResearch/C-PC1X-094/`. Il firmware non è stato eseguito né modificato; nessun Program, payload, codice applicativo, MIDI/SysEx, installazione, emulator, dispositivo o prova fisica.

## Gate e review

Comando previsto: `python tools/run_task_checks.py --base b7e48e598af9bf2b26bebd6c98e3d7808ea23e43`. Il risultato verrà registrato nel manifest dopo l’esecuzione. Esito in self-review; nessuna review indipendente.
