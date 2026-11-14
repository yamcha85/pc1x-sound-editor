# PC1X — conoscenze per il sound design

Ricerca basata sul **Kurzweil PC1 Musician's Guide, Rev B** presente in
`tmp/manual/PC1_Manual_Rev_B_Ver4.pdf`, sui dump catturati dalla PC1X dell'utente e sulle prove MIDI
documentate nel progetto. Il manuale descrive la famiglia PC1; assegnazioni modificate, ROM, OS e
comportamento effettivo dello strumento devono essere verificati separatamente.

**Ambito delle catture:** su richiesta dell'utente, la base storica comprende soltanto i dump
acquisiti l'8 novembre 2026, fuso Europe/Rome; sono incluse anche le nuove prove autorizzate dal
9 novembre. Il 9 novembre sono stati rimossi dal Vault del tablet tre dump del 2 novembre con i
rispettivi metadati. Le copie nel progetto sono state verificate con SHA-256; i manuali restano
fonti documentali separate.

## Obiettivo musicale

Ottenere lead personali utilizzabili e rifinibili, tra cui un lead prog ispirato a Rudess e un
lead più aggressivo ispirato a Sherinian. I nomi descrivono un'intenzione sonora: non dimostrano
fedeltà a un artista o a un particolare preset. Le ricette devono essere ascoltate e confrontate.

## Cosa sappiamo fare

| Elemento | Evidenza | Utilizzo e limite |
|---|---|---|
| Program | Manuale cap. 3–4; cambio suono PC1X verificato via CME | Richiamare una base di fabbrica o User con Bank/Program Change. |
| Solar Lead Primary 080 | Manuale pp. 4-8 e C-11: Knob C = LowPass Freq, Knob D = LowPass Resonance, SW4 = Layer Switch, Mod Wheel/aftertouch = vibrato | Regolare via MIDI timbro ed espressione secondo la configurazione della tastiera. Il manuale non precisa qui quale posizione SW4 attivi un particolare layer. |
| MIDI predefinito | Manuale cap. 3: Knob C CC6, Knob D CC13, SW2 CC9, SW4 CC29, Mod Wheel CC1, Knob A CC91 e Knob B CC93 | Le assegnazioni della Internal Setup sono programmabili: l'effetto reale di un CC può cambiare. CC6 è anche Data Entry in MIDI standard; non inviarlo presupponendo comportamento universale. |
| Effetti | Manuale pp. 3-12, 4-17–4-20, 5-22–5-23 | FX-A e FX-B, routing e parametri sono modificabili dal pannello. I CC di mix non dimostrano né selezionano il tipo di effetto. |
| Layer / split | Manuale pp. 3-15 e 4-9; routing nell'app | Si possono combinare Program tramite Setup/zone, tenendo conto dei canali, dei limiti degli effetti e della latenza misurata dall'utente con la vecchia interfaccia. |
| Program User | Dump CME ripetibili e prove su User 001 | L'app acquisisce e ispeziona i dump; reinvio e ripristino sono stati verificati solo per i casi di laboratorio documentati, non come restore generale. |

### Mappatura MIDI degli effetti e incongruenza del manuale

Il [manuale PC1X, pp. 3-12–3-14](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf)
assegna ai messaggi MIDI ricevuti **CC91 = mix FX-B**, **CC92 = mix globale A→B** e
**CC93 = mix FX-A**; descrive inoltre **CC94** per routing: 0–31 None, 32–63 FX-A,
64–95 FX-B e 96–127 Both. Si tratta di documentazione, non ancora di un test sulla PC1X dell'utente.
Il manuale descrive il controllo A→B come globale, mentre A e B sono regolabili per zona/canale.

La stessa documentazione descrive Knob A come controllo FX-A e Knob B come FX-B, ma la tabella
delle assegnazioni fisiche elenca Knob A=CC91 e Knob B=CC93. Questa apparente incongruenza non va
risolta ipotizzando che il movimento locale dei knob sia identico alla ricezione MIDI. Le etichette
del controllo TUNE seguono provvisoriamente la tabella MIDI ricevuta di p. 3-12; verificare dal
display FX Wet/Dry dello strumento inviando un controller alla volta prima di considerarle collaudate.
Le ricette esistenti mantengono gli stessi byte e valori: la correzione delle etichette non modifica
automaticamente il loro suono. Nessun routing CC94 è stato inviato o introdotto nei preset.

## Effetti: opportunità per un lead

Il manuale, pp. 4-18 e B-8–B-13, elenca preset di effetti e i relativi parametri. Esempi da valutare
con ascolto, **non ancora applicati da PC1X Next**:

- `102 4-Tap Delay`: Dly Tempo, Fdbk Level, Tap2 Level e Tap4 Level;
- `334 SubtleDistortion`: Dist Drive, Warmth, Highpass e Out Gain;
- `335 Synth Distortion`: Dist Drive, Mid1 Gain, Treb Gain e Out Gain;
- `360 HKCompressor 3:1`: Ratio, Threshold, MakeUpGain e Attk Time.

Questi sono preset documentati, non impostazioni comprovate per Rudess. La disponibilità e i valori
su questa PC1X vanno controllati. Il manuale indica che la maggior parte degli effetti espone quattro
parametri selezionati per quel preset: non offre una matrice di effetti arbitraria. FX-A supporta la
maggior parte degli effetti; FX-B è principalmente per riverberi. Routing e mix incidono sul risultato.

`FX Chg Mode = Auto` richiama effetti associati a Program/Setup; `Panel` mantiene gli effetti
selezionati dal pannello e impedisce di salvarli nel Program/Setup in quel contesto (manuale p. 4-17).
`FX Channel` può influire sul canale che cambia gli effetti. Il manuale segnala che la regolazione
può essere globale e condivisa tra zone, quindi non si deve promettere un effetto indipendente per
ogni layer. Verificare anche routing, bypass e assegnazioni prima di interpretare una differenza.

## Cosa resta ignoto

- Un metodo documentato e verificato per modificare keymap, oscillatori, algoritmi DSP, inviluppi
  e sorgenti di modulazione dall'esterno. L'esistenza di un parametro nel motore non dimostra che
  sia esposto via MIDI o modificabile nel file SysEx.
- Il formato completo dei Program e degli effetti, i riferimenti fra oggetti, l'algoritmo di
  controllo e la compatibilità con OS/ROM. Le ipotesi dell'inspector sono limitate ai due Program
  catturati. Le sole scritture di laboratorio sono limitate a varianti User 001 specifiche e documentate; non costituiscono un editor generale.
- La resa acustica di ogni ricetta: l'app non acquisisce automaticamente l'audio della PC1X.
  Né il nome del preset né l'invio riuscito di CC dimostrano il suono effettivo.

### Limite del pannello PC1X e pista PC2

Il [manuale PC1X, Program Editor pp. 4-8–4-9 e 5-1](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf)
specifica che nel Program Editor i menu sono **Timbre**, con cinque valori iniziali dei
controller (Mod Wheel, Knob C, Knob D, SW2, SW4), ed **Effect**. Precisa che il timbro viene
modificato attraverso controller già assegnati nel Program, invece di editare direttamente
cutoff, risonanza, LFO e altri parametri. Pertanto il pannello PC1X non fornisce un esperimento
diretto per variare una keymap o un algoritmo DSP mantenendo tutto il resto fisso.

Il [manuale ufficiale PC2, Program Editor](https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf)
descrive Program di uno–quattro layer e la modifica dei parametri dei layer e delle funzioni DSP
esistenti, pur senza cambiare liberamente le funzioni DSP assegnate. La PC2 è una pista per
interpretare dati affini, **non** una prova che la PC1X accetti quei campi, importi un Program
PC2 o permetta la stessa profondità via SysEx. Resoconti storici su PC2 Manager suggeriscono
editing più profondo da computer, ma non abbiamo un formato PC1X verificato; nessun file o
eseguibile di terze parti è stato inviato alla tastiera.

## Ricerca offline: struttura dei dump Program

Il [manuale di riferimento K2600, capitolo 7](https://kurzweil.com/k2600/) (download
«K2600 Reference Guide»; [PDF consultabile](https://c3.zzounds.com/media/referenc-3e81a6aafffed94532ee1f4382fd30bf.pdf))
descrive un formato SysEx a oggetti, con dati binari impacchettati in gruppi di 7 bit e una somma
di controllo. **Il K2600 è un altro strumento**: il suo manuale non costituisce una specifica PC1X.
Il confronto con i cinque file PC1X acquisiti dà tuttavia questi risultati ripetibili:

| Interpretazione ipotetica secondo K2600 | Risultato nei campioni PC1X |
|---|---|
| Messaggio, tipo oggetto e formato | `09`, tipo `138`, formato dati `1`, in tutti e cinque |
| Identificativo candidato | `129` per Solar Lead User 000; `256` per Piano & Strings User 127 |
| Dimensione dati | `1218` byte binari, rappresentati da `1392` byte MIDI a 7 bit |
| Controllo candidato | somma dei byte MIDI dei soli dati, modulo 128: coincide in tutti e cinque |

Gli identificativi sono coerenti con `129 + numero User` per le sole due posizioni osservate;
non è dimostrato che la formula valga per altri oggetti o configurazioni. La coincidenza del
controllo non certifica autenticità, integrità completa, né accettazione da parte della PC1X.

L'interpretazione a bit del K2600 restituisce anche differenze molto specifiche: confrontando i
tre dump Piano, nel corpo binario il passaggio SW2 da 0 a 127 cambia il solo byte all'offset 10,
mentre SW4 da 0 a 127 cambia il solo byte all'offset 12. Confrontando i due dump Solar disponibili
variano due byte: all'offset 8 `35 → 0` e all'offset 9 `127 → 35`, coerenti con i valori Knob C/D
registrati. Gli offset sono a partire da zero **nel corpo decodificato**, non nel file `.syx`.
Queste associazioni descrivono i campioni, non provano quali campi interni governino oscillatori,
filtri o inviluppi. I dump sono varianti di due Program, non cinque suoni indipendenti.

### Confronto dell'intera sessione dell'8 novembre

Dal Vault sono state copiate in `research/captures/2026-11-08` 51 catture con metadati: 31 di
Piano & Strings (21 payload decodificati distinti) e 20 di Solar Lead (10 distinti). Ogni file è
stato confrontato con data, nome, dimensione e SHA-256 nei metadati; il controllo candidato è
coerente in tutti e 51. Le cinque fixture precedentemente nel progetto hanno hash presenti in
questa stessa sessione. Eventuali duplicati sono conservati perché documentano ripetizioni.

Secondo la decodifica sperimentale, le variazioni annotate durante la sessione corrispondono ai
seguenti offset nel corpo binario: Knob C `8`, Knob D `9`, SW2 `10`, SW4 `12`, Mod Wheel `13`.
Nel confronto a coppie, selezionando le catture di uno stesso Program con un solo valore fra questi
cinque diverso, tutti i confronti trovati cambiano solo quel byte nel corpo. Le prove coprono più
valori per entrambi i Program; alcuni valori estremi sono presenti solo per uno dei due. La scelta
delle coppie dipende dagli stessi offset ipotizzati, quindi **non è una prova indipendente** del
loro significato: la corrispondenza con i controlli si basa anche sulle annotazioni delle prove.
Questa mappa riguarda valori di controller salvati, non un editor di oscillatori o parametri DSP.

In tutte le 51 catture dell'8 novembre, gli unici offset variabili nel corpo decodificato sono
`8, 9, 10, 12, 13`, sia per Piano & Strings sia per Solar Lead. Gli altri byte non sono stati
esplorati da queste prove: confrontare Program diversi non consente di attribuire loro un
significato, perché variano molte caratteristiche contemporaneamente. Il prossimo esperimento
mirato riguarda un parametro di effetto su una copia User, con dump prima e dopo e, se possibile,
un terzo dopo il ripristino del valore originale. Il manuale PC1, pp. 4-17–4-19, indica che gli
effetti vanno salvati e che FX Chg Mode=Panel impedisce di salvarli nel Program; evitare la
sovrascrittura di Program personali e la modifica degli effetti di fabbrica.

### Prova FX-B Sax Chamber su User 001, 9 novembre

L'utente ha creato User 001 Solar Lead da Primary 080 in uno slot proposto come libero, senza
modificare il Program di fabbrica. Sul display ha mostrato `FX Routing: FXB`, effetto FX-B `18 Sax
Chamber` e `Rvrb Time: 1.9s`. Ha acquisito un dump, portato il tempo a 3.0s, salvato gli effetti
nel solo User 001 e acquisito un secondo dump; infine ha riportato il tempo a 1.9s e acquisito un
terzo dump. I tre file e i metadati sono in `research/captures/2026-11-09-fx`.

I tre file sono lunghi 1419 byte e risultano coerenti con il controllo candidato. Tra 1.9s e 3.0s
cambia solo un byte nel corpo decodificato, offset `60`: `0E → 14` (cambia anche il controllo nel
file SysEx). Il dump di ritorno a 1.9s è **identico byte per byte** al primo. Questo è un forte
indizio che il campo sia associato al tempo del riverbero di questo effetto in questo Program, ma
non dimostra la formula di conversione, la mappatura su altri effetti/Program o la sicurezza di
scrittura. Questa sola osservazione non giustificava un invio; le successive prove
controllate di scrittura e rollback dell'11 novembre sono documentate sotto.

Una successiva serie dichiarata dall'utente, nello stesso ordine, ha prodotto altri tre dump:
`1.0s → 05`, `5.0s → 1B`, `1.9s → 0E` all'offset 60 del corpo decodificato. Con i dati precedenti
abbiamo anche `3.0s → 14`. In entrambe le nuove variazioni cambia un unico byte decodificato rispetto
al riferimento; il secondo ritorno a 1.9s è ancora identico all'originale in ogni byte. Le sei
catture rimangono in `research/captures/2026-11-09-fx`. La relazione fra secondi visualizzati e
valore memorizzato non va estrapolata dai quattro punti osservati.

Il 9 novembre, con lo stesso Program e Rvrb Time ripristinato a 1.9s, l'utente ha mostrato
`HF Damping: 15804 Hz` e ha dichiarato altre tre prove, nell'ordine `4978 Hz`, `988 Hz`,
`15804 Hz`, salvando e acquisendo un dump dopo ciascuna. Le due variazioni cambiano soltanto
l'offset `61` del corpo decodificato: `77` (119) per 15804 Hz, `63` (99) per 4978 Hz, `47`
(71) per 988 Hz. Il ritorno a 15804 Hz è identico byte per byte al riferimento. I file e
metadati, come quelli del tempo di riverbero, sono in `research/captures/2026-11-09-fx`.

Ipotesi numerica, ancora non validata oltre questi tre valori: `Hz ≈ 440 × 2^((codice − 57)/12)`.
Arrotondata all'hertz produce rispettivamente 15804, 4978 e 988 Hz; il codice incrementa di 12
per un raddoppio della frequenza. La coincidenza suggerisce una scala a semitoni, ma non prova
range, arrotondamento, eccezioni, validità per altri effetti né sicurezza di scrittura. Nessuna
funzione dell'app genera o invia SysEx basandosi su questa ipotesi.

In una seconda serie l'utente ha riferito di aver eseguito, nell'ordine richiesto, 440 Hz, 880 Hz e
il ripristino a 15804 Hz; non sono stati riportati separatamente i valori effettivamente letti sul
display. I due dump intermedi hanno rispettivamente `39` (57) e `45` (69) all'offset 61, cioè i
codici previsti dall'ipotesi per 440 e 880 Hz; non differiscono dal riferimento in altri byte
decodificati. Il terzo dump è identico al riferimento. Questi due punti rafforzano l'ipotesi,
fermo restando che i valori a display non sono stati confermati indipendentemente con una foto.

Terzo parametro, `Size Scale`: fotografia iniziale `1.00x`, poi l'utente riferisce di aver eseguito
le prove richieste a `0.50x`, `1.50x` e di nuovo `1.00x`, senza indicare valori alternativi.
I dump intermedi differiscono dal riferimento soltanto all'offset `62` del corpo: `14` (20) nel
riferimento, `0A` (10) e `1E` (30) nelle due prove. Il terzo dump è identico all'originale.
La relazione `valore memorizzato = 20 × fattore` è coerente con questi tre punti, non è dimostrata
per tutti i valori o per altri effetti. Al momento di questa acquisizione non era stata testata la scrittura di questo parametro; le prove successive riguardano un altro parametro FX.

Quarto parametro, `Density`: fotografia iniziale `1.00x`; l'utente riferisce di aver eseguito le
prove richieste `0.50x`, `1.50x`, `1.00x` senza indicare valori alternativi. I primi due dump
variano soltanto all'offset `63`: `14` (20) nel riferimento, `0A` (10) e `1E` (30) nelle prove.
Il terzo è identico al riferimento. Anche qui `20 × fattore` coincide con i tre punti osservati,
senza provare la regola generale. Per questo Program e questo effetto i quattro parametri
documentati sono associati a quattro byte consecutivi decodificati (60–63), per confronto
sperimentale; questo non prova che i campi abbiano lo stesso significato con un altro effetto.

Selezione FX-B: l'utente riferisce di aver selezionato e salvato `17 Brass Chamber`, acquisito un
dump, poi ripristinato e salvato `18 Sax Chamber` e acquisito un secondo dump. Rispetto al
riferimento, nel primo variano tre soli byte decodificati: offset `49` da `12` a `11` hex,
offset `60` da `0E` a `0F` e offset `61` da `77` a `57`. Il valore all'offset 49 corrisponde
numericamente all'ID visualizzato nei due casi (18 e 17 decimali); le altre variazioni possono
riflettere impostazioni predefinite diverse dell'effetto, ma il loro significato per Brass Chamber
non è stato ancora verificato. Il ritorno a 18 ha prodotto un dump identico al riferimento.
Due soli ID non dimostrano la codifica generale, né che si possa modificare soltanto l'ID.

Un'ulteriore prova dichiarata `21 Grandiose Hall` ha portato il byte decodificato all'offset 49 a
`15` hex (21 decimale); sono variati anche gli offset 60 e 61 (`0E → 19`, `77 → 5B`). Al ritorno
a `18 Sax Chamber`, il dump è nuovamente identico al riferimento. Tre selezioni sono coerenti con
l'associazione dell'offset 49 all'ID FX-B, ma non dimostrano che l'ID da solo basti a impostare un
effetto funzionante. Al momento di queste acquisizioni l'invio di dump modificati non era verificato; le successive prove User 001 non dimostrano la scrittura dell'ID effetto.

### Prima prova FX-A Basic Chorus Delay, 9 novembre

L'utente ha mostrato su User 001 `FXA Select: 200 BasicChorusDelay` e il parametro `Mix Chorus:
50%`. In precedenza il routing visualizzato era soltanto `FXB`: la selezione di FX-A, da sola,
non dimostra che il suo segnale fosse udibile. L'utente riferisce di avere eseguito i valori
richiesti `0%`, `100%`, `50%` con salvataggio e dump per ciascuno. I primi due variano rispetto
al riferimento solo all'offset decodificato `56`, da `32` hex (50) a `00` (0) e `64` (100).
Il ritorno al 50% è identico byte per byte al riferimento. Tre punti associano il campo al mix
chorus di questo effetto, senza provarne la mappatura generale o la scrivibilità via SysEx.

Prova successiva di selezione FX-A: l'utente riferisce di aver selezionato, salvato e acquisito
prima `102 4-Tap Delay`, poi `335 Synth Distortion`, infine di nuovo `200 Basic Chorus Delay`.
Rispetto al riferimento, i primi due dump cambiano rispettivamente sette byte decodificati:

- 102: `42:02→00`, `43:BC→84`, `45:C8→66`, `56:32→00`, `57:00→14`, `58:26→5A`, `59:78→46`.
- 335: `43:BC→D7`, `44:00→01`, `45:C8→4F`, `56:32→00`, `57:00→06`, `58:26→00`, `59:78→D2`.

Negli offset 44–45 si osservano le coppie `00 C8` (200), `00 66` (102), `01 4F` (335), coerenti
con un intero a 16 bit big-endian corrispondente all'ID visualizzato; l'effetto selezionato cambia
anche altri campi e non basta presumere di sostituire soltanto l'ID. Gli offset 42–43 cambiano in
modo non ancora spiegato e vanno preservati. La reselezione di `200` **non** ha ripristinato
interamente il riferimento: gli offset 56 e 58 sono passati da `32 → 64` e `26 → 1E` rispettivamente.
Il primo corrisponde a Mix Chorus da 50% a 100%; il significato e il valore visualizzato del secondo
non sono ancora accertati. Le tre catture sono state copiate in `research/captures/2026-11-09-fx`.
Non descrivere User 001 come ripristinato finché i parametri non saranno verificati e confrontati.

Ripristino successivo: l'utente ha letto i quattro parametri di Basic Chorus Delay come Mix Chorus,
Ch Fdbk, Mix Delay e Dly Tempo; dopo la riselezione Mix Delay risultava al 30%. Ha quindi impostato
Mix Chorus a 50% e Mix Delay a 38%, salvato e acquisito un dump. Questo dump è identico byte per
byte al riferimento iniziale: la copia User 001 è quindi ripristinata in base al contenuto catturato.
Il confronto è coerente con l'associazione dell'offset decodificato 58 a Mix Delay, con 30% = `1E`
e 38% = `26`, ma resta una conclusione sperimentale limitata a questo Program ed effetto.

### Routing effetti su User 001

Il 9 novembre l'utente riferisce di aver impostato, salvato e acquisito nell'ordine `Both`, `FXA`
e `FXB`. Rispetto al riferimento `FXB`, nel corpo decodificato il valore all'offset 55 è risultato
rispettivamente `03`, `01`, `02`: coerente con i quattro possibili routing, ma `None` non è stato
provato. Sono cambiati anche altri byte: offset 47 `01→00` sia con Both sia con FXA e offset 51
`00→01` con FXA. Perciò non si può presumere che il solo offset 55 contenga tutto lo stato del
routing. Il ritorno a FXB ha prodotto un dump identico all'originale. I tre file e metadati sono
nella cartella della sessione e non è stato eseguito alcun invio di SysEx modificato.

Analisi ripetibile, senza invio o modifica di dati:

```powershell
python tools/analyze_capture_corpus.py research/captures/2026-11-08 --date 2026-11-08
python -m unittest discover -s tools -p 'test_*.py' -v
```

Per i 32 dump della sessione effetti, `tools/describe_fx_observations.py` produce un riepilogo
sperimentale di routing, effetti e valori documentati. Accetta solo i timestamp noti della sessione,
controlla il riferimento con il suo SHA-256, controlla metadati e differenze attese e usa tabelle
limitate ai soli valori documentati: un valore sconosciuto resta tale. I parametri vengono mostrati
solo per l'effetto cui si riferiscono le prove; per esempio non attribuisce i parametri di Sax
Chamber a Grandiose Hall. Alcuni valori sono stati fotografati, altri dichiarati o eseguiti su
richiesta: consultare il README della sessione per la provenienza esatta. Non è un decoder universale,
non legge lo stato corrente dello strumento e non permette editing o invio MIDI.

```powershell
python tools/describe_fx_observations.py research/captures/2026-11-09-fx 1794245087450
```

Lo script di ricerca `tools/inspect_pc1x_envelope.py` legge file locali e riporta questa
interpretazione ipotetica senza inviare MIDI né modificare i file. Esempio:

```powershell
python tools/inspect_pc1x_envelope.py app/src/test/resources/pc1x-fixtures/solar-knobc35.syx
python -m unittest discover -s tools -p test_inspect_pc1x_envelope.py -v
```

Una verifica successiva ha convertito in memoria i dati a 7 bit in byte e poi di nuovo nella
sequenza originale, su 89 dump Program delle sessioni dell'8 e 9 novembre; tutti coincidono
esattamente. Tre brevi risposte note sono state escluse come tali. I 89 file includono duplicati
e non sono 89 Program indipendenti. La verifica dimostra la reversibilità di questo specifico
impacchettamento sui campioni, non la comprensione dell'oggetto, la correttezza di una modifica o
l'accettazione di un dump alterato. Nessun file SysEx modificato viene generato o trasmesso.

Una seconda prova ricostruisce **in memoria** 20 varianti FX di User 001 partendo dal dump
originale, applicando le differenze decodificate già misurate e ricalcolando la somma candidata
del payload. Tutte le 20 ricostruzioni coincidono byte per byte con le catture reali, incluse
varianti di singoli parametri, selezione degli effetti e routing con più byte correlati. Questo
valida l'aritmetica dell'impacchettamento e del controllo candidato **sui valori osservati**;
non dimostra che un valore nuovo sia semanticamente valido o che la PC1X accetti un dump creato
dall'app. Il tool non salva file `.syx` e non invia MIDI:

```powershell
python tools/verify_candidate_rebuild.py research/captures/2026-11-09-fx
```

**Verifica hardware successiva (11 novembre):** la PC1X ha ricevuto il dump *già
osservato* di User 001 con Rvrb Time 3.0s. Dopo la riselezione del Program, il dump
di ritorno coincide byte per byte con quella variante. L'invio del dump originale
1.9s ha prodotto un secondo dump di ritorno identico al backup iniziale. È una
prova concreta di scrittura e rollback per questo solo Program e questa variazione
FX, documentata in `research/captures/2026-11-11-write-proof`. Non prova che la
PC1X accetti un SysEx con un valore mai osservato, né una modifica di keymap o DSP. Le successive prove isolate su un valore FX e su una keymap sono riportate più avanti.

**Prima prova con valore generato (11 novembre):** un nuovo backup User 001 identico
all'originale ha preceduto l'invio. L'app debug ha prodotto un frame cambiando
solo il byte decodificato 60 `0E → 10`, un valore intermedio assente dal corpus
precedente, e ricalcolando il controllo finale candidato. Dopo la riselezione del
Program, la PC1X ha emesso un dump **identico byte per byte al frame generato**,
SHA-256 `fb930b8b…`. Il dump dopo rollback coincide byte per byte con l'originale.
Questo valida un singolo valore FX generato e il ripristino nel solo User 001.
Il display non è stato letto per associare `0x10` a un tempo in secondi e non è
stata misurata la differenza sonora. I cinque file e il metodo sono in
`research/captures/2026-11-11-generated-fx-proof`. Questa singola prova FX non verifica keymap, algoritmo o parametri DSP; la successiva prova keymap è descritta nella relativa sezione.

Un confronto separato del corpo decodificato conferma che la copia Solar Lead User 000 dell'8
novembre e la copia User 001 di riferimento del 9–10 novembre sono **identiche nei 1218 byte**;
cambiano identificativo User nell'involucro e metadati del file. Confrontando Solar Lead User 000
con Piano & Strings User 127, 288 byte del corpo differiscono: 20 prima dell'offset 289 e 268
dall'offset 289 in poi. È evidenza che il corpo conserva molto più dei valori dei controller e
degli effetti osservati. Non attribuiamo quelle differenze a layer, keymap o DSP: i due Program
di fabbrica differiscono simultaneamente in molti aspetti. `tools/compare_pc1x_bodies.py` rende
il confronto ripetibile, senza scrivere o inviare dati.

```powershell
python tools/verify_pc1x_bitstream.py research/captures/2026-11-08 research/captures/2026-11-09-fx research/captures/2026-11-09-restore-proof
```

I test verificano anche l'esempio di conversione pubblicato nel manuale K2600, i cinque dump,
alterazioni dei dati e le differenze controllate. Non dimostrano che il contenuto binario PC1X sia
uguale a quello K2600. Nel K2600 il messaggio `09` può sostituire oggetti esistenti: non reinviare
i dump come prova finché comportamento PC1X, destinazione e backup/restore non saranno verificati.

### Confronto con Program ufficiali PC2

La [scheda ufficiale PC1X](https://kurzweil.com/pc1x/) dichiara che la PC1X include la ROM
sonora completa della PC2. Questo rende il factory `Solar Lead` della PC2 un riferimento
potenzialmente molto utile per il timbro di partenza. Non prova che un dump del Program PC2
abbia gli stessi byte, la stessa struttura interna o sia caricabile sulla PC1X: serve un
file factory identificato e verificabile prima di fare un confronto specifico.

Kurzweil pubblica sulla [pagina PC2](https://kurzweil.com/pc2/) dieci Program «Kurzdaddy Electric
Pianos» per PC2 ([archivio originale](https://kurzweil.com/wp-content/uploads/2019/10/PC2Ep.zip)).
Questo è **materiale di un altro modello**; la compatibilità di questo pacchetto PC2 con PC1X non
è verificata. Il manuale PC1, p. 4-4, menziona il caricamento di oggetti esportati dalla PC1 su
un'altra PC1 o PC2/X/R compatibile con SysEx: non dimostra il percorso inverso per questi Program
PC2 né la corrispondenza dei campi interni. È stato scaricato temporaneamente e analizzato offline
senza aprire applicazioni, riprodurre il MIDI
o inviarlo alla tastiera. SHA-256 dell'archivio osservato:
`06ed7092245868e7ac3cb80dcf36341f96cbb99b4167ffc7a7de9be116ffeaab`.

Il file MIDI contiene dieci messaggi SysEx spezzati in più eventi: occorre ricomporli prima del
confronto. Tutti usano il tipo candidato 138 e identificativi 129–138; il documento nell'archivio
li assegna agli slot PC2 User 00–09. Le somme candidate coincidono per tutti. Il corpo dichiarato è
di **1306 byte**, impacchettati come 2612 semibyte (`form=0`), mentre i dump Program PC1X del corpus
hanno **1218 byte**, impacchettati a gruppi di 7 bit (`form=1`). Questo rafforza la pista
di un involucro di famiglia, ma la diversa dimensione è una ragione per non assumere un layout
interno o un caricamento intercambiabili. Non dimostra che la differenza di 88 byte corrisponda a
un blocco specifico, né che PC1X possa interpretare o riprodurre questi Program.

**Confronto dei corpi decodificati (10 novembre):** il riferimento PC1X è la copia Solar Lead
User 000 `PC1X-1794167500705-8d6015c9-0bfc-47c8-8357-21fb540358bf.syx` e il dump iniziale
Piano & Strings User 127 `PC1X-1794157077540-c254e06f-64a8-472f-88d2-8c8a594934fb.syx`,
entrambi nelle catture dell'8 novembre. Usare un'altra variante di Piano & Strings cambia
legittimamente i conteggi. Senza confrontare i byte MIDI ancora
impacchettati, Solar Lead PC1X condivide da 187 a 207 byte **non nulli allo stesso offset** con
ciascuno dei dieci Electric Piano PC2; Piano & Strings ne condivide da 214 a 235. Per gli stessi
confronti, il migliore spostamento di offset diverso da zero nell'intervallo -128…+128 raggiunge
al massimo rispettivamente 31 e 19 corrispondenze non nulle. Nei 1218 offset comuni, 208
variano fra i dieci PC2 e 288 differiscono fra i nostri due Program PC1X: **132 offset** sono
in entrambi gli insiemi, di cui 119 dall'offset 289 in poi. È un indizio quantitativo forte di
regioni strutturali allineate tra i modelli; molti byte comuni possono essere costanti o valori
predefiniti. Non è una mappa dei layer e non prova che i 88 byte aggiuntivi PC2 siano un blocco
finale separato.

Un controllo semantico indipendente riguarda l'ID candidato FX-A agli offset decodificati
44–45: nei Program PC2 «GreenFlowerPHASE», «FunkyTK's Mutron» e «Gilpin's Revenge» i valori sono
rispettivamente 180, 301 e 370. Il `ReadMe.txt` originale del pacchetto descrive phaser,
envelope filter e tremolo; la tabella degli effetti del manuale PC1 elenca gli stessi ID come
«Slow Deep Phaser», «EPno Env Filter» e «Tremolo». «Herbie Fuzz WAH1» usa ID 334,
«SubtleDistortion» nella stessa tabella. Questo rafforza l'identificazione di FX-A 44–45 già
ottenuta con variazioni controllate sulla PC1X. **Non** attribuisce automaticamente il resto del
corpo ai parametri VAST.

`tools/analyze_pc2_alignment.py` ripete il confronto con l'archivio ufficiale, verificandone
prima l'hash. Il file ZIP resta un riferimento PC2 esterno e non viene inviato alla PC1X.

L'archivio ufficiale PC2Ep contiene solo Electric Piano. Il riferimento storico `Solar Lead`
di PC2 Manager trovato successivamente è esaminato qui sotto come dato offline.

### Riferimento storico PC2 Manager: Solar Lead e Piano & Strings

**10 novembre, ricerca offline:** individuata una [copia archiviata della pagina di distribuzione
di PC2 Manager](https://web.archive.org/web/20160710130455/http://www.mysterdee.com/kurzweil.html)
e il suo archivio del 2021. L'archivio è denominato `.zip` ma contiene un file RAR; SHA-256
`bc49a7050cc64dcaa1eafedcddfb2e350d909b72edb104a159d68cfe527e1aec`.
È stata estratta **solo** la parte dati `Internal.pc2` e le tabelle `.dat`; nessun eseguibile
è stato avviato. `Internal.pc2` ha SHA-256
`a178451ae1684430e7f4baf8a574e9e3748487a9e38af23ce62287acd6ca439c`.
Il `ReadMe.txt` incluso lo descrive come raccolta dei Program factory PC2 e dice che il formato
dei Program è quello usato nei messaggi SysEx. È una testimonianza dell'autore di un editor
storico, **non** una specifica Kurzweil o una garanzia di compatibilità PC1X.

Nello stesso file sono presenti `Solar Lead` e `Piano & Strings`. Dopo aver escluso il nome e
l'involucro del record successivo, i corpi compatti osservati misurano rispettivamente 760 e
676 byte. Il confronto con i nostri dump PC1X dell'8 novembre, decodificati a 1218 byte,
produce questa relazione di **sequenza**, non un'identità di formato:

| Program | Byte del riferimento PC2 che ricompaiono in ordine nel PC1X | Di cui non nulli | Byte aggiunti nel corpo PC1X | Differenza nel riferimento |
|---|---:|---:|---:|---|
| Solar Lead | 759/760 | 353 | 458 | `00` nel riferimento contro `02` all'offset PC1X 55 |
| Piano & Strings | 675/676 | 290 | 542 | `00` nel riferimento contro `01` all'offset PC1X 55 |

L'offset PC1X 55 è già candidato per il routing FX. I due ID FX-A e FX-B osservati
corrispondono anch'essi dopo l'allineamento. Non sappiamo perché il routing differisca:
potrebbe dipendere dalla rappresentazione di PC2 Manager o dallo stato salvato sulla PC1X.
I 458/542 byte aggiuntivi sono ancora **sconosciuti**; la differenza di 84 byte fra i due
corpi compatti coincide con la differenza opposta fra i byte aggiuntivi, perché i due dump
PC1X sono entrambi di 1218 byte. Non attribuiamo quei blocchi a layer, keymap o DSP.

`tools/analyze_pc2_manager_alignment.py` riproduce il confronto in sola lettura, verifica
l'hash di `Internal.pc2` e accetta uno dei due dump PC1X di riferimento. Il dato storico non
viene caricato sulla tastiera. Il passo successivo è mappare i segmenti aggiunti e incrociare
le tabelle dei keymap/DSP del pacchetto con i campi del corpo, verificando ogni ipotesi su
almeno due Program. La successiva variazione controllata della keymap del
layer 1 è descritta sotto; da sola non abilita un editor generale degli oscillatori.

### Quattro posizioni candidate per le keymap

Il corpo PC1X di 1218 byte si divide, nei due Program osservati, in 290 byte iniziali e
quattro segmenti consecutivi di **232 byte**. Gli offset `452`, `684`, `916` e `1148`
(distanza 232) contengono ID a 16 bit big-endian. Le stesse posizioni nel corpo PC2 ufficiale
di 1306 byte contengono ID coerenti; i suoi 88 byte aggiuntivi sono dopo l'offset 1218.
Questa ripetizione è evidenza per quattro blocchi di layer, ma non prova ancora la semantica
di ogni altro campo nei blocchi.

| Program | ID ai quattro offset | Nomi nella tabella storica `Kmp_PC2_K2X00.dat` |
|---|---|---|
| PC1X Solar Lead | 174, 174, 177, 177 | Sawtooth Wave ×2; Saw Wave Dullest ×2 |
| PC1X Piano & Strings | 20, 18, 16, 110 | Piano 440 mp L; Piano 440 mf L; Piano 440 f L; Stereo Strings |
| PC2 ufficiale Herbie Fuzz WAH1 | 51, 50, 51, 51 | Rhoadz Soft / Rhoadz Hard |

Gli altri nove Electric Piano PC2 ufficiali usano agli stessi quattro offset ID 50–62,
presenti nella medesima tabella storica come Rhoadz/Wurly. Questo è un secondo controllo
indipendente del **posizionamento** del campo, oltre al confronto dei due Program PC1X.
I nomi delle keymap provengono da un editor di terza parte; sono mostrati nell'app come
**candidati in sola lettura**, con gli ID numerici sempre visibili.

**Prima variazione hardware isolata, 11 novembre:** la build debug ha inviato per
il solo User 001 Solar Lead un Program generato con ID del layer 1 `174 → 177`,
già presente nel layer 3. Cambia un solo byte del corpo decodificato, offset
`453`, oltre al controllo finale nel frame. La PC1X ha restituito un dump
**identico byte per byte al frame generato**, con ID `177/174/177/177`; dopo il
rollback ha restituito il backup originale `174/174/177/177`. La differenza
all'ascolto è stata giudicata «non chiaro» dall'utente. La prova dimostra
scrivibilità e persistenza di questo campo sul solo User 001, ma non ancora
che il suo effetto acustico corrisponda al nome della tabella storica. Non è
un editor generale: l'unico comando di laboratorio è vincolato al backup e
all'hash di questa variante. Evidenze in `research/captures/2026-11-11-keymap-proof`.

### Archivio GM ufficiale PC2: struttura dei layer e algoritmo candidato

La [pagina PC2 ufficiale](https://kurzweil.com/pc2/) pubblica `GMRAM.zip` (SHA-256
`51420cac4105bcef3278242621c3ac28b209f9ffee190ec41faecf5c279b3f10`).
L'archivio contiene 128 Program SysEx in `GMRAM.mid`. È stato letto solo offline; **non**
è stato inviato alla PC1X e potrebbe sovrascrivere la User bank se caricato su uno strumento.
I corpi sono impacchettati a 7 bit (`form=1`), diversamente dai dieci Program PC2Ep.

Tutti i 128 corpi rispettano la formula **290 + 232 × numero di layer**:

| Layer | Corpo decodificato | Program |
|---:|---:|---:|
| 1 | 522 byte | 41 |
| 2 | 754 byte | 31 |
| 3 | 986 byte | 34 |
| 4 | 1218 byte | 22 |

Questi 293 layer offrono un controllo indipendente molto più ampio dei quattro blocchi
osservati nei nostri Program PC1X. L'ID keymap candidato è ancora a offset relativo 162
in ogni blocco; `Grand Piano` usa ID 5/3/1, coerenti con i tre campioni di piano a diversa
dinamica nella tabella storica. `Chiffer Lead` usa anche ID 415, che la stessa tabella
chiama `Chiff`.

L'offset relativo **180** (assoluto `470 + 232 × indice layer`) contiene soltanto 1, 2
o 3 in tutti i 293 layer: 169 volte 1, 122 volte 2 e 2 volte 3. I due valori 3 sono
nel Program `Chiffer Lead`; negli stessi punti Solar Lead PC1X ha 1/1/1/1 e Piano & Strings
ha 2/1/2/2. La tabella storica `Alg_PC2_K2X00.dat` enumera algoritmi PC2 1–4. Questo
fa dell'offset 180 un **candidato forte per l'ID algoritmo del layer**, ma non ne prova
la semantica tramite modifica controllata, né identifica le singole funzioni DSP o i loro
parametri. Per ora non lo mostriamo come controllo modificabile nell'app.

**Tre funzioni DSP candidate per layer:** gli offset relativi `183`, `199` e `215`
(`290 + 232 × indice layer + offset`) forniscono tre ID. Nei 293 layer GM ufficiali,
il primo coincide con un ID della tabella storica `Dsp_PC2_K2X00.dat` in **290 casi**,
il secondo in **288 casi**, e il terzo è sempre `1`, etichettato `Amp` dalla tabella.
Le eccezioni dei primi due sono ID 33, 42 o 64, assenti da quella tabella di conversione:
non sono automaticamente errori né vanno rinominati senza un'altra fonte.

| Program PC1X | Algoritmo candidato per layer | Funzioni DSP candidate per i quattro layer |
|---|---|---|
| Solar Lead | 1 / 1 / 1 / 1 | `2/19/1`, `2/19/1`, `2/60/1`, `2/60/1` |
| Piano & Strings | 2 / 1 / 2 / 2 | `22/60/1`, `5/60/1`, `22/60/1`, `15/15/1` |

La tabella storica di conversione associa etichette agli ID (ad esempio `19` a
`Shaper` e `60` a `None`), ma **non descrive necessariamente la funzione effettiva
di ogni slot**. Nel Solar Lead PC2, PC2 Manager mostra risonanza del filtro
2-pole sia nel layer 1, il cui secondo ID è 19, sia nel layer 3, il cui secondo ID
è 60. Un confronto controllato del layer 1 collega il byte del secondo descrittore
al parametro di risonanza. La vecchia lettura `Lowpass → Shaper/None → Amp` non è
supportata e viene ritirata. Il significato degli ID dipende dal contesto e non è
ancora stabilito sulla PC1X. Gli ID restano invariati nelle 31 catture Piano &
Strings e nelle 62 Solar Lead dei controlli originari.

**Struttura interna dei tre stadi:** immediatamente prima degli ID DSP, agli offset
relativi `182`, `198` e `214`, compaiono sempre i byte `50`, `51` e `52` in esadecimale.
La sequenza è identica in **tutti i 293 layer** dell'archivio GM ufficiale e in **tutti
i quattro layer dei 93 dump Program PC1X** validi. I tag distano esattamente 16 byte:
questo sostiene la lettura di tre descrittori consecutivi, rispettivamente `182–197`,
`198–213` e `214–229` all'interno di ogni blocco da 232 byte. L'ID funzione è il
secondo byte di ciascun descrittore. I byte relativi `230–231` restano fuori dai tre
descrittori e hanno significato ignoto.

Nel riferimento GM, i 293 layer producono rispettivamente **260, 219 e 283 varianti
distinte** dei descrittori per gli stadi 1, 2 e 3. Lo stadio 3 ha sempre ID funzione
`1`, ma quasi ogni layer ha un descrittore diverso: l'ID da solo non rappresenta
tutta la configurazione dello stadio. Le differenze possono includere valori,
modulazioni o riferimenti; i byte non sono ancora decodificati.

Un ulteriore controllo sulle **triple complete di ID funzione DSP** dei 293 layer GM
non trova alcuna tripla associata a due ID algoritmo diversi. Per esempio,
`2/60/1` compare 70 volte con algoritmo candidato 1, mentre `22/60/1` compare
due volte con algoritmo candidato 2; la tripla `2/19/1` del Solar Lead PC1X
non compare in questo archivio GM. Questa osservazione non definisce le
combinazioni ammesse dalla PC1X, ma rende poco motivato un test che cambi il
solo ID algoritmo mantenendo intatti gli stadi. Prima di scrivere un algoritmo
servono un Program di riferimento con combinazione coerente o una specifica
più precisa. I prossimi test di formato non richiedono una valutazione sonora:
la ricezione del frame generato e il rollback sono i criteri binari.

Il confronto dei descrittori **completi**, non soltanto dei loro ID, mostra una sola
sequenza per ogni coppia layer/stadio in tutti i 31 dump Piano & Strings e in tutti
i 62 Solar Lead: nessuno dei 16 byte cambia nei test registrati con controller ed
effetti diversi. I primi due descrittori sono uguali fra i layer Solar Lead 1 e 2,
e anche fra i layer 3 e 4; il terzo presenta differenze raw. Questo non identifica
i **14 byte rimanenti** di ogni descrittore, né dimostra che siano fissi in altri
Program o che i controller non possano modulare il DSP durante l'esecuzione. Per
assegnare nomi a parametri interni servirà una variazione isolata e documentata
di un parametro realmente accessibile. Il report riproducibile è prodotto da
`tools/audit_pc1x_layer_candidates.py`.

`INSPECT FRAME` li mostra come **candidati in sola lettura** con ID raw; non esiste
ancora un comando di editing DSP o un serializer autorizzato a scriverli.

`tools/analyze_pc2_gm_structure.py` verifica l'hash dell'archivio e ripete conteggi e ID
senza salvare o inviare Program. È stata estesa la lettura MIDI per il diverso valore di
divisione temporale del file GM; il test automatico copre entrambe le divisioni osservate.

**Controllo sul corpus PC1X:** `tools/audit_pc1x_layer_candidates.py` ha esaminato le 97
catture `.syx` dell'8–10 novembre. Quattro sono risposte brevi e sono state escluse;
93 sono dump Program validi (31 Piano & Strings, 62 Solar Lead), per **52 frame distinti**.
Tutti i 31 Piano & Strings mantengono keymap `20/18/16/110` e algoritmo candidato
`2/1/2/2`; tutti i 62 Solar Lead mantengono keymap `174/174/177/177` e algoritmo
candidato `1/1/1/1`, anche nelle varianti con controller o FX modificati. Questo esclude
che i due campi osservati siano semplici copie di quei controlli/effetti, ma non prova
ancora l'effetto sonoro di una modifica degli ID.

`tools/analyze_pc2_reference.py percorso/PC2Ep.zip` ricostruisce i messaggi di questo file di
riferimento e produce un rapporto, senza generare file di suono. Il lettore supporta intenzionalmente
solo il sottoinsieme di eventi MIDI presente nel file, non tutti i file MIDI. Test:
`python -m unittest discover -s tools -p 'test_*reference.py' -v`.

### Basi alternative e pitch bend per i lead

Il [manuale PC1, appendice C, pp. C-12–C-14](https://kurzweil.com/pc1x/) indica alcune basi
aggiuntive da **ascoltare** in confronto con Primary 080 Solar Lead:

| Program Primary | Controlli di timbro indicati | Possibile uso da valutare |
|---|---|---|
| 081 Vox Lead | C: filtro passa-basso; D: risonanza; SW2: release layer off; SW4: layer enable | Lead con carattere vocale e varianti di layer. |
| 082 Alazawi | C: inviluppo del passa-basso; D: risonanza; SW4: trasposizione layer per quinte | Lead armonizzato o più aggressivo. |
| 093 Analogy | C: filtro passa-basso; D: risonanza e rilascio; SW2: attacco; SW4: layer enable | Timbro synth con possibilità di variare la risposta. |

Sono descrizioni dei controlli, non una previsione garantita del suono o della fedeltà a un artista;
non sono state provate sulla tastiera dell'utente. SW2/SW4 possono agire su più aspetti, e i valori
utili e le polarità vanno ascoltati. Le assegnazioni MIDI fisiche possono essere riprogrammate.

La [FAQ ufficiale riportata nella pagina PC1X](https://kurzweil.com/pc1x/) documenta anche la
regolazione dell'estensione del pitch bend tramite RPN: selezione con CC101/CC100 e valore tramite
CC6, seguita dalla deselezione del parametro. È interessante per i lead espressivi, ma **CC6 è anche
il controller predefinito di Knob C** usato dalle nostre ricette Solar Lead. Un RPN lasciato attivo
può quindi interpretare una successiva regolazione come Data Entry; non assumere che i due usi
siano indipendenti. Il progetto attuale non implementa l'impostazione della gamma pitch bend e il
comportamento concreto dei due usi contemporanei sulla PC1X dell'utente è ancora da verificare.
L'eventuale funzione futura dovrà gestire la selezione/deselezione RPN e i messaggi concorrenti sul
canale in modo esplicito, e valutare eventuali effetti sul filtro prima di presentarla come pronta.

## Prossimi passi concreti

1. **Offline:** mantenere una tabella per Program e controller basata sulle assegnazioni del manuale;
   evitare etichette generiche che attribuiscano a ogni Program la stessa funzione del CC.
2. **Alla prossima sessione sulla tastiera:** annotare effetti e routing attivi di Solar Lead e
   confrontare una regolazione alla volta, con i due mix confrontati indipendentemente. Se utile,
   registrare l'audio prima/dopo con livelli costanti.
3. **Ricerca SysEx:** preservare e confrontare due catture dello stesso effetto, variando un solo
   parametro noto; verificare il tipo di oggetto e la ripetibilità prima di attribuire un campo.
4. **Prima della scrittura:** validare formato, integrità, backup e restore su un oggetto User
   esplicitamente sacrificabile. I dati sconosciuti devono restare invariati.
5. **Solo dopo la verifica:** realizzare controlli nominati per gli effetti effettivamente esposti,
   con anteprima, confronto e salvataggio appropriato alla PC1X.

I dump originali dell'8 novembre restano nel Vault del tablet; le 51 copie e cinque fixture per i
test sono anche nel progetto.
Le copie di ricerca sullo strumento sono User 000 Solar Lead e User 127 Piano & Strings.

#### Confronto tra gli slot DSP e l'architettura PC2

Un controllo incrociato con il manuale ufficiale PC2 (sezione Program Editor) e
con i 293 layer GM rafforza, senza provarla per PC1X, la possibile suddivisione
degli slot. Il manuale PC2 descrive per ogni layer due parametri DSP assegnati
in fabbrica; separatamente descrive Volume/Amp. Nei layer GM, gli slot candidati
1 e 2 hanno ID funzione variabili e corrispondono alle voci della tabella storica
`Dsp_PC2_K2X00.dat` in 290/293 e 288/293 casi. Lo slot 3 ha sempre ID `1`, che
quella tabella chiama `Amp` (293/293). Il manuale distingue due **parametri**
DSP e un controllo Volume/Amp: i due parametri possono appartenere a due
funzioni a parametro singolo oppure a una funzione con due parametri. Perciò
non si può concludere che i primi due descrittori siano sempre due funzioni
distinte, né associare ciascun byte a un parametro del manuale. Il manuale PC2
non documenta la struttura SysEx PC1X: il confronto resta un'analogia.

È stata inoltre conteggiata la variabilità dei 14 byte dopo tag e ID funzione,
raggruppando i layer GM per slot e ID. Per le funzioni con almeno cinque esempi,
nei primi due slot gli offset locali `13` e `14` sono costanti all'interno di
ogni gruppo; `15` varia in tre gruppi del primo slot ed è costante nei gruppi
del secondo. Nel terzo slot, ID candidato `Amp`, tutti i 14 byte assumono più
valori nei 293 esempi. I dati variano, ma non sappiamo quali byte siano usati
dal motore, né quali corrispondano a parametri; la variazione non dimostra una
funzione sonora. Il confronto non autorizza a trasferire valori GM su PC1X.

Esito pratico: una coppia di dump PC1X dello stesso Program con un'unica
variazione DSP nota sarebbe molto utile, ma il pannello PC1X documentato non
consente tale variazione diretta. Occorre quindi trovare una fonte indipendente
o un esperimento motivato dai dati effettivamente accessibili. Un cambio del
solo ID funzione o algoritmo non è ancora motivato dai confronti disponibili.
L'Inspector resta in sola lettura per i descrittori DSP; questa analisi non
richiede un nuovo dump.

Questi conteggi sono riproducibili con `python tools/analyze_pc2_dsp_descriptors.py tmp/PC2-GMRAM-reference.zip`; il report raggruppa per stadio e ID funzione candidato e fornisce i valori distinti a ogni offset locale 2–15. Non interpreta i byte.


#### Rivalutazione indipendente delle ultime analisi — 11 novembre 2026

La decodifica dei 128 frame GM è stata ripetuta usando un'implementazione
separata del bitstream; 128 controlli candidati della somma coincidono. Si
ottengono 293 layer e rispettivamente 260, 219 e 283 descrittori distinti.
Lo slot 3 contiene ID `1` in tutti i layer. Le triple di ID osservate non
compaiono associate a più di un algoritmo candidato nel solo corpus GM.

La stessa decodifica indipendente dei file delle prove User 001 conferma la
differenza isolata a offset corpo 453 (`174 → 177`) nella prova keymap e a
offset 60 (`14 → 16`, decimali) nella prova FX. In entrambi i casi il dump
dopo il rollback coincide byte per byte con il backup iniziale. Questi dati
dimostrano la restituzione dei valori nei casi specifici, non il significato
sonoro degli slot DSP né una scrittura generalizzata.

#### Confronto mirato tra layer simili

Sono stati confrontati offline 337 layer: 293 dal GM PC2 ufficiale, 40 da dieci
Program PC2 EP ufficiali e i quattro del backup PC1X Solar Lead User 001 già
verificato. Gli archivi e il backup sono vincolati ai loro SHA-256. La ricerca
richiede ID keymap e algoritmo candidati uguali, tag e ID funzione DSP uguali,
e una sola differenza nei 48 byte dei tre descrittori. Riporta separatamente
tutte le differenze negli altri byte del layer. Questo criterio non garantisce
che due layer svolgano la stessa funzione o usino gli stessi valori musicali.

Sono risultate quattro coppie, fra cui:

- PC2 EP, `Van Halen Wurly` layer 3 e `Rufus Wurly` layer 3: il solo byte
  diverso nei descrittori è all'offset relativo al layer `216` (`247 → 251`);
  fuori dai descrittori differisce anche l'offset `85`.
- PC2 GM, `Atmosphere` layer 2 e `Star Theme` layer 4: offset `216`
  (`22 → 11`); fuori dai descrittori differisce anche l'offset `230`.
- PC1X Solar Lead User 001, layer 3 e 4: offset `229` (`2 → 254`); fuori dai
  descrittori differiscono anche gli offset `39, 51, 112, 113, 115, 117, 169,
  230`. I primi due descrittori dei due layer sono identici.

Gli offset `216` e `229` sono rispettivamente il terzo e l'ultimo byte del
terzo descrittore, il cui ID candidato è `Amp`. Nei due confronti PC2 lo
stesso offset `216` varia, ma cambiano anche altri dati del layer e i Program
sono diversi. Non si può quindi attribuire il byte a volume, modulazione o a
un altro controllo, né trasferire i valori PC2 alla PC1X. Analogamente, la
coppia di layer PC1X non dimostra che copiare il byte `229` sia un'operazione
sicura o che modifichi un parametro sonoro. Questi confronti delimitano la
ricerca, ma non costituiscono ancora una prova per un editor DSP.

Il report è riproducibile con `tools/compare_dsp_layer_pairs.py`, usando gli
archivi `tmp/PC2-GMRAM-reference.zip`, `tmp/PC2Ep-reference.zip` e il file
`PC1X-1794418308428-3d9feccf-c82e-48ec-afe6-d448a097bf76.syx` in
`research/captures/2026-11-11-keymap-proof`. Il confronto opera in sola lettura.

### 11 novembre 2026 — PC2 editor: candidato Amp layer 1

Un confronto controllato con PC2 Manager isolato ha collegato `Amp Adjust` del
layer 1 a un byte nel Program PC2 Solar Lead: 6/5/0/-1 dB corrispondono a
`06/05/00/FF` nei quattro salvataggi confrontati. Il descrittore di 16 byte
del riferimento 6 dB è identico a quello del backup PC1X User 001; il byte
corrispondente PC1X è l'offset decodificato `506`. L'osservazione PC2 e la
similitudine con PC1X sono un candidato forte, non una prova di scrittura o di
significato sonoro sulla PC1X. Il metodo, gli estratti e le schermate sono in
`research/pc2-editor-amp-reference-2026-11-11`.

La build debug include una prova mirata che richiede il backup originale User
001 e un nuovo dump originale nella sessione di cattura attiva: genera solo la variante `06 → 05` a offset `506`, con
hash fissato, e controlla che tutti gli altri byte decodificati restino uguali.
È un comando di laboratorio per User 001, non un editor Amp né un restore
generale. Non è stato ancora inviato o verificato sulla PC1X.

### 11 novembre 2026 — prima scrittura hardware di un campo candidato Amp

La PC1X ha ricevuto la variante debug User 001 con offset `506` del corpo
`06 → 05`. Dopo riselezione, il dump coincide con il frame generato. Dopo il
reinvio del backup originale, il dump finale coincide con il backup iniziale.
La prova conferma memorizzazione e ritorno del valore in questo caso isolato;
non verifica ancora l'interpretazione in dB o un editor generale. Evidenze in
`research/captures/2026-11-11-amp-proof/README.md`.

### 11 novembre 2026 — PC2 editor: candidato frequenza del filtro

Nell'editor PC2 isolato, Solar Lead layer 1 mostra per il filtro 2-pole `C3`
(131 Hz), `C#3` (139 Hz) e `C4` (262 Hz). Tre salvataggi confrontati variano
solo un byte del corpo PC2: `F4`, `F5`, `00`. Il descrittore originale a C3
coincide con il dump PC1X User 001 e il byte corrispondente è a offset `474`
del corpo decodificato. Questo identifica un candidato, non dimostra il valore
in Hz sulla PC1X. Dati e schermate sono in
`research/pc2-editor-filter-reference-2026-11-11`.

Preparata nella sola build debug una prova User 001 `F4 → F5`, vincolata al
backup originale per hash e a un nuovo dump originale nella sessione corrente.
Il controllo del generatore garantisce un solo byte decodificato modificato.
La successiva prova hardware del 12 novembre è documentata qui sotto.

### 12 novembre 2026 — verifica hardware del campo candidato filtro

La PC1X ha ricevuto la variante User 001 Solar Lead con il solo byte corpo
`474` cambiato `F4 → F5`. Il dump dopo riselezione coincide con la variante
generata; quello dopo ripristino coincide byte per byte con il backup iniziale.
Questa è una verifica di memorizzazione e restituzione per un valore e un
Program, non una conferma della frequenza o della resa sonora. Dettagli in
`research/captures/2026-11-12-filter-proof/README.md`.

### 12 novembre 2026 — risonanza del filtro e correzione degli ID DSP

Con PC2 Manager isolato, il controllo `Resonance (2POLE LOWPASS) / Adjust` di
Solar Lead layer 1 è stato impostato a -10,5, -10,0, -9,5 e 0 dB: gli estratti
salvati variano soltanto al byte PC2 394 (`EB`, `EC`, `ED`, `00`). Il
corrispondente descrittore originale coincide con il dump PC1X User 001: il byte
candidato PC1X è `490`, inizialmente `EC`. Questa è evidenza PC2 e di
corrispondenza binaria; nessuna scrittura di risonanza è stata inviata alla PC1X.

L'editor PC2 mostra inoltre la risonanza 2-pole nel secondo blocco sia del layer
1 (ID raw 19) sia del layer 3 (ID raw 60). Per questo sono state ritirate le
precedenti etichette di percorso `Shaper` e `None` dedotte dalla tabella di
conversione; il contesto dell'algoritmo è determinante. L'Inspector è stato
corretto per mostrare gli ID raw senza attribuirli a funzioni. Evidenze e limiti
in `research/pc2-editor-resonance-reference-2026-11-12`.

### 12 novembre 2026 — mappa sperimentale più ampia del layer 1

Nell'editor PC2 isolato sono stati prodotti 24 confronti a variazione singola,
raggruppati in 13 controlli di filtro, sorgenti di modulazione e ENV2. Ogni
salvataggio differisce dal controllo per un solo byte; intorno alla posizione
candidata il controllo PC2 coincide per nove byte con il dump originale PC1X.
Gli offset PC1X candidati includono `414–415` (livello e tempo ENV2 Attack 3),
`419` (tempo ENV2 Release 1), `475–483` (regolazione fine, tracking, sorgenti e
profondità del filtro) e `517` (clipping nella pagina del filtro). Dettagli,
valori mostrati, hash e screenshot sono in
`research/pc2-editor-layer1-fields-2026-11-12` e
`research/pc2-editor-layer1-routing-2026-11-12`.

La variazione del Clipping nella pagina filtro cambia l'offset `517`, dentro la
regione prima chiamata descrittore Amp: le regioni raw non dimostrano una
separazione funzionale esclusiva. Le interpretazioni in unità reali riguardano
l'editor PC2; non sono ancora verificate sulla PC1X per questi nuovi campi.

Tre regolazioni contemporanee del layer 1 PC2 producono esattamente la
composizione dei tre byte osservati singolarmente: Fine 10 ct, Key Track 4 ct/key
ed ENV2 Attack 3 1,00 s. Questa è una prova di composizione per un singolo
esempio PC2; la successiva prova PC1X è riportata sotto. In un'altra prova
PC2, la risonanza del layer 3 8,0 → 8,5 dB varia solo il byte corrispondente
all'offset candidato PC1X `954`, 464 byte dopo quello del layer 1. Dettagli in
`research/pc2-editor-layer1-multifield-2026-11-12` e
`research/pc2-editor-layer3-resonance-2026-11-12`.

Preparata una nuova prova debug per User 001: varia solo il byte candidato
risonanza layer 1 `EC → ED` all'offset corpo `490`; richiede backup originale,
nuovo dump originale nella sessione e successivo confronto e rollback. Non è
ancora stata inviata sulla PC1X e non dimostra la corrispondenza in dB.

### 12 novembre 2026 — verifica hardware del campo candidato risonanza

La PC1X ha ricevuto la variante User 001 Solar Lead con il solo byte corpo
`490` cambiato `EC → ED`. Il dump dopo riselezione coincide con la variante
generata; il dump dopo ripristino coincide byte per byte con il backup iniziale.
È verificata la memorizzazione e restituzione di questo valore nel Program di
prova; l'interpretazione in dB e la resa sonora restano da verificare. Evidenze
in `research/captures/2026-11-12-resonance-proof/README.md`.

### 12 novembre 2026 — prova PC1X combinata riuscita

La PC1X ha restituito identico il frame con tre byte candidati modificati (`415`, `475`, `476`); dopo ripristino il dump coincide con il backup originale. La semantica dei campi e la resa sonora non sono confermate. Evidenze e verifica ripetibile in `research/captures/2026-11-12-multifield-proof/README.md`.

### Candidato sperimentale a sei campi

`tools/audit_multifield_proof.py` controlla il round trip a tre campi e compone in memoria sei variazioni PC2 singole, a offset corpo PC1X `414`, `419`, `477`, `479`, `481`, `482`. La build debug controlla baseline, differenze e hash del frame risultante. La composizione non è stata verificata nell'editor PC2 né inviata alla PC1X; associazioni, intervalli ed effetto restano ipotesi.

### Prossimo confronto con maggiore contrasto sonoro

Aggiunti al candidato di sei campi due valori singolarmente osservati nel PC2: filtro Coarse C3 → C4 (`474: F4 → 00`) e risonanza −10 → 0 dB (`490: EC → 00`). La PC1X ha già restituito separatamente valori vicini su questi due offset, ma non questi valori estremi né la loro combinazione. Le unità e la semantica PC1X non sono dimostrate; essendo modificato solo il layer 1, la differenza potrebbe anche non essere udibile. La build debug generata usa un frame vincolato per hash; non è stata installata o inviata. Fonte, procedura e verificatore offline in `research/captures/2026-11-12-multifield-proof/AUDIBLE_NEXT_TEST.md`.

La build debug con `AUDIBLE BATCH` è stata successivamente installata sul tablet: CME IN/OUT OK e cattura avviata. Non è ancora stata inviata alcuna variante.

La prova a otto campi è stata successivamente eseguita: il frame modificato è stato restituito identico e il ripristino verificato byte per byte; l’utente ha riferito una differenza sonora riconoscibile. Non si può attribuire il cambiamento a un singolo campo. Evidenze in `research/captures/2026-11-12-audible-batch-proof/README.md`.

Nel backup Solar Lead User 001, i descrittori candidati filtro e risonanza sono identici fra layer 1 e 2, e rispettivamente fra layer 3 e 4; i due gruppi differiscono tra loro. È una relazione binaria, non una prova di attivazione, equivalenza sonora o trasferibilità. La variante filtro isolata per il layer 1 è stata predisposta nella build debug, non ancora installata o inviata.

Analisi di isolamento del filtro: `tools/analyze_filter_isolation.py` verifica il round trip già effettuato e conferma che il candidato futuro differisce dall'originale solo al byte 474, e dalla variante a otto per i sette byte restanti. È possibile valutare, durante lo stesso A/B e senza nuovi dump per ciascuna nota, registro, dinamica e durata; queste osservazioni non isolano separatamente tracking o inviluppi. La prova precedente non dispone di una registrazione audio né di condizioni completamente documentate.

Prova isolata del candidato filtro su User 001 completata: `474 F4 → 00` restituito esattamente, originale ripristinato byte per byte. L’utente inizialmente non ha riconosciuto la differenza, poi l’ha notata al ritorno all’originale. L’ascolto è soggettivo e non prova il significato in Hz. Evidenze in `research/captures/2026-11-12-isolated-filter-proof/README.md`.

L’inventario riproducibile `research/verified-fields-2026-11-12.md` consolida le cinque prove User 001 del 12 novembre: 11 offset distinti e 13 coppie offset/valore, con verifica completa di dump e rollback. La persistenza di un byte non stabilisce semantica o intervalli su altri Program.

La base offline `ExperimentalSolarLeadDraft` compone solo byte già osservati su Solar Lead User 001, inclusa la prova keymap 174 → 177 e i campi della raccolta del 12 novembre. Ricostruisce tre frame osservati e verifica il round trip; combinazioni non osservate restano ipotesi, senza invio o export. Il nome della keymap proviene dal riferimento PC2, e le altre semantiche rimangono candidate.

Nuova correlazione offline per le sorgenti stereo: nei Program ufficiali PC2 Grand Piano e Bright Grand gli offset relativi 158 e 162 di ogni layer riportano le coppie (6,5), (4,3), (2,1), corrispondenti alle coppie Right/Left nel manuale PC2. Solar Lead PC1X ha (0,174), (0,174), (124,177), (124,177). Il primo campo è un candidato per una seconda keymap, non una mappatura PC1X verificata né necessariamente un campo attivo nel Solar Lead. Dettagli in `research/stereo-source-candidates-2026-11-12.md`.

Nel laboratorio PC2 isolato, due variazioni individuali nel layer 1 di Stereo Grand confermano due campi distinti: Keymap cambia solo il byte candidato corrispondente a PC1X 453; Keymap2 solo quello candidato PC1X 449. L’allineamento a PC1X 449 resta un’ipotesi e non è stato scritto sulla PC1X. Dettagli, screenshot e verificatore in `research/pc2-editor-stereo-keymaps-2026-11-12/README.md`.

Nel laboratorio PC2, Solar Lead mostra Stereo disattivato nei layer 1 e 3. Attivarlo nel layer 1 cambia il solo byte PC2 201 `02 → 22`, con finestra corrispondente al candidato PC1X 297; il secondo valore di sorgente PC2 è 999 mentre nel dump PC1X è 0. Non è dimostrato che lo stesso bit o valore abbia lo stesso ruolo sulla PC1X. Evidenza `research/pc2-editor-solar-stereo-mode-2026-11-12/README.md`.

Nel Solar Lead PC2 layer 3, Stereo off nasconde Keymap2; attivandolo l’editor mostra Take6 Ooh Loop e cambia il solo byte 665 `06 → 26`. La posizione candidata PC1X è 761 e il valore del secondo campo sorgente è 124 su entrambi i riferimenti. La visibilità nell’editor PC2 non prova attività sonora o significato PC1X. Evidenza in `research/pc2-editor-solar-layer3-stereo-2026-11-12/README.md`.

Confronto delle ricerche: `research/github-firmware-crosscheck-2026-11-13.md` distingue le analisi indipendenti dell’OS 2.02 su GitHub dalle nostre verifiche di User Program su PC1X OS 1.01. L’ulteriore prova PC2 su Switched Alt è documentata in `research/pc2-editor-switched-alt-2026-11-13/README.md`; non dimostra la semantica PC1X.

Nuova prova PC2 Filter Coarse: C2/C3/C4/C5 corrispondono ai byte E8/F4/00/0C, unico byte differente nel corpo; la legge signed a passi di 12 per ottava è candidata, non generalizzata alla PC1X. Dettagli in `research/pc2-filter-coarse-octaves-2026-11-13/README.md`.

Ricerca PC2 ampiezza: 12 varianti controllate separano moltiplicatori Env Control Attack/Release e durate segmenti Ampenv Attack 1/Release 1, con riferimento Natural ON/OFF esplicito. Candidati PC1X dedotti da confronto dei layer, non provati sul dispositivo. Evidenze in `research/pc2-amp-envelope-2026-11-13/README.md`.

### Ampenv PC2 — 13 novembre 2026

Studio offline Solar Lead layer 1 con Natural OFF: 13 controlli, tre varianti isolate ciascuno e confronto di tutti i 1.096 byte. Mappati sette tempi e sei livelli nell'editor PC2; candidati PC1X non verificati sullo strumento. Dettagli, screenshot, hash e validatore: [mappa Ampenv](../research/pc2-ampenv-segments-2026-11-13/README.md). Loop/contatore e significato del codice temporale 00 restano aperti.

### Ampenv Loop PC2 — 13 novembre 2026

Solar Lead layer 1, Natural OFF: selettore e contatore condividono il byte PC2 297 (relativo 103; candidato PC1X 393). Nessuna modifica al byte PC2 310, candidato PC1X 406, nei controlli Ampenv provati. [Prove, hash e limiti](../research/pc2-ampenv-loop-2026-11-13/README.md).

### LFO PC2 — 13 novembre 2026

Solar Lead layer 1, Natural OFF: mappati cinque controlli per ciascuno dei due LFO con 30 varianti isolate e dieci ritorni. Candidati PC1X non verificati sullo strumento; codifica delle frequenze soltanto locale. [Risultati, limiti e validatore](../research/pc2-lfo-2026-11-13/README.md).

### Modulazione PC2 — 13 novembre 2026

Solar Lead layer 1, Natural OFF: isolati Source 1 e Depth di Pitch, filtro e Amp, oltre a funzione e ingressi FUN 1. Un percorso LFO1 → Frequency (2POLE LOWPASS) usa byte distinti per sorgente e profondità. [Risultati e limiti](../research/pc2-modulation-2026-11-13/README.md); nessun test PC1X.

### Source 2 PC2 — 13 novembre 2026

Solar Lead layer 1, Natural OFF: isolati Source 2, Depth selettore e limiti Min/Max per Pitch, Filter e Amp, con 36 varianti e 12 ritorni validati. FUN1 e LFO1 hanno codici coerenti nei selettori campionati; scale numeriche non uniformi. [Risultati e limiti](../research/pc2-source2-2026-11-13/README.md). Nessun test PC1X.
