# C-PC1X-090 — Preregistrazione della riconciliazione

## Baseline e fonti congelate

- Task base: `903da0fce4a3b857c79e64765026598c6033a977`.
- Stato precedente: C-PC1X-089 riporta 39/56 posizioni localizzate e 17 gap, come risultato corretto alla sua data.
- Evidenza successiva dichiarata: PC1X-166, branch head `77a840af3f92b84c1c01bc40f730aca560529412`, codice testato `23ac19ef4d3d4427a00678c4ebd5d64cc556eaa6`; port PC1X-172 testato `82fc01c4249185fc01657664b555cbef05ad0219`.
- Riferimenti fissi: C-PC1X-089 `REPORT.md`/`atlas_residual_map_audit.py`; PC1X-166 `REPORT.md`/`manifest.json` dal ref sorgente; PC1X-172 `REPORT.md`/`manifest.json`; atlante v0.14 e `tools/sound_inspection_extended.py`.
- Nessun input firmware, dump o raw è necessario o autorizzato dal perimetro.

## Predizione e controllo

Predizione: i 17 ID Envelope definiti nell'implementazione locale v3 corrispondono 1:1 ai 17 candidati dell'atlante, con width 1 e offset espanso uguale all'inizio del blocco (70 per tag 0x20, 102 per tag 0x21) più l'offset interno dichiarato. Le famiglie sono 15 AmpEnv e 2 Env Control. L'unione disgiunta con i 39 ID strutturalmente mappati da C-PC1X-089 contiene 56 ID.

Un ID duplicato, assente, con offset/larghezza discordanti o un conteggio diverso falsifica la predizione e impone STOP senza modificare mapping o atlante.

## Metodo, budget e limiti

Confronto statico degli ID e delle coordinate fra codice, schema e report già verificati; un controllo dei conteggi. Nessuna nuova scansione binaria o ripetizione del verificatore PC1X-166. Aggiornare la raccomandazione solo dopo esito coerente. L'esito riguarda esclusivamente localizzazione strutturale; semantica e scrivibilità restano UNKNOWN. Gate focused unico sul risultato documentale completato.
