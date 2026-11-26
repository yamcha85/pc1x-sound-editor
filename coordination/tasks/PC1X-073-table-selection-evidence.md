# PC1X-073 — Identificare il significato della soglia e della selezione di tabella (P0)

Owner PC1X Next. Dipendenza: PC1X-072 accepted. Riusare il replay, i tre testimoni e gli ingressi locali già verificati di 069/072. Non ripetere 071 o Filter Coarse.

## Domanda discriminante
Dopo la sottrazione signed della soglia ROM e il BLT di 072, il fallthrough effettivamente osservato in tutti i nove replay utilizza il residuo per scegliere una risorsa, una voce di tabella, una coordinata interna o altro? Identificare il primo uso concreto e, solo se i dati lo consentono, il significato musicale. Non assumere pitch dalla formula 100×byte1+byte2+4800.

## Metodo delimitato
- Ripartire da commit 9748e9cafadd57dd7886b319ab566e66a2dbcf08 e dal confine BLT fissato nel report 072. Riprodurre baseline e due perturbazioni già esistenti, distinguendo campione reale e controllo sintetico. Tracciare l'origine del residuo attraverso registri/flag/memoria; uguaglianza numerica da sola non è prova. Separare addendi indipendenti e valore target; test negativo overwrite uguale e origine ignota.
- Seguire soltanto il fallthrough fino al primo uso non banale che dipende dal residuo (indirizzo, indice, confronto, argomento o scrittura); se è una lettura di tabella, verificare base, larghezza, indice/scala, limiti, valore e origine ROM. Confrontare elemento selezionato e coordinata relativa nei tre testimoni. Se il ramo resta invariato, dichiararlo; un attraversamento sintetico non dimostra comportamento su timbro reale. Non forzare valori arbitrari o range legali.
- Budget esplicito, massimo una routine aggiuntiva direttamente pertinente. Se il primo uso è ancora solo aritmetico, identificare se le evidenze di tabella o di contesto già disponibili possono discriminare un'ipotesi. Non prolungare semplicemente la trace per accumulare istruzioni. Se non emerge una relazione discriminante, fermarsi con NO-GO e una specifica osservazione mancante; il coordinatore decide se proseguire o cambiare strategia.
- Consultare schema hardware/diagnostica soltanto se un preciso accesso o confine ASIC impedisce l'attribuzione. Prima indicare sito, domanda e insufficienza dell'evidenza esistente; consultare la sola parte pertinente. Non mappare integralmente MABEL/LISA o cercare driver generici.
- Nessuna promozione semantica, codec, dominio, compatibilità OS1.01, UI, scrivibilità o export per inferenza. Nessuna prova fisica/TX/flash/installazione. Dati e trace proprietari restano local_only.

## Consegna
REPORT.md, manifest.json e summary aggregato in coordination/results/PC1X-073, con tabella dei tre testimoni, risultato differenziale, guardie e confine preciso, evidenze per distinguere interpretazioni concorrenti, esito GO/NO-GO separato. Eseguire i replay pertinenti e una volta il gate finale `python tools/run_task_checks.py` sul commit sorgente; dichiarare esiti e skip. NO-GO documentato è valido. Nessun nuovo task autonomo.
