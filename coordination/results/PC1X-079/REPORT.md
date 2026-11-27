# PC1X-079 — Piano PC2→PC1X diagnostico, conversione NO-GO

**Sawtooth Wave** è stato selezionato dal banco ufficiale PC2 GM già disponibile in locale. Il parser identifica un Program di due layer; nell'inventario Primary PC1 OS 2.02 esaminato, 128 record, non compare lo stesso nome e non compare alcuno dei suoi due gruppi DSP completi da 48 byte. Non è una prova che il timbro sia assente dall'intera PC1X o che non esista un equivalente sonoro. L'identità numerica PC2 e quella dei record PC1 non sono assunte intercambiabili.

Il prototipo produce un **piano diagnostico non applicabile**, non un Program convertito. Per il contesto reale tutti i 13 gruppi funzionali restano `unknown`: non è dimostrato che i dati o le risorse possano essere usati dal motore della PC1X OS 1.01. Il registry reale collega ai gruppi 56 ID candidati e mantiene **zero campi scrivibili**; il validatore esistente rifiuta esplicitamente il piano come patch. Nessun valore di Program, SysEx installabile, serializer o nuova UI è stato prodotto. Il piano locale resta fuori Git.

## Fonti e selezione

| Fonte | Identità e risultati |
|---|---|
| PC2 GM ufficiale già archiviato | `PC2-GMRAM-reference.zip`, hash nel [manifest](manifest.json); 128 Program nel contenitore. Sawtooth Wave, ID nel campo PC2 **210**, frame hash verificato, corpo decodificato **754 byte** e due gruppi DSP completi. Framing, lunghezza, checksum osservato e padding verificati. |
| PC1 factory 2.02 | Immagine decodificata fissata da 061/067: 128 record Primary con confini verificati. Nessun nome identico e nessuna sequenza DSP identica; entrambi i singoli gruppi trovano **0** corrispondenze nei gruppi ancorati di quel banco. Equivalenza nel resto del repertorio **UNKNOWN**. |
| Target PC1X OS 1.01 | Cattura Solar Lead User 001 già fissata, hash e checksum verificati; l'OS proviene dalla documentazione storica, non dal frame. È un riferimento di struttura, **non** un target equivalente al nuovo timbro. |
| Controllo positivo | Ripetuto il confronto 077 sulle cinque fonti già fissate: **4/4** gruppi in ciascuno dei quattro confronti con la cattura Solar Lead. Questa convergenza non garantisce conversione generale. |

Il confronto preliminare dei due banchi Primary PC2 4.00 e PC1 2.02 ha trovato gli stessi 128 nomi e gruppi DSP ordinati corrispondenti per ciascun nome. Questo controllo non verifica campioni, FX o comportamento. La scelta del banco GM separato evita di presentare un altro Program Primary con descrittori già identici come candidato distinto.

## Matrice di fattibilità per Sawtooth Wave → riferimento PC1X

| Gruppo | Evidenza disponibile | Compatibilità e blocco |
|---|---|---|
| Program, layer, algoritmo | Due layer nel corpo PC2; identità del target storico fissata. | **UNKNOWN**: nessun percorso verificato di conversione dell'oggetto PC2 nel target OS 1.01. |
| Keymap e stereo | Campi candidati a 16 bit nel layout PC2; 077 offre un confronto solo Solar Lead. | **UNKNOWN**: un ID uguale non dimostra disponibilità o identità dei campioni, né routing stereo. |
| DSP e filtro | Due gruppi PC2 strutturalmente delimitati, assenti in forma identica nei gruppi Primary esaminati. | **UNKNOWN**: selettori e consumer PC1X non verificati per questo Program e algoritmo; i riscontri PC2 e le divergenze 078 non si trasferiscono automaticamente. |
| Pitch, amplificatore e inviluppi | Registry read-only e geometrie candidate. | **UNKNOWN**: unità, range, dipendenze e semantica sul target non dimostrati. |
| LFO, modulazioni e controller | ID candidati del registry dove presenti. | **UNKNOWN**: sorgenti, scala, instradamento e disponibilità non stabiliti per il target. |
| FX | Nessuna corrispondenza dimostrata per il contesto. | **UNKNOWN**: risorse e routing non verificati. |

I 13 gruppi del piano includono separatamente programma, keymap, stereo, algoritmo, DSP, pitch, filtro, amplificatore, inviluppi, LFO, modulazione, controller ed effetti. I campi senza un ID corrispondente non ricevono ID inventati. Il conteggio dei gruppi **non** è una misura di somiglianza sonora. Con tutte le dipendenze `unknown`, anche un'eventuale uguaglianza strutturale non costituirebbe una verifica target o un permesso di scrittura.

## Riproduzione e controlli

[CLI](../../../tools/pc1x_discovery/pc2_conversion_plan.py) · [Test sintetici](../../../tests/test_pc2_conversion_plan.py) · [Manifest](manifest.json). La CLI accetta solo gli input e l'OS fissati; l'output deve essere un nuovo file fuori dai checkout Git. I percorsi sotto sono locali al workspace; non trasferiscono dati alla tastiera.

```powershell
python -m tools.pc1x_discovery.pc2_conversion_plan ../tmp/PC2-GMRAM-reference.zip ../research/captures/2026-11-12-isolated-filter-proof/PC1X-1794514187704-24a739d7-1240-428a-9e51-e488a1bb1527.syx "$env:LOCALAPPDATA/Pc1xResearch/PC1X-063/firmware.bin" --target-os 1.01 --local-output "$env:LOCALAPPDATA/Pc1xResearch/PC1X-079/new-diagnostic.json"
python -m unittest tests.test_pc2_conversion_plan -v
```

I test sintetici coprono classificazione `unknown` e `unsupported` per risorsa/algoritmo, contesto OS/hash errato, registry modificabile respinto, determinismo, immutabilità e rifiuto come patch. Anche con `structural_match` il piano non è applicabile. Sul candidato reale il controllo ripetuto verifica identità degli input e determinismo; nessuna prova fisica è stata eseguita.

**Requisito minimo residuo per la conversione reale:** evidenza verificata e specifica per OS 1.01 che colleghi un oggetto Program e le sue dipendenze a una rappresentazione target interpretabile e scrivibile. Senza tale collegamento non è possibile attribuire compatibilità o generare un Program applicabile.
