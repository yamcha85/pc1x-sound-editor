# Roadmap operativa V3

L’obiettivo è aprire un suono della PC1X sul tablet, modificarlo a mano o con una ricetta JSON, ascoltare il risultato sulla tastiera e poter ripristinare l’originale. La [missione V3](SOUND-DESIGN-MISSION.md) definisce il perimetro del prodotto.

## Stato al 28 dicembre 2026

| Macro-task | Risultato atteso | Stato | Prova che manca |
|---|---|---|---|
| 1. Decodifica | Per ogni controllo sappiamo cosa fa, come si legge e quali valori accetta nel suo contesto. | In corso | Completare unità, domini, condizioni di utilizzo e confronto con i dump per ogni famiglia. |
| 2. Editor Android | Il tablet mostra i controlli del suono aperto, con valori, vincoli e motivi dei blocchi. | Parziale | Completare la navigazione sui Program reali e verificare i controlli sul tablet. |
| 3. Modifica offline | Una modifica produce una bozza controllabile, reversibile e salvabile. | Parziale | Dimostrare l’intero percorso su un parametro ammesso, preservando ogni altro dato. |
| 4. Ricette JSON | Una ricetta valida produce lo stesso piano di una modifica manuale. | Parziale | Collegare la preview alla bozza e verificare l’equivalenza dei due percorsi. |
| 5. Verifica sulla PC1X | Il suono modificato persiste, si può ascoltare e ripristinare. | Prove isolate | Verificare un percorso completo dall’editor alla tastiera con consenso specifico. |

Le fasi possono avanzare in parallelo su controlli diversi. Ogni fase si chiude quando tutte le prove richieste sono ripetibili. La data di chiusura si registra insieme al risultato, al commit e ai limiti verificati. Per le fasi aperte la tabella indica la condizione di completamento. Le date dipendono dalle prove ancora mancanti e, per la tastiera, dalla disponibilità del proprietario.

## 1. Decodifica dei parametri

**Risultato atteso.** Per un Program e un layer precisi, l’editor deve poter riconoscere ogni controllo disponibile, leggere il valore e spiegare quali alternative sono ammesse. La prima versione di riferimento è PC1X OS 1.01. Ogni estensione a un altro OS richiede prove proprie.

### Copertura attuale

| Famiglia | Evidenza acquisita | Lavoro residuo |
|---|---|---|
| Program e layer | 128 Program Primary, 416 layer. Regole di posizione per 56/56 campi dell’atlante. | Verificare i campi comuni, le differenze tra formato compatto e dump, la presenza per layer e i contesti User e Setup. |
| Limiti e intonazione | 416 intervalli di nota e dinamica interna verificati. La dinamica dell'evento Note On passa attraverso una curva prima del confronto; dieci curve factory sono simulabili offline. Base pitch, profondità e selettori ricavati dal compilatore. | Stabilire la curva attiva e la provenienza dell'evento nel contesto d'uso; verificare le unità della modulazione. |
| Keymap e stereo | 328 percorsi singoli e 88 doppi. In 62 coppie gli ID sono diversi. Tutte le risorse selezionate si risolvono. | Verificare allocazione delle voci, instradamento audio e corrispondenza col pannello. |
| Algoritmi, DSP, filtro e amplificazione | 23 selettori associati a moduli nativi. Per algoritmo 1 e selettore 2, 99 valori iniziali del filtro con segno verificato. Nove valori interni dell’amplificatore per ciascuno dei 416 layer. | Verificare unità, limiti e risposta dopo la modulazione. Completare gli altri moduli e verificare la scala in dB. |
| Inviluppi | 2.912 segmenti. Il percorso copia i segmenti in 138 layer e li salta in 278. Fra i 966 segmenti copiati, 464 tempi zero, 464 letture positive e 38 lookup alternativi. | Verificare Natural sul pannello, tempi in secondi e curve. I 38 tempi alternativi hanno ora una word interna verificata. |
| LFO | 400 LFO1 e 133 LFO2 nei layer. Forme, fase e calcolo delle velocità disponibili nel lettore locale. | Verificare le sorgenti dinamiche oltre ai codici 10–13, la conversione in Hz e quando il secondo LFO usa il ramo condiviso. |
| FUN | 1.029 blocchi, 23 funzioni osservate su 52 risorse. Selettori dei due ingressi identificati. | Identificare i segnali A e B e le condizioni di attivazione. |
| Effetti | 823 voci su 192 effetti con conversioni di pannello. Sei voci di intonazione hanno indicazioni ambigue. | Collegare i controlli alla memoria attiva e al dump nei contesti supportati. Conservare il codice originale nei casi ambigui. Verificare routing e mix. |
| Controller e Setup | Sette controlli iniziali per 128 Program. Corrispondenza dei sette valori e delle due sorgenti comuni in 72 frame di due Program. | Verificare il percorso dalla manopola alla sorgente, le sostituzioni esterne e la configurazione Setup. |

[Inventario](pc1x-sound-capability-inventory.md) · [Atlante](../schemas/pc1x-layer-field-atlas-v0.14.json) · [Layer e risorse](../coordination/results/PC1X-160/REPORT.md) · [DSP](../coordination/results/PC1X-168/REPORT.md) · [Inviluppi](../coordination/results/PC1X-115/REPORT.md) · [LFO](../coordination/results/PC1X-194/REPORT.md) · [FUN](../coordination/results/PC1X-195/REPORT.md) · [FX](../coordination/results/PC1X-193/REPORT.md)

### Lettura verificabile

Con gli input locali PC1X-153 e PC1X-064, il comando `python -m tools.decode_pc1x_layer_firmware 81 1` mostra il primo layer del Program 81. Il comando con `1 1` mostra la coppia di keymap 6 e 5 in ordine di voce. Il lettore espone sia i codici originali sia le conversioni dimostrate. La verifica copre 128 Program e 416 layer. L’atlante contiene 56 posizioni candidate e la matrice autorizza zero campi per la scrittura generica.

[Lettore](../tools/decode_pc1x_layer_firmware.py) · [Soglie e correzione del byte dinamico](../coordination/coordinator-results/C-PC1X-132/REPORT.md) · [Inviluppi](../coordination/results/PC1X-197/REPORT.md) · [Keymap](../coordination/results/PC1X-198/REPORT.md) · [DSP](../coordination/results/PC1X-199/REPORT.md)

Le sorgenti 10–13 leggono due campi comuni del Program in forma diretta e inversa, con possibilità di sostituzione esterna. Il primo layer del Program 81 usa la sorgente 13 per l’amplificazione. [Amplificazione](../coordination/results/PC1X-201/REPORT.md) · [Sorgenti](../coordination/coordinator-results/C-PC1X-140/REPORT.md)

La simulazione `python -m tools.decode_pc1x_layer_firmware 81 1 --velocity-curve 2 58` usa una curva factory scelta esplicitamente per calcolare la classe dinamica e il confronto con il layer. Il byte proviene da un evento Note On nel consumer; l'origine fisica dell'evento e la curva effettivamente attiva non sono dimostrate. La simulazione non prova l'udibilità né abilita modifiche. [Curve](../coordination/coordinator-results/C-PC1X-154/REPORT.md) · [Evento nota](../coordination/coordinator-results/C-PC1X-155/REPORT.md) · [Simulazione](../coordination/results/PC1X-214/REPORT.md)

La configurazione factory seleziona la curva 1, che nel replay lascia invariati i 128 valori; `--factory-velocity 64` simula questa configurazione. Il dispositivo può usare una configurazione diversa. Per LFO e FUN il lettore collega separatamente ciascuna sorgente alle celle controller e alle costanti già verificate. Per i selettori 10–13 riporta inoltre la word iniziale del Program quando non intervengono sostituzioni esterne: 172 posizioni nei 416 layer factory e verifica su 288 layer di frame storici. Valore runtime e attivazione restano ignoti. [Configurazione factory](../coordination/coordinator-results/C-PC1X-157/REPORT.md) · [Simulazione factory](../coordination/results/PC1X-215/REPORT.md) · [Sorgenti LFO e FUN](../coordination/results/PC1X-216/REPORT.md) · [Valori iniziali](../coordination/results/PC1X-217/REPORT.md)

Le due tabelle di modulazione condividono 122 sorgenti costanti su 256 codici. Nel Program 81, layer 1, il secondo segnale del filtro vale 32767. Il comando `python -m tools.decode_pc1x_layer_firmware 81 1 --filter-inputs 0 0 0 16384 32767` simula un controllo di profondità a metà scala con tracking nullo. Il risultato è 2399 prima dei limiti e coefficienti −6537 e 17567. Resta da collegare il controller fisico al valore interno. [Simulazione](../coordination/results/PC1X-203/REPORT.md) · [Costanti](../coordination/coordinator-results/C-PC1X-144/REPORT.md) · [Controller](../coordination/coordinator-results/C-PC1X-142/REPORT.md)

Il blocco Timbre 0x08 corrisponde all’inizio del corpo del dump nei due Program verificati. Le sorgenti comuni del blocco 0x41 corrispondono ai byte 46 e 50. Il byte 55 codifica il routing FX nei 72 frame verificati, con bit 0 per FX-A e bit 1 per FX-B. Il valore zero factory richiede una verifica del caricamento. [Controlli Timbre](../coordination/results/PC1X-205/REPORT.md) · [Confronto con i dump](../coordination/coordinator-results/C-PC1X-146/REPORT.md) · [Routing FX](../coordination/coordinator-results/C-PC1X-147/REPORT.md) · [Layer nei dump](../coordination/results/PC1X-207/REPORT.md) · [Tempi alternativi](../coordination/results/PC1X-211/REPORT.md)

La sorgente 6 è collegata al ramo diretto dei controller 6 e 38 solo quando il byte di stato non vale 3 o 12. Questa verifica corregge una conclusione precedente; gli altri percorsi e la manopola effettiva restano aperti. Il lettore mostra la condizione per 145 posizioni nei 416 layer. [Rettifica](../coordination/coordinator-results/C-PC1X-159/REPORT.md) · [Lettore](../coordination/results/PC1X-218/REPORT.md)

I due valori che possono sostituire i controlli comuni del Program provengono da una struttura selezionata dal firmware. `--program-source-override 0 127` simula esplicitamente le quattro word dei selettori 10–13 per quei valori, senza cambiare il Program. Per stabilire quali word siano effettivamente usate manca la prova della condizione che attiva la sostituzione, dell'origine dei valori e dello stato corrente. [Percorso statico](../coordination/coordinator-results/C-PC1X-161/REPORT.md) · [Simulazione](../coordination/results/PC1X-219/REPORT.md)

La simulazione collega il confronto iniziale/ipotetico alle sorgenti del layer: nell'esempio del Program 81, layer 1, individua le sorgenti di amplificazione e shape. Il confronto copre 172 posizioni nei 416 layer factory e non cambia i dati originali. Attivazione, risultato sonoro e modifica reale restano da verificare. [Confronto delle sorgenti](../coordination/results/PC1X-220/REPORT.md)

Quattro selettori restituiscono zero nel percorso di aggiornamento ma non sono stati risolti con una lettura letterale nel percorso Note On. Il lettore distingue le due fasi per 88 posizioni; il prossimo ostacolo è stabilire la provenienza e il valore delle celle lette a Note On, senza presumere che siano zero. [Verifica delle tabelle](../coordination/coordinator-results/C-PC1X-164/REPORT.md) · [Lettore](../coordination/results/PC1X-221/REPORT.md)

Per questi selettori sono stati individuati gli indirizzi relativi usati a Note On; identità dell'oggetto e writer restano da ancorare. La funzione FUN 61 usa uno di essi come ingresso A in 76 blocchi. Il lettore ne simula la regola iniziale e le due continuazioni con ingressi esplicitamente ipotetici, distinguendo le soglie e conservando ignoti i valori reali e l'attivazione. [Celle Note On](../coordination/coordinator-results/C-PC1X-166/REPORT.md) · [Inizializzazione FUN](../coordination/results/PC1X-223/REPORT.md) · [Continuazioni FUN](../coordination/results/PC1X-224/REPORT.md)

La sorgente FUN 66 è collegata nel modello al ramo interno controller 66 e alla cella `PROGRAM+0xa6`; il lettore mostra il collegamento in quattro posizioni factory. Il valore runtime, la provenienza fisica e la continuità fra eventi restano ignoti. [Prova offline](../coordination/coordinator-results/C-PC1X-190/REPORT.md) · [Lettore](../coordination/results/PC1X-226/REPORT.md)

La FUN 1 somma due word con gestione verificata degli overflow. `python -m tools.decode_pc1x_layer_firmware 122 2 --fun-sum 1 4660 -1705` simula un risultato iniziale 2955 con ingressi ipotetici; non prova valori runtime o suono. [Regola firmware](../coordination/coordinator-results/C-PC1X-191/REPORT.md) · [Simulazione](../coordination/results/PC1X-227/REPORT.md)

La FUN 9 usa un prodotto signed raddoppiato con wraparound a 32 bit; la funzione compare in 129 blocchi factory. `python -m tools.decode_pc1x_layer_firmware 25 2 --fun-product 1 -32768 -32768` simula il caso limite con ingressi ipotetici. [Regola firmware](../coordination/coordinator-results/C-PC1X-194/REPORT.md) · [Simulazione](../coordination/results/PC1X-228/REPORT.md)

Le funzioni 2, 3 e 4 sono simulabili con ingressi ipotetici; per la funzione 3 i due shift avvengono separatamente. `python -m tools.decode_pc1x_layer_firmware 81 1 --fun-arithmetic 3 -1 -1` restituisce −2. [Regole firmware](../coordination/coordinator-results/C-PC1X-195/REPORT.md) · [Simulazione](../coordination/results/PC1X-229/REPORT.md)

Le funzioni 22 e 70 inizializzano il risultato a zero; la 64 conserva la sola differenza positiva. `python -m tools.decode_pc1x_layer_firmware 1 1 --fun-initial-extra 1 10000 -20000` simula 30000 con ingressi ipotetici. Non è dimostrato il comportamento successivo. [Regole firmware](../coordination/coordinator-results/C-PC1X-196/REPORT.md) · [Simulazione](../coordination/results/PC1X-230/REPORT.md)

Il comando unificato `python -m tools.decode_pc1x_layer_firmware 122 2 --fun-simulate 1 4660 -1705` seleziona la simulazione iniziale disponibile. Nel corpus comprende tutti i 1029 blocchi per la sola inizializzazione, di cui 389 etichettati NONE; uno richiede una word B aggiuntiva esplicita. Sono simulazioni con input ipotetici, non controlli modificabili. [Lettore](../coordination/results/PC1X-235/REPORT.md)

Per la FUN 22 è simulabile anche un singolo aggiornamento dell’accumulatore: `python -m tools.decode_pc1x_layer_firmware 30 2 --fun-lowpass-step 1 16384 16384 0`. Stato e ingressi sono ipotetici; frequenza e attivazione reali restano ignote. [Regola firmware](../coordination/coordinator-results/C-PC1X-202/REPORT.md) · [Simulazione](../coordination/results/PC1X-236/REPORT.md)

Per i 389 blocchi FUN 70, il lettore indica che il callback, se chiamato, scrive zero senza leggere i valori delle sorgenti. Attivazione e routing reali restano ignoti. [Prova firmware](../coordination/coordinator-results/C-PC1X-203/REPORT.md) · [Lettore](../coordination/results/PC1X-237/REPORT.md)

I comandi `--fun-update FUN A B STATE` e `--fun-gate-step FUN MODE A B BLOW HELD` simulano un aggiornamento isolato per tutti i 1029 blocchi FUN factory, di cui 389 NONE; 89 richiedono stato e word B aggiuntivi. Ingressi, stato e chiamata sono ipotetici; la word bassa resta ignota ove non dimostrata. [Lettore](../coordination/results/PC1X-241/REPORT.md)

### Criteri di chiusura

- [ ] Confrontare inventario, manuale, firmware e dump per ogni famiglia. Dare a ogni voce un ID stabile, una provenienza e un contesto. Registrare anche i controlli disponibili solo sul pannello.
- [ ] Per ogni controllo leggibile, dimostrare posizione, larghezza, segno, maschera, unità, conversione, valori ammessi e condizioni di presenza. Indicare il valore iniziale quando è noto. Per i campi discreti verificare anche eccezioni e codici riservati.
- [ ] Verificare la lettura su casi reali o immagini ufficiali, con un caso di controllo indipendente dalla derivazione. Provare gli estremi, il campo vicino, il layer sbagliato e un algoritmo incompatibile. Per le conversioni ambigue preservare il codice.
- [ ] Documentare i limiti tecnici dimostrati. Per ogni lacuna aperta indicare la prova mancante. Un campo con significato o dominio ancora ignoti conserva lo stato aperto.
- [ ] Ripetere i controlli sull’intero perimetro dichiarato e pubblicare un riepilogo per famiglia con i riferimenti alle prove. La chiusura richiede che ogni controllo abbia una lettura verificata o un limite di accessibilità dimostrato.

**Filtro del primo layer del Program 81.** Il gestore iniziale salta il blocco DSP. La registrazione successiva collega il selettore 2 a f2plp. La funzione somma cento volte il byte +2 con segno al byte +3 con segno. Per le due variazioni storiche del byte 474 il modello prevede −1200 → −1100 e −1200 → 0. Il lettore simula i due coefficienti a modulazione nulla. Le 51 basi dei 99 layer producono 44 coppie. Per il primo layer del Program 81 la coppia è −2945 e 11426. Il clock del DAC è 24,576 MHz. Per ricavare gli Hz mancano il periodo effettivo del filtro e la funzione di trasferimento di MABEL. [Simulazione](../coordination/results/PC1X-200/REPORT.md) · [Clock audio](../coordination/coordinator-results/C-PC1X-138/REPORT.md) Restano aperti il dominio ammesso e la verifica dell’avvio su OS 1.01. [Percorso DSP](../coordination/coordinator-results/C-PC1X-135/REPORT.md) · [Variazioni storiche](../coordination/results/PC1X-155/REPORT.md)

## 2. Editor Android

**Risultato atteso.** Dal Program aperto puoi scegliere un layer, trovare un parametro e capire subito che cosa controlla, quale valore ha e se puoi cambiarlo.

- [ ] Collegare importazione, selezione Program, layer, sorgente, algoritmo, filtri, inviluppi, modulazione, amplificazione, FX e controller. Conservare il contesto durante ricerca, confronto e ritorno alla schermata precedente.
- [ ] Mostrare valore, unità, provenienza, condizioni e motivo di ogni blocco. Distinguere campo assente, valore sconosciuto, dato osservato e conversione verificata. Abilitare l’editing solo nei contesti approvati.
- [ ] Verificare sul tablet un Program multilayer, un cambio di algoritmo, un effetto con valori speciali, un dato ignoto e un file invalido. Controllare anche riapertura, aggiornamento dell’app e regressioni.

**Chiusura.** Tutti i controlli identificati sono raggiungibili e il valore mostrato coincide con il lettore di riferimento. Un controllo bloccato spiega il motivo. La prova sul tablet richiede consenso. [Ispettore Android](../coordination/results/PC1X-192/REPORT.md) · [Revisione del contratto](../coordination/reviews/PC1X-054.md)

## 3. Modifica offline e recupero

**Risultato atteso.** Puoi preparare un cambiamento, vedere cosa cambia, annullarlo, salvare la bozza e riaprirla senza perdere l’originale.

- [ ] Per ogni campo ammesso definire contesto, valori, conversione inversa, dipendenze, formato e condizioni di rifiuto. Collegare la modifica manuale a una sessione locale con originale immutabile.
- [ ] Mostrare valore precedente e nuovo, differenze nei dati e conseguenze sugli altri controlli. Gestire annullamento, ripetizione, bozze, versioni e ripristino.
- [ ] Verificare decodifica e ricodifica identiche senza modifiche, conservazione dei byte estranei, integrità, riapertura e ripristino esatto. Rifiutare file alterati, contesti discordanti e valori fuori dominio.
- [ ] Dimostrare prima un percorso completo per un parametro, poi ripeterlo per tutti i contesti ammessi. Per i campi in ricerca usare esclusivamente simulazioni non installabili.

**Chiusura.** Ogni modifica supportata produce una bozza ripetibile, con differenze previste e recupero verificato. Oggi la matrice generale Android autorizza **0 dei 56 campi dei layer**. Le prove isolate sugli effetti hanno un perimetro separato. [Matrice](../evidence/pc1x-edit-allowlist-matrix-v0.14.json) · [Prova sintetica](../coordination/results/PC1X-175/REPORT.md)

## 4. Ricette JSON

**Risultato atteso.** Una persona o un’AI esterna può descrivere una modifica usando nomi, valori e unità dell’editor. L’app controlla la richiesta e mostra il risultato previsto.

- [ ] Pubblicare il contratto versionato per stato del suono, parametri, contesto, vincoli, capacità e modifiche. Supportare copia e incolla e file locali.
- [ ] Verificare ID, tipi, unità, layer, algoritmo, dipendenze e valore iniziale. Spiegare gli errori prima di creare una bozza.
- [ ] Usare lo stesso controllo delle modifiche manuali. Confrontare i piani e le differenze prodotte dai due percorsi. Provare anche ricette obsolete, ambigue, incomplete o incompatibili.
- [ ] Verificare che un assistente esterno possa leggere il modello, preparare una ricetta e ricevere un esito comprensibile senza conoscere il formato SysEx.

**Chiusura.** A parità di Program e richiesta, i due percorsi producono la stessa bozza e gli stessi rifiuti. La preview attuale distingue parametri di layer e comuni al Program. [Ricette v0.3](../coordination/results/PC1X-188/REPORT.md)

## 5. Verifica sulla PC1X

**Risultato atteso.** Con autorizzazione esplicita, il proprietario può caricare una modifica supportata, ascoltarla e ripristinare il suono precedente.

- [ ] Preparare offline una prova per un contesto preciso. Identificare modello, OS, destinazione, backup e risultato atteso. Concordare il criterio di arresto e il recupero.
- [ ] Ottenere il consenso specifico prima di ogni operazione fisica o trasmissione. Usare una destinazione autorizzata, rileggere il risultato e verificare la persistenza dopo la riselezione.
- [ ] Confrontare dati, display e risposta sonora. Provare il ripristino concordato e verificare l’identità del backup. Documentare qualsiasi divergenza.
- [ ] Ripetere la verifica per i percorsi supportati e bloccare quelli non dimostrati. Verificare l’uso finale sul tablet con modifica manuale e ricetta.

**Chiusura.** Il proprietario può ripetere il flusso con esito verificabile e recuperare l’originale. La prova storica sul riverbero dimostra un singolo ritorno e ripristino. La milestone Solar Lead resta sospesa. [Prova storica](../coordination/coordinator-results/C-PC1X-095/REPORT.md)

## Come aggiornare lo stato

Dopo ogni consegna registrare il cambiamento effettivo, la prova, i limiti e il prossimo ostacolo. Contare separatamente posizioni, conversioni, domini, modifiche offline e prove fisiche. Il numero di schede chiuse misura il lavoro organizzativo. Per la copertura del prodotto usare i controlli verificati nel loro contesto. Un risultato negativo chiude l’esperimento e lascia aperto il requisito che doveva dimostrare.

Le [due code](../coordination/DUAL-QUEUE-RULES.md) conservano le singole attività. La roadmap riassume i cinque risultati di prodotto. L’eventuale MCP è successivo alla verifica dell’editor e del codec.
