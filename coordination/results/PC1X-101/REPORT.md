# PC1X-101 — Tag opzionali e valori impliciti

**GO parziale strutturale.** Il payload espanso associato ai tag 11 e 15 assenti è costante nei tre layer di Classic E Piano usati per derivazione. La previsione fissata prima del confronto coincide anche con tutte le assenze di Piano & Strings.

| Tag | Classic E Piano assente | Piano & Strings assente | Piano & Strings presente | Solar Lead presente |
|---|---:|---:|---:|---:|
| 11 | 3/3 default | 3/3 default | 1/1 uguale al compatto, diverso dal default | 4/4 uguali al compatto, diversi dal default |
| 15 | 3/3 default | 1/1 default | 3/3 uguali al compatto, diversi dal default | 4/4 uguali al compatto, diversi dal default |

I conteggi valgono separatamente per i record compatti PC2 OS 4.00 e PC1 OS 2.02 confrontati con lo stesso archivio espanso PC2. I gruppi DSP completi e distinti ancorano i Program dopo che lo scanner nativo ha delimitato i layer. Il valore candidato è espresso come hash nella preregistrazione. I default dei due tag hanno lo stesso hash: scambiarli è un controllo non discriminante. I tag presenti di Solar Lead e Piano & Strings forniscono 12/12 controlli diversi dal default per ciascun confronto di modello.

Rispetto a PC1X-094, la predizione delle quattro sezioni mancanti di Piano & Strings aggiunge **32 byte posizionali** ai 64 già confrontati nelle sezioni complete. I 96 byte includono identificatori e dati costanti. Non sono stati attribuiti significati sonori. Il confronto con Solar Lead come Program errato produce 0/4 corrispondenze DSP nel precedente controllo 094; la presenza diversa dal default fornisce qui un controllo ulteriore per ciascun tag.

L'archivio locale Internal.pc2 ha consentito 126 delimitazioni su 128 Program Primary, senza geometrie espanse 194 + N×232. Due nomi o confini sono rimasti ambigui. Non sono stati aperti altri Program nell'editor isolato, perciò non c'è un nuovo Program indipendente e non è soddisfatto il criterio di GO forte. La prova sintetica rifiuta tag e lunghezza alterati, ma non dimostra reversibilità. I default dipendenti dal contesto e il funzionamento su OS 1.01 restano sconosciuti.
