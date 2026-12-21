# PC1X-178 — Nessun consumer Release1 nella continuazione delimitata

**Esito: accepted in self-review, non indipendente.** La continuazione ancorata non ha raggiunto un accesso distinto alle celle candidate Release1; il risultato è limitato a questo percorso Note On OS 2.02 e alla sua finestra.

## Verifica

- Tutti i **18 file locali univoci** richiesti dai manifest 118/120/121 e dai relativi input fissati hanno dimensioni e SHA corrispondenti. Sono rimasti local-only.
- In **due passate identiche**, tre testimoni × quattro condizioni (12 replay per passata), gli indirizzi d'istruzione e gli eventi del prefisso PC1X-121 di 40 istruzioni coincidono esattamente prima di continuare: 12/12 per passata.
- Nessuno dei 24 replay ha letto o scritto le celle candidate dopo la copia. Tutti si sono fermati all'anchor Note On già usato per il controllo word: 8/12 a 51 passi totali (11 oltre il prefisso), 4/12 a 56 (16 oltre). Nessun replay ha consumato il budget massimo di 80 passi.
- Il controllo sintetico di writer è stato riconosciuto in tutti e tre i testimoni per ciascuna passata; il writer del byte tempo è rimasto quello della copia. Il verificatore locale ha confermato passate canoniche identiche e 0 accessi distinti.
- Il primo avvio dello script non è entrato nel replay per `ModuleNotFoundError` (PYTHONPATH del processo assente). Impostato PYTHONPATH alla root del repository, il replay e il verificatore sono terminati con PASS; l'avvio fallito non ha letto input.

## Gate e artefatti

- `python tools/run_task_checks.py --base f935bab850d2d69e459b7bdbd4b19458e2962d33`: **PASS 3/3**, metadata-only, checkout pulito su `c06528b980a00f717322595b7c8d5c7e68d73005`; JSON e entrambe le code passano. Full suite e Android **NOT RUN** per diff solo metadata. Log: `C:\Users\Giuseppe\AppData\Local\Temp\pc1x-checks-2kfsgh2x`.
- Il replay dedicato e la verifica dei trace sono probe specifici offline, separati dal gate. Script, trace grezzi e log sono in `%LOCALAPPDATA%/Pc1xResearch/PC1X-178/`, esclusi da Git.
- La raccomandazione di percorso critico è aggiornata in `coordination/PRODUCT-FOCUS-RECOMMENDATIONS.md`: non estendere questa radice senza un nuovo ancoraggio indipendente.

## Limiti

Il risultato non dimostra l'assenza di consumer altrove o dopo un'altra radice; documenta solo lo stop ancorato entro 11/16 istruzioni ulteriori. Non stabilisce semantica, durata, unità, comportamento runtime PC1X, audio o scrivibilità. Nessun dispositivo, input privato pubblicato, CI, MIDI/SysEx o prova fisica. Branch locale e PR non verificata; self-review non indipendente.
