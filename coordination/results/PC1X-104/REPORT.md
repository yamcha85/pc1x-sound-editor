# PC1X-104 — Preflight MIDI simulato per PC2 Manager originale

**NO-GO per il preflight dell'eseguibile originale.** Nell'ambiente Wine isolato esistono i backend ALSA e PulseAudio, ma non è presente /dev/snd e non risultano disponibili i comandi aconnect, amidi, aplaymidi, timidity, fluidsynth, jackd, pulseaudio o pw-cli. L'inventario non ha individuato un endpoint MIDI software locale utilizzabile dall'originale senza installazioni, device o modifica dell'eseguibile.

Il simulatore FAKEM.dll è presente accanto a PC2Lab.exe. Quest'ultimo ha hash diverso da PC2Manager.exe e il suo uso precedente non stabilisce che l'originale disponga di una porta equivalente. PC1X-102 ha già osservato il messaggio di mancata apertura MIDI nell'originale. In assenza di un endpoint idoneo non è stata ripetuta l'apertura, né la scansione memoria A/B/A′.

L'hash dell'originale è 944faea63bddbe76a355be14c480be88be11a27b3570208cf6064b4123d2db24. La sandbox controllata ha network none, nessun device passato, privilegi disattivati e input montato in sola lettura. Il contenitore è stato arrestato dopo l'inventario.

Il prerequisito mancante è un endpoint MIDI software compatibile già disponibile all'eseguibile originale in un ambiente isolato senza hardware o rete. La disponibilità dei backend audio da sola non dimostra che tale endpoint esista.
