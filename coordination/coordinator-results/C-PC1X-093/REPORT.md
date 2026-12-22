# C-PC1X-093 — Consumer statico OS 1.01 del candidato Reverb Time `body+60`

**Esito: NO-GO per il collegamento statico al consumer FX-B 18.** È una mancata dimostrazione entro il perimetro preregistrato, non prova dell’assenza del consumer.

La singola scansione sull’immagine ufficiale OS 1.01, verificata prima e dopo (1.769.472 byte; SHA-256 fissato da PC1X-153), ha trovato 35 decodifiche candidate di indirizzamento diretto con displacement `+60`. La scansione di controllo ha trovato rispettivamente 62 candidati a `+58` (puntatore traslato di due byte), 4 a `+59` e 9 a `+61`. Sono conteggi di pattern/decodifiche locali, **non** istruzioni confermate in codice, riferimenti a Program-common o prove di data-flow. Non sono stati pubblicati indirizzi, byte o disassembly.

## Evidenza e criterio di arresto

- Capstone 5.0.7 già disponibile; un solo passaggio allineato a word sui displacement signed 58–61. Le decodifiche sono state limitate a tentativi locali di 2/4/6 byte prima della parola candidata; nessun disassemblaggio completo dell’immagine e nessun trace CFG.
- La scansione non ha fornito un root statico indipendente della base Program-common. Le fonti PC1X-153 e PC1X-159 ancorano rispettivamente altre strutture e punti riferiti sul pannello, non il consumer FX. Nessuno dei candidati è stato promosso a root.
- Root indipendenti: 0; istruzioni tracciate da root: 0. Di conseguenza il controllo della guardia FX-B 18 e i negativi contestuali nello stesso root non sono stati eseguiti. I conteggi `+58/+59/+61` non distinguono il consumer e non giustificano un’estensione della ricerca.
- L’ipotesi H1 non è soddisfatta; H0/NO-GO è l’esito previsto dal criterio di arresto. Nessuna prova per semantica, conversione, lookup, runtime o scrivibilità.

PC1X-159 resta una serie riferita per Solar Lead/User 001, FX-B 18; i quattro punti dichiarati non costituiscono holdout indipendenti né autorizzano interpolazione o dominio generale. Il Reverb Time resta read-only e senza promozioni in allowlist.

## Limiti e verifiche

Immagine e hash invariati; nessun download. Dati di scansione dettagliati e disassembly sono rimasti `local_only` in `%LOCALAPPDATA%/Pc1xResearch/C-PC1X-093/`. Nessun replay/esecuzione firmware, modifica Program, payload, MIDI/SysEx, installazione, emulator, dispositivo o prova fisica. PC1X-054 resta blocked e PC1X-098/099/070 sospesi.

## Gate e review

Gate locale su `c39a8cac1c1320ab7e305fb87b09673e0f339bfb`: **PASS 3/3** — metadata JSON, coordination queue (3 test) e coordinator queue (4 test). È un gate metadata-only: full suite e Android **NOT RUN**; CI non controllata. Log locale: `%LOCALAPPDATA%/Temp/pc1x-checks-6jcbzsd3`.

Esito in self-review; nessuna review indipendente. Nessun dispositivo, emulator, installazione, MIDI o prova fisica.
