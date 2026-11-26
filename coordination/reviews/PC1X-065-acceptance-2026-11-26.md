# PC1X-065 — Esito della revisione del correttivo

**Accettato come evidenza statica per OS 2.02.** Decisione del coordinatore sostituto per questo passaggio. Verificata la consegna `2f6c8d5e547b748f023ebf7c8a308efa8faddd05` sul ramo dedicato. La revisione precedente resta disponibile insieme ai rilievi originali. [Revisione iniziale](PC1X-065-review-2026-11-26.md) · [Consegna corretta](https://github.com/yamcha85/kurzweil-pc1x-research/blob/2f6c8d5e547b748f023ebf7c8a308efa8faddd05/coordination/results/PC1X-065/REPORT.md)

- Il resolver verifica l’hash dell’intero artefatto di PC1X-064 e controlla conteggio, ordine e limiti dei record. I test rifiutano elenchi vuoti, troncati e alterati.
- Il controllo del tag verifica la destinazione del ramo `BLE` e rifiuta i percorsi che potrebbero raggiungere il caricamento indicizzato senza rileggere il tag. Il test con destinazione errata viene rifiutato.
- Il classificatore distingue accessi da calcoli d’indirizzo. Nell’intervallo LISA risultano quattro istruzioni che formano un indirizzo, un sito di lettura e zero scritture. `LEA` e `PEA` sono controlli espliciti.
- Due replay dell’immagine riproducono lo stesso file privato e lo stesso riepilogo. Passano 50/50 test mirati e 392/392 nella suite completa con la correzione di PC1X-056. Gli hash e le dimensioni del manifest coincidono con i file esaminati.

Il risultato accettato riguarda la classificazione Flash/SRAM e il percorso di dispatch. Le letture ancorate di Filter Coarse restano a zero. I file proprietari e le evidenze con indirizzi restano locali. Il codice di analisi rimane sul ramo di ricerca, l’allowlist resta invariata e l’attività successiva è PC1X-066. [Scheda operativa](../tasks/PC1X-066-note-on-dsp-consumer.md)
