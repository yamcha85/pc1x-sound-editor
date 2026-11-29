# PC1X-114 — Predizioni LFO e nuove osservazioni

La formula congelata 50 × 2^(signed16(word)/1200) corrisponde ai due valori mostrati dal controllo PC2, entro 0,005 Hz. A 0,05 Hz predice 0,0500561 Hz; a 7,00 Hz predice 6,9991975 Hz. I controlli con indice +1, endian invertito e fattore 25 falliscono in entrambi i casi.

Le copie PC2 salvate differiscono dalla baseline per un solo byte, nella posizione LFO1 Min Rate prevista. Il codice relativo a 0,05 Hz era tuttavia già presente nel ledger: non è una nuova osservazione indipendente. Quello relativo a 7,00 Hz non risulta esposto nel ledger verificato. Non ci sono due nuovi codici validati.

Il reset programmato non è stato acquisito: dopo le due modifiche la sequenza GUI non ha prodotto il file di ripristino. Inoltre il Program è stato riaperto tra i salvataggi, diversamente dal protocollo di una sola apertura; la seconda variazione deriva dalla prima, non da reset intermedio. Non si attribuisce pertanto il livello GO predittivo richiesto, nonostante il diff isolato e la concordanza numerica. Le due etichette visualizzate sono state osservate nella GUI, ma non sono stati conservati screenshot separati per una verifica indipendente; le copie, le tracce e i dati grezzi restano local_only.

Il test usa PC2 Manager nel laboratorio isolato, con MIDI simulato e senza dispositivo fisico. Non dimostra frequenza effettiva sulla PC1X, validità dell’intero intervallo o scrivibilità. Nessuna modifica all’allowlist.
