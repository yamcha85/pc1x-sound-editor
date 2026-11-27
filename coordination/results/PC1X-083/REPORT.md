# PC1X-083 — Nessun consumer indiretto risolto nel perimetro esaminato

**NO-GO per la catena Depth → tabella → uscita.** La scansione preliminare ha riprodotto l'ancora unica PC1X-082 in entrambe le immagini. Nei grafi statici già ricostruiti, la ricerca delimitata non ha trovato una lettura indiretta a 16 bit con base e indice risolti nella tabella, né un caricamento decodificato delle coincidenze numeriche da slot nelle regioni dati già identificate. Il risultato non esclude accessi tramite percorsi o rappresentazioni fuori da questo perimetro.

| Evidenza | PC1 OS 2.02 | PC2 OS 4.00 | PC1X OS 1.01 |
|---|---|---|---|
| Ancora dati FRQ | 1 tabella completa, unicità riprodotta | 1 tabella completa, unicità riprodotta | **UNKNOWN**, immagine eseguibile non disponibile |
| Word allineate con valore nell'intervallo | 110 coincidenze raw | 101 coincidenze raw | **UNKNOWN** |
| Slot fra quelli sopra in regioni factory già delimitate | 0 | 0, nella regione factory candidata di 076 | **UNKNOWN** |
| Istruzioni decodificate che caricano tali slot come long | 0, incluse le coincidenze in regioni non classificate | 0, incluse le coincidenze in regioni non classificate | **UNKNOWN** |
| Siti distinti con sorgente memoria/lettura word esaminati | 1.232 | 1.341 | **UNKNOWN** |
| Letture word indirette con base e indice risolti nella tabella | 0 | 0 | **UNKNOWN** |
| Origine da byte DSP Depth, conversione numerica e destinazione | **UNKNOWN** | **UNKNOWN** | **UNKNOWN** |

Le word raw sono conteggi di valori compatibili con un indirizzo, non puntatori o letture provate. Il grafo PC1 riusa **55.670 istruzioni** da root e dispatch conservati in 063; il grafo PC2 ricostruisce **56.645 istruzioni** con il metodo di 076 e una mappa ancora candidata. Il passaggio offset-file → indirizzo usa per PC1 la base ricostruita e per PC2 la base candidata, distinte per versione. La scansione 082 è stata ripetuta una volta, con hash verificati e identico dettaglio locale; l'audit precedente dei riferimenti diretti non è stato ripetuto.

## Perimetro e controlli

Le classi e i limiti sono stati fissati in [preregistration.json](preregistration.json) prima della ricerca. La prima passata identifica slot allineati e possibili lettori `MOVE`/`MOVEA` long con sorgente assoluta o PC-relative; richiede una regione dati precedentemente delimitata prima di attribuire provenienza a uno slot. La seconda esamina letture word con sorgente indiretta o indicizzata, ricostruendo fino a 16 istruzioni precedenti su cammino lineare univoco; gestisce il sottoinsieme di istruzioni di propagazione documentato dallo [strumento](../../../tools/pc1x_discovery/frq_indirect_probe.py). Base, indice, scala, displacement e larghezza devono essere risolti e l'intera lettura deve ricadere nella tabella. Un indice sconosciuto non è una lettura provata.

La propagazione parte senza registri preinizializzati e perde le origini dopo chiamate, scritture o istruzioni non supportate; si arresta a merge non risolti. Le costanti caricate da memoria sono accettate solo da regioni dati delimitate. La verifica comprende basi costruite e displacement concretamente materializzati nel sottoinsieme supportato, **non** tutte le possibili tabelle di puntatori, rilocazioni, basi di segmento dinamiche o forme indicizzate. Il conteggio di zero candidati si riferisce a questo filtro: non prova l'assenza di codice fuori dai grafi o con stati non risolti.

Sei test sintetici verificano una lettura indiretta numericamente risolta in un piccolo grafo CPU32 originale, il suo blocco per sovrascrittura della base, un puntatore raw senza consumer, basi/displacement errati, lettura fuori limite e perdita di provenienza a merge. Il caso sintetico dimostra il comportamento dello strumento, non l'esecuzione sul firmware. Non essendo emerso un accesso reale risolto, non è stata selezionata né decompilata una routine, e non sono stati dichiarati origine DSP, tre confronti numerici o destinazione del valore.

```powershell
$r = "$env:LOCALAPPDATA/Pc1xResearch"
python -m tools.pc1x_discovery.frq_firmware_anchor "$r/PC1X-080/krznames.cpp" "$r/PC1X-080/krzio_fparam.cpp" "$r/PC1X-063/firmware.bin" "$r/PC1X-076/pc2-image.bin" --local-output "$r/PC1X-083/new-preflight.json"
python -m tools.pc1x_discovery.frq_indirect_probe "$r/PC1X-080/krznames.cpp" "$r/PC1X-080/krzio_fparam.cpp" "$r/PC1X-063/firmware.bin" "$r/PC1X-076/pc2-image.bin" "$r/PC1X-063/evidence-v1.json" "$r/PC1X-076/calibration-sites-local.json" "$r/PC1X-083/new-preflight.json" --local-output "$r/PC1X-083/new-indirect.json"
python -m unittest tests.test_frq_indirect_probe -v
```

Il prossimo esperimento più discriminante è identificare, mediante un'osservazione indipendente dello stesso OS e algoritmo, il caricamento di un byte Depth e seguirne la provenienza verso un accesso alla tabella; va progettato e approvato separatamente. Nessuna promozione di semantica o scrivibilità, modifica ad Android/allowlist/serializer, MIDI o prova fisica.
