# C-PC1X-100 — Preflight per Reverb Time

Self-review. Dei 30 frame distinti classificati come Program verificati da PC1X-152, tutti hanno superato il controllo di hash, dimensione e integrità. Zero candidati con nome diverso da Solar Lead e contemporaneamente body+49 = 18 e body+60 in {14,16}. Questo esito riguarda solo le catture archiviate. Per una nuova serie occorre identificare un Program di prova separato con FX-B 18 Sax Chamber, OS 1.01 e baseline verificata a 1,9 s con codice 14.

Il controllo seguente ha accettato la terna storica C-PC1X-095 e respinto la variante scambiata con il ritorno. Il codice 16 resta privo di lettura sul display. Per una futura prova concordata, annotare il valore a ogni scatto e associare ciascuna lettura alla sua cattura. Due scatti sono un'ipotesi. Fermare il confronto se il codice atteso manca, cambiano altri campi o il ritorno differisce. Il controllo binario richiede a parte la verifica del contesto e delle etichette.

Riproduzione dalla radice con i tre frame locali in ordine e l'atlante v0.14 già caricato in atlas.

```python
from tools.audit_historical_captures import compare_chain, decode_observed_program

def check(original, changed, restored):
    result = compare_chain(original, changed, restored, True, atlas)
    if result['status'] != 'restore_exact':
        return False
    body = decode_observed_program(original, allow_attested_selector=True)[1]
    return (body[49]==18 and
            [(d['offset'],d['before'],d['after']) for d in result['body_changes']]==[(60,14,16)])

```

Nessuna nuova prova fisica. Reverb Time resta in sola lettura.

Gate documentale 3/3 PASS su 709cad0f674553545fb3afcea73b3e48bdc2afae. Suite completa e Android NOT RUN. Log locale pc1x-checks-67i0tm7w.
