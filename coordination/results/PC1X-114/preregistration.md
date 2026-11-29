# Predizioni LFO fissate prima delle nuove osservazioni

La formula rimane 50 × 2^(signed16(word big-endian)/1200), con tabella ancorata in PC1X-110/112 e tolleranza di 0,005 Hz per display a due decimali. Un singolo campo LFO1 Min Rate di Solar Lead, layer 1, Natural OFF, nel laboratorio PC2 087.

Due obiettivi di display preregistrati: 0,05 Hz e 7,00 Hz. Sono diversi dai valori di riferimento e dalle varianti conservate nel ledger LFO e si trovano nelle due fasce di passo osservate. La loro selezionabilità sarà verificata dalla GUI, senza assumere il codice. Per ciascuna osservazione occorrono salvataggio, nome e ID, gruppi DSP invariati, diff isolato, valore sul display e ritorno esatto alla baseline. Controlli congelati: indice +1, endian invertito e fattore 25. Nessun aggiustamento della formula.
