# PC1X-139 — Collegamenti FUN1

| Passaggio | Riscontro | Confine |
| --- | --- | --- |
| Tag 0x18 → record 0x73 → blocco emesso | Nei due casi Solar Lead i writer a +4/+8/+10 sono verificati in compilazione. Tipo, ID, due displacement e target in Flash coincidono | Il contenuto appartiene al blocco compilato |
| Dispatcher comune → target | La traccia Note On del layer raggiunge una volta ciascun bersaglio tramite il medesimo salto indiretto | Il bersaglio 02 è presente già nella baseline. L'A3 e i writer del blocco FUN1 specifico non sono registrati al fetch |
| Due word via A3 → risolutori → D0 | Ordine statico A, B verificato. 01 aggiunge B, 02 sottrae B. Rami di overflow e store lungo via A2 | I valori degli operandi della stessa voce e la scrittura effettiva non sono registrati |
| Continuazione pubblicata → due puntatori → risultato | Destinazione interna delimitata, operazione analoga e store lungo via A3 nella decodifica statica | Trasferimento nativo e lettore del risultato da ancorare |

Il confronto dello stesso target nella baseline respinge la classificazione basata sul solo valore del puntatore. Il tipo e l'indice sono vincolati dai record della directory. Scambio A/B e controlli sul writer di uscita restano riservati a un replay con provenienza verificata.
