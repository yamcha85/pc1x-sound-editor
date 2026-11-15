# PC1X — inventario timbrico evidence-based v0.1

Inventario di ricerca, **non encoder, ricetta installabile o prova audio**. Manuale PC1 Musician’s Guide Rev. B ver.4, SHA-256 `2068127f1cef34b222ced50af940aeff50de0aa9eaf434ea8bc2d90e0316c491`, consultato localmente (non incluso); pagine stampate 4-8, 5-1/5-2 e Appendice C. Distinguere `DOCUMENTED_PC1X` (manuale), `EDITOR_PC2` e `STAT_PC2` (atlante), `DEVICE_PC1X` **riferito** da precedente rapporto, e `INFERRED` (strategie, non controlli provati).

## Sei famiglie: risorse documentate

Tutti gli esempi seguenti sono Program **Primary Bank 0** come elencati in appendice C del manuale; ogni indicazione è un'assegnazione factory documentata, non una prova effettuata su questo esemplare. Compatibilità OS, ROM/espansione, algoritmi e layer non specificati nella tabella sono **ignoti**, da controllare sul Program concreto. I controller possono essere riassegnati e non equivalgono a un accesso profondo all'algoritmo; invio MIDI escluso.

| Famiglia | Program | Controlli e effetto documentati | Pagina |
|---|---|---|---|
| lead | 080 Solar Lead | Knob C filtro passa basso; Knob D risonanza; MW e pressione vibrato | C-12 |
| pad | 088 Rez Aah Pad | Knob C filtro; Knob D velocità LFO; SW2 release; pressione swell layer 3 | C-13 |
| piano | 000 Stereo Grand | Knob A/B mix FX; Knob D velocità vibrato; SW4 vibrato | C-1 |
| organo | 050 Prog Rocker's B | Knob C Perc XFade; SW4 rotary; MW velocità rotary | C-9 |
| basso | 084 Groove Bass | Knob C filtro; Knob D risonanza; SW2 release; SW4 layer ottava | C-13 |
| archi | 064 Lyrical Strings | Knob C brightness; SW4 envelope; MW attack switch | C-10 |

Per un suono arbitrario scegliere un punto di partenza per famiglia e valutare attacco/rilascio, dinamica, filtro, spazialità e controlli in base a questa tabella. L'adattamento a un riferimento è un'**ipotesi progettuale**, non una promessa di somiglianza. La mappa delle keymap, la loro disponibilità e corrispondenza con i Program non sono dimostrate qui.

## Parametri e limiti

Il manuale §4-8 e §5-1 documenta l'editor Timbre come valori iniziali dei controller Mod Wheel CC1, Knob C CC6, Knob D CC13, SW2 CC9 e SW4 CC29, dipendenti dal Program/setup; non attribuisce a ogni Program filtro, inviluppo o LFO controllabili individualmente. Effetti e mix sono documentati ma routing, gamma e unità vanno verificati nel contesto. Setup e zone non sono layer interni di un Program (§5-2).

| Funzione | Evidenza e coordinate | Valore/unità | Controllo PC1X e rischio |
|---|---|---|---|
| Keymap ROM | PC2 layer relativo 162–163; PC1X OS1.01 Solar Lead User001 offset 453 `AE→B1` riferito | ID e semantica PC1X sconosciuti | Nessun accesso profondo generale approvato; campioni/ROM ed effetti stereo incerti. |
| Filter coarse | PC2 rel 184; PC1X stesso contesto offset 474 `F4→00` riferito | Hz e gamma sconosciuti | I controller factory sopra sono documentati, la modifica byte non è consentita; effetti collaterali sconosciuti. |
| Amp envelope | Candidati PC2 nell'atlante; unità e campioni campo per campo nella matrice | campioni parziali, non intervalli PC1X | Natural/algoritmo e curve possono alterare la semantica; nessuna scrittura autorizzata. |
| Pitch, LFO, FUN e modulazione | Candidati PC2 con offset e campioni in JSON allegato | scala e compatibilità PC1X sconosciute | Interazioni sorgente/depth e routing da dimostrare per Program e layer. |
| DSP/FX, amp pad | PC2/STAT_PC2, side effects nell'atlante v0.14 | algoritmo e unità non trasferibili al PC1X | Verificare dipendenze e clipping; FX di pannello non dimostrano struttura binaria. |
| Performance e Setup | Manuale §3/§5; controlli per Program nell'appendice C | valori iniziali controller MIDI 0–127 dove applicabile | Canale, assegnazioni, zone e destinazioni dipendono dal setup; nessun invio. |

Il file JSON accompagna questa tabella con tutti i 56 campi candidati PC2, posizioni relative, larghezza e campioni riportati dalla matrice PC1X-019, senza promuoverli a dati PC1X. Allowlist generale **0/56**. Sul dispositivo OS1.01 i due byte sono dati riportati con rollback: non sono stati riesaminati i dump e manca misurazione audio. OS2.02 e altri Program non sono coperti. Per campioni, maschere, livelli e cautele usare la [matrice originale](android-edit-allowlist-evidence.md).

## Dieci verifiche prioritarie

1. Catalogo effettivo keymap/ROM e dipendenze espansioni per Program.
2. Identità Program/bank/OS e mapping dei controller già documentati.
3. Scala filtro e risonanza con contesto DSP e risposta misurata.
4. Inviluppo amp: tempi, curve, Natural e relazione con velocity.
5. DSP1/DSP2: selettori, vincoli algoritmo e modifiche collaterali.
6. Pitch/LFO: range, sorgenti, profondità e modulazione per layer.
7. FUN/routing: input, output, scala e combinazioni disponibili.
8. FX: blocchi, routing e wet/dry effettivi per Program/setup.
9. Stereo, voci e layer: keymap doppie, polifonia e side effects.
10. Codec, checksum, rollback e confronto audio ripetibile, separando OS e dispositivi.

Qualsiasi prova su hardware e registrazione richiede autorizzazione specifica. La GUI PC2 locale non è stata ispezionata in questa sessione: tentativo di accesso desktop fallito con `GetCursorPos` access denied; le conclusioni PC2 derivano dai report esistenti, non da nuovi esperimenti. Fonte aggiuntiva: [rapporto OS1.01](pc1x-next-os101-direct-observations.md), [atlante v0.14](../schemas/pc1x-layer-field-atlas-v0.14.json).
