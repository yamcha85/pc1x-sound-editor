# PC1X-038 — import/export JSON per proposte di AI esterne, senza AI integrata

**Owner esclusivo PC1X Next / Codex · Priorità 2.** Dipende da PC1X-036 e PC1X-037. Prerequisiti di contratto del coordinatore: `schemas/pc1x-ai-parameter-patch.schema.json`, `schemas/pc1x-parameter-registry.schema.json`; per i controlli di sicurezza riusare il validatore `C-PC1X-008` completato come riferimento di conformità, con implementazione Android fail-closed equivalente.

## Obiettivo

L'utente chiederà a ChatGPT o a una AI esterna come configurare il Program. L'app deve permettere di **esportare uno snapshot/registro di parametri leggibili da una AI** e **importare una proposta JSON** da file locale o copia/incolla, mostrando un'anteprima chiara: parametri validi/non noti, tipi, layer, conflitti, expected/current values, motivi di blocco e differenze. Niente chatbot, LLM integrato, chiamate cloud o riconoscimento audio. JSON **non** equivale a comandi MIDI.

## Sicurezza

Il JSON dell'AI è **dato non fidato**: non può dichiararsi write-verified; il validator deve usare il registry/evidence locale per stabilire permessi. Con allowlist 0/56, qualsiasi proposta di modifica PC1X viene *previsualizzata come non applicabile*, mai eseguita. Non esporre secret, dump o raw Program proprietari a modelli/remoti automaticamente: export locale e consenso esplicito alla condivisione. Non creare MCP server in questa fase.

Test emulator/JVM per JSON valido/invalidi, ID inesistenti, doppioni, OS errato, hash incompatibile, layer errato, patch fuori range, fuga da allowlist; benchmark UX tablet, cancellazione import e assenza TX.

Deliverable implementazione, test, documentazione `coordination/results/PC1X-038/{REPORT.md,manifest.json}`. Non dichiarare che l'AI è già capace di generare Program PC1X.
