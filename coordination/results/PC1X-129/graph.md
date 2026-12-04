# PC1X-129 — Provenienza dalla radice alla prima copia

```text
Compilatore del layer
    └─ writer lungo → radice nell'oggetto Program
                           └─ lettura Note On → flusso del layer
                                └─ fetch callback del layer → dispatcher
                                     └─ fetch all'inizio del blocco LFO1
                                          └─ callback di inizializzazione LFO
                                               ├─ copia lunga del puntatore
                                               └─ copia lunga di fase e word
```

Gli offset sorgente sono relativi al blocco LFO compilato. Gli offset destinazione sono relativi alla prima scrittura del callback in scratch nella voce. Il fetch del callback usa il campo a +0. Il puntatore copiato a +4 è un valore distinto, restituito dalla routine Shape durante la compilazione.

| Campo | Writer nel blocco | Primo accesso nel callback | Destinazione relativa |
|---|---|---|---|
| Puntatore dalla routine Shape | +4, 4 byte | Lettura da +4 di 4 byte e copia diretta | +0…+3 |
| Fase ruotata | +14, 2 byte | Primi 2 byte della lettura congiunta da +14 | +12…+13 |
| Word trasformata | +16, 2 byte | Ultimi 2 byte della stessa lettura di 4 byte | +14…+15 |

Per ogni copia, il modello ha verificato l'indirizzo effettivo, i bit noti, l'ordine dei byte e l'identità di ogni writer. La copia congiunta conserva due writer distinti sul lato sorgente e produce una sola scrittura a destinazione. Il callee intermedio segue il target del testimone archiviato da PC1X-068 e conserva la provenienza del ritorno. Le misure si fermano al primo consumo dei campi.

## Confronti osservati

| Program e condizione | Puntatore rispetto alla baseline del Program | Fase a 16 bit | Word a 16 bit |
|---|---|---|---|
| Solar Lead 20/0 | riferimento | 0000 | 0000 |
| Solar Lead 21/0 | diverso | 0000 | 1000 |
| Solar Lead 20/1 | uguale | 4000 | 7FFF |
| Solar Lead 20/0, Min Rate variato | uguale | 0000 | 0000 |
| Piano & Strings 0/0 | riferimento | 0000 | 0000 |
| Piano & Strings 20/1 | diverso | 4000 | 7FFF |

Il replay sintetico copia lo stesso valore lungo da +4 alla stessa destinazione ma perde l'identità del writer di compilazione. Il controllo di origine confronta il fetch con un diverso blocco compilato il cui callback ha lo stesso valore. L'identità di indirizzo fallisce. Entrambi sono controlli sul predicato di provenienza.

Le copie riguardano il percorso Note On iniziale nel modello OS 2.02. L'uso successivo della voce rimane da ancorare.
