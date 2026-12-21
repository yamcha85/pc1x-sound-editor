# PC1X-171 — Mappa hardware statica e classificatore CPU

**Esito: accepted in self-review, non indipendente.** GO limitato alla classificazione delle finestre OS 2.02 e dei collegamenti schematici; NO-GO per trasferimento parametri, semantica audio o scheduling.

## Base e perimetro

- Task start sulla base aggiornata: `95739be7dada502c58faeee2308b265de31f9a7f`; claim `ad0a493`; implementazione riusata `125298d`, chiarimento dei limiti JSON `0f3c3f4`; gate finale eseguito sull'HEAD pulito `b13770efe9d8a05c5b9fae5ede5e0f3ce13d605f`.
- Branch locale: `codex/pc1x-171-hardware-map-main`. La mappa e il classificatore riusano il risultato PC1X-171 già prodotto; non è stata avviata una nuova ricerca o scansione.
- PC1X-166 resta la diversa consegna Android Envelope sul branch remoto `origin/codex/pc1x-166`; nessuna modifica a quel branch. Lo storico conflitto d'ID è risolto rinominando il task hardware PC1X-171.
- Perimetro della mappa: schema Young Chang PC1 Engine Board Rev A Ver. 1 e configurazione chip-select dell'immagine PC1X OS 2.02 fissata da PC1X-065. Revisione installata, jumper J2, firmware installato e mappa OS 1.01 restano `UNKNOWN`.

## Risultato statico

| Chip select | Intervallo CPU half-open | Ciclo decodificato | Destinazione / condizione |
|---|---|---|---|
| CSBOOT | `0x000000–0x100000` | word 16-bit, R/O | Flash U4 solo se J2 la instrada a CSBOOT/CS0 |
| CS0 | `0x100000–0x200000` | word 16-bit, R/O | stessa condizione J2 |
| CS1 | `0x200000–0x300000` | word 16-bit, R/O | possibile U4 nella posizione J2 alternativa; destinazione fisica `UNKNOWN` |
| CS2 | `0x300000–0x400000` | word 16-bit, R/O | stessa condizione J2 alternativa |
| CS3 | `0x400000–0x480000` | word 16-bit, R/W | SRAM U3 256K×16, nel modello statico |
| CS8 | `0x600000–0x620000` | word 16-bit, R/W | decoder U9A; cablaggio Y0→U8 MABEL master, Y1→U7 MABEL slave, Y2→U13 LISA, Y3 non connesso |

R/O e R/W descrivono i cicli configurati dall'immagine OS 2.02, non risposte fisiche, programmazione Flash o permessi di editing. Le finestre CS1/CS2 non provano che U4 sia fisicamente collegata lì. Gap e finestre non mappate restano sconosciuti. Gli ingressi CA15/CA16 non hanno combinazioni risolte: nessun intervallo figlio da 32 KiB è inventato. Sound ROM, DAC e collegamenti MABEL/LISA non ricevono un indirizzo CPU dedotto dai soli nomi dei segnali.

La mappa distingue i dati statici dai limiti firmware: PC1X-065/122 riportano una lettura LISA assoluta word16, zero scritture e zero riferimenti assoluti MABEL riconosciuti nel perimetro esaminato; non è un censimento degli accessi indiretti o del traffico runtime. PC1X-123 non ancora il contesto runtime del chiamante LISA; PC1X-141 non dimostra l'identità fra callback PIT e descrittore della voce LFO; PC1X-163 non stabilisce la mappa hardware OS 1.01.

Diagramma funzionale; le linee continue rappresentano selezione/cablaggio statico nel contesto dichiarato, mentre la linea tratteggiata indica un percorso runtime non provato:

```mermaid
flowchart LR
    CPU["MC68331 U1"] -->|"CSBOOT/CS0 · J2 condizionale"| FLASH["AM29F160 U4"]
    CPU -->|"CS3"| SRAM["SRAM U3"]
    CPU -->|"CS8 /ASICS"| DEC["U9A 74VHC139"]
    DEC -->|"Y0"| MM["U8 MABEL master"]
    DEC -->|"Y1"| MS["U7 MABEL slave"]
    DEC -->|"Y2"| LISA["U13 LISA"]
    MM -->|"SMA/SMD/SMOE"| ROM["PC2ROM e J7"]
    MS -->|"SMA/SMD/SMOE"| ROM
    MM -->|"DACDATA/DACL_R/DACBCLK"| DAC["U28 AK4382"]
    MM ---|"KISI/KISO/TOPO · protocollo UNKNOWN"| LISA
    CPU -.->|"consumer o scheduling non ancorato"| PARAM["Parametri voce / percorso runtime"]
```

## Riproducibilità e test

- Verificati senza copiare contenuti proprietari **7/7** pin locali registrati nel manifest della consegna sorgente: sei input (schema, diagramma, manuali CPU, archivio OS e provenance) e l'aggregato `memory-edges-v2.json`.
- Riprodotte dall'aggregato PC1X-065 **6/6** finestre `rooted_windows`; intervalli e valori coincidono con `hardware-map.json`.
- `python -m unittest tests.test_pc1x_hardware_map -q`: **6/6 PASS**. I casi coprono limiti inclusivi/esclusivi positivi e negativi per ogni finestra, gap, range figli ASIC non noti, input invalido, sovrapposizioni e fail-closed.
- JSON mappa e fonti validi.
- `python tools/run_task_checks.py --base 95739be`: gate completo **PASS 12/12**, scope `full`, `dirty=false`; Python **541 test, 2 skip**; Android PASS usando l'SDK locale tramite `ANDROID_HOME` e `ANDROID_SDK_ROOT` impostati solo per il processo.
- Log gate locale: `%LOCALAPPDATA%/Temp/pc1x-checks-c8v7xi92`. Nessun emulatore/dispositivo, test strumentale, CI, MIDI, audio o hardware.

## Prossimi esperimenti offline discriminanti

1. Riprendere il chiamante LISA solo dopo aver ancorato una radice che preservi A5 e il writer della guardia; cercare un percorso che raggiunga il read word16 e confrontare un controllo negativo. Sbloccherebbe soltanto la classificazione del percorso di lettura, non la semantica del registro.
2. Cercare una catena statica bounded da un produttore con base/alias ancorati verso MABEL/LISA oppure verso callback PIT e la stessa voce LFO. Fermarsi senza identità del descrittore e controlli positivi/negativi. Potrebbe sbloccare l'ispezione del percorso di trasferimento o scheduling, non l'editing.

Self-review, non indipendente. Nessuna promozione allowlist, prova fisica, scrittura, installazione, flash o MIDI/SysEx outbound. Il branch non è pubblicato; PR e stato remoto non verificati.
