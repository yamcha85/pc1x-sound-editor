# C-PC1X-082 — Riduzione dei costi del flusso di coordinamento

## Obiettivo e contesto

Su richiesta del proprietario, ridurre letture e lavoro duplicato senza modificare missione, ruoli, controlli, consenso o criteri di accettazione. Base `52be34a`; code e gate esistenti restano le fonti ufficiali. PC1X-164 è già assegnato all'esecutore e il suo branch remoto esiste; non alterare task o branch altrui.

## Metodo e criterio di arresto

1. Preparare un riepilogo read-only delle due code, compatto, con dipendenze e possibili branch remoti di task non conclusi; evidenziare che riferimenti remoti, PR e disponibilità possono essere incompleti o non aggiornati. Nessuna sincronizzazione o claim implicito. Errori di struttura o dipendenze non valide devono interrompere il comando.
2. Aggiungere due skill brevi, compatibili con OpenCode, una per il coordinamento e una per la review, usando fonti e gate esistenti senza duplicare le regole. Nessuna riduzione delle verifiche, né automazione hardware.
3. Testare casi sintetici, dipendenze cross-queue, ID duplicati, branch con suffissi, input mancanti e output reale compatto; misurare byte del riepilogo rispetto alle code. Non inferire risparmi monetari senza dati di fatturazione o sperimentazione comparabile.

Consegnare script, test, skill, report e manifest; eseguire il gate completo sul commit sorgente. Fermarsi a questi due percorsi: nessun cambio modello, billing, configurazione globale o apertura di nuove ricerche.
