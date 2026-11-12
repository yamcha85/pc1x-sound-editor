# Kurzweil PC1X Research

Progetto indipendente di reverse engineering **non invasivo** dell'hardware, del firmware e del motore sonoro Kurzweil PC1X.

**Stato:** strumenti iniziali pronti; il binario originale OS 2.02 non è ancora stato esaminato in questo ambiente. Il progetto non è affiliato a Kurzweil.

## Obiettivi

- Comprendere la catena tastiera/MIDI → CPU MC68331 → chip MABEL-2/LISA → Sound ROM → DAC.
- Analizzare il firmware ufficiale OS v2.02 fornito come archivio ZIP di file MIDI/SysEx.
- Ricostruire i messaggi SysEx logici (anche quando divisi in molti eventi F0/F7).
- Capire come vengono rappresentati Program, Setup e risorse timbriche.
- Verificare quali timbri aggiuntivi siano ottenibili con Program utente o espansioni ROM.
- Studiare i limiti tecnici di campioni nuovi o firmware modificati **senza fare flash dello strumento**.

## Analizzare il firmware ufficiale

Richiede Python 3.9+ senza dipendenze esterne.

~~~bash
python tools/analyze_firmware.py --download --output reports/official-firmware.json
python tools/analyze_firmware.py firmware/PC1X_COMB202.zip --json
python -m unittest discover -s tests -v
~~~

L'archivio viene scaricato da Kurzweil in firmware/ (ignorata da Git).
Lo script legge lo ZIP senza estrarlo su disco, conta i file MIDI, ricostruisce i messaggi SysEx e calcola hash, dimensioni, header e frammenti. Non trasmette MIDI.

**Esecuzione su GitHub:** apri la scheda **Actions** → **Analyze PC1X firmware** → **Run workflow**. L'azione scarica l'archivio sul runner e pubblica soltanto il rapporto JSON come artifact **pc1x-firmware-analysis**.

## Materiali e metodologia

- [Fonti](docs/sources.md)
- [Hardware](docs/hardware.md)
- [Analisi firmware: metodologia e limiti](docs/firmware-analysis.md)
- [Primi risultati verificati OS 2.02](docs/observed-firmware-v2.02.md)
- [Roadmap](docs/roadmap.md)

**Importante:** il firmware OS aggiornabile NON coincide con i campioni nella Sound ROM. La decodifica del payload SysEx e del codice macchina 68k richiede ulteriori studi. Non importare firmware, dump o schemi proprietari nei commit senza permesso/licenza.

## Sicurezza

Il progetto è solo lettura. Prima di qualsiasi futura prova sullo strumento reale, esportare via SysEx i Program/Setup utente. Non eseguire flash modificati in assenza di una procedura affidabile di ripristino.
