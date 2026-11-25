# PC1X-063 — Provenienza degli argomenti dei quattro metodi

Il seguito dell'[audit CPU32](REPORT.md) completa il tracciamento dei quattro metodi raggiunti dal dispatch condizionale. Le destinazioni formano due coppie di lettura e aggiornamento di parole di stato da 16 bit, in due slot distinti.

## Percorso verificato

- Nella prima coppia, il setter copia direttamente la seconda parola di argomento nello slot. Il getter legge lo stesso slot.
- Nella seconda coppia, il metodo inoltra due parole dello stack a una routine che usa confronti signed. La prima parola abilita la scrittura per i valori da **0 a 3**. La seconda viene limitata all'intervallo **1–515** prima della scrittura. L'interprete riproduce la regola nei **144 casi** ottenuti mettendo alla prova le soglie e gli estremi del dominio signed a 16 bit.
- Nei primi tre passaggi del metodo, la parola di stato viene aggiornata, riletta dal getter e passata a un'altra routine, che la memorizza in un secondo slot. Il tracciatore segue il valore e la provenienza del dato in **24 prove di confine**. Nei casi osservati con selettore fuori intervallo, il primo setter lascia intatto il valore precedente e il metodo inoltra quel valore.
- Nei **quattro siti di chiamata** che alimentano i setter, la prima parola viene letta dallo stack precedente al tratto lineare verificato. La seconda proviene da un registro in ingresso a quel tratto. L'identità del dato prima di questo confine e il nome funzionale degli slot rimangono da stabilire.

Il risultato descrive routine e parole di stato dell'OS 2.02. Per attribuire una di queste operazioni a **Filter Coarse** serve ancora un percorso che parta da un descrittore noto o da una sua copia con provenienza verificata. La semantica ricavata in PC2 e le catture OS 1.01 restano fonti distinte. L'allowlist è invariata.

## Ricerca di ancoraggi alternativi

Delle 416 finestre Primary, 409 descrittori DSP di 48 byte sono distinti. **23** ricompaiono integralmente fuori dal Primary, per **35 occorrenze**. Sono tutte nella regione dei record adiacenti già delimitati per lunghezza. Gli operandi decodificati raggiunti dall'audit non puntano agli inizi di queste copie né ai byte candidati Filter Coarse al loro interno. Non è emersa alcuna copia integrale di un Program Primary. Il confronto copre copie identiche nell'immagine, mentre le rappresentazioni trasformate o costruite a runtime rimangono aperte.

## Riproduzione

Il [modello](../../../tools/pc1x_discovery/cpu32_arguments.py) segue i push, le letture relative a stack e `A5` e le chiamate dirette a routine brevi. Le scritture hanno effetto soltanto sullo stato Python dell'analisi. Il [comando](../../../tools/pc1x_discovery/cpu32_followup.py) ricostruisce il dispatch dal firmware verificato e produce un [riepilogo aggregato](followup-summary.json). Indirizzi e riscontri dettagliati restano fuori da Git.

```sh
python -m tools.pc1x_discovery.cpu32_followup path/to/archive.zip path/to/solar.syx path/to/piano.syx
python -m tools.pc1x_discovery.cpu32_followup path/to/archive.zip path/to/solar.syx path/to/piano.syx --local-output path/outside/git/method-arguments-v1.json
python -m unittest tests.test_pc1x_cpu32_followup tests.test_pc1x_cpu32_audit tests.test_pc1x_factory_miner tests.test_pc1x_preset_alignment tests.test_pc1x_firmware_evidence tests.test_pc1x_discovery tests.test_pc1x_semantic tests.test_triage_firmware tests.test_analyze_firmware tests.test_disassemble_candidates -q
python -m unittest discover -s tests -q
```

Sono passati **72 test mirati su 72** e **359 su 360** nella suite completa. L'unico errore è la verifica preesistente delle dipendenze tra code. Il riepilogo è stato riprodotto da una seconda esecuzione.

## Prossima verifica offline

Risolvere l'origine del puntatore usato a monte del caricamento dei Program, cercando una regola di copia o relocazione che predica i confini di almeno due record di lunghezza diversa e la posizione di un descrittore su un terzo Program riservato.
