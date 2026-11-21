# PC1X Next — anteprima offline, editing non abilitato

L'apertura locale tramite SAF crea `OfflineEditSession` solo dopo la validazione della forma di frame osservata in `ResearchProgramCodec`. La sessione conserva copie separate e private di originale e draft in memoria; non dispone di API per modificare byte o inviare MIDI. La vista mostra nome, numero di layer, dimensione, stato checksum osservato e confronto A/B. Undo e reset nella UI sono disabilitati perché non esistono modifiche ammesse; il metodo reset interno ripristina una copia byte-identica.

Un'azione separata e facoltativa `SAVE LOCAL BACKUP` può scrivere, soltanto nella destinazione SAF scelta dall'utente, un envelope versionato contenente il frame originale esatto, il suo SHA-256 e contesto sorgente esplicitamente UNKNOWN. Non esporta il draft, non crea un Program modificato e non fornisce un'azione di restore verso lo strumento. Vedere [formato backup locale v1](local-program-backup-v1.md). L'envelope può contenere dati proprietari e va conservato localmente; non aggiungerlo a GitHub o condividerlo senza consenso.

## Limite decisivo

La ricerca documenta esperimenti specifici su un Program, con risultati PC2 e alcuni roundtrip PC1X limitati. Non dimostra una allowlist generale di valori editabili per Program arbitrari o la compatibilità OS 2.02. Pertanto **nessun controllo di modifica è abilitato**, inclusi algoritmi e byte relativo 227/bit 0x04. Non vengono inventati slider o significati. `ExperimentalSolarLeadDraft` resta separato e vincolato all'esatto hash del backup di ricerca; non è richiamato automaticamente dall'import generale. Il backup locale non costituisce autorizzazione o formato installabile.

Questa milestone non implementa packing/serializzazione di nuovi valori né roundtrip di un draft modificato: il checksum viene verificato dal decoder di frame esistenti. I test sintetici verificano validazione, copia e immutabilità dell'input, confronto senza differenze, reset bit-identico tramite digest, input corrotti e assenza di metodi di scrittura/esportazione. Non sostituiscono una prova hardware. Non è possibile rilevare la versione OS dello strumento dal solo frame: la UI non afferma che OS 1.01 o 2.02 siano compatibili.

## Minacce e ripresa

- File malevolo o troncato: limite 1500 byte, controllo header/formato, lunghezza, byte 7-bit, checksum e padding; errori non producono sessione.
- Mutazione esterna: l'input viene copiato prima della validazione, senza esportare o persistere copie. Eliminare la vista/import libera i riferimenti, senza garantire cancellazione crittografica della memoria gestita.
- Inferenze scorrette: i quattro campi mostrati sono candidati, non parametri audio verificati; la vista è esplicitamente ricerca read-only.
- Per abilitare modifiche occorrono una specifica per contesto e allowlist con valori e guardie verificati, test sintetici di packing/diff/rollback e revisione. Una futura trasmissione richiede backup, validazione hardware e autorizzazione esplicita separata.
