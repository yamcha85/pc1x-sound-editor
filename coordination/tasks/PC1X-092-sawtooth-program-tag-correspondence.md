# PC1X-092 — Corrispondenza strutturale Program Sawtooth (P1)

Owner PC1X Next. Dipendenze 064/089/090 accepted. Baseline 64fffa503267b3897893eb03ea5dc62007cb39ed. Obiettivo: capire quali sezioni oltre ai descrittori DSP possono essere correlate tra Sawtooth GM PC2 espanso e il Program PC1 compatto già ancorato. Lavorare sulla struttura di un solo timbro; non produrre un convertitore né un file suonabile. Misura: sezioni delimitate con corrispondenza verificabile, sezioni ambigue e non mappate.

## Input e metodo
Usare i riferimenti e hash già fissati in 089/090/079, scanner dei tag e dimensioni da 064, parser espanso/atlas già esistenti. Solar Lead come unico controllo positivo di geometria. Non ripetere il confronto keymap 091, né interpretare nuovi byte tramite semplice uguaglianza. Non leggere campioni ROM.
1. Preregistrare massimo tre sezioni non DSP candidate individuate dai confini già verificati (es. header di layer, inviluppi, LFO solo se il parser delimita effettivamente i blocchi). Definire per ciascuna la geometria prevista e un controllo che la falsifica prima del confronto Sawtooth. Se non esiste una coppia di sezioni motivata, stop NO-GO.
2. Verificare con Solar Lead il confine e la relazione strutturale scelta; applicarla senza adattamento ai due layer Sawtooth. Confrontare dimensione, ordine, byte corrispondenti e lacune, distinguendo dati di controllo costanti e valori variabili. Controlli confine spostato, sezione diversa e layer diverso dove discriminante. Non assumere corrispondenza semantica da sequenze uguali.
3. Consegnare una matrice sintetica per sezione: structural_match / contradiction / unknown, numero di byte/elementi confrontabili, condizioni e prova mancante. Non inventare coordinate, mapping, unità o range. Non modificare il piano 079 né produrre payload. Fermarsi dopo tre sezioni o al primo prerequisito non risolto; niente decompilazione globale.

## Consegna
REPORT.md + manifest.json in coordination/results/PC1X-092; hash, preregistrazione, controlli e risultati. Eventuale helper originale minimo, dettagli e derivati proprietari local_only. Nessuna modifica Android/registry/allowlist/serializer, MIDI, hardware, nuovi download o export. Gate unico dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.
