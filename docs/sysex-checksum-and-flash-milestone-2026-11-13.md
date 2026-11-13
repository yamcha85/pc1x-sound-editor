# Milestone offline — Kurzweil PC1X / PC2 SysEx (13 novembre 2026)

## Obiettivo

Conoscere i parametri profondi della sintesi PC1X (layer, keymap, filtri, envelope, LFO e algoritmi), anche se non esposti dall'editor frontale, e descrivere con precisione quali valori il PC1X accetterà eventualmente come oggetti Program via SysEx.

La ricerca corrente **non ha accesso alla tastiera** e **non invia dati MIDI**. Lo studio del firmware OS e la specifica di trasporto Program sono **due formati diversi**.

## Risultati riproducibili e stati

| Evidenza | Fonte | Stato |
|---|---|---|
| Firmware PC1X OS 2.02 contiene "Operating System and Preset Objects" | README dello ZIP ufficiale | Confermato come dichiarazione del produttore |
| OS PC1X ha 35 frame dati da 74.919 byte, con 31 frame distinti | Parser SMF/SysEx nel repo | Verificato sui byte |
| Campo header PC1X bytes 10–12 aumenta di 32 per i primi 31 frame | Verifica base128 | Verificato sui byte; **significato ancora ipotetico** |
| Bitstream MSB-first dei 31 frame restituisce 65.536 byte per frame | Decoder offline | Dimensione verificata; **codifica semantica non validata** |
| 5 bit finali del decode MSB PC1X assumono 0 o 16 | Scan dei 31 frame distinti | Verificato: 16 frame con 0, 15 con 16 |
| Nessun campo header 7–18 corrisponde stabilmente a checksum semplice del payload | Prove di somma/XOR su 31 frame | Negativo per le **sole formule provate** |
| 138/138 Program PC2 decodificati | GM RAM (128) + Electric Pianos (10) | Verificato |
| Algoritmo PC2 \`xsum = sum(encoded MIDI data) & 0x7F\` | Documentazione Kurzweil K2600/KSP8 + dati PC2 | **138/138 confermati** |
| Ritorno \`decode → encode\` PC2 byte-per-byte identico (header originale conservato) | 128 form 1 + 10 form 0 | **138/138 confermati** |
| Record sonoro PC2 di 232 byte per layer | Differenze di lunghezza e 293 regioni candidate | Modello dimensionale molto forte, offset/campi da confermare |
| Parametri profondi installabili sul PC1X via normale Program SysEx | Nessuna prova diretta disponibile | **Non dimostrato** |

## Checksum: scoperta forte, ma specifica al Program SysEx PC2

I messaggi PC2, sia in formato \`form=1\` (7-bit bitstream MSB) sia \`form=0\` (due nibble per byte), terminano con \`xsum\` seguito da \`F7\`. La somma dei **byte MIDI codificati del solo campo dati** modulo 128 riproduce **138/138** checksum.

Le somme dei byte *decodificati* oppure dell'intero messaggio (header incluso) non riproducono in generale il controllo.

Verifiche riproducibili:
- [verify_pc2_program_checksum.py](../tools/verify_pc2_program_checksum.py)
- [verify_pc2_program_roundtrip.py](../tools/verify_pc2_program_roundtrip.py)
- [Workflow e report JSON](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43399837091)
- [Protocollo Kurzweil K2600](https://www.manualslib.com/manual/399257/Kurzweil-K2600-Musicians-Guide-Rev-A-Part-Number-910331-Chap-7.html?page=3), descrive l'algoritmo \`xsum\`; confermato sui nostri esempi PC2.

**Limite del roundtrip:** il ricodificatore ricrea da zero il *payload dati* e il checksum ma riutilizza immutato il prefisso originale (ID, nome e altri campi). È un roundtrip integrale di un oggetto invariato, **non** una validazione di mutazioni arbitrarie del Program o di scrittura sul PC1X.

## Firmware PC1X: nuovi vincoli documentati

[probe_pc1x_flash_integrity.py](../tools/probe_pc1x_flash_integrity.py) ha verificato i 31 blocchi distinti:

- 16 hanno cinque bit di coda tutti zero; 15 hanno valore 0b10000.
- Rielaborando in MSB-first ogni frame, l'unica differenza tra contenuto originale e nuova codifica è, nei 15 casi, l'ultimo byte del campo di trasporto, con maschera XOR \`0x10\`.
- Non possiamo quindi considerare l'intera codifica MSB-first **completamente reversibile e validata** finché non sappiamo che cosa codifichi quel bit.
- Test sulle somme e XOR del payload per un valore di intestazione (byte 7–18) non hanno trovato una corrispondenza universale: non basta copiare l'algoritmo del PC2.

### Ipotesi sul layout Flash (da verificare)

Se gli indici di frame \`32,64,...,992\` fossero espressi in **unità di 2 KiB**, i 31 frame dati distinti, ognuno interpretabile come **64 KiB**, coprirebbero esattamente l'intervallo \`0x010000..0x1FFFFF\`, lasciando \`0x000000..0x00FFFF\` intatto. Quest'ultimo spazio potrebbe corrispondere al boot block protetto. Questa è una corrispondenza matematica con una Flash da 2 MiB, **non una mappa memoria hardware confermata**; il significato del campo \`32\` non è ancora noto.

L'immagine candidata all'inizio del primo frame non è stata validata come tabella di vettori CPU32/68k. Le occorrenze di opcode \`JSR\` ottenute prima con Capstone non dimostrano routine eseguibili.

## Conseguenze per il piano

1. **Usare il modello PC2 come guida strutturale e non come formato da installare sul PC1X.** Le Sound ROM, l'oggetto preset, il trasferimento ordinario Program e la Flash OS vanno tenuti separati.
2. **Localizzare i Preset Objects PC1X** nei 31 blocchi, dopo aver spiegato la codifica completa e i suoi campi di framing; confrontare firme di strutture dati, non solo testi ASCII.
3. **Analizzare i 232 byte per layer di PC2** per scoprire keymap e campi di filtro/envelope tramite dati e manuali: finché non esiste prova, gli offset rimangono candidati.
4. **Mappare OS CPU32 e driver dei chip MABEL/LISA** soltanto dopo aver identificato con evidenza il codice e una mappa di indirizzi.
5. **Consegnare all'altro agente solo campi verificati**, da confrontare con dump effettivi del PC1X. Nessun Program PC1X viene dichiarato pronto da installare.

## File e replicabilità

La [pipeline GitHub Actions](https://github.com/yamcha85/kurzweil-pc1x-research/actions) scarica temporaneamente gli esempi ufficiali, esegue test e pubblica solo JSON. Il repository non redistribuisce il firmware e non scrive sulla tastiera.
