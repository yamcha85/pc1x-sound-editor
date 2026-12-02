# PC1X-128 — Preregistrazione

Base `736e7a2d046901c3c80f5953ff797d68d1718719`. Testimoni OS 2.02 e tag 0x14 come in PC1X-125. Prima dei replay verificare gli hash degli artefatti, l'identità di tag dei tre testimoni e i controlli PC2 archiviati. Ancorare Phase a +51 nel layer espanso, +5 nel tag, e Shape a +52 nel layer espanso, +6 nel tag. Nel Program compatto la distanza dall'inizio del layer varia; usare l'identita del tag ancorato. Le varianti sono sostituzioni di byte in memoria limitate al record del singolo Program. Il replay deve leggere direttamente Phase dal record.

## Predizioni fissate prima del replay

Il chiamante applica la maschera 3 e ruota la word di due bit a destra. Per Shape 20/21 la routine raddoppia la word a 16 bit. Se il raddoppio signed supera l'intervallo −32768…32767, applica il complemento bit a bit alla word troncata. Shape 20 restituisce quel risultato. Shape 21 applica a seguire ASR di un bit, somma 0x4000 modulo 2¹⁶ e ASR di due bit. Shape 0 azzera D0.w e resta senza etichetta PC1X. A0 deve rimanere stabile al variare della fase entro lo stesso Shape e distinguere i tre target già osservati in PC1X-126. I valori D0.w sono esadecimali a 16 bit.

| Phase raw | Ingresso | Overflow signed del raddoppio | Shape 20 | Shape 21 | Shape 0 |
|---:|---|---|---|---|---|
| 0 | 0000 | no | 0000 | 1000 | 0000 |
| 1 | 4000 | sì | 7FFF | 1FFF | 0000 |
| 2 | 8000 | sì | FFFF | 0FFF | 0000 |
| 3 | C000 | no | 8000 | 0000 | 0000 |

## Condizioni e arresto

- Gate A: Solar Lead, griglia 20/21 × 0…3. Ripetizione della baseline 20/0 e controllo Min Rate su 20/0. Dieci replay al massimo, con verifica dell'ingresso dalla lettura nativa, delle rotazioni, delle maschere di conoscenza e della provenienza del ritorno. Il controllo cambia soltanto Min Rate di un'unità mantenendo Shape/Phase.
- Gate B: seguire i due risultati dalla stessa istanza di replay sino al primo consumo ancorato di ciascuno, entro 60 istruzioni complessive e al massimo una chiamata ulteriore con stato verificabile. Fermare il tracciamento del singolo valore a consumo, overwrite o input ignoto. Per discriminare dipendenza da Shape e Phase confrontare 20/0 contro 21/0, 20/0 contro 20/1 e il controllo Min Rate usando lo stesso sito e destinazione quando disponibili. Eseguire un controllo sintetico a parità di valore su una destinazione scritta solo se il replay conserva l'identità del writer. Se manca un lettore nativo nel limite, un'osservazione locale della cella attesta solo la provenienza del modello.
- Piano & Strings, riservato per le nuove predizioni: baseline 0/0 e variante 20/1, con radice e handler verificati. Le predizioni sono rispettivamente 0000 e 7FFF. A0 deve cambiare. Classic E Piano resta riferimento geometrico già noto. Nessuna correzione della formula dopo il confronto.
- Il GO è circoscritto al caso in cui le predizioni siano confermate e almeno un consumo o destinazione successiva sia verificabile con controllo discriminante. Le prove riguardano il compilatore OS 2.02 e questi punti campionati.

## Previsione della continuazione, prima dei replay

La decodifica statica dei due move dopo la chiamata indica due copie. Rispetto all'inizio del blocco emesso dall'handler, il puntatore lungo dovrebbe sostituire lo slot inizialmente azzerato a +4. La word dovrebbe essere appesa a +16 e avanzare A2 di due byte. I due writer vanno verificati partendo dallo stesso stato effettivo del ritorno. Il controllo sintetico verifica separatamente che riscrivere gli stessi byte cambi l'identità di provenienza, anche quando il valore è invariato.
