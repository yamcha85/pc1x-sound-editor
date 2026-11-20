# C-PC1X-029

La reference C-PC1X-028 usava Array.every, che salta indici mancanti. La nuova reference la supersede: richiede byte densi e width 1/2, le sole larghezze dell'atlante v0.14 ispezionato. Mantiene ordine raw, senza conversioni semantiche. Una nuova larghezza richiede revisione esplicita. 16 casi sintetici eseguiti con implementazione equivalente nell'ambiente JS del coordinatore; file reference non eseguito separatamente. Nessun test Android, hardware, modifica allowlist o TX.
