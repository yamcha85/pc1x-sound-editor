# PC1X-039 — audit offline per allargare la copertura dei parametri realmente editabili

**Owner esclusivo PC1X Next / Codex · Priorità 1.** Dipende da PC1X-033, PC1X-019. Indipendente dal task PC1X-034 bloccato per GUI.

## Obiettivo

Rispondere al problema più importante del progetto: **quali dei 56 candidati (e quali altri campi non ancora identificati) possono diventare editabili su PC1X**? Creare un harness di verifica offline, basato sul codec SysEx osservato e su metadata provenienti da file legittimamente posseduti disponibili nell'ambiente, per generare schede di prova per campo e contesto. Non assumere che l'editor PC2 sia PC1X o che esistano file originali se non sono accessibili.

## Procedura

- Ricostruire coverage/unknown per struttura Program, layer, DSP/FX, keymap, envelope, modulation, controller, OS1.01/OS2.02; inventariare campi sconosciuti/buchi e condizioni di applicabilità.
- Produrre per i candidati prioritari una scheda: campo, modello/OS/Program/layer/algoritmo, range ammesso ancora ignoto, maschere/endian, isolamento A/B, verifiche checksum/rollback, rischio di altri byte coinvolti e **quale prova su dispositivo sarebbe necessaria**.
- Se desktop PC2 Manager è ancora inaccessibile, **non** ricreare GUI A/B: concentrarsi sul percorso offline documentale e su dati già accessibili. Se non ci sono file reali, il test può rimanere solo un protocollo e va dichiarato.
- Non modificare un Program hardware, non trasmettere MIDI/SysEx e non fare flash. Non promuovere il campo in allowlist; proporre evidenze/review al coordinatore.

Consegna matrice/rapporto e strumenti/test con fixture sintetiche quando utili, più `coordination/results/PC1X-039/{REPORT.md,manifest.json}`. Successo = prove e limiti meglio circoscritti, NON percentuale arbitraria di controlli sbloccati.
