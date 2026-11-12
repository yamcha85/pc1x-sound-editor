# Analisi firmware OS 2.02

**Stato aggiornato:** il parser ha superato i test sintetici e il [workflow GitHub Actions del 12/11/2026](https://github.com/yamcha85/kurzweil-pc1x-research/actions/runs/43317639549) ha scaricato e analizzato con successo l'archivio originale. Vedi i [risultati misurati](observed-firmware-v2.02.md).

## Cosa fa l'analizzatore

1. Scarica PC1X_COMB202.zip dalla fonte ufficiale, in una directory ignorata da Git.
2. Legge i membri ZIP senza estrarre file sul disco.
3. Trova i file .MID ed esamina i loro eventi.
4. Ricostruisce ogni messaggio SysEx F0...F7 aggregando le continuazioni F7.
5. Produce dimensioni, numero frammenti, prefissi e suffissi esadecimali, SHA-256.

Comando:

~~~bash
python tools/analyze_firmware.py --download --output reports/official-firmware.json
~~~

Oppure nella scheda GitHub **Actions** eseguire il workflow manuale **Analyze PC1X firmware** e scaricare il report (non il firmware).

## Ipotesi da verificare

Il progetto indipendente jlamons/kurzweil-pc1x-flash riferisce che una versione dell'OS comprende 35 segmenti dati, oltre a intestazione e footer, e migliaia di continuazioni F7: https://github.com/jlamons/kurzweil-pc1x-flash . Si tratta di una fonte terza e non ancora di un'osservazione diretta di questo repository.

## Passi successivi

- Verificare le esatte dimensioni e i campi del protocollo SysEx.
- Riconoscere eventuale codifica 7-bit, indirizzi e checksum.
- Distinguere i blocchi di aggiornamento del firmware dalle Sound ROM con i campioni.
- **Solo dopo** individuare il payload binario e verificare se il codice è compatibile con l'ISA Motorola 68k.

**Attenzione:** un messaggio SysEx non è automaticamente un'immagine CPU disassemblabile.
