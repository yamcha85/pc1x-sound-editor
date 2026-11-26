# C-PC1X-064 — Audit indipendente della copertura e dei livelli di prova

12/12 asserzioni di coerenza eseguite via JavaScript sui tre JSON GitHub, identificati dai blob nel manifest. Verificati: 56 ID atlas; unicità separata nei tre file; uguaglianza degli insiemi; coordinate e larghezze coincidenti; copertura e complemento; tutti i gate di modifica disabilitati; due soli A/B riportati; collocazione degli A/B entro il campo; proiezioni per i quattro layer.

## Risultato concreto per 067/069

- 56 campi candidati, 58 posizioni coperte su 232 del layer espanso; 174 posizioni non coperte da candidati, non necessariamente inutilizzate.
- 25 campi (27 posizioni dell'atlante, 28 includendo il candidato algoritmo a 180 non contato fra i 56 campi) interamente nella finestra relativa [150,230) del miner 062; 17 campi interamente nel descrittore [182,230). La copertura è solo un'intersezione di coordinate: non prova la semantica ROM né un passo fisso dei record.
- Tutti i 56 campi contengono una voce DEVICE_PC1X nell'atlante. Il tier identifica la categoria di evidenza, anche quando il testo dice non testato: NON è un booleano di conferma. Solo due record della matrice hanno un A/B storico con offset, Filter Coarse e keymap A. Per gli altri non esiste un A/B in questa matrice. Per i due esistenti sono riportati echo e rollback OS1.01, non una conferma semantica indipendente. Zero campi scrivibili.
- Per 067: mantenere separati presenza di una voce, tipo di prova, esito positivo/negativo/ignoto, contesto e autorizzazione. Non conteggiare le 56 etichette come verifiche dispositivo; nessun badge hardware positivo derivato dalla sola presenza del tier. Questo è un requisito di interpretazione dei metadati, non un difetto UI verificato.
- Per 069: Filter Coarse resta priorità; se si valuta una sola alternativa, keymap A ha un A/B storico ma il campo a due byte non è convalidato integralmente. Confrontarla con la word del blocco 0x40 dopo 068, che potrebbe avere provenienza più forte ma funzione sonora ignota. La scelta dipende dal risultato 068; non aprire una terza pista.
- Indicatori misurabili oggi: 56 candidati; 25 in finestra strutturale; 2 A/B storici riportati; 0 semantica end-to-end indipendente; 0 scrivibili. Nessuna percentuale arbitraria di completamento.

Nessun replay di firmware, verifica di file local_only, build Android o test fisico effettuato. Non alterato atlas, proof card, allowlist o codice. Le verifiche riguardano coerenza dei metadati, non accuratezza binaria o sonora.
