# C-PC1X-052 — Coordinare preparazione delle due prove PC1X

Status: done (planning only); no physical tests performed.

## Gate A — reinvio di Program originale
- File originale disponibile localmente, integrita' e formato verificati, dispositivo OS 1.01 e Device ID verificati.
- Slot User di destinazione esplicito, backup verificato e percorso di rollback predisposto.
- Android TX resta spento fino a consenso esplicito sulla singola operazione.
- Successo = invio controllato + readback coerente + riproduzione sonora; se readback non disponibile non dichiarare prova completa.

## Gate B — suono originale
- Specifica creativa: `docs/sound-design/original-preset-001-aurora-lead.md`.
- Richiede almeno un cambiamento reale verificato nel formato PC1X OS 1.01, encoder/serializer validato, diff dei byte autorizzati e checksum/framing validi.
- Se la allowlist resta 0, B bloccata: non trasformare una modifica ipotetica in file installabile.
- Backup, consenso separato, verifica e ripristino come A.

## Regole comuni
Esattamente due prove fisiche disponibili, non due invii automatici. Nessun firmware, SysEx outbound, accesso a tastiera o installazione nel task di preparazione. Non archiviare dump proprietari su GitHub. L'utente decide quando e su quale User Program effettuare le prove.
