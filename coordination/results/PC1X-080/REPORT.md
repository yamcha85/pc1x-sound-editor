# PC1X-080 — Confronto FRQ arrestato per hash sorgente discordante

**NO-GO: 28 confronti Depth e cinque confronti Coarse non eseguiti.** Con autorizzazione specifica dell'utente sono stati acquisiti solo i due file pubblici elencati nella scheda, alla revisione indicata. Il primo corrisponde al Git blob fissato; il secondo ha un Git blob diverso da quello fissato nella scheda e in C-PC1X-067. Il vincolo di arresto richiede di non usare il sorgente discordante né cercare versioni sostitutive.

| File alla revisione indicata | Git blob atteso | Git blob ricevuto | Esito |
|---|---|---|---|
| [krznames.cpp](https://github.com/tweakoz/orkid/blob/a8490457e7adaa45a7b7dc976ef63d8abde909f7/ork.lev2/src/aud/singularity/krz/import/krznames.cpp) | `dd3eceb8908f88224c0490e0f500c9a8cde14ca3` | `dd3eceb8908f88224c0490e0f500c9a8cde14ca3` | MATCH |
| [krzio_fparam.cpp](https://github.com/tweakoz/orkid/blob/a8490457e7adaa45a7b7dc976ef63d8abde909f7/ork.lev2/src/aud/singularity/krz/import/krzio_fparam.cpp) | `dc32516d7d9149960e77e7700f58c371d071d084` | `dc32516d7d9149960e77e7700f58c371d271d084` | **MISMATCH** |

Gli hash sono stati calcolati sia con `git hash-object` sia indipendentemente con SHA-1 sull'intestazione Git `blob <dimensione>\0` seguita dai byte ricevuti. I file sono conservati soltanto in `%LOCALAPPDATA%/Pc1xResearch/PC1X-080`; nessun sorgente esterno è copiato nel repository. La differenza può indicare un errore nel pin, nella fonte o nella revisione: non è stata attribuita una causa senza review.

Prima dell'acquisizione, il verificatore esistente PC1X-060 ha ricontrollato il ledger locale con SHA-256 `e9b246faf69668b987731435dd3cbba0167a1542e9a01d443480a8dfdc5bc151`: 28 coppie isolate, suddivise in 13 Source 1 e 15 Source 2 Max, con entrambi i ripristini identici. Questa verifica **non confronta** i valori con la tabella esterna. Nessun match o contraddizione FRQ può essere dichiarato; il 5/5 citato dall'audit precedente resta riferito e non riprodotto. Nessun controllo code-shift FRQ è stato eseguito dopo il mismatch.

Per riprendere serve una decisione del coordinatore sul pin discordante e una scheda che autorizzi l'eventuale nuova verifica. Nessuna modifica a catalogo, allowlist, Android o serializer; nessun MIDI, dispositivo o prova fisica. La semantica e la scrivibilità PC1X restano **UNKNOWN**.
