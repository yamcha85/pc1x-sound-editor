# PC1X-133 — Scheda dei tre campi FUN1

| ID atlante | Offset nel layer espanso | Offset nel tag nativo | Primo uso nel compilatore |
|---|---:|---:|---|
| `fun1_function_candidate` | +39 | +1 | Lettura di un byte, indice e puntatore directory, due displacement signed, writer lungo a +4 |
| `fun1_input_a_candidate` | +40 | +2 | Lettura di un byte e writer a +8 di una word calcolata come codice × 8 |
| `fun1_input_b_candidate` | +41 | +3 | Lettura di un byte e writer a +10 di una word calcolata come codice × 8 |

Le destinazioni sono relative all'inizio del blocco FUN1 emesso. La prima word lunga è distinta dal puntatore ottenuto tramite la risorsa. Il riscontro di Input B copre il calcolo e il writer nelle condizioni osservate.

```text
tag 0x18
  +1 Function → indice directory → record → due displacement signed → blocco +4 lungo
  +2 Input A  → estensione senza segno e shift di tre bit             → blocco +8 word
  +3 Input B  → estensione senza segno e shift di tre bit             → blocco +10 word
```

| Program | Layer con tag / totale | Sezione espansa verificata | Condizioni superate |
|---|---:|---|---:|
| Solar Lead | 4 / 4 | Primo layer | 4 / 4 |
| Classic E Piano | 3 / 3 | Primo layer | 4 / 4 |
| Piano & Strings, riservato | 4 / 4 | Primo layer | 4 / 4 |

In ciascun Program, Function varia il puntatore, Input A varia solo la relativa word e il controllo Min Rate preserva le tre celle. Il riscontro riguarda il compilatore OS 2.02. I valori mostrati dall'editor PC2 rimangono evidenza PC2; i replay usano i codici osservati come stimoli.
