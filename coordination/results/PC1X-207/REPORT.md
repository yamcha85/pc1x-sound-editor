# PC1X-207 — Lettura di layer dai dump osservati

Il comando `python -m tools.decode_pc1x_layer_firmware --program-file percorso.syx 1` legge il primo layer dei due Program supportati. Usa i valori del frame e le tabelle OS 1.01. Il campo `empty_or_absent` segnala i blocchi di modulazione senza contenuto. La versione installata resta da attestare.

Verificati 288 layer di 72 frame, 18 blocchi ambigui e 70 esclusioni. I due riferimenti storici coincidono con il factory nei campi confrontati. Le varianti leggono i valori effettivi del dump. Le verifiche di posizione e la replica sono in C-PC1X-148. Gate completo su d999fc0, 12/12, 602 test Python con 2 skip, test JVM e build Android debug e strumentale PASS. Nessuna installazione o prova hardware.
