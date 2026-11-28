# PC1X-090 — Sawtooth Wave trovato nel directory Program PC1

Nel directory delimitato di **521 Program** del firmware PC1 OS 2.02 c'è un solo record chiamato Sawtooth Wave. È un oggetto Program di famiglia 138 fuori dall'intervallo Primary. Il manuale PC1 elenca il nome nella lista GM al numero visualizzato 081. Il numero visualizzato, l'ID nativo PC1 e il campo ID del frame PC2 sono coordinate distinte. Il contesto nativo resta il contenitore factory delimitato da 064.

Il parser di 062/064 ha delimitato **due layer e due gruppi DSP** nel record. Entrambi i gruppi da 48 byte coincidono integralmente e nello stesso ordine con i due del frame GM PC2 fissato. Solar Lead ha fornito il controllo positivo con 4/4 gruppi. I tre controlli negativi danno ciascuno 0/2 gruppi coincidenti: confronto con Solar Lead, confine spostato di un byte e inversione dei due gruppi distinti.

079 aveva verificato la distinzione dal solo Primary. Estendendo il confronto al directory Program già delimitato emerge un omonimo strutturalmente ancorato. La verifica copre descrittori e ordine dei layer. Identità delle keymap, risorse, campioni, routing, comportamento del motore e compatibilità con OS 1.01 restano aperti. [Piano](preregistration.md) · [Manifest](manifest.json)
