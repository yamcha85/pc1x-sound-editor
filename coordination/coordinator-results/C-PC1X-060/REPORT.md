# C-PC1X-060 — avanzamento preliminare 23/11/2026

Creato `semantic-dependencies-draft.json` (commit `f8f0523eefc6f40502fc5802c7454304be8a9d92`): bozza additiva con 4 nodi **esclusivamente sintetici**, 3 scenari (algoritmo, layer, keymap stereo), riferimenti espliciti, tri-state e blocco di ogni editing non verificato. Nessuna deduzione di supporto da PC2 o OS2.02, nessun nuovo parametro reale censito, nessun dato proprietario.

**Verifiche effettivamente eseguite:** controllo JavaScript sulla struttura prima del commit: ID univoci, riferimenti risolti, grafo aciclico, `editable_when=false` per tutti i nodi, tipi e valori reali sconosciuti (`value_type=unknown`, `allowed_values=null`): PASS. **Non eseguiti:** validatore Python richiesto dalla scheda, test Python negativi, Gradle, CI e prove hardware. Il draft non è un contratto di produzione e non abilita scritture.

**Stato:** C-PC1X-060 resta `pending` in quanto dipende da C-PC1X-059, ancora `in_progress`; questo è solo lavoro preparatorio, non claim/completamento. Prossimo passo: dopo la chiusura verificata del 059, implementare schema e validatore Python (cicli, riferimenti assenti, tipi, promozioni, OS mismatch) con test negativi e manifest.

## Consegna tecnica del 25 novembre 2026

La versione 0.1 dell'overlay sintetico riprende il draft e lo affianca al contratto esistente `schemas/pc1x-semantic-contract-v1.schema.json`. Sette nodi rappresentano Program, layer, algoritmo, DSP, keymap stereo, controller e FX. Gli ID hanno il prefisso synthetic. I tre esempi mostrano l'impatto transitivo del cambio algoritmo, del cambio layer e della modifica del selettore stereo. Ogni scenario resta bloccato. Le relazioni modellano ipotesi di contesto per esercitare il contratto e non descrivono il comportamento provato della PC1X.

`requires` definisce i riferimenti strutturali. Le condizioni `visible_when` e `editable_when` fanno riferimento solo a prerequisiti dichiarati. I loro stati sono stringhe tri-state. Per la vista, true mostra, false nasconde e unknown mostra con stato da verificare. In questo contratto la scrittura resta sempre disabilitata. Lo schema rifiuta editable_when=true e la promozione automatica. Le dipendenze sintetiche restano unknown. Il tipo unknown impone un dominio null. I domini tipizzati servono soltanto a collaudare il validatore su ID sintetici. L'OS 1.01 è il target dichiarato, l'identità resta non verificata. Riferimenti di evidenza sperimentale o tag PC2 non attribuiscono capacità a questi esempi.

```sh
python -m pip install -r coordination/coordinator-results/C-PC1X-061/requirements.txt
python coordination/coordinator-results/C-PC1X-060/validate_semantic_dependencies.py coordination/coordinator-results/C-PC1X-060/semantic-dependencies.synthetic.json
python coordination/coordinator-results/C-PC1X-060/test_semantic_dependencies.py
```

Esito: esempio valido, 7 nodi, 3 scenari, 0 scrivibili. Tre test Python passati, inclusi 16 grafi negativi e 4 valori incompatibili. Il validatore controlla riferimenti, cicli, ID duplicati, impatto transitivo, tipi, promozione e mismatch OS. La matrice del 059 è stata validata prima del grafo. Il manifest registra prove e limiti. La coda resta sotto revisione del coordinatore.
