# Proposta · Primo consumo nativo di FUN1 su PC1X OS 2.02

Verificare, su un solo layer, se il blocco FUN1 emesso dal compilatore seleziona un calcolo di somma o sottrazione e se il motore usa il risultato. Una prova positiva chiarirebbe il significato di due valori nell'atlante dei parametri per il contesto verificato.

## Evidenze di partenza

PC1X-133 ha seguito il tag `0x18` fino a tre celle del blocco FUN1. La cella a +4 riceve il puntatore lungo scelto da Function. Le word a +8 e +10 codificano le sorgenti. Il report si ferma al ritorno del compilatore. Nelle 12 predizioni archiviate, con SHA-256 verificato contro il manifest, tre condizioni usano Function 1 e tre usano Function 2. Il primo layer idoneo di Solar Lead comprende entrambe. È il candidato per mantenere contesto e layer costanti. [Report PC1X-133](https://github.com/yamcha85/kurzweil-pc1x-research/blob/67489aef3dd0a651bd3fd5395b29a4cb2b13275f/coordination/results/PC1X-133/REPORT.md) · [Manifest PC1X-133](https://github.com/yamcha85/kurzweil-pc1x-research/blob/67489aef3dd0a651bd3fd5395b29a4cb2b13275f/coordination/results/PC1X-133/manifest.json)

PC1X-138 conferma che l'editor PC2 OS4 mostra `a+b` e `a-b` per i codici 1 e 2 nei campioni esaminati. Queste etichette fissano le due predizioni da confrontare con il comportamento PC1X OS 2.02. [Matrice PC1X-138](https://github.com/yamcha85/kurzweil-pc1x-research/blob/edf540a6d506a034736c077949a4dc960a88a910/coordination/results/PC1X-138/summary.md)

## Esperimento per la coda

1. Dopo revisione di PC1X-133 e PC1X-138, verificare gli hash delle fixture locali e riusare i due testimoni di Solar Lead. Seguire un solo percorso dal writer del blocco FUN1 alla pubblicazione e al primo lettore. Per accettare il percorso, verificare l'identità di Program, layer e blocco, l'origine del puntatore letto a +4 e l'uso delle word a +8 e +10 come selettori. Un puntatore identico proveniente da un altro blocco deve fallire il controllo. Fermarsi al primo arco irrisolto.
2. Quando il percorso è ancorato, identificare le celle o i registri degli operandi **dopo** la risoluzione delle sorgenti. Fissare prima della prova larghezza, segno, scala e rappresentazione del risultato in quel percorso. Usare quattro condizioni offline, con i due codici Function e le due coppie di operandi sotto. Le coppie sono espresse nella stessa unità intera del calcolo, con valori piccoli per evitare saturazione. Se la rappresentazione o il primo consumatore del risultato resta ignoto, registrare il blocco e fermarsi prima dei replay.
3. Verificare su entrambe le coppie che il codice 1 produca la somma e il codice 2 la differenza, con un lettore a valle riconducibile alla stessa istanza FUN1. Il secondo caso distingue anche la sottrazione con A e B invertiti. L'eventuale riproduzione resta locale e senza accesso a hardware.

| A | B | Function 1, somma prevista | Function 2, differenza prevista |
| ---: | ---: | ---: | ---: |
| 24 | 8 | 32 | 16 |
| −8 | 16 | 8 | −24 |

**Esito atteso della scheda.** Consegna un report breve e un manifest secondo la procedura del repository. Registra per ogni condizione produttore degli operandi, passaggio al calcolo, risultato e primo lettore, oppure il primo arco mancante. Il GO è circoscritto ai due codici nel layer verificato. Periodicità, comportamento audio, OS 1.01 e scrivibilità PC1X rimangono questioni distinte.

Controllo preliminare già eseguito sui metadati archiviati. Le prove sul consumatore richiedono un task del coordinatore.
