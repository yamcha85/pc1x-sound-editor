# C-PC1X-074 — Audit indipendente ENVCTRL: cercare l'impronta numerica nelle due immagini fissate

Owner ChatGPT coordinatore. Priorità P0. Dipendenze PC1X-138, PC1X-082, PC1X-086.

## Ipotesi registrata prima della ricerca

La tabella ENVCTRL da 87 interi del blob Orkid fissato in PC1X-138 potrebbe essere presente come dati contigui nelle due immagini già fissate in PC1X-082/086. Questa prova misura presenza numerica. La provenienza del gestore e la semantica saranno verifiche separate affidate a Codex.

Verificare SHA Git del blob e SHA-256 delle immagini PC1 OS 2.02 e PC2 OS 4.00. Estrarre la tabella esclusivamente dalla funzione getEnvCtrl; controllo 87 elementi. Cercare tutte le occorrenze esatte della tabella completa come interi big/little endian a 16 e 32 bit. Come controllo per ciascuna rappresentazione cercare anche lo scambio di due valori distinti adiacenti al centro. Classificare un eventuale match per allineamento e unicità; registrare solo conteggi, mai offset o blob. Validare il metodo su una fixture sintetica con match a offset pari e dispari e una falsa sequenza con i valori scambiati. Stop dopo i pattern definiti. Nessun fit su frammenti, nessuna attribuzione di lettore o uso audio, nessuna estensione a OS 1.01.

Un match unico, allineato e con controllo scambiato assente rende prioritario un aggancio statico del lettore; zero match limita l'ipotesi alla rappresentazione contigua cercata. Consegnare strumento parametrico riusabile senza tabelle incorporate, report e manifest. Nessun hardware, MIDI, export binario o promozione.
