# Review coordinatore — PC1X-062 / PC1X-064, 2026-11-26

## Decisione

Revisione statica e confronto indipendente degli aggregati completati. PC1X-062: idoneo al consolidamento come evidenza strutturale read-only, condizionato ai replay/test della PR 067. PC1X-064: stesso esito condizionato, con precisazioni obbligatorie sotto. Entrambi restano submitted fino alla verifica di integrazione. PC1X-067 è già in_progress e resta proprietario di codice, test e integrazione; nessun task duplicato.

Fonti fissate: PC1X-062 229d658c070ec55a5d6dc8a40bb749bf8f9bbe1a; PC1X-064 2b6e8f463b8a540b2a81e7897550ebb9d5097027. Consultati report, manifest, summary, factory_miner.py, preset_alignment.py, test_pc1x_factory_miner.py e pc1x_object_provenance.py. Nessuna acquisizione proprietaria.

## Verifiche indipendenti eseguite dal coordinatore

14/14 asserzioni sui JSON di consegna ottenuti a commit fissati, eseguite via JavaScript:
1. Hash sorgenti comuni identici fra i due riepiloghi.
2. Hash riepilogo 062 coerenti con manifest 062.
3. Hash riepilogo 064 coerenti con manifest 064.
4. Istogramma record: 7+19+37+65 = 128.
5. Istogramma pesato: 7+38+111+260 = 416.
6. Partizioni finestre: 8+329+79 = 416.
7. Partizioni Program: 2+101+25 = 128.
8. Somma cluster algoritmo candidato: 219+194+3 = 416.
9. Per ogni partizione: conteggi finestre identici per scanner nativo, predittore strutturale e miner; record esatti identici; zero finestre extra.
10. Terminatori scanner: 128/128.
11. Blocchi attraversati: 117+4719+1158 = 5994.
12. Copertura Primary nel contenitore: 128, con 521 Program su 1760 oggetti.
13. Zero promozioni di scrittura nei due manifest e nel riepilogo 064.
14. Manifest 064 fissa esattamente il commit di consegna 062.

Questi controlli accertano coerenza interna e collegamento fra le consegne, NON ricalcolano gli hash dei file local_only e NON costituiscono replay indipendente del firmware. Le 416 finestre non equivalgono a 416 parametri né a 416 layer con semantica verificata. I due metodi strutturali condividono corpus, ancore e dipendenze: la convergenza non è prova indipendente del significato sonoro.

## Correzioni/precisazioni per PC1X-067

- 064: in layout_audit il controllo wrong_os_rejected modifica soltanto version nella prediction e chiama layout_match, che confronta esplicitamente le versioni. Il 128/128 è un test del gate di metadati, non una verifica di incompatibilità binaria OS1.01. Esplicitare questo limite nel report, catalogo e denominazione/descrizione del contatore; aggiungere test unitario del gate se manca. Analogamente distinguere wrong_record_rejected (identità) da wrong_record_geometry_rejected (geometria). Non introdurre nuove prove fisiche.
- 062: la deduplicazione atlas_positions associa posizioni relative ricavate dalle finestre dei descrittori a offset dell'atlante del layer espanso. Preservare espressamente la coordinata descriptor-relative, non attribuire le 28 posizioni a campi ROM con offset assoluti o stride fisso. Non propagare osservazioni sui valori come range legali.
- 062/064: l'input archive viene letto per hash e riaperto per parsing in data_blocks; ATLAS.read_text(...).encode(...) normalizza eventuali newline prima dell'hash. Per il replay riproducibile usare lo stesso buffer di byte per hash e parsing, o verificare nuovamente l'hash a fine elaborazione e dichiarare se l'atlante è hashato come byte raw o testo normalizzato. Non bloccare l'integrazione per una variazione del digest dovuta esclusivamente alla normalizzazione documentata; conservarne entrambe le rappresentazioni se necessario.
- La suite 062 (340/341) e 064 (381/382) dichiarano un errore già noto sulle code, corretto da 056: richiedere suite verde su main consolidato, senza ignorare quel test. Ripetere i replay con gli ingressi locali esatti e documentare eventuali differenze. Zero promozioni semantiche e allowlist invariata.

## Impatto sul prodotto

Consolidare una rappresentazione affidabile delle posizioni e dei limiti dei descrittori OS2.02 come evidenza del catalogo, in sola lettura. Non aggiungere controlli editabili né creare nuovi ID per le finestre. Zero nuovi candidati statistici in 062 e zero letture Filter Coarse ancorate in 064 sono esiti validi; la priorità successiva resta il primo parametro end-to-end. Nessuna prova hardware, TX, build Android o suite Python eseguita direttamente in questa revisione. Nessuna PR aperta rilevata e nessuna run PR trovata per 062 nel controllo del coordinatore.
