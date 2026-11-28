# PC1X-089 — Proiezione keymap verificata sui tre riferimenti PC2

Il valore BE16 a 20 byte prima del gruppo DSP nel record compatto coincide con il campo espanso +162 in tutti gli 11 layer PC2. La verifica ha esaminato prima Solar Lead e Classic E Piano (7/7), poi Piano & Strings riservato (4/4). L'ordine dei descrittori e i confini dei record sono stati verificati prima di confrontare il campo. L'esito è **GO per la proiezione strutturale sui tre riferimenti**.

| Confronto | Solar Lead | Classic E Piano | Piano & Strings |
|---|---:|---:|---:|
| PC2 OS 4.00 contro PC2 Manager | 4/4 | 3/3 | 4/4 |
| PC1 OS 2.02 contro gli stessi riferimenti espansi PC2 | 4/4 | 3/3 | 4/4 |
| PC1 OS 2.02 contro le catture PC1X storiche fissate | 4/4 | — | 4/4 |

Nel confronto riservato, le corrispondenze per le cinque alternative sono identiche nei due firmware: secondo campo come predittore del principale 1/4, offset compatto +1 byte 0/4, little-endian 0/4, scambio di due layer con ID distinti 2/4 e Program errato 0/4. Ogni alternativa ha almeno un mismatch. Il secondo campo compatto coincide 4/4 con il proprio omologo espanso +158 nel solo campione riservato. Questo controllo non stabilisce la proiezione generale del secondo campo.

Il confronto con i record PC1 e fonte espansa PC2 misura uguaglianza dei valori. Le due catture storiche sono un controllo separato e non costituiscono un terzo riferimento PC1 indipendente. La funzione del campo nel motore, la disponibilità delle risorse, il routing e la scrivibilità restano da stabilire. Il risultato si limita ai Program e alle immagini fissati. [Piano](preregistration.md) · [Manifest](manifest.json)
