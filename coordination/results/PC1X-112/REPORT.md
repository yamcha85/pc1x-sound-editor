# PC1X-112 — Riscontro numerico della tabella LFO

Una formula esplorativa collega le word della tabella ROM letta dal tag 14 ai valori Hz mostrati dal PC2 Manager nei sei punti esaminati. Il calcolo usa la word come intero signed big-endian e applica **50 × 2^(word / 1200)**. Il fattore 50 è calibrato su quattro punti, mentre 1200 è un'ipotesi logaritmica ispirata alla scala in cent.

| Serie | Corrispondenze entro 0,005 Hz | Errore massimo |
|---|---:|---:|
| Derivazione, 4 codici | 4/4 | circa 0,00122 Hz |
| Verifica fuori dal fit, 2 codici | 2/2 | circa 0,00020 Hz |

I due codici di verifica non sono stati usati per calibrare i fattori, ma i loro valori grezzi e le etichette erano già visibili durante l'inventario preliminare. La verifica **non è cieca**. Gli indici spostati di uno, l'endian invertito e la scala alternativa 25 danno ciascuno 0/2 corrispondenze nei due punti di verifica. Il ledger PC2 è stato verificato con hash, diff isolati, reset e screenshot nei campi selezionati.

La tabella è ancorata alle letture dell'handler PC1X-110, senza ricerca di firme. Il byte consente di indirizzare 256 word entro l'immagine; la validità semantica dell'intero intervallo non è stabilita. La word della differenza compilata è distinta dalla prima word usata nella formula. Nel percorso di replay già disponibile non è stata trovata una lettura successiva delle due celle compilate; il loro consumer rimane aperto.

La formula è una corrispondenza esplorativa fra dati PC1 e display PC2 per i campioni esaminati. Non dimostra la frequenza generata dalla PC1X, una conversione universale o la scrivibilità.
