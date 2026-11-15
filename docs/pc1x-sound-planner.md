# PC1X Sound Creator — primo planner di ricerca offline

`tools/plan_sound_recipe.py` trasforma un **Sound Design Brief** JSON in una bozza descrittiva **research_only** utilizzabile per qualsiasi artista, genere o timbro. Non analizza audio, non crea Program, non modifica dati SysEx, non invia MIDI, non seleziona keymap o valori numerici non provati.

Esempio:
```json
{"schema_version":"0.1","target_instrument":"Kurzweil PC1X internal sound engine","request_text":"Pad caldo e in movimento","reference":{"kind":"description_only"},"characteristics":{"family":"pad","attack":"slow","brightness":2},"deliverable":{"format":"pc1x_sound_recipe","installability":"research_only"}}
```

Esecuzione locale con Python 3.11: `python tools/plan_sound_recipe.py brief.json` (nessun server, nessun file audio caricato). Output: famiglia, obiettivi timbrici, gruppi di controlli da studiare e divieti di editing. Lo schema di input è `schemas/sound-design-brief.schema.json`, ma il programma valida solo i vincoli applicativi necessari, non l'intero standard JSON Schema.

`tests/test_sound_recipe_planner.py` copre famiglie differenti, riferimenti arbitrari, input non validi, audio non realmente analizzato, rifiuto di Program device_verified e di modifiche a byte. La prova reale su PC1X resta futura.
