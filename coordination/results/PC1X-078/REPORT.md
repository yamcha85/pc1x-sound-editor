# PC1X-078 — Riscontro KRZ incompleto, geometria PC1X confermata

**NO-GO per il confronto semantico richiesto.** Le sorgenti Orkid fissate da [C-PC1X-067](../../coordinator-results/C-PC1X-067/REPORT.md) non sono state trovate nelle copie locali esaminate. La tabella FRQ Depth a 255 punti e la formula sorgente non sono riproducibili dalla sola descrizione dell'audit; non sono state ricostruite dai valori PC2. Perciò non si possono contare match o contraddizioni delle 28 coppie, né riprodurre indipendentemente le cinque previsioni. L'audit del coordinatore riferisce 5/5 sul PC2: quel dato resta **riferito, non rieseguito**. Sono stati verificati il ledger e le coordinate già ancorate, con i limiti sotto.

| Funzione e contesto | Predizione esterna riferita | Osservazione indipendente | Esito e perimetro |
|---|---|---|---|
| FRQ Coarse, PC2 Manager | Conversione K-series riportata da C-PC1X-067; cinque valori | L'[handoff](../../../docs/pc1x-filter-stereo-handoff-2026-11-13.md) riporta cinque coppie nota/codice. | 5/5 **riferito dall'audit**, non ricalcolabile qui senza sorgente. Nessuna unità promossa su PC1X. |
| FRQ Depth, Source 1 LFO1 e Source 2 Max, PC2 Manager | Tabella esterna di 255 punti, non disponibile localmente | Il verificatore PC1X-060 riproduce **28 coppie isolate**, 12/12 confronti riflessi, 2/2 controlli di segno e due ripristini identici. | **UNKNOWN** su tutti i 28 confronti con la tabella esterna; nessun fit sostitutivo. Il riscontro riflesso usa gli stessi dati e non è un controllo indipendente della tabella Orkid. |
| Selettori DSP, PC2 Manager | C-PC1X-067 riferisce 7 associazioni concordanti, `1B` discordante e `20` assente nella mappa esterna | [PC1X-002](../PC1X-002/REPORT.md), [003](../PC1X-003/REPORT.md), [006](../PC1X-006/REPORT.md), [009](../PC1X-009/REPORT.md) documentano contesti GUI distinti; 006 associa `1B` a SW+SHP, 009 `20` ad AMP L*. | Contraddizione e assenza **riferite dall'audit**, non ricontate dal sorgente. Nessuna enumerazione universale, né trasferimento a PC1X. |
| Geometria PC1 2.02 | Audit K-series: tag 0x40 lungo 32, tag DSP da 16, word +2/+3; keymap candidate +8/+12 e algoritmo candidato +30 | In 3/3 testimoni già selezionati da 069, hash e coordinate 068/064 fissati confermano tag 0x40 e 0x50/51/52 nell'immagine e +2/+3 come input registrati. 073 ha lo stato `verified` nelle stesse tre partizioni. | **Match strutturale 3/3**, non verifica di keymap o nome musicale. Il legame 073→069 è quello conservato nei rispettivi artefatti, non un nuovo replay. |
| Geometria cattura PC1X OS 1.01 e PC2 Manager A1 | Stessa geometria candidata nel contesto Solar Lead | Tag 0x40 seguito da 0x50/51/52 nelle posizioni previste in 4/4 layer di entrambe le fonti; [077](../PC1X-077/REPORT.md) documenta gli offset keymap a due byte nei corpi espansi. | Match di geometria; proiezione keymap nei record ROM e semantica del consumer **UNKNOWN**. |
| Filter Coarse PC1 2.02 | Terzo byte del descrittore nel parser esterno, secondo audit | Nei tre testimoni 069 l'accesso candidato descrittore +2 non è letto nel percorso eseguito. | Geometria compatibile, consumo e conversione **UNKNOWN**. |

Il controllo negativo del nuovo verificatore sposta le due coordinate di lettura di un byte e viene respinto **3/3** prima di qualsiasi confronto; non è un controllo della tabella FRQ. La fixture sintetica verifica anche un tag alterato e una partizione errata. La word del blocco 0x40 resta senza unità o nome musicale verificati; la sua aritmetica e il suo consumo parziale restano limitati a OS 2.02. Nessun esperimento hardware, TX, promozione, cambiamento dell'allowlist o conversione installabile.

## Riproduzione offline

Lo [strumento aggregato](../../../tools/pc1x_discovery/krz_geometry_crosscheck.py) accetta soltanto sette input identificati per SHA-256, non emette raw e usa gli artefatti 064/068/069/073 esistenti. Il [manifest](manifest.json) contiene hash, esiti e versione dei controlli. La riproduzione del ledger usa il verificatore preesistente; i file dei campioni e screenshot restano locali.

```powershell
python -m tools.pc1x_discovery.depth_followup "$env:LOCALAPPDATA/Pc1xResearch/PC1X-060/depth-2026-11-25/ledger.json"
python -m tools.pc1x_discovery.krz_geometry_crosscheck "$env:LOCALAPPDATA/Pc1xResearch/PC1X-063/firmware.bin" "$env:LOCALAPPDATA/Pc1xResearch/PC1X-064/object-provenance-final.json" "$env:LOCALAPPDATA/Pc1xResearch/PC1X-068/strict-final-local.json" "$env:LOCALAPPDATA/Pc1xResearch/PC1X-069/final-local.json" "$env:LOCALAPPDATA/Pc1xResearch/PC1X-073/final-detail.json" ../research/pc2-dsp-abc-2026-11-13/A1.pc2 ../research/captures/2026-11-12-isolated-filter-proof/PC1X-1794514187704-24a739d7-1240-428a-9e51-e488a1bb1527.syx
python -m unittest tests.test_krz_geometry_crosscheck -v
```

Il confronto FRQ può essere concluso solo disponendo localmente delle esatte sorgenti esterne fissate dal manifest C-PC1X-067, da verificare rispetto ai relativi Git blob SHA, e delle etichette indipendenti già registrate. Non è stato aperto un nuovo filone di analisi.
