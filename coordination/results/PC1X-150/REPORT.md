# PC1X-150 — Eleggibilità del layer

**NO-GO per il predicato di eleggibilità nota/velocity.** L'inventario offre più indizi per la selezione dinamica nei Program; manca un contrasto indipendente che indichi quale layer è accettato o rifiutato a velocity note e a nota fissa, comprese le soglie.

| Fonte verificata localmente | Evidenza | Limite |
|---|---|---|
| Manuale PC1 Rev. B, §4-15 | Stereo Grand usa tre gruppi di campioni in base alla dinamica. | Nessun numero di layer o soglia. |
| Appendice C | 070 Velocity Strings e le voci Expansion relative a tremolo/articolazione descrivono timbri e controller. Staccato Strings lega un trigger forte anche allo stato MIDI 13. | Soglie numeriche e identità del layer assenti. Il controller condiziona il risultato. |
| §§3-15–18, 5-6–11 | Split e min/max velocity con regole numeriche. | Riguardano zone Setup/AutoSplit, estranee al predicato del layer interno. |
| Immagine OS 2.02 e provenienza 064 | Hash del firmware coincidente e 128 record Primary concatenati con il parser preesistente, fra cui Stereo Grand e Velocity Strings. | Disponibilità del record e del nome; nessuna osservazione indipendente del ramo. |
| PC1X-068 strict-final | Hash verificato, 416 testimoni, 12 controlli. Il replay usa nota centrale ricavata dal modello e velocity interna fissa 0x4000. Il controllo rejected_layer imposta una maschera sintetica e verifica il rifiuto. | Il mask non è una mappa nota/velocity proveniente dalla PC1X; non ci sono estremi osservati. |
| PC1X-144/146 e 147 | Due A/B raw e restore Solar Lead, risorse factory e gruppi DSP. | Nessuna osservazione dell'eleggibilità dei singoli layer. |

Verificati prima della ricerca i nomi dei record tramite il parser, l'identità delle fonti e la struttura dei testimoni archiviati. La preregistrazione contiene la predizione condizionale e i negativi, senza inserire valori ricavati dal risultato da spiegare. Mancano due Program e un riservato con etichette layer/soglia indipendenti. Zero scansioni di offset, zero radici, zero nuove istruzioni, zero replay.

Il dato mancante è una descrizione o traccia PC1 con layer identificato, nota, velocity, controller e decisione di eleggibilità alle due soglie e appena oltre, con un secondo layer verificabile. L'audio dell'intero preset può suggerire il contrasto, ma non attribuisce da solo la decisione al layer. La delimitazione del record e l'ordine dei layer non provano che il layer contribuisca al suono. [Predizione e stop](preregistration.md).
