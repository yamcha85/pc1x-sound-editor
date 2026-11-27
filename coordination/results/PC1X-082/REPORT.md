# PC1X-082 — Tabella FRQ trovata, consumer non ancorato

**Trovata una corrispondenza completa e unica della tabella FRQ a 16 bit in entrambe le immagini esaminate.** Nei grafi di istruzioni precedentemente ricostruiti non è stato trovato un riferimento diretto decodificato all'intervallo della tabella. Il consumer, la provenienza dal descrittore DSP e l'interpretazione sonora restano **UNKNOWN**. Nessun campo è abilitato alla scrittura.

| Rappresentazione preregistrata | PC1 OS 2.02 | PC2 OS 4.00 | Controllo con due voci scambiate |
|---|---:|---:|---:|
| Intera, 255 signed big-endian a 16 bit | 1 | 1 | 0 in entrambe |
| Metà non negativa, 128 signed big-endian a 16 bit | 1 | 1 | 0 in entrambe |
| Intera, 255 signed big-endian a 32 bit | 0 | 0 | 0 in entrambe |
| Metà non negativa, 128 signed big-endian a 32 bit | 0 | 0 | 0 in entrambe |

In ciascuna immagine la corrispondenza della metà positiva è **contenuta** nella tabella completa: un solo candidato indipendente per immagine, non due prove. Le tabelle coincidono anche come posizione nell'immagine ricostruita; le due versioni possono condividere dati e non vanno considerate osservazioni statisticamente indipendenti. La ricerca è esatta, limitata alle rappresentazioni fissate in [preregistration.json](preregistration.json), con indirizzi pari e sequenze intere: un eventuale esito negativo per altri formati non è stato testato.

| Ambito | Dati | Accesso nel codice verificato | Relazione con Depth / effetto |
|---|---|---|---|
| PC1 OS 2.02 | Una tabella completa; fuori dagli intervalli di codice e dai confini factory già individuati in PC1X-063. Il tipo dell'oggetto o della regione circostante non è stabilito. | Ricostruito il grafo con root e dispatch conservati da 063: **55.670 istruzioni**, zero operandi decodificati diretti/PC-relative nella tabella. Le **110** word allineate con valore numerico nell'intervallo sono coincidenze raw, non accessi dimostrati. | **UNKNOWN**: nessuna origine da un byte DSP Depth o effetto audio verificati. |
| PC2 OS 4.00 | Una tabella completa; fuori dal grafo ricostruito da 076. L'appartenenza a una regione dati o a un oggetto rimane **UNKNOWN**. | Ricostruito lo stesso grafo a root con prologo usato in 076: **56.645 istruzioni**, zero operandi decodificati nell'intervallo; **101** word allineate sono soltanto coincidenze raw. La mappa PC2 resta candidata. | **UNKNOWN**: il confronto PC2 Manager di 081 non collega da solo questa tabella al motore. |
| PC1X OS 1.01 | Nessuna immagine eseguibile verificata disponibile. | **UNKNOWN**. | **UNKNOWN**; la corrispondenza dei descrittori Solar Lead in 077 non trasferisce la semantica. |

La ricerca dei riferimenti considera operandi assoluti e PC-relative riconosciuti, inclusa una base indicizzata PC-relative, e costanti immediate long; un'immediata o `lea` sarebbe comunque un riferimento, non da sola una lettura. Non copre costruzione indiretta di indirizzi, tabelle di puntatori, percorsi fuori dai grafi o mapping alternativi. I grafi sono ricostruzioni statiche delimitate e non dimostrano raggiungibilità o completezza del firmware. Non essendoci un riferimento decodificato, non è stata selezionata né decompilata alcuna routine candidata e nessuna larghezza di lettura o trasformazione input→output è stata attribuita.

## Riproduzione e controlli

[Ricerca delle quattro sequenze](../../../tools/pc1x_discovery/frq_firmware_anchor.py) · [Riferimenti nei grafi preesistenti](../../../tools/pc1x_discovery/frq_reference_audit.py) · [Manifest](manifest.json). I test sintetici coprono tabella iniettata, metà annidata, ordine scambiato, dati troncati, allineamento dispari, limite dell'intervallo, e distinzione tra costante raw e operando decodificato. La sequenza numerica e gli indirizzi dettagliati restano soltanto in output locali fuori Git.

```powershell
$r = "$env:LOCALAPPDATA/Pc1xResearch"
python -m tools.pc1x_discovery.frq_firmware_anchor "$r/PC1X-080/krznames.cpp" "$r/PC1X-080/krzio_fparam.cpp" "$r/PC1X-063/firmware.bin" "$r/PC1X-076/pc2-image.bin" --local-output "$r/PC1X-082/new-offsets.json"
python -m tools.pc1x_discovery.frq_reference_audit "$r/PC1X-080/krznames.cpp" "$r/PC1X-080/krzio_fparam.cpp" "$r/PC1X-063/firmware.bin" "$r/PC1X-076/pc2-image.bin" "$r/PC1X-063/evidence-v1.json" "$r/PC1X-076/calibration-sites-local.json" "$r/PC1X-082/new-offsets.json" --local-output "$r/PC1X-082/new-references.json"
python -m unittest tests.test_frq_firmware_anchor tests.test_frq_reference_audit -v
```

Il requisito residuo più discriminante è un percorso verificato, nello stesso OS e algoritmo, che colleghi un byte Depth ancorato del descrittore a una lettura di questa tabella e alla trasformazione del valore. La presenza dei dati non autorizza inferenze su OS 1.01, scrittura o prova hardware. Nessun cambiamento ad Android, registry, allowlist o serializer.
