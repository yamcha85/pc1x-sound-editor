# C-PC1X-075 — Audit perimetro 144

Audit JS sui metadata dell'atlante v0.14, confrontati con le costanti del CLI 142 e la scheda 144. Nessun replay o accesso ai dump. 6/6 controlli passati.

| ID | Offset layer | Byte |
|---|---:|---:|
| keymap_id_candidate | 162 | 2 |
| stereo_keymap_selector_b_candidate | 158 | 2 |
| filter_coarse_candidate_unverified | 184 | 1 |
| filter_source1_candidate | 188 | 1 |
| filter_source1_depth_candidate | 189 | 1 |
| filter_source2_candidate | 193 | 1 |
| filter_depth_source_selector_candidate | 190 | 1 |
| filter_min_depth_candidate | 191 | 1 |
| filter_max_depth_candidate | 192 | 1 |
| dsp1_function_selector_candidate | 183 | 1 |
| dsp1_clipping_related_byte_candidate | 227 | 1 |
| dsp2_function_selector_candidate | 199 | 1 |

12 ID nell'atlante, 14 byte distinti entro 232; un solo ID condiviso con i sei campi del CLI 142. Unione prevista 17 ID atlas, più selettore strutturale a +180 che non possiede un ID nell'atlante v0.14. Non aggiungerlo come campo semanticamente verificato: namespace separato, versionato. I 17 ID atlas dell'unione sono un massimo teorico per la modalità estesa, non 17 parametri editabili né 17 valori disponibili in ciascun layer. Non attribuire Clipping o altri nomi PC2 per inferenza. Il 144 non è obbligato a promuovere i campi privi di geometria. Il confronto v1 resta invariato. Nessun nuovo gate generale eseguito.