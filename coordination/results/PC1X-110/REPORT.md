# PC1X-110 — Provenienza dei due campi LFO candidati

**GO per la trasformazione strutturale del tag 14 nel replay PC1 OS 2.02.** Nel ledger PC2 Manager, le variazioni isolate e i reset verificati identificano LFO1 Min Rate al relativo +49 e Max Rate a +50. I sei file di variante/reset e i rispettivi screenshot corrispondono agli hash registrati. Queste etichette e unità sono osservazioni PC2.

La corrispondenza strutturale dei blocchi predice per il tag compatto 14 i byte +3 e +4. L'handler nativo installato legge effettivamente quei due byte, ciascuno a larghezza uno, nei tre testimoni 108. Per ciascuno consulta due word nella stessa tabella ROM con indice pari al doppio del byte. Scrive nel layer compilato il primo valore di tabella e una differenza fra i due, con un incremento condizionale secondo il ramo eseguito. L'output è rappresentato come word; l'unità e la conversione in Hz su PC1 restano sconosciute.

| Controllo offline | Esito |
|---|---:|
| Lettura dei due byte e due lookup con indirizzo previsto | 3/3 |
| Variazione sintetica del byte +3 cambia la prima word scritta | 3/3 |
| Variazione sintetica del byte +4 cambia la word della differenza | 3/3 |
| Variazione del byte adiacente +5 lascia invariate le due word | 3/3 |
| Replay completo ripetuto con dettaglio identico | 1/1 |

I valori alternativi sono modifiche solo nella copia in memoria del replay e non rappresentano valori PC1 certificati. La verifica associa sorgente, lettura, lookup e prime scritture nell'handler sul percorso delimitato. L'uso successivo delle word e la relazione con il suono non sono stati verificati. L'handler del tag 15 ha un ramo che può raggiungere il percorso del tag 14 e un ramo alternativo, ma l'origine del valore in assenza del tag rimane ignota. Nessuna estensione della scrivibilità o della semantica OS 1.01.
