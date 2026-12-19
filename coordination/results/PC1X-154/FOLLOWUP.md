# Riesame delle evidenze locali

La prima consegna si è fermata troppo presto nell'inventario del riservato. Il riesame ha controllato hash e decodifica dei 142 file dell'inventario 151. Fra i frame Program che passano i controlli di formato con selettore anche non attestato compaiono solo due nomi, Solar Lead in 89 file e Piano & Strings in 31. Le ripetizioni e i selettori non attestati non sono Program indipendenti. Questo non esclude un terzo Program in altre fonti locali non incluse nell'inventario 151.

Ho confrontato le 28 registrazioni native già inventariate nel 064 con l'immagine 1.01, usando per ogni record una finestra di 16 byte fissata sul record 2.02. Tutte le 28 finestre compaiono una sola volta nella 1.01. Le 28 posizioni candidate di ingresso e le 23 coppie di siti e destinazioni candidate si decodificano come istruzioni. Il controllo si limita alla decodificabilità e alle corrispondenze di frammenti. Non verifica che siano eseguite, né che le scritture raggiungano quelle destinazioni nella 1.01. Tutti gli spostamenti di record coincidono in questo insieme; ciò non prova una traslazione globale.

Risulta necessario seguire in modo specifico il percorso di inizializzazione che chiama i registratori e identificare origine e percorso del writer. I riscontri ottenuti non bastano ancora per calibrare il replay o dichiarare trovato un consumer del filtro. Script locale riproducibile in %LOCALAPPDATA%/Pc1xResearch/PC1X-153/review154.py, con hash degli input verificati. Nessun replay o accesso hardware.

## Ulteriore verifica dei registratori 1.01

Durante il riesame successivo ho superato il limite della scheda PC1X-154, che consente al massimo due radici statiche. Ho avviato la decodifica statica limitata di 28 entry candidate dei moduli invece di scegliere prima una o due radici. Il limite di 120 istruzioni è stato applicato separatamente a ciascuna entry. Questo risultato richiede pertanto una revisione del coordinatore e non costituisce un GO del task.

La scansione delimitata con il parser preesistente ha trovato 28 record di famiglia 98 in una regione candidata della 1.01, individuata tramite una firma del primo record 2.02 e l'offset relativo della regione. Per tutti e 28 l'entry calcolata dalla word interna è compresa nel record e il percorso statico delimitato presenta almeno un ritorno entro 120 istruzioni. Il tracciamento delle origini di registro nelle scritture verso A5 riconosce una scrittura alimentata dall'indirizzo del writer Ampenv individuato nel 153. La presenza di un percorso con ritorno non prova che venga eseguito dall'avvio. La regione di partenza è candidata e il suo collegamento al selettore di avvio 1.01 resta da verificare indipendentemente.

Non sono stati eseguiti replay o nuovi accessi hardware. Non si può ancora attribuire il comportamento del filtro ai byte cambiati nei dump.
