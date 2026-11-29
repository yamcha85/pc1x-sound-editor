# PC1X-115 — Compilazione dei segmenti Ampenv

Il percorso nativo OS 2.02 copia nel layer compilato i byte strutturalmente corrispondenti ad Attack1 Time e Release1 Time del PC2. Il risultato riguarda tre testimoni ricostruiti, uno riservato, ed è una prova di provenienza e copia, non ancora una conversione in secondi o una verifica sonora.

Il tag 0x21 è presente una volta per layer e coincide integralmente con i blocchi espansi di Solar Lead e Piano & Strings in 8/8 layer storici e 8/8 layer PC2 corrispondenti. Le catture storiche OS 1.01 riferito e il PC2 sono confronti strutturali, non repliche hardware indipendenti del replay OS 2.02.

Nel replay il byte Attack1 candidato fa parte di una lettura e scrittura diretta di una word di due byte; modificare solo il tempo cambia il byte corrispondente della word scritta in 3/3 casi. Il controllo sul livello adiacente cambia invece l’altro byte. Il byte Release1 candidato è letto e scritto separatamente in 3/3 casi; il controllo sul livello adiacente lascia invariato il tempo scritto. Le varianti usano valori osservati nel PC2 e sono applicate solo in copie di memoria.

Nei tre baseline il tempo Release1 letto è zero: il percorso scrive successivamente 100 nel byte compilato del livello precedente. Con il tempo alternativo non zero questo sovrascrivere non avviene; anche la perturbazione del livello può essere annullata da tale percorso. È una condizione osservata nel replay, non una conversione universale. Non è stato stabilito se il flag Natural condizioni il ramo.

Il ledger verifica tre varianti isolate e screenshot per ciascuno dei due tempi, oltre a nove reset identici del contesto per altri campi; non risultano reset esplicitamente etichettati per i due tempi stessi. La formula in secondi resta limitata alle osservazioni PC2. Nessuna prova di scrivibilità o promozione allowlist.
