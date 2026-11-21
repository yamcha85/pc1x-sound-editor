# PC1X-049 — gerarchia tablet e filtri catalogo

La schermata parametri è stata resa più interrogabile senza attivare controlli di editing:

- Breadcrumb: identità Program UNKNOWN → layer selezionato → famiglia selezionata.
- Layer 1–4, ricerca ID/etichetta/famiglia, filtro famiglia, 6 record per pagina e dettaglio selezionato. Offset assoluti sono candidati; raw value/unità/range restano UNKNOWN.
- Filtri OS leggono solo contesto dichiarato (OS 1.01 riferito; OS 2.02 non testato); filtri evidenza mostrano etichette fonte e stato readback. Nota esplicita: i tag non abilitano scrittura.
- Filtro Access offre Read-only / All / Writable. Writable restituisce 0; canStageEdit/canTransmit sono falsi per tutti i 56 campi.
- Dettaglio mostra stato readback, ambiguità, motivo del blocco e campioni PC2. Nessuno slider.

`TabletMainActivityTest` copre navigazione portrait/landscape e About; `ParameterCatalogPanelTabletTest` copre ricerca, layer, filtri OS/evidenza/access e preview read-only. Screenshot, risultati e limiti QA sono nel manifest dopo il test finale. La schermata scorre a livello pagina e usa paginazione; non richiede TalkBack come gate.
