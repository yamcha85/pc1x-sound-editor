# Preregistrazione PC1X-092

La geometria deriva dallo scanner nativo PC1X-064, dalla griglia espansa PC1X-089 e dai confini osservati esclusivamente su Solar Lead, unico controllo positivo. Prima di aprire Sawtooth fissiamo tre sezioni a coppie di tag. Tutti gli offset espansi sono relativi all'inizio del layer.

| Sezione | Tag PC1 | Blocchi PC2 (offset, byte) |
|---|---|---|
| Coppia iniziale | 0x10, 0x11 | (22, 8), (30, 8) |
| Coppia nella regione LFO dell'atlante | 0x14, 0x15 | (46, 8), (54, 8) |
| Coppia nella regione inviluppi dell'atlante | 0x21, 0x22 | (102, 16), (118, 16) |

Richiediamo una sola occorrenza per tag, coppia contigua e ordinata nel layer compatto, tag espansi ai confini fissati, e aggancio DSP identico e ordinato. Se il controllo Solar Lead fallisce sulla geometria interrompiamo l'applicazione a Sawtooth. Per ogni coppia contiamo uguaglianze byte e record interi, separando posizioni costanti, variabili e byte identificatori. Falsificazioni fissate: spostamento espanso di +1, scambio con l'altro blocco di pari ampiezza, rotazione di un layer solo come controllo discriminante quando il contenuto espanso cambia. Una geometria coerente con divergenze di contenuto vale come contraddizione dell'ipotesi di copia esatta, le lacune fuori dalla copertura restano unknown. Le etichette di famiglia seguono l'atlante.

## Applicazione del controllo Solar Lead

Il tag nativo `0x22` manca nei layer 3 e 4 di Solar Lead mentre è presente nella griglia PC2 espansa. La geometria universale della coppia inviluppi è falsificata nel controllo e quella coppia si ferma qui. Restano due sezioni indipendenti con confini verificati su tutti e quattro i layer, sufficienti per proseguire senza cambiare coordinate o criteri. Sawtooth non è stato aperto nella prima esecuzione.
