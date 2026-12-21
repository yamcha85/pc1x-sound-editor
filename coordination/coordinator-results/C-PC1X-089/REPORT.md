# C-PC1X-089 — Mappature compatte residue dell'atlante

**Esito: `GO_SCOPED_RESIDUAL_MAPS`.** La copertura strutturale passa da 33/56 a **39/56** candidati. Sei posizioni sono localizzabili; **17 restano senza mappatura compatta**. Nessuna semantica, unità, causalità o scrivibilità è stata dedotta.

## Nuove localizzazioni strutturali

- `stereo_enable_mask_candidate`, offset layer-relative 7: byte 7 del tag layer 0x09. Il tag 0x09 è registrato a 16 byte, è unico in ognuno dei 416 layer e il byte è entro il blocco in tutti i layer.
- I cinque candidati LFO2, offset 56–60: tag 0x15, offset interno 2–6. Il legame è ancorato ai candidati LFO1 già mappati nel tag 0x14 (inizio espanso 46; fase/shape ai byte interni 5/6). Tag 0x14 e 0x15 sono entrambi registrati a 8 byte; in tutti i **133/133** layer che contengono entrambi, il tag 0x15 è unico e inizia esattamente 8 byte dopo il tag 0x14. La mappa è posizionale e non prova il ruolo funzionale dei tag.

Le sei nuove posizioni sono presenti rispettivamente in 416/416 layer (byte header) e 133/416 layer (campi tag 0x15). Tra i campi LFO2 candidati, i valori osservati hanno cardinalità 7, 7, 8, 1 e 11; il candidato Phase è costante a 0 nei 133 layer. Il byte header presenta 17 valori distinti. Min/max e conteggi aggregati sono riportati qui; i dettagli restano locali.

## Gap residuo

Restano **17 candidati** senza un ancoraggio compatto verificabile: **15 AmpEnv** (13 campi di segmento, Natural e loop/count) e **2 Env Control**. Il solo fatto che i byte compaiano in offset della forma espansa, o che tag vicini abbiano dimensioni compatibili, non basta ad assegnare loro una posizione compact. Servirebbe un ancoraggio indipendente per tag e offset; non è stato introdotto alcun nuovo mapping per analogia.

Correzione del report C-PC1X-088: la famiglia AmpEnv non localizzata comprende 15 campi, non 13; il totale di 23 gap iniziali rimane invariato.

## Verifiche e limiti

Lo script verifica gli SHA-256 fissati dell'immagine firmware OS 1.01 e della provenance, il conteggio di 56 ID, i 416 layer, le dimensioni registrate dei tag, unicità/bounds, adiacenza e ripetibilità di due estrazioni complete. Controlla inoltre casi sintetici positivi e negativi per tag errato, tag troppo corto, ambiguità, offset non adiacente e superamento del limite layer.

La presenza o variabilità di un byte factory non prova semantica, comportamento runtime, unità, compatibilità con Program utente o scrivibilità. Allowlist invariata, **0 promozioni**. Nessun hardware, MIDI, audio, emulatore, installazione o CI.

## Riproduzione

`python coordination/coordinator-results/C-PC1X-089/atlas_residual_map_audit.py`

Il dettaglio JSON viene scritto in `%LOCALAPPDATA%/Pc1xResearch/C-PC1X-089/residual_maps.json` (`local_only`); nel repository restano aggregati e hash, non byte o dump proprietari.
