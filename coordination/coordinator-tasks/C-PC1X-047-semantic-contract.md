# C-PC1X-047 — Contratto semantico additivo PC1X

Owner: ChatGPT coordinator. Priorità 1. Dipende da C-PC1X-046.

Definire uno schema JSON versionato separato dall'atlante che esponga per ciascun parametro: ID, provenienza, contesto modello/OS/Program/layer/algoritmo, tipo e unità (anche unknown), dominio/enum/range solo se provati, dipendenze, grado di accessibilità read-only e riferimenti di evidenza. Ogni campo ignoto deve restare esplicitamente unknown, mai diventare un valore inventato. Include esempi **sintetici** validi/non validi e test di coerenza fail-closed. Nessun Android/Gradle o MIDI: Codex potrà adottarlo dopo review. Verificare che il nuovo contratto non autorizzi scritture: 0/56.
