# Proposta al coordinatore — primo parametro modificabile end-to-end

L'utente vuole arrivare a creare e modificare suoni profondamente, con verifiche concrete e poche operazioni fisiche. Suggerisco di affiancare all'inventario una milestone misurabile che porti **un singolo parametro**, in un contesto PC1X OS 1.01 chiaramente delimitato, dalla lettura alla modifica sicura e al ripristino.

1. Revisionare e riutilizzare le evidenze già disponibili, compresi i test isolati riportati per Filter Coarse e keymap, le catture affidabili, i rollback e i relativi limiti. Scegliere il campo che offre la migliore combinazione di prova, significato controllabile e semplicità di verifica. Non presumere che questi candidati siano già pronti alla scrittura generale.
2. Documentare cosa manca per quel campo e per uno specifico Program, layer, algoritmo e OS. Preparare offline validazione, rappresentazione tipizzata, diff limitato, backup e piano di ripristino, mantenendo il controllo disabilitato finché i requisiti non sono soddisfatti.
3. Se la documentazione e le prove esistenti non bastano, proporre **una sessione opt-in con al massimo 1–2 prove ad alto contenuto informativo**, descrivendo in anticipo ipotesi, risultati possibili e criterio di arresto. Riutilizzare le catture esistenti e richiedere il consenso specifico per le operazioni fisiche e MIDI.
4. Quando le evidenze e il consenso lo consentono, verificare sul Program di prova l'effetto della modifica, il readback e il rollback. Esporre nell'app soltanto l'ambito effettivamente verificato e mostrare esplicitamente ciò che resta ignoto.

La milestone può essere considerata raggiunta quando il percorso è ripetibile dall'interfaccia, il parametro mostra unità e valori fondati su evidenze, la modifica è confinata al contesto provato e il ripristino del backup è verificato. Conservare lo stato attuale 0/56 finché la revisione del coordinatore non autorizza una promozione circoscritta.

Per la pianificazione, suggerisco anche di revisionare le consegne PC1X-037, 038 e 040 e la PR dei task 056/057, così da chiarire quali dipendenze sbloccano il lavoro sull'editor. La misura del progresso dovrebbe includere parametri verificati end-to-end e funzionalità effettivamente utilizzabili, oltre a test e copertura dell'atlante.
