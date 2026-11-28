# PC1X-093 — Dispatcher dei codec DSP nell'editor PC2 (P0)

Owner PC1X Next. Dipendenze 060/081/086 accepted. Baseline a91f464ef8062a68c2ba788ab9ec458354225245. Obiettivo strategico: trovare un meccanismo comune che associ famiglia DSP, coordinata del parametro e conversione visualizzata, invece di ricostruire un campo alla volta. Un dispatcher verificato nell'editor PC2 può accelerare la decodifica di intere famiglie (Pitch, filtro, amp, modulazioni); non dimostra l'esecuzione sul motore PC1X. Si cambia superficie d'analisi: eseguibile x86 PC2 Manager, non altro scan CPU32.

## Preflight
Usare solo PC2 Manager 1.1 già disponibile, copia locale, Wine isolato come 060/087, rete none, nessun device reale, MIDI simulato. Fissare SHA256 dell'eseguibile originale e distinguere eventuale wrapper di laboratorio. Strumenti di analisi statica/debug già installati soltanto, nessuna installazione, patch dell'eseguibile, bypass di protezioni o accesso a servizi. Se l'originale non è disponibile o non è possibile verificare isolamento, stop. Riutilizzare i due blob Orkid fissati in 081/086 e i salvataggi PC2 già verificati. Non pubblicare eseguibile, disassemblato, tabelle o screenshot proprietari.

## Esperimento a gate
1. Preregistrare due famiglie note, FRQ e PCH, un campo Depth per famiglia, i valori previsti dai codec e due input distinti che distinguono le famiglie. Analizzare la mappa PE e cercare una sola volta le due tabelle complete note nei formati LE16/LE32 (x86), con un controllo scambio voci. Distinguere offset file e VA/RVA, dati mappati e coincidenze. Se nessuna ancora, stop su questa pista; niente brute force di formati.
2. Se almeno una tabella è ancorata, usare riferimenti decodificati o un debugger già disponibile in sandbox per risolvere massimo due routine consumer e un chiamante comune. Se eseguibile e debugger lo consentono senza modifiche, osservare letture durante la visualizzazione del campo, confrontando due stati PC2 già fissati per famiglia, baseline ripetuta, campo/algoritmo alternativo. Richiedere indirizzo realmente letto, indice derivato dal valore del campo, risultato numerico coerente con GUI; se osservabile solo statica, classificare come candidato, non runtime provato. Nessuna iniezione, modifica di processo/firmware, invio dati o test hardware.
3. Solo se viene verificato un dispatch comune con discriminante famiglia/parametro, formulare una predizione per una terza famiglia (preferire FINAL AMP dB, con campioni storici signed in atlas). Verificare su almeno due punti già osservati e un controllo famiglia errata. Non ricavare regole dalla stessa osservazione usata come holdout. Distinguere conversione GUI da eventuale serializzazione e motore.
4. Massimo due ancore, due routine e un chiamante, tre famiglie; stop al primo blocco non risolvibile, senza altri tentativi generici. GO forte solo per dispatcher + predizione terza famiglia; GO parziale per singolo consumer; NO-GO motivato valido. Indicare il singolo prossimo dato che renderebbe il test decisivo.

## Consegna
REPORT.md + manifest.json in coordination/results/PC1X-093, preregistrazione, hash, conteggi, prove e limiti. Eventuale helper originale minimo; dettagli, indirizzi, dati binari local_only. Nessuna promozione PC1X, modifica app/registry/allowlist/serializer, MIDI o hardware. Gate unico dopo commit sorgente `python tools/run_task_checks.py --base <SHA-inizio-task>`; SHA/esiti/skip. submitted.

## Sospensione di priorità
Mandato utente del 28 novembre: rinviato fino alla consegna e review di PC1X-099, primo timbro suonabile. Non iniziare prima di PC1X-099 accepted; la prova reale resta separata e richiede consenso. Priorità P2 nel frattempo; ripristino P0 su decisione del coordinatore.

La milestone è digitale: editing manuale rifiutato dall'utente. Il completamento della consegna non equivale a prova sonora.
