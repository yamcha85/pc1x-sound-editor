# PC1X-059 — motore differenziale offline

Il comando `python -m tools.pc1x_discovery MANIFEST REPORT` legge due file locali per esperimento, verifica hash e dimensioni e supporta body decodificati e il frame PC1X form 1 osservato. Il frame viene controllato per intestazione, nome, packing, checksum e padding usando il decoder esistente. Il nome, quando dichiarato, deve corrispondere al frame. Il manifest richiede fonte, Program, slot, OS, layer, algoritmo, azione e timestamp noto o null. UNKNOWN è esplicito. Il report evita percorsi locali e valori raw per qualsiasi fonte.

Il diff registra intervalli, offset e XOR. Prefix 290 e stride 232 sono usati soltanto su layout dichiarato e dimensioni riconosciute. Multi-byte e bit singoli sono ipotesi. I valori big/little endian e le coppie di valori non sono esportati: la dichiarazione SYNTHETIC non dimostra la provenienza. Le correlazioni sono separate per fonte e confrontate entro stessa azione e contesto. Non si promuove alcuna capability. Azione, fonte, identità, layout e OS dichiarati richiedono evidenza indipendente.

## Evidenze locali

Indice metadata in historical-observations.json. Test eseguiti in sola lettura:

- PC1X Solar Lead User001, filtro isolato: offset decodificato 474, relativo 184, variante e baseline con hash riportati nell'indice. Originale e rollback già verificati identici dal verificatore storico locale.
- PC1X Solar Lead User001, keymap: offset 453, relativo 163, byte basso del campo candidato che inizia a 162.
- PC2 Manager Solar Lead: body estratto localmente dall'archivio A1 e B, differenza offset PC2 377, relativo PC2 183. A1 e C differiscono a offset PC2 421, relativo 227. C0→C1 conferma una differenza a 421 per il controllo Clipping nel contesto LOWPASS. I body PC2 usano layout UNKNOWN: gli offset relativi sono quelli documentati dalla sessione PC2, non una conversione universale.
- PC2 DSP2 SHAPER→SW+SHP: ritrovati gli archivi originali con hash coerenti con PC1X-002/006. Dai body estratti risultano due cambi, offset PC2 393 e 421, documentati come relativi 199 e 227. L'effetto del cambio congiunto sulla PC1X non è dimostrato.

OS e identità sono riferiti dalla sessione storica, non verificati dai byte. PC1X_AUDIO non è stato acquisito o analizzato. Gli hash si riferiscono ai frame per PC1X e ai body estratti per PC2.

## Verifiche e limiti

`python -m unittest discover -s tests -p test_pc1x_discovery.py -v`: 15 test passati. Esempio sintetico e CLI eseguiti. Suite generale: 310 test, 1 failure preesistente test_coordination_queue dovuto alla dipendenza tra code, corretto separatamente nel task PC1X-056 in revisione.

Limiti del prototipo: la correlazione raggruppa per fonte, azione e contesto dichiarato; non identifica autonomamente effetti indotti, normalizzazione, scala o causalità. Non estrae automaticamente un body da archivi PC2 .pc2: l'estrazione locale richiede offset e provenienza documentati. L'output segnala cambi congiunti e casi non comparabili, ma le raccomandazioni di studio sono generiche. Non è un sostituto del riesame delle prove né uno strumento di editing.

Prossimo lavoro offline: confrontare più casi DSP2 con diverso algoritmo evidenziando i controesempi e identificare le cause dei cambi congiunti nei dati già disponibili. Per PC1X, una sola sessione fisica eventuale va proposta dopo l'audit dei dati già disponibili e il consenso specifico dell'utente.

## Correzioni successive alla review

Le ipotesi sono generate per ogni combinazione di fonte, azione, layout, contesto prima/dopo e offset. Campioni con contesto o layout ignoto, parametri cambiati, confondenti dichiarati o variazioni in altri layer sono separati come uncertain, esclusi da supporto e controesempi. Il layer dichiarato deve esistere nel body. La sorgente è una dichiarazione non verificata: nessuna etichetta abilita valori raw; le maschere XOR restano metadati da valutare prima della pubblicazione. Il report sintetico è stato rigenerato e validato dallo schema nel test mirato. Nessun dato hardware o proprietario è stato acquisito.

Suite completa: l’unico fallimento è `test_coordination_queue.CoordinationQueueTests.test_queue_valid_and_task_files_exist`, relativo a dipendenze tra code; non è una verifica del motore differenziale.

## Seconda revisione

La dimensione del corpo decodificato entra nel raggruppamento ed è esposta per ogni ipotesi. La regressione usa due corpi da 522 e 1.218 byte con la stessa azione e lo stesso contesto dichiarato. Il corpo invariato di dimensione diversa risulta non comparabile.

Una coppia di body PC2 GUI con layout `UNKNOWN` può contribuire all'ipotesi sull'offset assoluto nel corpo, se il contesto è completo e la coppia è priva di confondenti. Il test con un body sintetico da 1.096 byte verifica la presenza del supporto e l'assenza di coordinate relative al layer o di un candidato dell'atlante PC1X.

Le proposte offline dipendono dalle lacune rilevate. Una correlazione con controesempi richiede un confronto delle condizioni iniziali, una correlazione con un solo caso richiede una replica e un gruppo senza coppie idonee richiede di chiarire il contesto. Il motore propone fino a due confronti e indica il risultato discriminante e le verifiche sulle acquisizioni esistenti.

La riesecuzione ha dato 18 test mirati superati e 312 su 313 nella suite generale. L'unico errore resta l'asserzione sulle dipendenze tra le code già riportata sopra. Report sintetico rigenerato e validato. Nessuna operazione MIDI o hardware.
