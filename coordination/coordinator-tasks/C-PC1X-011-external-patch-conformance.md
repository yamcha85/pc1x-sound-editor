# C-PC1X-011 — Matrice di conformità JSON per AI esterne

Task esclusivo coordinatore. Non implementare Android (PC1X-036/037/038), MCP, MIDI o codec binari.

## Invarianti
- Target PC1X e OS/Program/layer/algoritmo espliciti; mai dedurre PC1X da PC2.
- Parametri sconosciuti, duplicati o non verificati: errore fail-closed; allowlist resta 0/56.
- Nessuna conversione implicita booleano/numero/stringa; range, enum, dipendenze e precondizioni obbligatori.
- Un errore annulla l'intera patch; niente staging parziale o privilegi via JSON.
- L'importazione è offline; non autorizza trasmissione, serializzazione SysEx o scrittura.

## Casi di conformità proposti (non ancora test eseguiti)
| Caso | Input | Atteso |
|---|---|---|
| EXT-01 | patch vuota valida | dry-run no-op |
| EXT-02 | ID sconosciuto | reject unknown_parameter |
| EXT-03 | ID duplicato | reject duplicate_parameter |
| EXT-04 | campo candidato | reject not_editable |
| EXT-05 | booleano per intero | reject type_mismatch |
| EXT-06 | fuori range/enum ignoto | reject invalid_value |
| EXT-07 | OS/algoritmo errato | reject context_mismatch |
| EXT-08 | expected value differente | reject precondition_failed |
| EXT-09 | raw offset arbitrario | reject unsafe_field |
| EXT-10 | richiesta transmit/apply | reject unsupported_operation |
| EXT-11 | modifica valida + invalida | reject atomico |
| EXT-12 | JSON malformato o troppo profondo | reject senza crash |

I codici sono nomi proposti, NON garantiti dall'implementazione esistente. Il passo successivo è confrontarli con tools/validate_pc1x_parameter_patch.py, preparare fixture sintetiche, eseguire test e registrare CI. Integrazione UI solo nella coda Codex PC1X-038.