# PC1X-147 — Identità binaria Form 1

Baseline `d49126774e14f747a8e7ad99a29ef263413a497c`. Fissati i sei hash del manifest 097 e l’hash Piano & Strings del manifest 067. Quest’ultimo richiede il selettore attestato già gestito dal decoder 142. Se il file manca o la verifica si interrompe, registrare il blocco. L’OS resta un dato esterno all’interpretazione del frame.

Ogni verifica richiede contesto Form 1 esplicito e hash atteso. Decodificare con il parser esistente, ricostruire il corpo packed e l’intero frame in memoria da identità, selettori osservati, lunghezza, nome, delimitatori e checksum. Verificare anche la decodifica del corpo ricostruito. Il risultato del processo contiene esclusivamente esito, hash, conteggi e classe del primo scostamento.

Usare fixture sintetiche per checksum, padding, troncamento, larghezza e identità, byte opaco, bit order e contesto mancante. Il confronto vince solo a parità integrale del frame. Nessuna scrittura di frame su disco.
