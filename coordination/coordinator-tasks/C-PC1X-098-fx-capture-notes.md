# C-PC1X-098 — Valori FX nelle note delle catture storiche

Owner ChatGPT coordinator, P1; base `3d6bc67fe1767f2ae338acd043318a1e922e6422`. Dipendenze PC1X-152/157/159 e C-PC1X-095. Obiettivo: verificare se i campi `operationNote` delle 142 catture già inventariate contengano un valore Mix Chorus o Reverb Time con contesto e frame che possa costituire osservazione indipendente oltre le serie note; non riaprire milestone Solar Lead né avviare hardware.

## Metodo e limiti
Fissare prima e dopo hash e conteggio dei 142 file `.properties` nelle 13 cartelle storiche; leggere solo il campo `operationNote` cercando termini chorus/reverb/rvrb/riverbero e verificare eventuali candidati contro l'inventario PC1X-152, hash frame, note originali e punti già noti. Un candidato richiede valore display esplicito, contesto Program/FX/OS documentato, catena A/B/restore e indipendenza dimostrabile; assenza di uno qualunque implica NO-GO, non prova dell'assenza universale. Nessuna scansione indiscriminata di altre fonti, pubblicazione di note private, dump, firmware o identificativi personali. Non modificare capture, applicazione, allowlist o Program.

Budget una passata sui 142 metadati e verifica di soli match; fermarsi su conteggio diverso o input non leggibile. Nessuna nuova prova fisica/MIDI o installazione. Report e manifest nella propria coda, gate `python tools/run_task_checks.py --base 3d6bc67fe1767f2ae338acd043318a1e922e6422`, self-review esplicita, prossimo ostacolo preciso.
