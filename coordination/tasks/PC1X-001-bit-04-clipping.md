# PC1X-001 — significato del bit 0x04 (priorità 1)

**Executor:** PC1X Next · **Ambiente:** PC2 Manager 1.1, Wine isolato senza rete, MIDI simulato · **Stato ufficiale iniziale:** pending.

## Evidenza già acquisita

Su Solar Lead layer 1, Natural ON, DSP1 LOWPASS `02`, il byte relativo 227 (file PC2 normalizzato offset 50795, corpo offset 421; offset PC1X OS 1.01 **soltanto candidato** 517) presenta due cicli di Clipping:
- A1/E: Medium `05` e D: None `06`.
- C0/C2: Medium `01` e C1: None `02`.
Le coppie differiscono esattamente per `0x04`. `BANDPASS` e `NOTCH` non mostrano il comando Clipping nelle schermate dell'editor viste finora.

Leggere [il rapporto della v0.12](../../docs/pc2-manager-dsp1-clipping-dependency-2026-11-14.md) e [l'atlante](../../schemas/pc1x-layer-field-atlas-v0.12.json) **prima di eseguire**.

## Cosa fare

1. Da **A1** e da **C0** ripristinati e riaperti, annotare **tutti i controlli visibili** della pagina DSP1 e delle pagine contestualmente pertinenti. Verificare se due riferimenti con stesso DSP1 e Clipping Medium mostrano qualche impostazione differente.
2. Cercare **solo tramite GUI** una variazione singola e riproducibile di un controllo *diverso da Clipping* che trasformi `227=01↔05` oppure `02↔06`, mantenendo lo stesso DSP1.
3. Se sembra esserci, prova A/B isolata, salva nuove copie, chiudi, riapri, calcola SHA dell'intero file e differenze **complete** contro riferimento normalizzato; ripristina e verifica esatta identità.
4. Studia separatamente la sequenza **LOWPASS→BANDPASS→LOWPASS** con lo stesso riferimento, registrando quali controlli la GUI reimposta da sé e le differenze di tutti i byte. Non assumere un solo byte modificato.
5. In caso di impossibilità o tempo esaurito, registra lo stato come **blocked** o **submitted (partial)** con limiti precisi; non attribuire al bit `0x04` un significato non dimostrato.

## Consegnabili

- `coordination/results/PC1X-001/REPORT.md`: contesto, procedura, tabella GUI ↔ raw, delta completi, rollback, conclusioni e questioni aperte.
- `coordination/results/PC1X-001/manifest.json`: file/sha256/dimensioni e `storage`, screenshot con hash, metadati di controllo; `hardware_tested=false`.
- Se autorizzati e consentiti: screenshot e dati diff leggibili nel repository. Per binari proprietari usare soltanto l'opzione privata descritta nel [protocollo](../PROTOCOL.md), altrimenti `local_only`.
- Nuove ipotesi in un documento `coordination/proposals/`, **non** nuove affermazioni definitive in schema senza review.

**Criterio di riuscita:** identificazione isolata e reversibile del bit `0x04` tramite GUI **oppure** dimostrazione documentata del perché non è stato possibile. Niente test sulla PC1X reale, niente patch dirette.
