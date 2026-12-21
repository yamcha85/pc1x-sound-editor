# PC1X-178 — Continuazione delimitata del consumer Release1 (P0)

Owner PC1X Next. Dipendenze PC1X-068, PC1X-118, PC1X-120 e PC1X-121 accepted. Task start `f935bab850d2d69e459b7bdbd4b19458e2962d33`; branch `codex/pc1x-178-release1-consumer-continuation`.

## Domanda e base verificata

PC1X-120 ha collegato le celle candidate livello/tempo Release1 compilate alla struttura voce durante Note On su PC1 OS 2.02. PC1X-121 ha verificato che restano inalterate per le prime 40 istruzioni dopo la copia, ma non ha raggiunto un consumer distinto. La precondizione indicata è una continuazione runtime ancorata oltre quella frontiera. Questo task chiede solo se un accesso distinto avviene nella successiva finestra limitata; non cerca un consumer in altre radici.

## Prerequisiti e metodo

Usare esclusivamente gli stessi input, tre testimoni, precondizioni e quattro condizioni di PC1X-121: baseline; tempo 33 già osservato; livello adiacente variato a tempo zero; controllo sintetico di riscrittura identica del livello dopo la copia. Gli input e gli output grezzi restano local-only.

1. Verificare nuovamente tutti gli SHA degli input e degli artefatti local-only indicati nei manifest 118/120/121. In particolare, la traccia esistente 121 (`trace.py`, SHA `dde921fe34706df47da30e461e7779ea882e5ba7caf39a71feb0bc37352c7434`; `trace-final.json`, SHA `9c21ea4977d6bcaebb2cbaa88b581b748a7fdc4ad6bd9bc4afbe585f561e6dbe`) deve corrispondere al manifest. Non sovrascrivere artefatti precedenti.
2. Eseguire il replay esatto dall'inizio con i dati originali, ricostruendo la copia Note On e la provenienza delle celle; non serializzare o assumere valido uno snapshot di stato. Prima di continuare, confrontare indirizzi d'istruzione, eventi e writer delle prime 40 istruzioni con il trace 121. Se il prefisso differisce, fermarsi senza interpretare il seguito.
3. Solo dopo un prefisso identico, osservare al massimo **40 istruzioni aggiuntive** (massimo 80 dal punto di copia), mantenendo la stessa radice Note On. Per un eventuale call, proseguire solo se target e precondizioni sono già ancorati negli artefatti 068/120; altrimenti arrestarsi al confine. Ripetere l'intero replay una seconda volta e richiedere prefisso e finestra byte-identici.
4. Registrare il primo read/write sovrapposto alle due celle, larghezza, origine, destinazione e writer. Coprire tutte le quattro condizioni e tre testimoni, o fermarsi al primo criterio d'arresto. Non aggiungere valori, testimoni o condizioni.

## Criteri e limiti

STOP su hash/prerequisiti mancanti, prefisso non identico, lettura da stato ignoto, istruzione non supportata, sovrascrittura delle celle, call non ancorata, frontiera opaca, primo accesso distinto o 40 istruzioni aggiuntive. Un GO dimostra solo il trasferimento nel modello di replay per le condizioni raggiunte; non stabilisce unità, formula temporale, Natural, Note Off o comportamento audio. Nessun dispositivo, firmware modificato, MIDI/SysEx, Android, serializer, allowlist o promozione. In caso di STOP/NO-GO registrare la singola precondizione ancora mancante e non ampliare l'indagine.

## Consegna

Preregistrazione, `REPORT.md` e `manifest.json` in `coordination/results/PC1X-178/`; trace e script di analisi esclusivamente local-only. Dopo il commit sorgente eseguire `python tools/run_task_checks.py --base f935bab850d2d69e459b7bdbd4b19458e2962d33` e separatamente il replay preregistrato. Dichiarare scope, SHA, esiti, skip e limiti; self-review esplicita, non indipendente.
