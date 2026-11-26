# PC1X-059 — Accettazione del motore differenziale offline

Verificati 10 SHA-256 del manifest originale a `4c3412f`. La consegna corregge la separazione per azione, contesto e dimensione del corpo, esclude i campioni confusi dal supporto, controlla i limiti dei layer e omette i valori originali anche con etichetta SYNTHETIC.

Revisione e correzioni integrate nel commit `79086b8f349b598bffd9b6f7b1dee27fb2e1bd23`. La CLI crea solo nuove destinazioni, compreso il rifiuto di hard link verso le catture. I campioni PC2 GUI devono usare offset assoluti nel corpo con layout UNKNOWN. Prima del correttivo potevano rivendicare la geometria PC1X. Riproduzione su fixture sintetiche, inclusi gli esiti negativi. Suite mirata 20/20, suite Python consolidata 316/316, compilazione Python e verifica del catalogo OK.

Accettato il metodo di confronto offline e i controlli sintetici. Le osservazioni storiche private allegate sono indizi documentati, con contesti separati per sorgente. Il motore produce solo correlazioni, mantiene la scrittura a zero e non aggiorna il catalogo automaticamente.

SHA-256 dei blob Git modificati durante la revisione.

- `tools/pc1x_discovery/engine.py` — `d0711ef331a71b81934996cac813916848b472025a5575a8f8fbdc2e537d5314`
- `tools/pc1x_discovery/__main__.py` — `57d6e06ddd8b505fc56c08c03efaab620d63df5ec11bbb1f881b46d27cfe285f`
- `tools/pc1x_discovery/README.md` — `80dea2bb566b75a85fe7939e5ab02284e28db9ecc28e6836ae41b63f1afbc27a`
- `tests/test_pc1x_discovery.py` — `4136725031155e9b0672d6e714b968e0a461d5b5363408ad8150bbde18800615`
