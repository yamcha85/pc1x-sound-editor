# PC1X-147 — Identità binaria Form 1

**GO per l’identità offline delle catture verificate.** Il CLI ha ricostruito in memoria sette frame per due Program PC1X. Tutti i 9.938 byte coincidono con gli originali, comprese le varianti e i restore storici. Sette hash d’ingresso sono rimasti invariati, con quattro digest distinti.

| Corpus fissato | Esito |
| --- | --- |
| Sei catture storiche Solar Lead del 097, incluse due varianti e due restore | 6/6, 1.419 byte per frame |
| Piano & Strings del 067, selettore attestato dal digest e OS non assegnato | 1/1, 1.424 byte |

Il verificatore usa il decoder Form 1 e il packing MSB già presenti, ricontrolla il corpo decodificato dal packing ricostruito e confronta tutto il frame. Calcola lunghezza, nome, delimitatori e checksum dai valori decodificati e conserva i selettori e il flag osservati. L’output espone soltanto esito, hash, conteggi e classe del primo scostamento. L’identità resta circoscritta a queste catture e al decoder del formato osservato.

Cinque test mirati coprono checksum, padding, troncamento, larghezza, identità, perdita di byte opachi, ordine dei bit invertito, scostamento nel solo framing, contesto mancante e output JSON del processo.

```powershell
python tools/verify_program_identity.py $frame --expected-sha256 $sha --context observed-pc1x-form1
python -m unittest discover -s tests -p test_verify_program_identity.py -v
python tools/run_task_checks.py --base d49126774e14f747a8e7ad99a29ef263413a497c
```

Il verificatore locale ripete i sette processi a partire dagli hash dei manifest 097 e 067. Ricostruzione e confronto si svolgono in memoria. I file originali restano locali.

Gate **12/12** sul commit `6af91563585b0aecd8ef3639c1b8205618b1eda5`. Python 482 test passati e 2 saltati. Test JVM e build Gradle debug e strumentale passati.
