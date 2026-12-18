# PC1X-153 — Recupero firmware OS 1.01 e due ancore verificabili

**GO di provenienza e due corrispondenze strutturali circoscritte.** L'archivio ufficiale PC1X 1.01 è stato recuperato direttamente dal server Kurzweil con HTTP 200. La pagina prodotto oggi espone solo 2.02. La ricerca del nome precedente, seguendo il formato del pacchetto ufficiale già inventariato, ha restituito un ZIP pubblico di 917.476 byte al percorso ufficiale PC1X_COMB101.zip. La guida interna identifica specificamente PC1X, OS 1.01, aggiornamento combinato del sistema operativo e dei preset. I due membri del ZIP superano la verifica CRC. SHA-256 dell'archivio e dell'immagine nel manifest. Il server riporta Last-Modified 13 ottobre 2019, metadato di archiviazione web.

## Fonti consultate

| Fonte | Esito |
|---|---|
| [PC1X, pagina ufficiale Downloads](https://kurzweil.com/pc1x/#downloads) e pacchetto v2.02 già fissato nel 061 | Release 2.02 datata 27 giugno 2006. La cronologia inclusa documenta una versione 1.01 precedente con correzioni AutoSplit, Layer mode, boot loader e diagnostica. |
| [PC1X_COMB101, archivio ufficiale](https://kurzweil.com/wp-content/uploads/2019/10/PC1X_COMB101.zip) | HTTP 200, application/zip, guida PC1X v1.01 e MIDI combinato pc1xcomb101.mid. Due altre varianti ortografiche della URL ufficiale davano 404. |
| [PC161, pagina ufficiale](https://kurzweil.com/pc161/#downloads) e [PC1SE, pagina ufficiale](https://kurzweil.com/pc1se/#downloads) | Versioni 1.01 e 1.00 per modelli separati, non usate per attestare PC1X 1.01. |
| [Manuale PC1X, appendice A](https://www.midimanuals.com/manuals/kurzweil/pc1x/owners_manual/pc1xownersmanual.pdf#page=107) | Documenta il vecchio sito Young Chang e la convenzione dei file MIDI per gli aggiornamenti. |
| [Archivio del vecchio sito](https://archive.org/wayback/available?url=www.youngchang.com/kurzweil/html/downloads.html&timestamp=20040501) | L'API restituisce una snapshot del 2000, precedente al PC1X; la richiesta CDX di metadati per URL PC1 non ha restituito riscontri. |
| [Sound Programming](https://soundprogramming.net/synthesizers/kurzweil/kurzweil-pc1x/) | Solo manuale nel catalogo file. |

La copia ufficiale 2.02 e l'immagine candidata del 063 erano già disponibili in locale. Sono distinti dagli archivi PC2 e dai dump dei Program PC1X storici. La ricerca mirata si è fermata al reperimento del file ufficiale e alla sua verifica; nessuna fonte dubbia utilizzata.

## Framing OS 1.01

29 messaggi SysEx logici, un header di 39 byte, 27 blocchi distinti di 74.919 byte e un footer di 13 byte. Il decoder 061, MSB-first con accesso dal byte 10, è coerente con tutti i 27 blocchi. Indirizzi sequenziali osservati, 64 KiB di dati per blocco, quattro bit finali a zero e ricodifica esatta 27/27. L'immagine dati ricostruita in memoria misura 1.769.472 byte. La 2.02 contiene invece 31 blocchi distinti. La funzione degli ultimi quattro byte del blocco resta da stabilire e il mapping fotografato riguarda il contenitore ufficiale, senza attestazione del contenuto della Flash dello strumento.

## Due ancore preesistenti

Usati il digest 2.02 del 063, la provenienza 064, i siti già attestati da 108 e 115 e la grammatica tag precedente. Nessuna ricerca di altre routine. Per ciascuna sequenza calcolato un frammento di lunghezza fissata dalla finestra del percorso noto e cercato nella nuova immagine. Unico riscontro allineato in entrambe le versioni. Conteggi di disassemblaggio cumulativi entro 80 per ancora, e controllo locale di contenuto traslato di due byte e inversione dell'ordine delle word.

| Ancora | Esito osservato nella 1.01 | Limite |
|---|---|---|
| Famiglia 133 | Lookup indicizzato, controllo di limite e lettura puntatore. Finestra di 48 byte unica e identica. 15 istruzioni per versione, 30 totali. Il parser di regione delimitata trova 355 ID della famiglia nella 1.01, tutti presenti fra i 357 della 2.02. I tre ID testimoni di 108 risolvono record integralmente identici 3/3 nelle due immagini. | La famiglia e il pattern corrispondono; il percorso runtime completo e l'identità musicale/campione in 1.01 non sono verificati. |
| Writer Ampenv tag 0x21 | Finestra di 48 byte unica e identica, incluse le copie di word/byte e il ramo sul tempo Release. Il frammento di registrazione nativa da 16 byte è unico e identico, la destinazione PC-relative si sposta insieme al writer e lo slot di registrazione coincide. 15+5 istruzioni per versione, 40 totali. Applicando la grammatica del 115 ai record Solar Lead e Piano & Strings, i quattro tag per Program coincidono integralmente 8/8. | La registrazione e la copia sono un ancoraggio strutturale, non una conferma del ramo Natural o del calcolo dei tempi in secondi. Il controllo che scambia Program dà 2/8 tag uguali, quindi la sola coincidenza del tag non basta a identificare un preset. |

Tutti e sei i controlli locali su finestra traslata e word invertite respingono le corrispondenze; le due ancore e la registrazione presentano lo stesso scostamento di posizione fra le immagini. Gli indirizzi eseguibili, i byte di firma, i record e la disassembly restano local_only. Zero replay e zero operazioni fisiche. Nessuna deduzione di unità, dominio scrivibile o resa audio. Il riscontro consente di iniziare studi futuri direttamente sul codice 1.01 nel perimetro di una nuova scheda, senza assumere che la stessa relazione valga per ogni routine o ogni risorsa.

Riproduzione locale: script verify-anchors.py registrato nel manifest, eseguito dalla radice del worktree con Python e Capstone della venv PC1X-062. Ricontrolla i pin, l'archivio, le due ancore, la registrazione e le corrispondenze dei record. Le fonti proprietarie rimangono in %%LOCALAPPDATA%%/Pc1xResearch.

Gate 11/11 sul commit eb355ea04075689670e905f4a0e03f547121f169. Python 493 passati e 2 saltati. Android omesso per diff documentale e di coda.
