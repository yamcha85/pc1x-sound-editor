# PC1X-175 — Preregistrazione del candidato sintetico

## Base e fonti

- Task start `d341a064fad6111b71a410cca588d39bb04030f7`; claim `b4f037eab75d85a59df9feb9b97329bf531f16f3`; branch `codex/pc1x-175-synthetic-fx-candidate`.
- Fonti fissate: PC1X-147 `6af91563585b0aecd8ef3639c1b8205618b1eda5` (identità offline sulle catture verificate); PC1X-152 `30c5b4981b5e9bacb7304177f8afcd2863cc82c1` (audit storico, inclusi i contrasti); PC1X-157 `411fe9f7afbee355316d769aa0563b114adefb5f` (body+56, punti riferiti 0/50/100 e restore). Si riusano questi risultati accettati senza riaprire o copiare i relativi input privati.
- Il task non riattiva PC1X-098: niente ricetta, serializer applicativo o uso di fixture reali.

## Predizioni falsificabili

1. Il fixture in-memory, codificato e poi decodificato con il framing Form 1 osservato, torna byte-identico e mantiene lo stesso Program-name candidato/contesto selettore.
2. Nel solo candidato sintetico 50→0, la differenza del body è esattamente `{56}`; il frame mantiene lunghezza, intestazione e terminatore, aggiorna il checksum e decodifica byte-identicamente nel body atteso. Per la forma del fixture, la predizione di frame è `{89, 1417}` (payload e checksum).
3. Un raw non elencato (25) non ottiene una reference label; un checksum alterato viene rifiutato. Il sorgente immutabile resta invariato.

## Metodo, budget e limiti

- Aggiungere una singola prova JVM e un helper locale al test esistente `ExperimentalFxInspectorTest`; generare tutti i byte in memoria.
- Nessun file `.syx`, nessun accesso alle catture locali, nessuna mutazione di `ExperimentalSolarLeadDraft`/`ResearchFxProbe`, nessun codice di produzione.
- Un solo test/helper e il gate `python tools/run_task_checks.py --base d341a064`. STOP se round-trip, diff o checksum non coincidono con le predizioni.
- Un PASS dimostra solo la meccanica del fixture sintetico e il comportamento del catalogo per punti dichiarati; non prova serializzazione PC1X, significato, range, autorizzazione o modifica applicabile a un Program reale. Review separata necessaria per ogni futura promozione.
