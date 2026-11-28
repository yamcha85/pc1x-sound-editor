# Ramo fissato prima della verifica

Esaminare la chiamata indiretta del primo ciclo di scansione dei tag nel gestore nativo 0x08. Lo slot dipende dal tag letto e il cursore A3 è avanzato di un byte prima della chiamata. L'identità numerica del ramo, conservata localmente in branch-pin.json, è fissata dallo SHA-256 1fce7b3004b30aac5ac4a6a8c76b81c2cd9134cb240699ceb3f5b15f8ebb821e.

Usare esclusivamente i tre testimoni già selezionati in 069, incluso quello riservato, con algoritmo candidato comune. Risolvere la coordinata Depth a +7 dal tag del primo blocco DSP delimitato da 064. La predizione è che, se il cursore documentato raggiunge questo ciclo sul tag 0x50, la routine scelta legge il byte candidato oppure una word che lo include e dalla quale lo estrae.

Confermare prima lo slot del tag dalla mappa 065 e dai gestori inizializzati. Una corrispondenza dello slot in queste condizioni è un risultato statico. Per attribuire una lettura reale serve lo stato del cursore al sito selezionato nei testimoni. Fermarsi se questo stato manca o se il gestore risolto avanza soltanto il cursore. Le perturbazioni richiedono una lettura attribuibile.
