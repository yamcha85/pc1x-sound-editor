# C-PC1X-073 — Audit FUN1 nativo: isolare Input B e discriminare estensione signed/unsigned

Owner ChatGPT coordinatore. Priorità P0. Dipendenze PC1X-133.

## Ipotesi registrata prima del nuovo replay

Sulle tre geometrie già ancorate di PC1X-133 il byte Input B del tag 0x18 viene letto senza segno e influenza solo la word emessa a +10. Input A controlla solo la word a +8. Il puntatore lungo a +4 resta identico alla baseline. Il passaggio è limitato al compilatore OS 2.02 e termina al ritorno nativo.

Fissare gli SHA del replay, geometria e sorgenti PC1X-133 e riusarne il setup, con un oracolo separato calcolato dall'input e dalle celle della baseline. Provare per ogni Program una baseline fresca e tre modifiche su copia in memoria: A=0x80, B=0x80 e B=0xFF. I valori sono sonde sintetiche per discriminare l'estensione e non entrano in un dominio utente. Attesi rispettivamente 1024, 1024 e 2040 nella sola word target. Piano & Strings è riservato per questi nuovi stimoli, con geometria già esposta.

Verificare il singolo byte alterato, la stessa identità di Program/layer, il sito distinto di scrittura, i valori delle tre celle e il ritorno. Controlli negativi per ogni variante: parole scambiate A/B, modello signed e scrittura larga 4 byte. Richiedere divergenza dal valore della baseline per il campo perturbato. Max 12 condizioni e 60 istruzioni del gestore per condizione. Arresto su provenienza ignota, indice fuori dallo stato verificato, writer inatteso o primo ritorno. Non eseguire il puntatore. Il successivo consumatore è un compito distinto di Codex.

Consegnare righe aggregate, provenienza, report e manifest. Script, indirizzi, tracce, firmware e input non pubblici restano locali. Nessun dispositivo, MIDI, firmware modificato o promozione.
