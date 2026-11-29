# PC1X-120 — Le celle Release compilate raggiungono il Note On

Nel replay PC1 OS 2.02 il percorso Note On ancorato legge effettivamente le celle candidate livello e tempo Release1 dal layer compilato e le copia nella struttura della voce ricostruita. La prima lettura che copre entrambe è una **lettura a 4 byte**, comprendente anche i due byte immediatamente precedenti; la successiva scrittura a 4 byte copia lo stesso valore nella voce selezionata dal modello. Non è ancora dimostrato un calcolo di inviluppo o di durata.

| Condizione | Livello / tempo compilati | Ponte verso Note On | Testimoni |
|---|---|---|---:|
| Baseline | 100 / 0 | entrambi i writer originali conservati e byte copiati | 3/3 |
| Tempo Release1 alternativo | 0 / 33 | entrambi i writer originali conservati e byte copiati | 3/3 |
| Solo livello adiacente | 100 / 0 | livello nuovamente sovrascritto, poi copiato | 3/3 |
| Riscrittura sintetica identica del livello | 100 / 0 | valore identico, writer sostituito rilevato; tempo conserva il writer | 3/3 |

Per ogni caso il replay verifica anche il consumer già ancorato della word di controllo e l'identità del suo writer, collegando la voce allo stesso layer compilato. La lettura runtime conserva l'identità dei writer dei due byte, non solo il valore; il controllo sintetico dimostra che una riscrittura dello stesso valore invalida la provenienza. La destinazione della copia cade nella prima struttura voce predisposta dal modello e il suo valore a quattro byte coincide con quello letto.

Le precondizioni sono quelle di 068/069: directory e puntatori ricostruiti, nota centrale nel layer, velocity `0x4000`, canale zero, controller neutri e due voci libere. Non sono stati inizializzati altri dati ignoti per raggiungere questo punto. I due replay completi, sugli stessi tre testimoni incluso quello riservato, producono trace privati byte-identici. Le varianti sono esclusivamente in memoria.

Questo risultato prova un **handoff compilatore → lettura/copia Note On nel modello**, non che la voce fisica generi esattamente quell'inviluppo. Non identifica l'unità del tempo, il flag Natural o il comportamento Note Off e non dimostra OS 1.01, scrivibilità o audio. Nessuna promozione allowlist.

La prossima prova discriminante è seguire, con writer e limiti verificati, la prima lettura dei due byte nella struttura voce copiata, distinguendo calcolo, selezione del segmento e semplice copia. Se la cella viene sovrascritta, l'origine si perde o la radice runtime non è ancorata, fermarsi; non forzare Note Off.

[Preregistrazione](preregistration.md) · [PC1X-118](../PC1X-118/REPORT.md) · [PC1X-068](../PC1X-068/REPORT.md) · [Manifest](manifest.json)
