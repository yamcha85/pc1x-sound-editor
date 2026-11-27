# PC1X-081 — Confronto FRQ completato sui campioni PC2

**Le conversioni FRQ del parser K-series esaminato predicono tutti i 33 valori PC2 disponibili:** 13/13 Source 1 Depth, 15/15 Source 2 Max Depth e 5/5 Filter Coarse. È un riscontro circoscritto fra un'implementazione esterna fissata e osservazioni precedenti di PC2 Manager: **non verifica l'interpretazione o la scrivibilità sulla PC1X**.

| Contesto PC2 | Match | Contraddizioni | UNKNOWN | Controllo negativo: codice +1 |
|---|---:|---:|---:|---|
| Source 1 Depth, LFO1 | 13 | 0 | 0 | 0 match, 13 contraddizioni |
| Source 2 Max Depth | 15 | 0 | 0 | 0 match, 15 contraddizioni |
| Filter Coarse, note osservate | 5 | 0 | 0 | 0 match, 5 contraddizioni |

I 28 campioni provengono dal ledger PC1X-060, verificato per hash, differenza isolata, screenshot e due ripristini identici. Le etichette sono quelle registrate negli esperimenti PC2 Manager, non una nuova lettura GUI. I cinque punti Coarse provengono dall'handoff precedente. Il controllo negativo applica il medesimo interprete a un codice spostato; non costituisce un'ulteriore serie di osservazioni indipendenti. Non sono stati esaminati Source 2 Min, tutti gli altri valori possibili, altri algoritmi o altri OS.

## Metodo e provenienza

I due sorgenti Orkid già acquisiti per PC1X-080 corrispondono ai Git blob corretti: `krznames.cpp` **dd3eceb8908f88224c0490e0f500c9a8cde14ca3** e `krzio_fparam.cpp` **dc32516d7d9149960e77e7700f58c371d271d084**. Il pin storico errato è corretto dal coordinatore in [C-PC1X-067](../../coordinator-results/C-PC1X-067/manifest.json); il [report PC1X-080](../PC1X-080/REPORT.md) rimane una registrazione corretta dello stop eseguito allora. Nessun nuovo download.

Lo [strumento](../../../tools/pc1x_discovery/frq_external_crosscheck.py) controlla i due Git blob e lo SHA-256 del ledger prima di leggere le predizioni. Estrae dal sorgente locale la tabella di 255 voci e le costanti della conversione Coarse, controlla le associazioni FRQ e la conversione signed, poi riusa il verificatore del ledger. Non incorpora la tabella esterna nel repository e non effettua alcun adattamento ai campioni. Il valore signed -128 è trattato come **UNKNOWN** per Depth perché il sorgente richiede un indice non negativo; tale caso non compare nei 28 campioni. Il caso è incluso tra i test sintetici, senza estendere il dominio verificato.

```powershell
python -m tools.pc1x_discovery.frq_external_crosscheck "$env:LOCALAPPDATA/Pc1xResearch/PC1X-080/krznames.cpp" "$env:LOCALAPPDATA/Pc1xResearch/PC1X-080/krzio_fparam.cpp" "$env:LOCALAPPDATA/Pc1xResearch/PC1X-060/depth-2026-11-25/ledger.json"
python -m unittest tests.test_frq_external_crosscheck -v
```

Il limite residuo è l'assenza di un collegamento verificato tra queste rappresentazioni PC2 e il consumer dei parametri PC1X, nello specifico OS e algoritmo. I risultati non promuovono nomi, unità, range, codec o permessi della PC1X. Nessuna modifica a catalogo, allowlist, Android o serializer; nessuna trasmissione o prova fisica.
