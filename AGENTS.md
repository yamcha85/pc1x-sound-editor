# PC1X — istruzioni operative (missione V3)

Prima di lavorare, sincronizza main senza force-push e leggi:
- [Missione V3](docs/SOUND-DESIGN-MISSION.md), fonte vincolante.
- [Code esclusive](coordination/DUAL-QUEUE-RULES.md).
- [Protocollo](coordination/PROTOCOL.md).

## Obiettivo e priorità
Unico prodotto: editor parametrico tablet Android, progetto canonico `android/`, package `it.giuseppe.pc1xcontrol`. Catalogo profondo → UI read-only → editing verificato con undo/redo → JSON snapshot/patch per AI esterne → prove hardware autorizzate. Windows è solo laboratorio; niente sviluppo AI integrata, audio matching, soft synth o MCP in questa fase. La PC1X genera il suono.

## Comando «lavora»
- Codex/PC1X Next: leggi `coordination/queue.json`; riprendi task in_progress o scegli pending per priorità e dipendenze. Leggi solo la scheda del task e le fonti pertinenti; non rileggere tutti i report storici.
- Claim, implementazione, test, REPORT.md e manifest.json; pubblica submitted oppure blocked motivato. Solo il coordinatore approva. Nuove idee in coordination/proposals/.
- ChatGPT coordinatore: leggi entrambe le code, revisiona Codex e svolgi esclusivamente i propri task in coordinator-queue.json. Codex non modifica la coda o i risultati del coordinatore.
- Prima di push ricontrolla HEAD e preserva modifiche concorrenti. Se manca accesso o evidenza, segnala il limite senza simulare risultati.

## Sicurezza e prove
Nessuna scrittura su PC1X, MIDI/SysEx outbound, flash o prova fisica senza consenso specifico. Non pubblicare dump, ROM, firmware, SysEx proprietari, audio o segreti; non aggirare .gitignore. Preservare backup locali.
Distinguere PC2, PC1X e OS; sintetico/GUI non equivale a hardware. I 56 candidati hanno allowlist generale 0/56: mostra campi non verificati in sola lettura, mai scrittura per inferenza. Non dichiarare un suono ascoltato senza prova.

## Continuità di utilizzo Android

Requisito del proprietario: mantenere main utilizzabile su tablet Android in ogni fase, per quanto tecnicamente possibile. Rilasciare incrementi piccoli e coerenti; nuove funzioni incomplete dietro flag disattivati o in sola lettura, senza rompere navigazione, import, dati locali o funzionalità già supportate. Prima di integrare modifiche Android, eseguire build APK, test JVM e regressioni pertinenti; quando disponibile usare CI/emulatore. Se non verificabile, tenere il lavoro su branch/PR e non dichiararlo pronto. Conservare un APK/commit stabile identificabile e compatibilità di aggiornamento; nessuna installazione o prova hardware senza consenso specifico. La continuità non autorizza TX o editing non verificati né rende prioritarie le funzioni performance. Non dichiarare verificato su tablet ciò che è stato provato solo in CI.
