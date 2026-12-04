# PC1X-129 — Preregistrazione del primo consumo LFO1

Base effettiva `a17cc79737c01106c0a1279379ea5fc984a1be39`. Gli hash degli artefatti indicizzati da 068/110/125/126/128 sono verificati. La traccia 128 associa la prima word lunga emessa dall'handler LFO1 al callback che compare nel percorso Note On archiviato da 068. La pubblicazione della radice e il dispatch iniziale sono quelli di 068. Il fetch del callback avviene nel flusso di quel layer. Gli indirizzi esatti e i trasferimenti di riferimento sono fissati nell'artefatto locale dell'audit.

## Candidato e predizioni

Unico candidato di ingresso nel consumo del blocco. È la prima copia lunga dal cursore in ingresso al callback LFO che le due tracce 068 raggiungono dopo il fetch del callback da parte del dispatcher di layer. Predizione basata sulla decodifica statica. Il callback copia i quattro byte del puntatore a +4 del blocco compilato nell'area della voce. Nel medesimo callback, proseguire solo per i due campi ancora aperti. Se il passaggio attraverso il callee già attestato dalla traccia conserva lo stack e i cursori, il primo consumo di fase e word avviene mediante una singola copia lunga a partire da +14, due byte per campo. Il callee è selezionato da un campo intermedio, con il target fissato per ciascun testimone dal suo percorso 068.

| Condizione Solar Lead | Puntatore LFO | Fase a +14 | Word a +16 |
|---|---|---|---|
| Shape 20, Phase 0 | riferimento | 0000 | 0000 |
| Shape 21, Phase 0 | cambia | 0000 | 1000 |
| Shape 20, Phase 1 | come il riferimento | 4000 | 7FFF |
| Min Rate variato, Shape 20, Phase 0 | come il riferimento | 0000 | 0000 |

Per ciascun campo, verificare indirizzo effettivo, larghezza, destinazione, maschera di conoscenza completa e identità dell'ultimo writer per tutti i byte. Verificare anche la catena fra pubblicazione della radice, fetch del flusso, fetch del callback e writer del blocco. La stabilità attesa per Min Rate riguarda le tre celle. Il riscontro Piano & Strings usa 0/0 e 20/1 con word 0000 e 7FFF e fase 0000 e 4000. Confrontare le due destinazioni relative e il cambio del puntatore. Il Program è riservato per la nuova previsione di consumo, con geometria e predizioni di compilazione già esposte.

## Controlli e arresto

Eseguire al massimo sette condizioni. Quattro Solar Lead, un replay sintetico a parità di valore che sostituisce il writer del puntatore, due Piano & Strings se i prerequisiti coincidono. Il controllo statico di origine presenta al predicato di provenienza un altro blocco compilato che emette lo stesso callback. La validazione deve respingerlo per indirizzo anche se il valore del callback coincide.

La finestra dal callback termina alla prima lettura risolta di ciascun campo oppure alla perdita di provenienza. Il limite complessivo è 80 istruzioni dopo l'ingresso nei callback e un solo callee attestato per percorso. Se manca la pubblicazione nativa della radice o il fetch del blocco esatto, fermarsi. Se uno stato del callee, un ritorno o un indirizzo effettivo è ignoto, fermarsi per i campi ancora aperti. Le copie con provenienza dimostrano il trasferimento nella voce nel replay iniziale OS 2.02. Il calcolo periodico e l'effetto audio rimangono da verificare.
