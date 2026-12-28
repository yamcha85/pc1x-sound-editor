# C-PC1X-157 — Curva dinamica della configurazione factory

ChatGPT coordinator, P1. Base 226fcf24daad4bd2004520846337b843cb430331.

Obiettivo: verificare se la configurazione factory seleziona una curva nota, in modo da usare la simulazione esistente come lettura condizionata e non attribuirla allo stato attuale del dispositivo. Dipendenze: C-PC1X-154, C-PC1X-155 e PC1X-214. Input: immagini PC1X-153 e PC1X-063, directory ROM locale, nessuna operazione fisica.

Metodo: seguire l'ID dell'oggetto di configurazione e la chiamata alla routine che costruisce la tabella; verificare posizione e valore della word e la risorsa corrispondente su entrambe le immagini. Replay esaustivo di 128 ingressi. Controlli negativi: distinguere altri oggetti della stessa famiglia, valori utente/runtime e curve diverse dalla scelta factory. Arresto se non è dimostrabile la corrispondenza tra oggetto, word e selettore oppure se le immagini divergono. Budget: una verifica statica e un replay tabellare; massimo una correzione. Consegna: report e manifest, self-review e gate metadata-only; nessuna affermazione sul dispositivo attuale né autorizzazione di scrittura.
