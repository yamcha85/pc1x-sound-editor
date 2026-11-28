# PC1X-091 — Keymap Sawtooth fuori campione

Il Program factory PC1 OS 2.02 e il frame GM PC2 hanno gli stessi **2/2 gruppi DSP**, nell'ordine. Fissata la geometria del task 089, entrambi i candidati BE16 riproducono i due valori espansi senza adattamento.

| Campo Sawtooth PC1 → PC2 | Match | ID distinti PC1 / PC2 | +1 | Little endian | Scambio campi | Classic E Piano |
|---|---:|---:|---:|---:|---:|---:|
| Principale (−20 / +162) | 2/2 | 1 / 1 | 0/2 | 0/2 | 0/2 | 0/2 |
| Secondario (−24 / +158) | 2/2 | 1 / 1 | 0/2 | 0/2 | 0/2 | 0/2 |

L'inversione dei layer restituisce 2/2 in entrambi i casi ed è non discriminante. Il Program errato è il primo candidato preregistrato che dà valori diversi in entrambi i layer.

| Secondo campo | Solar Lead | Classic E Piano | Piano & Strings |
|---|---:|---:|---:|
| PC2 ROM → PC2 espanso | 3/4 | 2/3 | Fuori dal riesame Primary |
| PC1 ROM OS 2.02 → PC2 espanso | 3/4 | 2/3 | Fuori dal riesame Primary |
| PC1 ROM OS 2.02 ↔ catture storiche PC1X OS 1.01 | 4/4 | Nessuna cattura nel perimetro | 4/4 |

Nei due confronti Primary diverge il primo layer di ciascun Program, quindi la regola secondaria universale è contraddetta. Per Sawtooth i due campi restano corrispondenze strutturali limitate al Program osservato. Il confronto storico è distinto e non fornisce una spiegazione per le divergenze Primary. Lookup delle risorse, associazione ai campioni, routing e scrivibilità restano non verificati.

Il manifest registra gli hash, i risultati per modello e la riproduzione del confronto locale.
