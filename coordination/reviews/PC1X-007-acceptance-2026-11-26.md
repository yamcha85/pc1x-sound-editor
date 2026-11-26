# PC1X-007 — Accettazione e controllo del viewer Windows

Smoke test eseguito su Windows con Python e Tk 8.6, avvio reale da `start-viewer.bat`. Il viewer iniziale tagliava orizzontalmente il controllo Algorithm 2 e gli avvisi. Il correttivo `095c6a3754301f31e746533f055fa8297afe344a` adatta le dimensioni iniziali allo schermo, dispone il controllo nella riga successiva e manda gli avvisi a capo.

Riavviata l'app corretta. Dal selettore nativo è stato aperto un corpo sintetico di 1.218 byte. Usati click sui layer, scroll verticale e barra orizzontale. Sul layer 4 ho osservato offset assoluto 1185 / relativo 199 / raw 1B, offset 1212 / relativo 226 / raw 02 e relativo 227 / raw FE. Attivato il contesto Algorithm 2 solo per la fixture. La vista PC2 ha mostrato SW+SHP, 12 dB (PC2 sample) e unknown per 227. I controlli e gli avvisi risultano leggibili nella finestra verificata. La colonna Evidence contiene etichette lunghe che possono richiedere di allargare la colonna. Le due immagini mostrano solo i dati sintetici.

Il test di export verifica roundtrip JSON e il rifiuto del path sorgente e di un hard link con estensione JSON, con input immutato. Sette test mirati e 317 test Python completi passati, compilazione Python riuscita. Nessuna lettura di Program reale, prova hardware, trasmissione o conversione di valori PC2 in semantica PC1X.

- [viewer-layer-4-offsets.jpg](../results/PC1X-007/viewer-layer-4-offsets.jpg) — SHA-256 `d7567849a0329da48ce4ae15158b1926874a28781053325ec35d75b39fabec9e`
- [viewer-layer-4-pc2-labels.jpg](../results/PC1X-007/viewer-layer-4-pc2-labels.jpg) — SHA-256 `9dd1ec937c7a562fc3d95aa54531147e306191cdf80e25ec3f3e82206d9b20be`
