# PC1X-142 — Preregistrazione dell'ispettore offline

Baseline `12cedb32938041255f51097d8a7046df8a4c06ae`. Usare i parser e gli ID già presenti. Distinguere il formato espanso dei dump Form 1 dalla struttura di fabbrica verificata OS 2.02. Solo una corrispondenza con l'immagine o con un'attestazione di provenienza archiviata può stabilire il contesto OS. Non ricavare modello o OS dai soli byte del frame.

Congelare gli ingressi reali disponibili e i risultati attesi del confronto A/B prima di eseguire il nuovo comando sulle fonti reali. Confrontare per indice di layer e ID campo, riportando separatamente valori raw, interpretazione, osservazione e previsione locale. Calcolare le previsioni del compilatore esclusivamente quando contesto, layer e codice sono coperti dalle evidenze 128/133 e C071/C073. Per Function 01/02 usare l'evidenza strutturale 139. Considerare campi o layer mancanti come UNKNOWN con causa. Nessun assegnamento di scrivibilità o comportamento audio.

Testare il comando come processo su identità, differenza a un campo, troncamento, formato errato, OS sconosciuto, layer assente e codice non documentato. Validare il profilo e il diff macchina e controllare l'hash dei file originali prima e dopo. Tutti gli ingressi reali rimangono locali.
