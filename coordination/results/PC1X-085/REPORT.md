# PC1X-085 — Il ramo selezionato avanza il cursore

Sul firmware PC1 OS 2.02, la verifica statica del ramo fissato ha risolto la destinazione condizionale del primo tag DSP 0x50. Se il ciclo del gestore Program 0x08 riceve quel tag e usa la tabella inizializzata documentata, chiama la routine che avanza il cursore di 15 byte e ritorna. Il ciclo ha già consumato il byte del tag. Le due istruzioni della routine non effettuano letture del descrittore. Il collegamento fra il byte Depth e una conversione FRQ rimane **UNKNOWN**.

| Verifica | Risultato |
|---|---|
| Testimoni fissati in 069 | 3/3 con coordinata del primo gruppo DSP verificata nel record delimitato. Un testimone riservato. Stesso valore del selettore candidato nei tre casi. |
| Coordinata del byte candidato | +7 dal primo tag DSP. La differenza fra +189 e +182 nel layout espanso coincide con la coordinata relativa al gruppo delimitato. |
| Risoluzione statica | Il registro indice viene azzerato a 16 bit e riceve il tag appena letto. Displacement e scala dello slot corrispondono alla mappa 065. Il target coincide con il gestore di avanzamento registrato in 064. |
| Arrivo nel ciclo preregistrato | 0/3 trace di compilazione conservati da 068 coprono la chiamata selezionata. Il cursore a quel sito rimane sconosciuto per i testimoni. |
| Replay aggiuntivi, letture Depth attribuite, perturbazioni | 0, 0, 0. |

Il ramo testato è distinto dai replay di layer 068/069. La risoluzione condizionale utilizza la tabella inizializzata e gli operandi decodificati del ramo. I replay conservati iniziano dal gestore del layer 0x09. Non è disponibile uno stato verificato che porti il cursore da quel contesto alla chiamata 0x08 selezionata. L'analisi si ferma al singolo ramo fissato, con lettura, conversione, destinazione ed effetto sonoro indeterminati.

Lo [schema sperimentale](preregistration.md) fissa il ramo e la predizione. Lo script locale riproducibile riusa il decoder, il resolver dei gestori inizializzati e le tracce precedenti. Il [manifest](manifest.json) identifica script, dettagli e input tramite hash. Il limite residuo è un percorso ancorato che inoltri il cursore del descrittore a un gestore che legga il payload.
