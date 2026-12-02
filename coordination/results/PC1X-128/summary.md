# PC1X-128 — Risultati aggregati e scheda di prova

## Griglia osservata

Solar Lead, layer 1. Phase e Shape sono codici decimali. L'ingresso e il ritorno sono word esadecimali a 16 bit. La word scritta nel blocco coincide con quella restituita. Il puntatore restituito e scritto è costante nelle quattro fasi di ciascuna forma ed è distinto fra Shape 20 e 21.

| Phase raw | Ingresso D0.w | Overflow signed del raddoppio | Shape 20 | Shape 21 |
|---:|---|---|---|---|
| 0 | 0000 | no | 0000 | 1000 |
| 1 | 4000 | sì | 7FFF | 1FFF |
| 2 | 8000 | sì | FFFF | 0FFF |
| 3 | C000 | no | 8000 | 0000 |

L'overflow porta al complemento della word troncata in 4/8 condizioni di griglia. Il controllo Min Rate sul caso 20/0 restituisce 0000 e lo stesso puntatore, replicando le due copie alle stesse destinazioni. Il riferimento riservato Piano & Strings, layer 1, conferma 0000 su 0/0 e 7FFF su 20/1, con cambio del puntatore e le stesse destinazioni relative. Il Program riservato era già stato usato per la geometria e per la chiamata a fase zero.

## Grafo del primo utilizzo

```text
tag 0x14, +5 → lettura Phase (1 byte) → AND 3 → ROR.w 2
                                                ├─→ blocco compilato +14 (2 byte)
                                                └─→ D0.w in ingresso ─┐
tag 0x14, +6 → lettura Shape (1 byte) → directory → routine selezionata
                                                      ├─→ A0 ───→ blocco +4  (4 byte)
                                                      └─→ D0.w ─→ blocco +16 (2 byte)
```

Gli offset di scrittura sono relativi all'inizio del blocco emesso dall'handler. A0 occupa lo slot inizialmente azzerato. D0.w viene aggiunto in coda, avanzando il cursore di due byte. Il valore della fase ruotata a +14 è distinto dall'uscita della routine a +16.

## Scheda di prova

| ID nell'atlante v0.14 | Evidenza OS 2.02 nel perimetro del replay | Limite |
|---|---|---|
| `lfo1_phase_candidate` | +51 nel layer espanso, +5 nel tag compatto ancorato. Lettura nativa, trasformazione e copia verificate per i raw 0…3 osservati. | Fase interna nei quattro punti campionati. |
| `lfo1_shape_candidate` | +52 nel layer espanso, +6 nel tag compatto ancorato. Predizioni e prime scritture verificate per 20/21 e per il test 0/0. | Etichette PC2 circoscritte alla fonte PC2. Significato audio PC1X e resto dell'enum aperti. |

Le scritture descritte sono istruzioni del firmware eseguite nel modello con memoria scratch. L'atlante e la matrice di scrivibilità mantengono le classificazioni esistenti.
