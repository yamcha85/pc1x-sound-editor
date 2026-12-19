# PC1X-157 — Mix Chorus FX-A osservato sul pannello

**GO limitato ai tre punti documentati nel contesto della sessione.** In Solar Lead User 001, con FX-A 200 Basic Chorus Delay, i valori Mix Chorus dichiarati 0%, 50% e 100% corrispondono rispettivamente ai byte decodificati 00, 32 e 64 esadecimali all'offset Program-common 56. Il 50% è il riferimento e il ritorno registrato. Le etichette delle due varianti derivano dal resoconto della sessione, che le indica come prove richieste e dichiarate completate.

| Confronto | Differenze corpo complete | Differenze frame complete | Ritorno |
|---|---|---|---|
| 50% → 0% | 56: 32 → 00 | 89: 19 → 00; 1417: 76 → 5D | identico al frame iniziale |
| 50% → 100% | 56: 32 → 64 | 89: 19 → 32; 1417: 76 → 0F | identico al frame iniziale |
| 0% → 100% | 56: 00 → 64 | confronto diretto degli stessi due frame | stesso ritorno, non indipendente |

Gli otto frame riletti per questa verifica passano il validatore 147, compreso roundtrip, checksum e packing. I nomi e selettori osservati sono coerenti con il Program e slot. Gli SHA dei quattro frame principali sono nel manifest, i dati restano locali. Il 50% non è una terza variante indipendente. I tre punti sono coerenti con la rappresentazione numerica indicata, ma non stabiliscono la codifica degli altri valori né il significato acustico in dB.

I due controlli di cambio algoritmo FX-A mostrano molteplici differenze nel corpo, compresi i byte dei mix. Il primo ritorno registrato a FX-A 200 resta diverso dal riferimento a 56 e 58. Il ritorno successivo con Mix Chorus 50% e Mix Delay 38% è identico. Il selettore e i possibili default dei mix non sono isolati da queste prove. Le risposte brevi non sono usate come misura sonora.

Il controllo 0% contro 100% e i due ritorni sono dipendenti dalla stessa serie e dalla stessa baseline. Serve un'altra sessione con un valore intermedio preregistrato, stesso Program e algoritmo e confronto controllato per verificare la regola oltre i tre punti. Nessuna autorizzazione di modifica, generalizzazione di OS o scala acustica.
