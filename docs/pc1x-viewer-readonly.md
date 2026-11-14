# PC1X Program Viewer — ricerca in sola lettura

Su Windows, con Python 3 e Tkinter installati, dalla radice del repository:

Avvia con doppio clic su `start-viewer.bat`, oppure da terminale:

```powershell
python viewer/app.py
```

Scegli **Open Program (.syx)** per un singolo frame Program SysEx, oppure **Open decoded body (synthetic)** per un corpo da 522, 754, 986 o 1218 byte. La seconda modalità non verifica alcun messaggio SysEx. Scegli il layer nella lista: la tabella mostra offset nel corpo, offset nel layer, byte raw, campo candidato, eventuale esempio PC2 e tier di evidenza. La tabella scorre in entrambe le direzioni.

Per mostrare gli esempi DSP2 `SHAPER`/`DIST`, spunta l'opzione di contesto Algorithm 2 **solo se quel contesto PC2 è già confermato indipendentemente**. Il semplice byte candidato dell'algoritmo non è una verifica indipendente. I codici sconosciuti restano senza nome; il relativo 227 resta un byte condiviso con bit `0x04` ignoto.

L'atlante v0.14 aggiunge gli esempi PC2 Amp Pad 0/6/12 dB e DSP2 SW+SHP. Sono osservazioni dell'editor PC2, non verifiche della PC1X.

Il pulsante **Export JSON report** salva un report descrittivo, non un Program. Non è consentito sovrascrivere il file aperto. Il viewer non dispone di uscita MIDI o funzioni di scrittura SysEx.

La modalità SysEx accetta un singolo frame raw con header e form osservati, lunghezza dichiarata e checksum coerenti. Usa il decodificatore del progetto; il controllo non garantisce che il suono sia compatibile o utilizzabile. Il nome viene letto solo se l'header e il nome rispettano il formato osservato. L'allineamento PC1X OS 1.01 è candidato e la compatibilità OS 2.02 è sconosciuta. Le etichette PC2 sono campioni di editor, non misurazioni audio PC1X.

Per verificare con dati sintetici, dalla radice:

```powershell
python -m unittest discover -s tests
```

Non condividere file SysEx, dump o firmware proprietari nel repository.
