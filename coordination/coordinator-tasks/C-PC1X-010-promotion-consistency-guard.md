# C-PC1X-010 — Guardrail di coerenza matrice di promozione PC1X

**Owner esclusivo:** ChatGPT coordinatore. **Priorità:** P1. **Dipendenze:** C-PC1X-007, C-PC1X-009.

Verificare in modo riproducibile che la matrice di promozione per i 56 candidati sia coerente con la matrice allowlist originaria e non autorizzi editing in assenza di evidenze. Realizzare controllo Python stdlib, senza dati proprietari, e test negativi sintetici. Non eseguire attività Android/Gradle riservate a PC1X Next.

**Accettazione:** identificatori e cardinalità identici; nessun duplicato; dieci gate obbligatori; blocco fail-closed se gate incompleti, stati ignoti, autorizzazioni inattese, allowlist non vuota o conteggi incoerenti. Documentare esecuzioni reali e limiti. Nessuna trasmissione MIDI.
