# C-PC1X-005 — planner research-only completato

Il tool `tools/plan_sound_recipe.py` legge una descrizione e un riferimento artistico opzionale, per qualunque timbro, e produce un piano di **ricerca**, mai un file da installare. Richiede lo schema PC1X e l'allowlist generale ancora vuota. Non inventa un Program factory, un valore DSP, una keymap o una corrispondenza sonora; vieta dati di editing non ammessi, invio MIDI e dichiarazioni di audio analizzato.

Pubblicati sei test positivi/negativi in `tests/test_sound_recipe_planner.py`, documentati in `docs/pc1x-sound-planner.md`. Test CI da verificare; nessun audio o hardware è stato raggiunto. Questo task non sblocca PC1X-018.
