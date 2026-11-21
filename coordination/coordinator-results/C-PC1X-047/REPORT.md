# C-PC1X-047 — contratto semantico additivo v1

**Consegna:** `schemas/pc1x-semantic-contract-v1.schema.json`, fixture `schemas/examples/pc1x-semantic-contract-v1-synthetic.json`, e `tests/test_pc1x_semantic_contract.py` (6 test sintetici, **non eseguiti in questa sessione**; richiedono `jsonschema` Python). Non sono stati modificati né l'atlante 56 campi né il codice Android Codex.

Schema JSON Draft 2020-12: per ogni parametro ID/source, contesto modello/OS/Program/layer, tipo/unità/dominio/default/applicabilità algoritmo/dipendenze con `status: unknown` esplicito o `known` con evidenza obbligatoria. Rifiuta proprietà extra, unità senza evidenza e `writable:true`; capability **sempre writable=false**. Esempio unicamente sintetico, non descrive un campo reale. È un modello di **metadati**, non un patch applicabile né un'autorizzazione alla scrittura.

**Limiti:** non è stata verificata qui la conformità con un validatore JSON Schema indipendente, né la compatibilità Android; non sono stati inventati range/enum/algoritmi. Test aggiunti per CI e futura esecuzione. Nessuna modifica a Codex PC1X-041 in_progress; PR #1 ancora da revisionare. Il catalogo attuale resta 56 candidati e 0/56 writable.

**Verifica repository:** confronto GitHub `main...codex/pc1x-android-integrated-review`: 23 ahead/6 behind al controllo; tre workflow associati al commit del branch risultavano `failure`, senza diagnosi completa dei singoli job in questa sessione. Non effettuato merge.

**Prossimo gate:** eseguire test schema con jsonschema e correggere eventuali incompatibilità; solo dopo valutare adozione Android tramite task Codex separato e non duplicativo.
