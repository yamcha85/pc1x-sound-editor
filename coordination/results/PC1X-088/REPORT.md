# PC1X-088 — ID Sawtooth estratti, tipo di risorsa PC1 non ancorato

Nel frame GM PC2 verificato, entrambi i layer di Sawtooth Wave hanno lo stesso ID principale BE16 a +162. Il valore coincide con uno dei due controlli Solar Lead, i cui ID distinti 174 e 177 sono documentati per PC2. La disponibilità della risorsa in PC1 OS 2.02 rimane **UNKNOWN**.

Il manuale PC1 riporta Sawtooth Wave come nome del **Program GM 081** nell'appendice delle assegnazioni controller. Il nome condiviso estende il contesto oltre il Primary esaminato in 079. Quella voce non documenta un ID di risorsa keymap o il suo tipo nativo. La documentazione PC1 locale e il directory di 064 non forniscono una corrispondenza indipendente fra un tipo nativo e un oggetto keymap identificato. Il directory è ancorato a 1.760 oggetti delimitati, ma manca la prova sul tipo necessaria per un lookup conclusivo.

| Verifica | Esito |
|---|---:|
| Layer Sawtooth estratti dalla sorgente PC2 fissata | 2 |
| ID principali distinti in Sawtooth | 1 |
| ID distinti di controllo Solar Lead | 2 |
| Tipi keymap ancorati con evidenza indipendente PC1 | 0 |
| Lookup per tipo/ID e relativi controlli negativi eseguiti | 0 |

La verifica si arresta al prerequisito sul tipo. Per riprendere serve una prova PC1 che colleghi il tipo nativo a risorse keymap identificate per ID. Identità dei campioni, routing e comportamento PC1X OS 1.01 restano indeterminati. [Piano fissato](preregistration.md) · [Manifest](manifest.json)
