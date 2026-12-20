# C-PC1X-080 — Preregistrazione

Prima di leggere nomi o valori delle differenze, sono fatti soltanto gli esiti PC1X-163: ID 241 offset 21; ID 242 offset 23/330; record a lunghezza invariata e tutti gli altri record comuni identici.

## Regole e predizioni discriminanti

- Il confine è `payload_start = 4 + BE16(record[4:6])`. Il nome candidato occupa `[6, nul)` entro quel confine ed è ASCII stampabile; `[nul, payload_start)` è intestazione/residuo separato; `[payload_start, fine)` è payload.
- Se l'offset 21 o 23 cade nel nome, la differenza corrispondente è una modifica di nome, non di payload. Se cade nel residuo è intestazione opaca; se cade nel payload è una modifica di payload. L'offset 330 segue la stessa regola, senza presumerne la regione.
- Se i nomi hanno lunghezze diverse, il payload viene confrontato dal proprio `payload_start`: gli offset assoluti successivi non sono automaticamente omologhi. Una corrispondenza raw residua non va nascosta da questa analisi.
- Il partizionamento deve spiegare tutti e tre gli offset e non creare nuove differenze: la somma di record identici, soli nomi diversi, solo residui diversi e solo payload diversi deve restare 353/355, coerentemente con i casi misti.

## Controlli fissati

- Parser: ID 174 `Sawtooth Wave` e 274 `Marimba`, già documentati in PC1X-109, devono essere recuperati nel record 2.02 e avere nome/payload identici fra immagini. Sono controlli noti, non holdout indipendenti.
- Negativi: scambio 241↔242 non conserva i nomi; ID duplicato errore; record troncato, NUL assente, byte non stampabile o confine fuori record errore. Test sintetico per confine spostato e nome di lunghezza diversa.
- Documenti: solo corrispondenza esatta fra nome completo e manuale PC1/catalogo PC2 già locali. Assenza di match o match parziale = semantica `UNKNOWN`; nessuna inferenza sul campione.
- Arresto: tutti e tre gli offset classificati oppure STOP motivato su confine invalido. Nessuna analisi di altri offset o consumer.

L'esito atteso non è prescritto: sono validi nome, residuo, payload o caso misto. Nessuna prova runtime, audio o scrittura è autorizzata da questo confronto.
