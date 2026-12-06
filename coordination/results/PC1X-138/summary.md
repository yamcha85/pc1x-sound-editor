# PC1X-138 — Matrice per modello e sottosistema

| Sottosistema | PC1X OS 2.02 | PC1X OS 1.01 | PC2 OS4 | K-series / Orkid al pin | PC3/PC3A |
| --- | --- | --- | --- | --- | --- |
| Program-common e geometria tag | Compatibile geometricamente nei casi compatti documentati, 094. Esecuzione ignota | Ignoto per i risultati nuovi | Struttura espansa confermata nei campioni 094. Percorso 079 arriva al dry-run | Concetti di Program e layer documentati. Equivalenza del record ignota | Program e layer documentati. Import K2 condizionato |
| Algoritmo e codici DSP | Enum nativo e corrispondenza con i codici K-series ignoti | Ignoto | Campioni GUI: 0x1B (SW+SHP) discordante con Orkid, 0x20 (AMP L*) assente nella sua mappa, secondo 078 | Algoritmi e funzioni documentati per modello. La mappa Orkid non riproduce integralmente i campioni PC2 | Diagramma keymap e algoritmo documentato dal manuale PC3A. Equivalenza del codice ignota |
| Mod sources, LFO e FUN | Strutture ancorate in 128–131 e riscontri di compilazione nell'indagine 133. Runtime e nuovo enum ignoti | Ignoto | Shape da Orkid contraddetta, 0/8 già noto. FUN1 confermato nominalmente 4/4 | Orkid prevede quattro operazioni FUN1 nel campione. Shape già contraddetta come oracolo PC2 | Funzioni di modulazione documentate a livello di modello. Import e identità dell'enum ignoti per PC1/PC2 |
| Envelope e controllo | Dominio dei nuovi moltiplicatori ignoto | Ignoto | Confermato 4/4 Attack Adjust e 4/4 Release Adjust al livello della GUI | Codec ENVCTRL su KRZ al pin. I manuali K2661 descrivono anche controlli di key tracking con limite K2000 | Inviluppi documentati. Identità del codec ignota |
| Keymap e risorse | Confronto 109 su quattro nomi. Identità di regione o audio ignota | Ignoto per i risultati nuovi | Riferimenti a keymap osservati. Equivalenza delle risorse ignota | Oggetti keymap documentati. Mappa sonora PC ignota | Import K2 con omissioni documentate per i campioni |
| FX | Confine binario ancora aperto nell'indagine 134 | Ignoto | FX documentato. Identità di riferimenti con PC1X ignota | FX dipendenti dal modello | FX esclusi nell'import K2 documentato. Compatibilità eseguibile PC1/PC2 ignota |

## Verifiche fissate

| Predizione | Campioni PC2 e valori previsti | Corretti | Controllo +1 |
| --- | --- | --- | --- |
| ENV Control Attack Adjust | E6 → 0,090×, E7 → 0,100×, F1 → 0,250×, FD → 0,730× | 4/4 | 0/4 |
| ENV Control Release Adjust | 0E → 3,600×, 0D → 3,300×, 08 → 2,000×, 01 → 1,100× | 4/4 | 0/4 |
| FUN1 Function | 01 → `a+b`, 02 → `a-b`, 03 → `(a+b)/2`, 04 → `a/2+b` | 4/4 | 0/4 |

Le dodici coppie campo/codice sono distinte. I casi DSP, Shape, keymap e geometria provengono dai confronti citati. [Guida PC3A, fig. 6-1](https://kurzweil.com/wp-content/uploads/2019/10/PC3A-MusicianGuide_Rev-2.pdf#page=60) · [Nota Kurzweil sulla compatibilità PC3](https://kurzweil.com/2022/02/04/file-compatibility/)
