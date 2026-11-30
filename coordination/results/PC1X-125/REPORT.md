# PC1X-125 — Shape LFO1 seleziona una routine nel compilatore PC1

Nel replay del compilatore PC1 OS 2.02, il byte candidato Shape LFO1 seleziona un oggetto in una directory e da quell'oggetto ricava il target di una chiamata indiretta. Cambiare soltanto il byte cambia la voce della directory, il puntatore e il target in 3/3 casi. Cambiare soltanto Min Rate lascia invariati tutti e tre in 3/3 casi.

| Program | Layer selezionato | Shape baseline → variante | Istruzioni prima della chiamata |
|---|---:|---:|---:|
| Solar Lead | 1 | 20 → 21 | 37 |
| Classic E Piano | 1 | 0 → 20 | 36 |
| Piano & Strings, riservato | 1 | 0 → 20 | 36 |

Gli hash del riferimento PC1, dell'archivio espanso 087 e del ledger 124 sono stati verificati. Identità e ordine dei gruppi DSP sono confermati per 4, 3 e 4 layer rispettivamente. Il primo layer idoneo in ciascun Program ha un singolo tag 0x14 di otto byte, identico alla sezione espansa +46..+53. Il candidato +52 coincide con il byte +6 del tag. Sono confermati corpi, screenshot, tre differenze a byte singolo e ripristino esatto del ledger PC2. Le etichette dei codici 20–23 sono osservazioni PC2. Il codice 0 è osservato nei Program PC1 e rimane senza etichetta verificata. Il disegno riusa la geometria già esposta da 087.

Lo stesso ingresso compiler di 068/110 è stato riprodotto per ciascun layer. Nel gestore, un accesso da un byte preleva Shape. Il codice sottrae la base letta dalla directory, confronta l'indice con il limite letto e usa un passo di quattro byte per caricare il puntatore. Nei nove replay l'indice è entro i limiti e l'oggetto è non nullo. Il target verificato coincide con il puntatore all'oggetto più quattro e il displacement signed a 16 bit letto a quella posizione. Il target è decodificabile, ma il replay si arresta prima della chiamata. La destinazione provata è quindi il registro usato per la chiamata. Un writer prodotto dalla routine selezionata e il significato audio della forma rimangono da verificare.

Il controllo Min Rate incrementa di uno il codice osservato e il gestore legge il nuovo valore. La predizione riguarda esclusivamente la selezione Shape. Le varianti sono copie volatili dei dati del replay. Il risultato è circoscritto alla selezione nel compilatore OS 2.02. La verifica della routine chiamata richiede un seguito separato, con stato d'ingresso ancorato e una prima scrittura o trasformazione osservabile.

[Preregistrazione](preregistration.md) · [Manifest](manifest.json) · [PC1X-110](../PC1X-110/REPORT.md) · [PC1X-124](../PC1X-124/REPORT.md)
