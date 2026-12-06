# C-PC1X-073 — Input A e Input B nel compilatore FUN1

**GO limitato al compilatore nativo OS 2.02.** Ho verificato i cinque hash di PC1X-133 e riutilizzato il replay CPU32 delimitato, con un oracolo separato costruito dalle celle della baseline. Ho eseguito 3 baseline e 9 varianti a un byte, ciascuna fino al ritorno del gestore in 25 istruzioni. Piano & Strings, già usato per la geometria, era riservato ai nuovi stimoli.

Su tutti e tre i Program, A=0x80 scrive 1024 a +8. B=0x80 scrive 1024 a +10 e B=0xFF scrive 2040 nella stessa word. La word dell'altro ingresso e il puntatore lungo a +4 conservano il valore della baseline. Le due word hanno writer distinti. I 27 confronti respingono i modelli signed, a word scambiate o con scrittura larga 4 byte. I controlli sono confronti contro le tracce delle nove varianti.

I codici alti sono sonde sintetiche. Restano aperti il dominio utente, il significato delle sorgenti e il consumo del puntatore. Il codice predice estensione senza segno e moltiplicazione per otto nella compilazione. PC1X-139 parte da questo confine per identificare valutazione e destinazione. Gli indirizzi, il replay originale e lo script di verifica restano locali. [Esiti aggregati](summary.json) · [Piano preregistrato](../../coordinator-tasks/C-PC1X-073-fun1-input-b-isolation.md)
