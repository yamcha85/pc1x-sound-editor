# PC1X-146 — Risorse timbriche PC1X

**NO-GO semantico.** Il comando associa i selettori principali di 20 layer a record delimitati della famiglia 133 sull’immagine fissata OS 2.02. Tutti i record associati hanno un’intestazione stampabile secondo il controllo a +6. Le etichette suggeriscono una famiglia timbrica, mentre il contenuto campionato e il layer attivo rimangono `UNKNOWN`.

| Controllo preregistrato | Piano riservato | Organo riservato |
| --- | ---: | ---: |
| ID principali in comune con i propri riferimenti | 0/2 | 1/2 |
| ID principali in comune con i riferimenti errati | 0/2 | 0/2 |
| Campo secondario in comune con i propri riferimenti | 0/2 | 0/0 |
| Endian invertito, ID presenti in directory | 0/2 | 0/2 |

L’ordine invertito dei layer cambia tutti e sei i vettori. Le etichette PC2 disponibili coincidono solo con 2/20 ID e non stabiliscono il contenuto PC1X. Nell’analisi lessicale descrittiva successiva, 8/8 layer di piano avevano indizi nominali di piano. Nei Program d’organo, 10/12 avevano indizi di organo e 2/12 di sintetizzatore. I nomi nativi restano locali. Il controllo si è fermato alle intestazioni, con zero nuove istruzioni di replay.

Il lookup 108 attesta il percorso nativo per i suoi testimoni. Qui le associazioni negli altri Program derivano dalla word e dalla directory fissata. Negli A/B OS 1.01 del 144, `174 → 177` e `F4 → 00` sono ciascuno l’unico scostamento raw e rimangono semanticamente ignoti. Il requisito mancante è una mappa PC1X indipendente che leghi un record al campione riprodotto dal layer attivo, verificata separatamente per OS 2.02 e OS 1.01.

```powershell
python tools/inspect_pc1_resource.py $firmware --provenance $provenance --program 'Stereo Grand'
python tools/inspect_pc1_resource.py $firmware --provenance $provenance --audit
python -m unittest discover -s tests -p test_inspect_pc1_resource.py -v
python tools/run_task_checks.py --base d49126774e14f747a8e7ad99a29ef263413a497c
```

Il verificatore locale ha eseguito entrambe le forme del CLI sul firmware fissato e verificato quattro hash di input prima e dopo. Le fonti, i rapporti con gli ID e il verificatore dettagliato sono registrati nel manifest.

Gate **12/12** sul commit `eb7d5f70278f192947fde0b027c5e0c2b6ab14b9`. Python 480 test passati e 2 saltati. Test JVM e build Gradle debug e strumentale passati.
