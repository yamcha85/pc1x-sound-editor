# PC1X-127 — Catene verificate

```mermaid
flowchart TD
    Init["Ciclo di avvio · 16 celle"] --> Slots["Tre celle DSP SRAM"]
    Parser["Parser nativo 0x08"] --> Tag["Due letture indicizzate del tag"]
    Tag --> Slots
    Slots --> Skip["Handler comune · A3 avanza di 15 byte"]
    Skip --> Tag
    Parser --> Fixed["21 indiretti fissi · 10 celle"]
    Fixed --> Default["10 dispatch con cursore di default"]
    Fixed --> Live["10 dispatch live con guardia su tag diversi"]
    Fixed --> Reject["Uscita di rifiuto dell'header"]
    Parser --> Calls["Chiamate dirette dell'header"]
    Calls -.-> Lookback["Confronto all'indietro · origine A3 irrisolta"]
```

| Pista | Riscontro | Motivo di scarto |
|---|---|---|
| Inizializzazione delle tre celle | Un ciclo ancorato, un puntatore comune | Setup dello skip già noto |
| Registrazioni e writer successivi | Zero sovrapposizioni risolte | Nessuna sostituzione ancorata |
| Dispatch indicizzati | Lettura del tag, avanzamento di 15 byte, nuovo tag | Zero accessi interni nell'handler |
| Dispatch fissi | Cursore di default salvato e ripristinato, guardie live su altri tag, uscita di rifiuto | Nessun inoltro dei tre payload dimostrato |
| Confronto con displacement negativo | Otto chiamate precedenti per due destinazioni locali | Nessun legame verificato tra A3 al ritorno e il Program originale |

| Testimone, layer 1 | Intervalli interni delimitati | Tag letti in 068 | Letture interne in 068 |
|---|---:|---:|---:|
| Solar Lead | 3 | 3 | 0 |
| Classic E Piano | 3 | 3 | 0 |
| Piano & Strings, riservato | 3 | 3 | 0 |

Ogni intervallo esclude il tag e contiene 15 byte. La tabella riporta il ricontrollo delle tracce archiviate. Nuovi replay e candidati ammessi: zero.
