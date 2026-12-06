# PC1X-140 — Provenienza e confronti preregistrati

| Passaggio | Riscontro | Limite |
| --- | --- | --- |
| Program e layer → tag 0x20 | Tag di 16 byte, 11/11 corrispondenze complete con l'espanso e gruppi DSP distinti | I primi tre layer conservano ordine e identità. Il riservato resta nuovo per un eventuale replay |
| +3 e +12 → indice signed → A1 | Entrambe le letture word sono a scala due e scrivono direttamente a +6 e +24 del blocco compilato | La base punta a una tabella diversa dall'impronta C074 |
| Base dell'impronta +86 → lettore | Un riferimento effettivo alla base corretta, un lettore BE16 con indice word dallo stack | L'origine del valore sullo stack rimane aperta |
| Chiamante → lettura di due voci → confronto | Due chiamate consecutive con indici adiacenti, seguite dal confronto con un argomento long | L'argomento resta da collegare a un campo ENVCTRL della stessa istanza |

| Stimolo prospettico | Indice con signed8 + 43 | Confronto di indirizzo | Word della tabella alternativa |
| --- | ---: | --- | --- |
| FD | 40 | Differente dall'impronta | Differente |
| 01 | 44 | Differente dall'impronta | Differente |

Con FD il modello senza estensione del segno cambia l'indirizzo. L'indice +1 sposta entrambi gli indirizzi di una word. I confronti su altre larghezze e sull'ordine dei byte appartengono all'impronta C074. La prova del chiamante ENVCTRL verso l'impronta è il prerequisito per confrontare writer e layer in replay.
