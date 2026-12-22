# C-PC1X-095 — Audit della prova storica FX

**GO limitato al readback storico e restore, non al dominio semantico.** La sorgente locale del 11 novembre 2026 documenta una prova fisica precedente su User 001 Solar Lead con FX-B 18: era stato generato il valore raw `0E → 10` al body+60. I tre frame originali baseline, readback e restore sono stati riletti offline e corrispondono ciascuno ai pin SHA e alla lunghezza 1419 dichiarati dalla sorgente. Il readback differisce integralmente dal baseline soltanto ai frame offset 94 e 1417; restore byte-identico. Hash verificati nuovamente dopo la lettura.

L'audit precedente PC1X-152 già esistente classifica i frame come Program verificati e registra un'unica differenza nel corpo al byte 60, `0E → 10`, con restore esatto. Non si tratta di una nuova sessione né di un nuovo confronto semantico: il valore del display per `10` non fu letto e l'audio non fu confrontato. La prova riferita non estende i quattro punti Reverb Time di PC1X-159, non verifica unità, dominio, altri effetti/Program/OS o scrivibilità generale e non autorizza nuove scritture. Baseline condivisa con le prove precedenti.

La ricerca testuale nelle note Markdown degli archivi storici ha trovato riferimenti a Mix Chorus e Reverb Time nelle serie 9–11 novembre già censite; questo non esclude altri nomi o fonti non testuali. Input e confronto dettagliato restano local_only; nessun hardware, MIDI, invio, installazione o modifica Program nella presente verifica. Nessun campo promosso.

**Self-review, non indipendente.** Il prossimo dato discriminante è il valore sul display associato a un codice intermedio in una nuova serie controllata, con provenienza e ripristino; qualsiasi prova fisica richiede una sessione esplicitamente richiesta e consensi specifici.

Gate metadata-only su `f7f495cb2f80ad8d1f73ebcdc5ad6640eff7d1c6`: PASS 3/3; full suite e Android NOT RUN. Log `%LOCALAPPDATA%/Temp/pc1x-checks-vmek8f9v`.
