# PC1X-102 — Ancoraggio differenziale del buffer Program

**NO-GO per la provenienza del buffer.** L'eseguibile originale PC2 Manager 1.1 con hash fissato ha aperto la copia locale dell'archivio verificato. L'apertura di Solar Lead si è fermata con il messaggio «MIDI device couldn't be opened» nell'ambiente senza dispositivi. Non è stato raggiunto uno stato A utilizzabile, quindi il confronto A/B/A′ e il holdout non sono stati eseguiti.

Le ancore di Solar Lead, Classic E Piano e Piano & Strings sono state fissate prima dell'osservazione. Entrambe le ancore distinguono i tre Program a coppie e hanno la distanza prevista di 54 byte. Le impronte sono nella preregistrazione e i byte restano locali.

Il preflight ha confermato rete none, nessun device passato, input montato in sola lettura, assenza di privilegi e hash dell'eseguibile originale. Un processo separato ha ricevuto Permission denied su /proc del target; un supervisore Perl che ha avviato il target ha invece aperto la sua memoria con i permessi ordinari, senza elevazione. Il contenitore è stato arrestato dopo la prova.

Nello stato iniziale, prima di aprire l'archivio, il supervisore ha letto 15.912.960 byte di regioni private anonime leggibili e non ha trovato la coppia Solar Lead nella geometria prevista né in ordine inverso. La selezione effettuata non copre tutte le regioni private, quindi questo risultato non dimostra l'assenza globale di copie. Non è stato prodotto un dump della memoria. Non si attribuisce alcun indirizzo a un buffer Program.

Per ripetere l'esperimento serve rendere disponibile all'eseguibile originale un ambiente MIDI simulato compatibile e autorizzato dai vincoli del task, senza dispositivi reali e senza modifiche all'eseguibile. Nessuna lettura di campo Depth o funzione del motore PC1X è stata dimostrata.
