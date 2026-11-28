# PC1X-084 — Proiezione keymap in attesa di un terzo Program

La verifica si è fermata alla selezione dei riferimenti. Nelle catture PC1X locali si trovano due Program distinti con nome e gruppi DSP abbinati in ordine al banco Primary PC1 2.02. Per PC2 4.00 l'unica coppia con un'origine espansa PC2 verificata è Solar Lead. Per entrambi i modelli la proiezione della keymap nel record compatto rimane **UNKNOWN**.

| Modello | Riferimenti espansi compatibili con il criterio DSP | Esito |
|---|---|---|
| PC1 2.02 | 142 file storici esaminati. 83 catture di Solar Lead e 31 di Piano & Strings soddisfano il criterio. I due riferimenti fissati hanno rispettivamente 2 e 4 ID principali distinti nel corpo espanso. | 2 Program distinti, 0 terzi riferimenti. |
| PC2 4.00 | Solar Lead A1 confermato su 4 gruppi. Su 128 Program GM, 1 nome compare nel banco Primary PC2 e 0 Program hanno insieme lo stesso nome e la stessa sequenza di gruppi. | 1 Program ancorato, 0 nuovi riferimenti. |

L’audit ha verificato gli hash delle due immagini, delle due catture di riferimento, di Solar Lead A1 e dell’archivio GM. Ha confermato l’identità del frame GM Sawtooth Wave. Il parser di trasporto ha verificato checksum e padding per i file ammessi. L'abbinamento richiede il nome nel prefisso, la geometria espansa e l'uguaglianza esatta dei gruppi DSP distinti in ordine entro il record ROM delimitato. La verifica di eleggibilità non usa il contenuto del campo keymap compatto.

La [preregistrazione](preregistration.md) fissa l'ipotesi prima del confronto. Con il criterio di arresto della scheda, **0 layer di verifica e 0 controprove di proiezione** sono stati eseguiti. La scansione dei banchi per ID compatti e il confronto di disponibilità per Sawtooth non sono stati eseguiti. La presenza di un ID in un Program e l'esistenza del corrispondente oggetto di risorsa restano domande separate.

Per avanzare serve per ciascun modello un insieme di tre Program distinti con rappresentazioni espanse e compatte indipendentemente abbinate, incluso un Program riservato con ID diversi tra i layer. Per PC1 manca un Program, per PC2 ne mancano due. L'audit riproducibile e i dettagli dei riferimenti sono identificati nel manifest e sono conservati in locale.
