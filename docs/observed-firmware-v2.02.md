# Osservazioni misurate — firmware PC1X OS 2.02

Analisi eseguita sul pacchetto scaricato dalla [pagina ufficiale Kurzweil](https://kurzweil.com/pc1x/) tramite [workflow GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43317639549), completato con successo il 12 novembre 2026.

## Archivio e file

| Elemento | Risultato |
|---|---|
| ZIP ufficiale | PC1X_COMB202.zip |
| Dimensione ZIP | 1.082.834 byte |
| SHA-256 ZIP | 648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd |
| Membri | PC1X-README.html (15.501 byte); pc1xcomb202.mid (2.644.223 byte) |
| Messaggi SysEx logici | 37 |
| Dimensione aggregata SysEx | 2.622.217 byte |
| Frammenti eventi MIDI SysEx | 5.147 |

## Segmentazione ricostruita

| Messaggi | Dimensione di ogni messaggio | Frammenti MIDI |
|---|---:|---:|
| #0, header | 39 byte | 1 |
| #1-#35, dati | 74.919 byte | 147 |
| #36, footer | 13 byte | 1 |

L'inizio di ogni messaggio è F0 07 00 30 01 04.
Il settimo byte vale 01 per l'header, 02 per i 35 messaggi dati e 00 per il footer. **Interpretazione dei campi ancora da verificare.**

## Segnali di struttura interna

- I 35 messaggi dati hanno lunghezza **identica**.
- I segmenti #32, #33, #34, #35 sono byte-per-byte identici rispettivamente ai segmenti #28, #29, #30, #31 (stesso SHA-256).
- Nei messaggi dati, i byte in posizione 11 e 12 (conteggiando da 0) seguono una sequenza che interpretata come coppia base-128 aumenta di 32 per messaggio, fino al #31, poi ripete gli ultimi quattro valori. **Non è ancora certo che siano indirizzi di memoria.**
- **Ipotesi di codifica da verificare:** 65.536 byte binari, codificati con una classica conversione 7-byte→8-byte MIDI-safe, diventerebbero 74.899 byte. La lunghezza rilevata (74.919) differisce di **20 byte**, compatibili con un overhead di protocollo, ma non è ancora una prova del formato.

## Che cosa NON abbiamo ancora dimostrato

- La mappa dei campi SysEx, i checksum e gli indirizzi.
- Il procedimento esatto di decodifica 7-bit e l'eventuale compressione.
- La presenza o posizione di codice eseguibile MC68331 nell'update.
- Il formato della Sound ROM o la possibilità di aggiungervi campioni.

**Prossima fase:** confermare il packing 7-bit, ricostruire i blocchi binari e cercare tabelle/stringhe/istruzioni Motorola 68k con strumenti statici offline. Nessuna modifica dello strumento.
