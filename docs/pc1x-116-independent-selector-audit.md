# PC1X-116 — verifica indipendente del selettore e dei limiti

Questa nota integra la preregistrazione PC1X-116 e non sostituisce la consegna o la review del task. Il replay offline di PC1 OS 2.02 collega il byte candidato nel blocco layer `0x40` a una **selezione di puntatore**, non ancora a un grafo audio. Il contesto PC2 suggerisce che sia legato all'algoritmo DSP; la semantica musicale PC1X e la scrivibilità non sono dimostrate.

## Proiezione e controlli

Con confini ottenuti dal parser nativo e gruppi DSP ordinati come ancoraggi, il byte +30 del blocco nativo da 32 byte corrisponde al +180 espanso: Solar Lead 4/4, Classic E Piano 3/3, Piano & Strings riservato 4/4. Il risultato si ripete per le immagini PC1 2.02 e PC2 4.00 usando lo stesso riferimento espanso PC2. Solar ha codice 1, Classic codice 2 e il riservato presenta entrambi. Due catture storiche PC1X coincidono anch'esse 4/4 e 4/4, ma sono confronti separati, non una prova della funzione sul dispositivo.

Il primo blocco di Solar e Classic **non è identico** fra compatto ed espanso: differiscono i due byte +8/+9; gli altri 9/11 blocchi sono identici. La corrispondenza del selettore va dunque intesa come verifica puntuale, non identità dell'intero blocco o del Program.

## Uso nel compilatore

Nel replay esistente PC1X-068/069, tre testimoni già accettati, inclusa una partizione riservata, leggono il byte +30 come byte. Nei tre casi il valore iniziale è 2. Il codice sottrae un minimo letto dalla directory ricostruita (1), confronta l'indice risultante con il limite letto (3), seleziona una voce a 32 bit con passo quattro e segue il puntatore fino a un controllo di tipo; nel tratto raggiunto viene poi copiato contenuto nel layer compilato. Si tratta di puntatori e dati di una struttura, non di una conta dimostrata dei blocchi DSP.

Per ogni testimone abbiamo ripetuto il replay con (a) baseline 2, (b) sola sostituzione in memoria del byte candidato con 1, valore osservato nel corpus, e (c) sola sostituzione del byte adiacente +31. Il caso (b) seleziona un puntatore differente dal baseline in **3/3**; il controllo (c) lascia invariati lettura e puntatore del lookup in **3/3**. I due valori portano entrambi al controllo di tipo osservato. La sostituzione è un esperimento sintetico su una copia immutabile del firmware in memoria, non una variante di Program valida o caricabile; la validità di tutte le dipendenze non è stata verificata. Non sono stati misurati audio, topologia, il comportamento di tutte le voci o un cambio di algoritmo su hardware. Il replay dipende dalla directory e dalle precondizioni ricostruite nei task precedenti.

## Collegamento a PC2 e parametri

Verificati nuovamente gli SHA-256 e il diff integrale delle due copie locali A1 e Algorithm 2 di PC1X-009: cambiano tre soli byte, relativi al layer +180 `01→02`, +183 `02→0f`, +227 `05→07`. Il cambio di algoritmo nell'editor comporta quindi cambi associati: non segue che si possa cambiare solo il selettore e ottenere un timbro coerente. Il terzo archivio Algorithm 3 non è stato ritrovato in questa verifica: la sua descrizione e i suoi screenshot restano evidenza storica, non una nuova ricomputazione. I riferimenti visivi e i dettagli sono in [PC1X-009](../coordination/results/PC1X-009/REPORT.md).

Il lookup del selettore non va confuso con quello studiato in [PC1X-113](../coordination/results/PC1X-113/REPORT.md): quest'ultimo riguarda un diverso valore derivato, saturato e usato per indicizzare una word; non dimostra ancora selezione di campioni. Analogamente la formula LFO di [PC1X-112](../coordination/results/PC1X-112/REPORT.md), rafforzata con limiti in [PC1X-114](../coordination/results/PC1X-114/REPORT.md), è una corrispondenza numerica PC1/PC2 campionata, non una misura dell'oscillatore fisico. Queste tre piste vanno tenute separate nella rappresentazione dell'editor.

## Riproducibilità e limiti

Input fissati ai manifest [PC1X-068](../coordination/results/PC1X-068/manifest.json), [PC1X-087](../coordination/results/PC1X-087/manifest.json), [PC1X-089](../coordination/results/PC1X-089/manifest.json) e [PC1X-009](../coordination/results/PC1X-009/manifest.json). Gli script locali `selector-projection.py` e `PC1X-independent-116/variant.py` e i dettagli con indirizzi restano in `%LOCALAPPDATA%/Pc1xResearch`; gli script usano i parser e il replay versionati e i file locali identificati da hash. Il confronto lookup riproduce tre esecuzioni per testimone; non include una prova di tutte le direzioni o dell'intero dominio. Nessun firmware, dump o indirizzo grezzo è pubblicato.

La prova successiva più discriminante è seguire, nello stesso percorso e con controlli, come il contenuto della struttura selezionata viene interpretato dal compilatore fino a un utilizzo ancorato ai blocchi DSP. Fino ad allora nessuna promozione di campi all'allowlist, ricetta esportabile o attribuzione di routing.
