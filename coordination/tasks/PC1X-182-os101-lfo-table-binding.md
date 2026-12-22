# PC1X-182 — Collegamento statico della tabella LFO1 in PC1X OS 1.01

Owner PC1X Next · Priorità P1. Base/task start `fedd9ee0fa83b1d5f81a8b797e10b6e6e82fd448`; branch `codex/pc1x-182-os101-lfo-table-binding`. Dipendenze accepted: PC1X-153 (immagine ufficiale OS 1.01 e ancore), PC1X-181 (corrispondenza handler/record LFO1 OS 1.01 limitata) e PC1X-128 (associazione Shape 20 osservata nel replay OS 2.02).

## Domanda e ipotesi

Determinare se nell’immagine ufficiale PC1X OS 1.01 esista un collegamento statico univoco fra l’inizializzazione/registrazione usata dall’handler LFO1 e il record candidato, riallineato in PC1X-181, che conduce alla routine corrispondente a Shape raw 20. Il risultato può restringere l’incertezza sul percorso di ispezione LFO1; non dimostra l’esecuzione runtime o l’OS presente sullo strumento.

- **H1:** un solo percorso statico verificabile collega il riferimento alla tabella dell’handler al record e alla routine candidati, con data-flow e controlli negativi completi.
- **H0:** nessun collegamento diretto, più candidati equivalenti, inizializzazione indiretta non tracciabile o budget esaurito. Consegnare NO-GO/UNKNOWN senza cercare una seconda radice.

## Input e metodo

- Riutilizzare soltanto immagini PC1X OS 1.01/2.02 e artefatti fissati da PC1X-153/128/181, disponibili localmente e con hash verificati. Nessun download, nuovo Program o accesso hardware.
- Usare i risultati dettagliati local-only PC1X-181 per indirizzare **una sola ricerca mirata** di riferimenti alla tabella/descrittore dell’handler LFO1 in OS 1.01. Esaminare al massimo due radici candidate. Non estendere la ricerca ad altri tag, tabelle o parametri.
- Tracciare solo gli archi necessari: inizializzazione/registrazione del riferimento globale → puntatore al descrittore → record candidato → routine già mappata. Distinguere accesso al dato, uso del puntatore e destinazione; una costante isolata o una coincidenza di byte non è un collegamento.
- Budget massimo: 80 nuove istruzioni decodificate per immagine, aggregate fra le due radici; nessuna scansione o disassembly generale, nessun replay o esecuzione del firmware. Controlli negativi: riferimento a offset adiacente, record adiacente e puntatore/endianness errati. Fermarsi appena il collegamento è ambiguo o il budget termina.

## Gate e limiti

GO solo se input pinned, radice/i univoche, collegamento statico completo e controlli negativi passano entro budget. Anche con GO, riferire soltanto la relazione statica nell’immagine OS 1.01: associazione runtime Shape 20, comportamento sonoro, OS installato, compatibilità, dominio e scrivibilità restano UNKNOWN. PC1X-181 non viene riscritto né esteso retroattivamente; PC1X-054 resta blocked. Nessuna modifica ad allowlist/UI, writer, serializer, payload installabile, replay, emulator/device, MIDI/SysEx, installazione o prova fisica.

Conservare indirizzi, byte e trace solo in `%LOCALAPPDATA%/Pc1xResearch/PC1X-182`; Git contiene report aggregato non reversibile e manifest. Eseguire `python tools/run_task_checks.py --base fedd9ee0fa83b1d5f81a8b797e10b6e6e82fd448` e registrare SHA, esito, skip e limiti. Self-review separata da review indipendente.
