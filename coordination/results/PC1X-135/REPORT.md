# PC1X-135 — Interfaccia CPU32, MABEL e LISA

**Esito:** conferma documentale del cablaggio, con verifica indipendente dei tre ingressi seriali del DAC. **NO-GO per attribuire un nuovo accesso ASIC all'OS 2.02.** Il read word16 già documentato rimane l'unico accesso LISA ancorato staticamente.

Base `77225d38f6ee17d66ffe81bb757e7bee6db0c5d4`. Criteri fissati in [preregistration.md](preregistration.md) prima della consultazione. La [matrice](graph.md) distingue direzione elettrica, funzione documentata e limiti.

## Riscontro sulla scheda PC1

Lo schema PC1 Engine Board Rev A Ver1 del 30 giugno 2003 porta `/ASICS` da CS8 di U1 al decoder U9A. A e B ricevono rispettivamente CA15 e CA16. Le uscite Y0, Y1 e Y2 selezionano U8 MABEL master, U7 MABEL slave e U13 LISA. I due MABEL sono collegati alle reti di indirizzo e dati del banco fisso PC2ROM e del connettore J7. Il datasheet MC68331 spiega selezione e configurazione del bus esterno, mentre il cablaggio locale assegna le destinazioni ai rami. [Schema PC1, ff. 2–4](https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf) · [NXP MC68331, §3.5](https://www.nxp.com/docs/en/data-sheet/MC68331TS.pdf#page=29)

U8 porta `DACDATA`, `DACL_R` e `DACBCLK` a SDTI, LRCK e BICK di U28. Le tabelle del produttore AKM confermano ingresso seriale, selezione del canale e clock di bit. Questo riscontro chiarisce la direzione e la classe funzionale delle tre reti. Il formato selezionato e il rapporto con gli aggiornamenti di modulazione restano aperti. Le reti `KISI`, `KISO` e `/TOPO` collegano U8 e U13, con protocollo e verso logico da confermare. [Schema PC1, ff. 2–3 e 5](https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf) · [AK4382, pp. 3](https://www.alldatasheet.com/html-pdf/54941/AKM/AK4382/145/3/AK4382.html) [e 10](https://www.alldatasheet.net/html-pdf/54941/AKM/AK4382/495/10/AK4382.html)

## Controllo sul PC2

Il manuale di servizio PC2 descrive un test di scrittura e rilettura che comprende MABEL e LISA e un controllo checksum della Sound ROM via MABEL. Il riferimento diagnostico era già noto. La revisione schematica 021197 Rev D V4 del 19 settembre 2000, intestata PC88 II nel manuale PC2, fornisce il controllo negativo. Qui il master è U11, lo slave U9 e LISA U15. L'omonimia dei chip da sola fallisce già nell'identificazione dei componenti fisici. Le due revisioni hanno un'origine progettuale comune. La conferma indipendente delle funzioni seriali viene dal datasheet AKM. [Manuale PC2, p. 2-4](https://civade.com/AudioPro/Kurzweil/Kurzweil_PC2_Series_Service_Manual.pdf#page=22) · [Schema 7-4](https://civade.com/AudioPro/Kurzweil/Kurzweil_PC2_Series_Service_Manual.pdf#page=106) · [Schema 7-5](https://civade.com/AudioPro/Kurzweil/Kurzweil_PC2_Series_Service_Manual.pdf#page=107)

## Predizione discriminante

Se una futura radice nativa qualifica il read LISA esistente come fase di verifica di un test analogo a quello PC2, nello stesso percorso deve apparire una scrittura word16 seguita dalla lettura word16 della stessa posizione effettiva sul ramo Y2, con esito dipendente dal confronto dei dati. Un percorso radicato che mostra solo una lettura con test di bit e dimostra l'assenza del write corrispondente smentisce questa interpretazione per quel percorso. La predizione resta da verificare. [Audit preesistente](../../../docs/pc1x-hardware-voice-interface-audit.md)

La URL dello schema PC1 ha fallito durante la consultazione web. Ho controllato il documento originale già verificato nell'archivio locale PC1X-065. Il registro delle fonti riporta provenienza, accesso e impronta.
