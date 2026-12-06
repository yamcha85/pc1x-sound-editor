# PC1X-141 — Provenienza del primo ripristino

| Passaggio | Verificato | Arco aperto |
| --- | --- | --- |
| Nodo voce PC1X-132 → descrittore corrente → collegato | Salva il cursore nel corrente. Dopo il postincremento legge il collegamento e ripristina A3 dal descrittore selezionato | Writer e identità del descrittore collegato |
| Configurazione PIT → vettore → gestore | PICR/PITR abilitanti nel codice e pubblicazione del gestore nella tabella VBR | Invocazione effettiva nella stessa catena causale |
| Gestore PIT → callback iniziale | Cella pubblicata dalla configurazione, callback di solo ritorno | Nessuna lettura della voce in quel callback |
| Setter alternativo → callback e testa/cursore | Due celle ricevono lo stesso puntatore dallo stack. Il setter pubblica anche il puntatore al callback alternativo | Chiamante, valore dell'argomento e primo writer degli elementi |
| Callback alternativo → A4 → A3 → fetch lungo | Selezione dalla lista, ripristino dal descrittore e salto indiretto nella decodifica statica | Inclusione della voce LFO e provenienza dei byte 302–305 e 318–321 |
| GPT | Screening limitato a configurazione e timer compare nelle forme immediate assolute | Catena di abilitazione, vettore e handler non radicata |

Sulle sei istantanee PC1X-132 il predicato di identità respinge la stessa destinazione da un'altra voce, il callback compilato, A3 a −2 e +2 e il fetch word. Due modelli senza PIRQL o senza PITM non possono armare il medesimo percorso PIT. La geometria attesa mantiene A3 a voce+306 alla consegna del puntatore Shape.
