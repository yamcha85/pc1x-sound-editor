# PC1X-152 — Audit delle catture storiche

**GO per differenze raw osservate e identità dei restore nei casi verificati.** Fissato l'inventario 151, tutti i 142 file corrispondono per hash/dimensione e metadati associati. Il parser 147 è riutilizzato per la verifica integrale del formato osservato.

| Classe | File | Digest distinti |
|---|---:|---:|
| Program con roundtrip identico e selettore ammesso dal 147 | 72 | 30 |
| Program con comando, formato, lunghezza, checksum, packing validi ma selettore non attestato dal 147 | 48 | 30 |
| Risposte brevi, comandi 02/03 | 22 | 2 |
| Involucro malformato o altro comando | 0 | 0 |

Il secondo gruppo passa il decoder con controllo selettore rilassato, resta indeterminato per l'identità di oggetto/slot. Le 21 risposte di 16 byte e una di 17 hanno involucro MIDI valido; possono assomigliare a conferma/rifiuto, ma il loro significato PC1X richiede riscontro separato. Cinque Program verificati, i 48 a selettore non attestato e le 22 risposte non sono stati legati come varianti indipendenti. Cronologia, metadati, ruoli e ripetizioni sono conservati nel rapporto privato.

## Confronti documentati

32 collegamenti baseline/variante/ritorno, fissati dai README delle sessioni e dai timestamp, danno 27 coppie di digest distinte (25 oltre le due già verificate nel 097). Questi sono contrasti raw distinti, spesso dalla stessa baseline e nella stessa sessione, senza indipendenza statistica o sonora dimostrata. Cinque coppie sono ripetizioni: non incrementano il conteggio. 19 coppie isolano un byte e otto coinvolgono più posizioni. 30/32 collegamenti hanno restore esatto, due confrontano il ritorno immediato FX-A non identico; un successivo ritorno corretto, allo stesso riferimento, è stato documentato separatamente per la seconda variante. La coppia Rvrb Time ripetuta e la risposta breve di possibile rifiuto del 9 novembre non costituiscono nuove prove indipendenti.

| Contrasto | Offset corpo (zero-based) | Classe e risultato |
|---|---|---|
| Amp candidato | 506 (layer 1 +216) | un byte, restore esatto; assenza di misura dB |
| Resonance candidata | 490 (+200) | un byte, restore esatto; nessuna valutazione audio |
| Multifield | 415, 475, 476 | tre byte, restore esatto; nessuna attribuzione sonora |
| Audible batch | 414, 419, 474, 477, 479, 481, 482, 490 | otto byte, restore esatto; cambiamento riconoscibile riferito dall'utente, senza registrazione né attribuzione causale |
| Filter Coarse, controllo adiacente | 474 | variante distinta F4→F5, restore esatto; nessun ascolto valutato |
| 097, Filter Coarse/keymap | 474, 453 in due prove distinte | F4→00 e 174→177 nel rispettivo campo; restore esatto; riferimenti già acquisiti |
| FX generato e FX pannello/restore | 42–63, posizioni sparse (16) | comuni al Program, valori isolati e multi-campo. Le due prove di selezione FX-A con ritorno iniziale non identico alterano anche i mix; il successivo ripristino elimina il residuo. |

29 posizioni complessive in 27 coppie, di cui 27 ulteriori rispetto alle due coordinate 097 (16 comuni, 11 interne al primo layer). Queste sono posizioni osservate nei cambiamenti, alcune già documentate in precedenza. Non sono nuovi parametri scoperti. Cinque offset corrispondono agli ID dell'atlante v0.14: keymap, Filter Coarse, Source1 Depth, Min Depth e Max Depth. Gli altri sono coordinate raw, incluse voci FX e candidati fuori dalla tabella dei layer. Le due prove di ripristino FX-A non identico differiscono nei mix e non vanno conteggiate come ripristini riusciti. I diff integrali con valori, frame, checksum e hash per ogni catena rimangono local_only.

L'informazione più discriminante per il motore sonoro è il confronto fra i due contrasti isolati già archiviati di Filter Coarse, F4→F5 e F4→00, mantenendo identificato il layer effettivo. Il piccolissimo scostamento adiacente consente una predizione differente da uno scostamento ampio, se il medesimo algoritmo di filtro fosse attivo. Entrambi sono verificati come readback con baseline uguale. Per F4→00 l'utente aveva riferito una differenza al ritorno; F4→F5 non ha una misura audio. Serve una misura indipendente della risposta del filtro, con layer, nota, velocity, livello, controller e FX controllati. Nessun nuovo invio richiesto qui. La verifica del campo 506 o di 490 non dimostra l'unità riportata da PC2.

## Riproduzione

```powershell
python -m tools.audit_historical_captures $captures $inventory $chains schemas/pc1x-layer-field-atlas-v0.14.json $privateOutput
python -m unittest tests.test_audit_historical_captures -q
python tools/run_task_checks.py
```

Tre test sintetici mirati superati, inclusi involucro/checksum non valido, selettore non attestato, baseline incerta, restore inesatto e duplicazione conservando ruoli. Il CLI emette solo aggregati e scrive i confronti dettagliati in un nuovo file fuori Git. Le annotazioni dichiarate dei README non costituiscono attestazione autonoma dell'OS o delle condizioni acustiche. Nessun campo promosso.

Gate 12/12 sul commit 30c5b4981b5e9bacb7304177f8afcd2863cc82c1. Python 493 passati e 2 saltati. Build debug, test JVM e APK strumentale passati.
