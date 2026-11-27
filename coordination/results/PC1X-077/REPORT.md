# PC1X-077 — Solar Lead: convergenza dei descrittori, semantica PC1X non verificata

**Risultato: convergenza strutturale 4/4; NO-GO per trasferimento semantico e scrittura.** I quattro gruppi DSP di 48 byte, ciascuno composto da tre descrittori di 16 byte, sono identici e nello stesso ordine nelle quattro fonti locali. Il primo descrittore di 16 byte coincide integralmente. Questo rafforza l'associazione del preset e del selettore con il contesto documentato PC2, ma non dimostra quale funzione sia eseguita dal motore PC1X, né l'interpretazione del cutoff o la scrivibilità.

Il [tutorial PC2](https://kurzweil.com/wp-content/uploads/2019/10/PC2MadeEasy.pdf#page=48) identifica Solar Lead Program 80 e un filtro passa-basso a due poli nel primo layer; la sequenza 174/174/177/177 deriva anche dall'appendice B-11 del manuale PC2, come ricostruito in [C-PC1X-066](../../coordinator-results/C-PC1X-066/REPORT.md). La documentazione è indipendente dal confronto dei file, ma i quattro insiemi di dati possono condividere una medesima origine di preset: non sono quattro campioni statistici indipendenti. La relazione fra il numero visualizzato nel manuale e l'ID del record non è stata dimostrata: nella catena candidata Solar Lead è il record **81°** (indice zero-based 80), con intestazione ID `0xA851`.

| Fonte e identità | Confini e DSP | Selettore e keymap | Indipendenza e limiti |
|---|---|---|---|
| PC2 factory 4.00, immagine locale verificata | Catena consecutiva di 128 record e nome univoco; Solar Lead a offset immagine 863288, lunghezza 804. Gruppi a offset record 210, 402, 578, 754; 4/4 identici al riferimento catturato. | Stesso descrittore del primo layer di A1; proiezione keymap ROM **UNKNOWN**. | Il pacchetto è una fonte separata dal file A1, ma l'origine dei preset può essere comune. L'associazione delle finestre è strutturale, non una traccia di esecuzione. |
| PC2 Manager 1.1 A1, Solar Lead, Algorithm 1 | Contenitore 82752 byte; corpo a 50374, primo layer a +194, passo 232, gruppi +182..229. 4/4 identici alla cattura. | Il relativo +183 è `02`; nel contesto A1 la GUI riportava 2POLE LOWPASS. Posizione candidata +162 a 16 bit: **174/174/177/177**; +158: **999/0/124/124**. | [Prova precedente](../PC1X-009/REPORT.md), non una nuova osservazione GUI. La genealogia esatta della copia Internal.pc2 rispetto ai preset ROM non è verificata. |
| PC1 factory 2.02 | Record Solar Lead di 804 byte e quattro gruppi a 210, 402, 578, 754; 4/4 identici alla cattura e quindi ad A1 e PC2 4.00. Confini da [PC1X-061](../PC1X-061/REPORT.md). | Stesso primo descrittore A1; proiezione keymap nel record compatto **UNKNOWN**. | Un altro pacchetto/versione; somiglianza dei dati non prova comportamento o decoder condivisi. |
| PC1X OS 1.01, cattura storica Solar Lead User 001 | Frame con hash verificato; corpo decodificato 1218 byte, layer a 290 + n×232, gruppi +182..229. | Posizione candidata +162 a 16 bit: **174/174/177/177**; +158: **0/0/124/124**. I due campi non sono intercambiabili; +158 differisce da A1 nel primo layer. | Cattura già esistente, non nuova prova hardware; significato completo delle due posizioni, instradamento e risultato sonoro non sono dimostrati. |

La posizione candidata +162 concorda 4/4 con la predizione PC2 in entrambe le rappresentazioni espanse; i due byte sono letti big-endian, non dedotti dal solo byte basso. Nei record ROM compatti non esiste una proiezione strutturale verificata per le keymap: nessun valore ROM viene attribuito. L'uguaglianza dei gruppi comporta **0 differenze su 192 byte** per ogni confronto riportato, incluse le tre posizioni candidate di selettore per gruppo; non attribuisce significato agli altri campi.

**Controlli negativi.** Invertendo i layer 1 e 3 della cattura, soltanto i due layer non scambiati corrispondono; i due scambiati differiscono per 25 byte ciascuno, comprese due differenze complessive nelle posizioni candidate dei selettori. Il controllo Piano & Strings contro Solar Lead PC1 produce 0/4 gruppi identici, con 22/22/27/31 differenze, di cui 7 alle posizioni candidate dei selettori e 95 altrove. Il controllo scambia layer effettivamente diversi; non si conta una permutazione di gruppi identici come prova discriminante.

## Riproduzione e confini

Lo [strumento](../../../tools/pc1x_discovery/solar_triangulation.py) richiede gli hash fissati nel [manifest](manifest.json), rifiuta record malformati e produce esclusivamente metadati e conteggi. I binari e descrittori completi restano locali. Esempio PowerShell dalla radice del worktree:

```powershell
python -m tools.pc1x_discovery.solar_triangulation "$env:LOCALAPPDATA/Pc1xResearch/PC1X-063/firmware.bin" "$env:LOCALAPPDATA/Pc1xResearch/PC1X-076/pc2-image.bin" ../research/pc2-dsp-abc-2026-11-13/A1.pc2 ../research/captures/2026-11-12-isolated-filter-proof/PC1X-1794514187704-24a739d7-1240-428a-9e51-e488a1bb1527.syx ../research/captures/2026-11-08/PC1X-1794160416195-665f3c3f-879b-405a-bb9c-6eb01c93097a.syx
python -m unittest tests.test_solar_triangulation -v
```

Il limite residuo che impedisce la conclusione richiesta è l'assenza di un collegamento verificato dal descrittore al consumer del motore PC1X, inclusa la proiezione keymap dai record compatti. Nessuna promozione del catalogo, modifica all'allowlist, trasmissione MIDI, dispositivo, nuova acquisizione o esperimento GUI.
