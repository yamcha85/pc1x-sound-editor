# PC1X — Interfaccia hardware e limite del replay Note On

Questa nota integra, senza sostituire, la mappa [PC1X-065](../coordination/results/PC1X-065/REPORT.md) e il ponte [PC1X-120](../coordination/results/PC1X-120/REPORT.md). La domanda è se il trasferimento delle celle Release nella voce simulata dimostri già un accesso ai chip audio: **no, nei trace disponibili non è osservato un accesso alla finestra ASIC**.

## Cosa mostra la scheda

Lo [schema Young Chang PC1 Engine Board, rev. A ver. 1, 30 giugno 2003](https://www.kevinchant.com/uploads/7/1/0/8/7108231/pc1x_engine.pdf) identifica sul foglio 1 il microcontrollore **MC68331 U1**, la **SRAM 256K×16 U3** e la **Flash AM29F160 U4**. La versione di `docs/hardware.md` precedente a questa nota scambiava U3/U4: il riferimento della SRAM è corretto qui. L'inventario non prova la revisione o la configurazione fisica dell'esemplare dell'utente.

Sul foglio 2 la linea `/ASICS` della CPU abilita il decoder U9A; `CA15/CA16` selezionano MABEL master U8, MABEL slave U7 e LISA U13. I due MABEL sono collegati alle linee `SMA`/`SMD` che il foglio 4 porta ai quattro componenti `PC2ROM` e allo slot di espansione. Sul foglio 2 le linee `DACDATA`, `DACL_R` e `DACBCLK` partono da U8 e arrivano al DAC AK4382 sul foglio 5. LISA condivide le reti `KISI`, `KISO` e `/TOPO` con U8 nei fogli 2–3; il significato del protocollo e il percorso audio interno non sono stabiliti dal solo cablaggio.

Il [manuale di servizio PC2](https://www.synfo.nl/servicemanuals/Kurzweil/KURZWEIL_PC2_SERVICE_MANUAL.pdf) descrive test di registri MABEL/LISA e lettura della Sound ROM tramite MABEL. È un riscontro su **PC2**, utile per formulare ipotesi su dispositivi correlati, non prova dei registri, del firmware o della revisione PC1X. La Flash che contiene OS e Program non va confusa con le Sound ROM collegate ai MABEL.

## Riscontro nei dati già tracciati

1. PC1X-065 ha ancorato, per OS 2.02 e la configurazione compatibile con l'immagine, la finestra ASIC suddivisa in quattro sottowindow e la SRAM usata per dispatch e directory. La configurazione fisica del jumper rimane sconosciuta. Non pubblicare indirizzi o firmware.
2. Riapplicando il classificatore di PC1X-065 alle quattro sottowindow sullo **stesso grafo di 55.670 istruzioni decodificate**, si ottengono zero riferimenti assoluti riconosciuti alle due sottowindow MABEL, e per LISA quattro formazioni di indirizzo e una lettura, come già riportato da 065; zero riferimenti per la quarta uscita non collegata. È un controllo su operandi assoluti riconosciuti, non un censimento degli accessi indiretti, dei dati non riconosciuti o di tutto il firmware. Non dedurre che i MABEL non vengano programmati.
3. Ricontrollate le 12 tracce Note On 120 già fissate per hash: nelle 435–438 registrazioni runtime di ciascuna, dopo l'inizializzazione esclusa dalla traccia, **nessun accesso registrato si sovrappone alla finestra ASIC**. Il controllo include le condizioni sintetiche; non osserva il tempo successivo al punto di arresto, né attività hardware non modellata.
4. La `VOICE` nel replay è una **regione scratch artificiale del modello**, non un indirizzo di RAM della tastiera misurato. La copia delle celle Release nella voce simulata dimostra un passaggio fra strutture modellate, non una scrittura in un registro MABEL/LISA. Questo non invalida la provenienza provata in 120, ma ne precisa la frontiera fisica.

## Conseguenza per l'indagine

La prossima prova utile è legare una cella della voce compilata a un **accesso effettivo del firmware alla finestra MABEL/LISA**, seguendone origine, larghezza, direzione e percorso a partire da una radice ancorata. Il filtro sugli operandi assoluti non basta: servono anche registri base e indirizzamenti indiretti, con controllo per distinguere la sola formazione di un indirizzo da una lettura o scrittura. Un accesso a un registro, da solo, non ne prova il significato musicale.

I due audit di questa nota usano l'immagine OS e i trace identificati dai manifest 065 e 120. Gli script locali `%LOCALAPPDATA%/Pc1xResearch/PC1X-hardware-study/absolute-mmio.py` e `verify-note-window.py` conservano metadati e indirizzi fuori da Git; il documento dello schema è stato scaricato localmente con SHA-256 `4c7ae6eb07fb30fed29196b9ff62361020318c7266fb4f2648830bcec7e6abb5`. Nessun dispositivo, MIDI, firmware modificato o dato proprietario viene pubblicato.
