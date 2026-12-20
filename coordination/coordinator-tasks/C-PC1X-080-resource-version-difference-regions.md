# C-PC1X-080 — Regioni delle differenze nelle risorse 241/242

Priorità P0, ricerca indipendente del coordinatore avviata il 20 dicembre 2026.

## Domanda e fatto di partenza

PC1X-163 ha fissato tre sole differenze byte nei record famiglia 133 comuni alle immagini ufficiali OS 1.01/2.02: ID 241 offset 21; ID 242 offset 23 e 330, lunghezze invariate. Domanda: quali differenze appartengono all'intestazione/nome delimitato e quali al payload, senza attribuire significato audio o runtime?

Dipendenza: PC1X-163 accepted. Input locali già fissati: immagini `be39b32e…` e `36bfd788…`, provenienza 064, directory e parser PC1X-146/160. Il Program Tripkit/Trashkit richiama 241, ma non prova il significato del cambiamento.

## Metodo e perimetro

1. Preregistrare prima della lettura dei nomi/raw la regola PC1X-146: `payload_start = 4 + BE16(record[4:6])`, nome stampabile da offset 6 al primo NUL entro quel confine. Confrontare separatamente nome, eventuali byte fra nome e payload e payload allineato al proprio confine; nessuna normalizzazione dell'intero record.
2. Verificare che la partizione spieghi tutti e tre gli offset e che gli altri 353 record restino identici. Controllare ID scambiati, confini errati, record troncati/NUL assente e duplicati. Usare ID 174 Sawtooth Wave e 274 Marimba come controlli parser già documentati, non come holdout semantici nuovi.
3. Per nomi differenti, cercare soltanto una corrispondenza esatta nel manuale PC1 locale e nel catalogo PC2 già fissato. Nome uguale o simile non prova contenuto, campione attivo o equivalenza PC1X/PC2. Per il byte di payload riportare solo coordinate relative e prova mancante.
4. Aggiungere alla strumentazione esistente un piccolo splitter fail-closed con test sintetici e un verificatore locale riproducibile. Report pubblico aggregato; nomi/record/diff dettagliati `local_only`, salvo metadati già documentati e necessari al risultato.

Nessuna scansione oltre la directory già delimitata, disassembly, replay, hardware, MIDI, export, allowlist o modifica Android.

## Accettazione, budget e arresto

GO soltanto per classificazione strutturale riprodotta e controlli negativi superati. Se manca un nome valido o il confine non è coerente, classificare il tratto come opaco senza inventare etichette. Fermarsi dopo aver spiegato tutti e tre gli offset e aver eseguito al massimo i controlli documentali fissati; non aprire un filone generale sulle risorse. Come unico follow-up possibile indicare la prova necessaria per il payload ancora ignoto.

Deliverable: preregistrazione, report e manifest in `coordination/coordinator-results/C-PC1X-080/`, splitter/test e verificatore locale con hash. Gate unico `python tools/run_task_checks.py` sul commit sorgente, quindi stato e limiti nella coda del coordinatore.
