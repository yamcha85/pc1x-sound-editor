# PC1X-181 — Audit statico del compilatore LFO1 OS 1.01

**Esito: corrispondenza strutturale statica circoscritta; non è una prova runtime OS 1.01.** Self-review, non indipendente.

## Evidenza

- Confrontate esclusivamente le immagini ufficiali già fissate per OS 1.01 e 2.02 e i risultati PC1X-128/153. Hash e dimensioni sono stati verificati prima e dopo l’analisi; gli input sono rimasti invariati.
- Tre ancore statiche indipendenti danno lo stesso riallineamento. Nel limite di 80 istruzioni per immagine, il grafo dell’handler ha 44 istruzioni per versione e la routine candidata Shape raw 20 ne ha 5 per versione: 49 istruzioni decodificate per immagine. Siti relativi, istruzioni, branch e riferimenti PC-relative corrispondono dopo la normalizzazione rispetto alle rispettive radici.
- I sei siti già identificati nel percorso OS 2.02 (lettura Phase, maschera/rotazione/scrittura Phase, lettura Shape e chiamata) ricadono nei due grafi e hanno istruzioni corrispondenti nell’immagine 1.01. Il record statico candidato di 16 byte e il suo displacement conducono alla routine candidata riallineata; il controllo sul byte order invertito, sugli elementi adiacenti, su uno spostamento di due byte e sulla radice errata non riproduce la corrispondenza.
- La geometria +5/+6 e le copie runtime nelle celle compilate +4/+16 provengono dalla prova OS 2.02 PC1X-128. In OS 1.01 sono state confrontate soltanto istruzioni e dati statici corrispondenti: non è stato eseguito né simulato il firmware 1.01.
- Il controllo riproducibile locale PC1X-181 ha superato **28/28** asserzioni; i dettagli raw e gli indirizzi restano local-only.

## Portata e limiti

Il risultato sostiene una corrispondenza del percorso e della routine candidata nei due firmware, limitata a Phase e al record associato a Shape raw 20 nell’evidenza di riferimento. Non dimostra che l’OS 1.01 inizializzi a runtime lo stesso selettore verso quel record, né il comportamento del dispositivo o dell’OS installato. Semantica sonora PC1X, dominio legale, compatibilità, scrivibilità e capacità di editing restano UNKNOWN; nessun campo o allowlist è stato promosso.

PC1X-054 resta blocked. PC1X-098/099 e PC1X-070 rimangono sospesi per preferenza del proprietario. Nessuna UI, serializer, payload installabile, replay nuovo, emulazione, MIDI/SysEx, scrittura o prova fisica.

## Verifica

Comando del gate: `python tools/run_task_checks.py --base 52066e78403ade1c340223d01c143a38b05c535f`. L’esito, lo SHA testato, gli skip e i limiti sono registrati nel manifest. Il gate è focused sul diff documentale/metadati; full suite e Android non sono stati eseguiti.
