# PC1X-066 — Consumo dei parametri DSP nel percorso Note On (P0)

Owner PC1X Next. Dipendenze PC1X-064 e PC1X-065. Usare un ramo separato. Risultati già fissati nei commit `2b6e8f463b8a540b2a81e7897550ebb9d5097027` e `2f6c8d5e547b748f023ebf7c8a308efa8faddd05`. Ripartire dal commit `2c438bae22d1e12a78d263a77168b008f6e36012` del ramo `codex/pc1x-threaded-parameters`. [Prova di partenza](https://github.com/yamcha85/kurzweil-pc1x-research/blob/2c438bae22d1e12a78d263a77168b008f6e36012/coordination/proposals/2026-11-26-dispatch-layer-os202.md)

## Obiettivo

Chiudere il collegamento fra l’ingresso Note On del layer compilato e un’istruzione che usa un parametro con provenienza verificata. Priorità al byte candidato Filter Coarse. La conversione signed del blocco `0x40` fornisce un controllo positivo per verificare il tracciamento del buffer. Il significato del valore di quel blocco rimane aperto.

1. Seguire lo stesso oggetto Program dalla tabella indicizzata fino al buffer del layer e alle chiamate indirette raggiungibili da Note On. Verificare come i rami di rifiuto del layer e le varianti delle chiamate modificano `A3` prima del callback successivo.
2. Ricostruire i caricamenti dei gestori a slot fisso e gli eventuali lettori alternativi dei tag DSP, con precedenza per la prima lettura all’interno del descrittore. Applicare l’analisi a due record con lunghezze diverse e ad almeno un Program riservato. Controllare puntatore alternativo, offset spostato, ramo che salta il layer e destinazione indiretta irrisolta. Le corrispondenze numeriche senza provenienza restano ipotesi.
3. Se emerge una lettura di Filter Coarse, legare il sito al record, al layer, all’algoritmo e alla trasformazione. Registrare separatamente prova statica, semantica e scrivibilità. Se la lettura resta assente, consegnare l’ultimo operando ancorato e il primo salto o scrittura che interrompe la prova, con un controllo offline mirato.

## Consegna

Tracciatore circoscritto, test riproducibili, riepilogo, report e manifest. Verificare hash completi degli input, test mirati e suite Python. Indirizzi, disassemblati, firmware, catture ed evidenze dettagliate restano locali. Attività solo offline e in lettura. Allowlist invariata. Ogni integrazione è soggetta a revisione.
