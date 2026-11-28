# Preregistrazione PC1X-103

Le predizioni PC1X-101 per il payload di sette byte dei tag 11 e 15 hanno SHA-256 837885c8f8091aeaeb9ec3c3f85a6ff470a415e610b8ba3e49f9b33c9cf9d619 per entrambi.

Nei due layer Solar Lead di derivazione privi del tag 22, il payload espanso di quindici byte ha SHA-256 5322fecfc92a5e3248a297a3df3eddfb9bd9049504272e4f572b87fa36d4b3bd. Si predice lo stesso hash per ogni assenza del tag 22, alla posizione espansa 118–133. Il tag 21, se presente, viene confrontato integralmente con la posizione espansa 102–117 e non è trattato come obbligatorio.

Prima di esaminare gli espansi, la scansione dei soli metadati compatti PC2 ha selezionato Stereo Grand, tre layer, e Solo Grand Piano, due layer. Entrambi hanno tag 11 presente e assente, Solo Grand Piano ha anche tag 22 presente e assente. I gruppi DSP compatti sono distinti fra layer. Le predizioni non verranno adattate. Per ciascun Program i tag presenti sono confrontati integralmente, i mancanti con l'hash fissato. Controlli di Program errato, spostamento e presenza diversa dal default sono distinti; i default 11/15 hanno lo stesso hash e il loro scambio non discrimina.
