# PC1X-130 — Provenienza della voce e audit delle radici

```text
PC1X-128                                  PC1X-129                 PC1X-130
3 writer nel blocco compilato ───→ 2 copie Note On ───→ 8 byte nella voce scratch
                                                              ⋯
                                ingresso di servizio e base voce da collegare
```

| Campo | Offset nel blocco compilato | Offset nella voce scratch iniziale | Byte noti alla copia |
|---|---:|---:|---:|
| Puntatore dalla routine Shape | +4 | +302 | 4 |
| Fase ruotata | +14 | +314 | 2 |
| Word trasformata | +16 | +316 | 2 |

La copia congiunta ha un unico writer per fase e word. Nei sei casi ordinari, tutti i byte delle due scritture sono noti. Nella rilettura dell'archivio, numeri di evento, valori e larghezze concordano con i writer di compilazione. La base della voce è un input scratch di PC1X-068. Gli offset non identificano un'allocazione SRAM reale.

## Percorsi e scarti

| Percorso | Evidenza circoscritta | Punto di arresto |
|---|---|---|
| Avvio radicato da PC1X-065 | L'immediato caricato in VBR coincide con la base archiviata. I primi tre slot contengono valori sentinella, seguiti da 253 puntatori. Un secondo gruppo di 353 puntatori completa la derivazione di A5. Il seguito esaminato inizializza memoria e pubblica il cursore. | L'estratto non lega un vettore a un ingresso di servizio che riceva la voce. |
| Radice voce e oggetto Shape dal percorso PC1X-068 | Due destinazioni della stessa catena di selezione voce sono ancorate dai trasferimenti archiviati. Il risultato passa da D0 ad A4 nel ramo Note On. Il dispatcher del layer preleva il callback dal flusso. Fra 71 trasferimenti di Solar Lead e 74 di Piano & Strings, non c'è una destinazione uguale a uno dei tre puntatori Shape osservati. | La catena termina all'inizializzazione già nota. Il confronto non assegna confini né un consumatore indipendente agli oggetti Shape. |

Il conteggio riguarda le sole radici selezionate e si ferma a 120 istruzioni ispezionate e due destinazioni risolte. I confronti delle tracce sono su dati archiviati. Il gate di ingresso ha ammesso zero candidati per un nuovo replay.
