# PC1X-121 — Nessun consumo Release nelle prime 40 istruzioni della voce

**Esito: nessun consumer trovato nella finestra esaminata.** Dopo la copia Note On di PC1X-120, le celle candidate livello e tempo Release1 nella struttura voce restano intatte per le successive 40 istruzioni: nessuna lettura né scrittura sovrapposta è osservata nei tre testimoni, per ciascuna delle tre varianti. Il replay si arresta al budget preregistrato, senza raggiungere un nuovo chiamante. Non si può concludere che i parametri non vengano utilizzati più avanti o su un altro percorso.

| Condizione | Writer finale del livello dopo 40 istruzioni | Writer finale del tempo | Accessi alle due celle |
|---|---|---|---:|
| Baseline tempo 0 | copia a quattro byte di 120 | stessa copia | 0/3 |
| Tempo 33 | copia a quattro byte di 120 | stessa copia | 0/3 |
| Livello adiacente, tempo 0 | copia a quattro byte di 120 | stessa copia | 0/3 |
| Riscrittura sintetica identica del livello dopo la copia | writer sintetico rilevato | copia originale | 0/3 |

La riscrittura del controllo avviene solo in memoria simulata: mantiene il valore e sostituisce l'identità del writer, dimostrando che la verifica non si basa soltanto sull'uguaglianza numerica. Il tempo conserva il writer della copia. Per le nove esecuzioni ordinarie, tutti gli accessi registrati nella finestra corrispondono al prefisso delle tracce Note On di PC1X-120. La copia originale è verificata per indirizzo sorgente e destinazione, larghezza, dati e writer dei due byte; il collegamento del layer e la selezione della voce derivano dal ponte ancorato e dalle precondizioni di 120, non da un nuovo consumer Release.

Il replay usa gli stessi tre testimoni e le stesse precondizioni 068/069/120, incluso il testimone riservato, e si ferma prima dell'istruzione 41. Due esecuzioni producono trace privati byte-identici. Il verificatore controlla stop, 40 passi, assenza di accessi sovrapposti, writer finale, controllo sintetico e corrispondenza ai nove prefissi precedenti.

Il risultato è limitato a questa finestra del modello OS 2.02. Il calcolo dell'inviluppo, il tempo in secondi, Natural, Note Off, comportamento audio e scrivibilità rimangono ignoti; nessuna modifica all'allowlist. La sola precondizione discriminante per proseguire è una **continuazione runtime ancorata oltre la frontiera di 40 istruzioni**, con stato e provenienza conservati fino al primo accesso o a un nuovo arresto motivato. Non cercare altri offset alla cieca né forzare Note Off.

[Preregistrazione](preregistration.md) · [PC1X-120](../PC1X-120/REPORT.md) · [Manifest](manifest.json)
