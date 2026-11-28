# PC1X-111 — Primo consumo del dato nella risorsa

**GO limitato al primo consumo scalare nel replay PC1 OS 2.02.** Nei tre testimoni PC1X-109, inclusa la variante riservata, il byte letto alla coordinata della risorsa viene esteso con segno e sommato a un registro indirizzo. La lettura, l'estensione e la somma sono riprodotte sulle tre baseline e su entrambe le perturbazioni di coordinata per ciascun testimone.

| Caso | Baseline | Prima perturbazione | Seconda perturbazione |
|---|---:|---:|---:|
| Riferimento | −2 | 0 | 0 |
| Scoperta | 0 | 0 | 0 |
| Riservato | −2 | 0 | 0 |

I numeri sono gli incrementi signed osservati nel replay, non unità musicali. In tutti i **9/9** percorsi il valore sommato coincide con l'estensione signed del byte letto. Nei due testimoni discriminanti le perturbazioni cambiano l'incremento; nel terzo il byte e l'incremento rimangono invariati. Il controllo sulla coordinata spostata non coincide con la lettura di un byte osservata, in 9/9.

Il primo consumo è una somma scalare al registro indirizzo. Non è stata osservata una selezione di campione in questo tratto. L'uso successivo dell'indirizzo, la semantica audio e il comportamento OS 1.01 rimangono aperti. Le variazioni sono quelle del replay precedente, su copie in memoria; gli originali non sono stati modificati.
