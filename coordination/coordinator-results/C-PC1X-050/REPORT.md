# C-PC1X-050 — esecuzione parziale verificata

Eseguiti localmente (Python unittest) 5 test sintetici del modulo `validate_semantic_invariants`, su copia locale ricostruita dal sorgente GitHub: **5/5 PASS** (unknown, duplicate identity, OS mismatch, inverted range, fractional integer bounds). Comando: `python -m unittest discover -s tests -v` dalla cartella temporanea di verifica. Nessun accesso a PC1X fisica.

**Non completato:** non è stata eseguita la suite originale del checkout GitHub; schema JSON originale e fixture non erano disponibili nel container locale e il download diretto era impossibile per DNS. Non si dichiarano superati i test di JSON Schema, CLI o integrazione. Restano da acquisire i file identici al repository, eseguire tutti i 16 test e CLI positiva/negativa e correggere eventuali anomalie. Stato C-PC1X-050 resta `in_progress`.
