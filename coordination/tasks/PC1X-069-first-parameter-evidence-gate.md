# PC1X-069 — Primo parametro sonoro: prova end-to-end e decisione go/no-go (P0)

Owner PC1X Next. Dipendenze PC1X-058, PC1X-067, PC1X-068. Avviare solo dopo 067/068 integrati e accettati dal coordinatore. Non ripetere il prototipo sintetico 058 né il parser Android 054. Non avviare un nuovo audit generale.

## Obiettivo misurabile
Arrivare a un singolo campo sonoro con catena di evidenza verificabile dalla posizione nel Program al consumatore e al significato. Se la prova è incompleta, consegnare un no-go motivato e un esperimento discriminante per il coordinatore. Non confondere supporto strutturale con semantica o scrivibilità.

## Piano
1. Leggere report/manifest 058, 060–068 e contratto sperimentale C-PC1X-063. Inventariare gli ingressi locali esistenti per OS, Program, layer, algoritmo, provenienza e hash; nessuna nuova acquisizione.
2. Priorità Filter Coarse: a partire dalla finestra DSP ancorata, cercare il primo accesso attribuibile al byte e seguirne valore, larghezza, signedness e trasformazione fino al consumatore; usare strumenti consolidati e guardie di provenienza 068. Distinguere il risultato OS2.02 e le osservazioni OS1.01, senza trasferire formule da PC2. Test negativo con campo adiacente e overwrite; riscontro su almeno due Program e un caso riservato se disponibili. Non imporre una formula attesa.
3. Se Filter Coarse non conduce a una lettura attribuibile, scegliere al massimo un'alternativa con evidenza più forte (es. word del blocco 0x40, solo se 068 ne conferma la provenienza), senza assegnarle nome musicale, unità o funzione non dimostrati. Documentare perché la scelta è più promettente. Limitare a due piste complessive e riportare esito anche nullo.
4. Per il campo migliore, produrre proof card e matrice dei gate: layout/OS e scope; codifica; provenienza valore; trasformazione e consumatore; semantica indipendente stessa versione; dominio/limiti; rollback e diff esatto; eventuale compatibilità OS1.01. Ogni gate pass/fail/unknown con riferimento, alternativa concorrente e controllo negativo. Confrontare con 058; riusare preview esistente e fornire fixture sintetica interoperabile JSON/Kotlin solo se serve a colmare un gap, senza scrivere un nuovo editor. Il catalogo conserva capability attuali.
5. Se restano gate semantici, preparare una proposta di massimo due verifiche fisiche discriminanti, descrivendo ipotesi, prerequisiti, risultato atteso/alternativo e criterio di arresto; nessuna esecuzione o trasmissione. Se una prova richiederebbe un'operazione non autorizzata, indicarla come bloccata. Non generare dump installabili o comandi di scrittura.

## Accettazione
Report e manifest in coordination/results/PC1X-069, proof card aggregata o sintetica con ID esistente, riferimenti ai commit, hash, risultati e limiti; regressioni Python e, se codice Android toccato, build e test JVM/applicabili. Separare esplicitamente prove reali, sintetiche e inferenze. Nessuna autorizzazione di scrittura, promozione semantica automatica, MIDI, SysEx, hardware, flash o dati proprietari in Git. Il coordinatore decide go/no-go e ogni ulteriore attività. Un no-go ben documentato è una consegna valida.
