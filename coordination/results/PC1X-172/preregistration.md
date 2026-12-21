# PC1X-172 — Preregistrazione dell'integrazione v3

## Base e input

- Task start: `9cc35b7f67a411191de5d5c1aff165d56742ada8`; claim: `4e9ae24`; branch `codex/pc1x-172-envelope-v3-integration`.
- Consegna sorgente: `origin/codex/pc1x-166`, head `77a840af3f92b84c1c01bc40f730aca560529412`, codice approvato `23ac19ef4d3d4427a00678c4ebd5d64cc556eaa6`, base comune storica `65ff87303517085aa4f51a96cc57d4709fd085e5`.
- La consegna sorgente è stata ispezionata senza modificarla. Gli 11 artefatti Git del suo manifest e i tre pin locali PC1X-153/063/064 sono risultati coerenti; l'audit aggregato è da ripetere sul worktree temporaneo della sorgente.
- Portare solo il delta di schema/generatore/decoder/UI/test necessario, preservando il codice corrente; non integrare modifiche estranee a governance, code, task 167–169 o raccomandazioni.

## Predizioni verificabili

1. Per i formati compatibili v3, il generatore aggiunge esattamente 17 candidati byte-width per layer ai 18 campi esistenti: 35 totali. Le modifiche PC1X-169 al modello LFO/FUN e i report v1/v2 restano invariati.
2. Il decoder/validatore accetta i claim solo con contesto, classe, motivazione canonica e stato semantico previsti; testo comparativo non attestato o classe discordante è rifiutato. Nessun campo ottiene semantica o editabilità.
3. I controlli Python e JVM, la compilazione Android e il gate completo superano sul nuovo HEAD pulito; un conflitto semantico non risolvibile produce STOP, non una sostituzione del codice locale.

## Metodo e budget

- Ricalcolare hash/dimensioni degli artefatti Git, verificare i tre input locali senza emettere contenuti e ripetere il verificatore sorgente con output aggregato.
- Applicare il port selettivo dei commit sorgente `63e9bf9`, `e83d575` e `23ac19e`, escludendo aggiornamenti di queue/AGENTS e cancellazioni di task; riconciliare esplicitamente le modifiche a `tools/inspect_sound.py`.
- Eseguire i test specifici del generatore/schema/patch e i test Android pertinenti; una singola esecuzione del gate completo `python tools/run_task_checks.py --base 9cc35b7` sul risultato pulito.
- Budget: nessuna nuova ricerca o scansione, un port, un audit aggregato, i test mirati e un gate. Nessun dato firmware/dump o byte raw entra nel repository.

Nessun emulatore/device, hardware, audio, installazione, scrittura, serializer, export installabile o MIDI/SysEx outbound è autorizzato da questo task.
