# Rapporto di ricerca: parametri sonori profondi — 13 novembre 2026


> **AGGIORNAMENTO POST-TEST PC1X NEXT (13/11/2026):** questo documento contiene una *fase storica* della ricerca. PC1X Next ha già eseguito dump reali e il validatore locale su OS 1.01 (byte 453 e 474, checksum/hash confermati dall'agente hardware). L'editor PC2 ha associato tramite variazioni isolate Filter Coarse al candidato 474 e due selettori keymap ai campi 448–449 e 452–453. **Non chiedere di ripetere i dump come se mancassero.** Per le conclusioni attuali e i tre livelli di prova, usa [l'atlante aggiornato](pc1x-layer-field-atlas.md) e [lo schema JSON v0.2](../schemas/pc1x-layer-field-atlas-v0.2.json). OS 2.02, stereo e scala del filtro restano aperti.

> **Stato:** abbiamo ricostruito i messaggi di trasporto del firmware OS 2.02, ma NON abbiamo ancora individuato la rappresentazione interna di filtri, envelope, oscillatori/keymap o DSP. Il codice di analisi è riproducibile tramite GitHub Actions. Nessun MIDI è stato trasmesso al PC1X.

## 1. Evidenze dirette sul firmware PC1X

Fonte: ZIP OS 2.02 originale Kurzweil scaricato sul runner. Workflow:
[analisi estesa](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43382838203).

- 37 messaggi SysEx: header, 35 blocchi dati identici per lunghezza, footer.
- Ogni blocco dati ha 74.919 byte, dei quali **74.899** possono essere interpretati come payload 7-bit dopo i primi 19 byte del frame e prima di F7.
- **74899 × 7 = 524293 bit = 65536 byte e 5 bit residui**. La decodifica candidata MSB-first produce dunque blocchi di **64 KiB**.
- I 5 bit residui valgono **0 o 16**, quindi **non sono tutti padding a zero**. Questo impedisce di proclamare validata la codifica; va verificata la struttura del trailer/checksum.
- Il file contiene 35 blocchi ma soltanto **31 frame distinti**: i messaggi 32–35 duplicano 28–31.
- Nel blocco #31 (contando come messaggio #1 il primo blocco dati) la variante MSB produce **65.528 byte zero consecutivi**, con soli 7 byte diversi da zero: compatibile con un segmento di padding, non prova una mappa memoria.
- La regolarità statistica del contenuto (blocchi 2 e 3, compressione Zlib inferiore per MSB-first rispetto agli altri cinque metodi provati) rende la variante MSB una **ipotesi promettente**, non una certezza.

## 2. Ricerca di codice Motorola 68k

Risultato del confronto statico e della disassemblazione diagnostica:
[workflow Capstone](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43382477758).

- Nel blocco #29 sono presenti dieci parole allineate **4E B9**, compatibili con l'opcode di chiamata assoluta lunga JSR del Motorola 68k.
- Nove dei dieci indirizzi a 32 bit che seguono queste parole rientrano numericamente in 24 bit. **L'indirizzo valido, da solo, non prova l'esistenza di una funzione.**
- Importando finestre di dati nel decoder Capstone in modalità M68020 (approssimazione della famiglia CPU32), ogni presunta JSR può essere decodificata, ma le sequenze successive arrivano soltanto a **6–40 byte** prima di interrompersi; molte appaiono casuali.
- **Esito:** nessuna routine operativa della sintesi è stata identificata. Non è corretto assegnare indirizzi a envelope, oscillatori, MABEL-2 o LISA.

## 3. Confronto di veri oggetti sonori: PC2 (NON PC1X)

Materiale Kurzweil ufficiale:
- [GMRAM.zip](https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip)
- [PC2Ep.zip](https://kurzweil.com/wp-content/uploads/2019/10/PC2Ep.zip)

Risultati dal rapporto [PC2 format comparison](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43382838203):

| Sorgente | Messaggi SysEx | Lunghezze per messaggio |
|---|---:|---:|
| PC2 General MIDI RAM | 128 | 618–1.424 byte (mediana 890) |
| PC2 Electric Piano | 10 | 2.640–2.645 byte |

- I Program di entrambe le raccolte PC2 iniziano con **F0 07 00 78 09 01 0A 01 ...**. Il byte 78 corrisponde al product ID della famiglia PC2 nel materiale analizzato.
- L'aggiornamento OS PC1X usa invece un header **F0 07 00 30 01 04 02 ...**. Si tratta anche di tipi di messaggio diversi: il confronto NON determina quale header abbia un **dump Program PC1X**.
- La variabilità nelle dimensioni dei Program PC2 suggerisce che si tratti di oggetti con strutture articolate, ma **non dimostra** che il PC1X accetti Program dello stesso formato o con gli stessi parametri.

**Non inviare al PC1X i file del PC2 sulla base di questo confronto.**

## 4. Esperimento decisivo ancora mancante: Program PC1X A/B

Il punto critico ora è stabilire se un dump SysEx di Program PC1X contenga:
1. soltanto un riferimento a preset ROM e valori iniziali dei controller, oppure
2. una definizione completa dei layer, delle keymap e dei parametri DSP, potenzialmente anche quelli nascosti nel pannello.

Per verificarlo senza modifiche firmware:
- Eseguire prima un backup dei Program e Setup importanti.
- Scegliere uno **slot utente di prova** non importante e salvarci una copia del Program factory **080 Solar Lead** (il manuale assegna Knob C al filtro passa-basso).
- Esportare il Program di prova via SysEx nel file **A.syx**.
- Cambiare **soltanto** il valore iniziale di Knob C tramite Editor, salvare il medesimo Program e fare un secondo dump **B.syx**.
- Confrontarli con lo strumento solo lettura:

~~~bash
python tools/diff_program_sysex.py A.syx B.syx --output reports/solar-lead-knob-c-diff.json
~~~

Dopo il primo confronto, ripetere con altri controlli documentati e con il solo nome del Program. Le differenze byte-per-byte aiuteranno a separare il valore di un parametro da checksum, nome, numero Program e metadati di trasporto.

**Il passo che sblocca l'obiettivo finale:** un dump reale PC1X + una correlazione provata con un effetto sonoro (ad esempio cutoff). Solo allora è possibile costruire un serializer affidabile per l'agente 2.

## 5. Limiti attuali

- Il file OS aggiornabile non include necessariamente i contenuti delle Sound ROM dedicate.
- Non esiste ancora alcuna evidenza di poter creare keymap, waveform o oscillatori completamente nuovi attraverso il normale SysEx Program del PC1X.
- Una struttura presente in ROM o usata internamente dal motore non è automaticamente scrivibile in User RAM.
- Non inviare messaggi sperimentali o flashare OS modificati. L'agente 2 rimane separato e riceverà solo dati validati.

## Link alle fonti

- [PC1X — scheda ufficiale Kurzweil](https://kurzweil.com/pc1x/)
- [PC1X User Manual](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf), capitolo 4 (Program Editor e dump SysEx)
- [PC2 — suoni aggiuntivi Kurzweil](https://kurzweil.com/pc2/)
- [Specifica Kurzweil KSP8 per bitstream MIDI](https://www.manualslib.com/manual/399293/Kurzweil-Ksp8-Rev-B.html?page=195) — *solo riferimento storico, non prova di identità di protocollo*
