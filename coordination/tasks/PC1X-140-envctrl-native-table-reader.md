# PC1X-140 — Ancorare il lettore nativo della tabella ENVCTRL

Owner PC1X Next. Priorità P0. Dipendenze PC1X-138, PC1X-094, PC1X-110, C-PC1X-074. Fonti: manifest e risultato del fingerprint C074, parser al commit Orkid fissato e campioni PC2 PC1X-138.

## Ipotesi

In PC1 OS 2.02 il byte Attack Adjust o Release Adjust di un blocco nativo ENVCTRL indirizza una voce BE16 della tabella da 87 interi già identificata. Gli offset espansi +73 e +82 e la formula signed8 + 43 sono ipotesi di corrispondenza. Il valore della tabella può essere un coefficiente intermedio. L'unità PC2 non si trasferisce senza chiudere il consumo.

## Metodo e soglie

1. Fissare input, ricavare l'unica tabella e classificare la regione secondo directory e mappa. Cercare riferimenti diretti e puntatori intermedi radicati. Selezionare al massimo due lettori e 140 istruzioni statiche complessive. Verificare delimitazione del tag e ampiezza indipendentemente da Orkid, ordine del layer e provenienza del byte dalla stessa immagine. Usare due Program già ancorati con Piano & Strings riservato a una nuova predizione. Conservare casi di tag assente come tali.
2. Soltanto se il lettore è radicato, preregistrare uno stimolo negativo signed e uno positivo da PC1X-138 per ciascun campo verificabile, isolando un byte. Esempi discriminanti FD e 01 prevedono indici 40 e 44. Verificare lettura BE16, valore e primo writer. Usare due testimoni di derivazione e un riservato con massimo 12 condizioni, 80 istruzioni a condizione. Se è radicato un solo campo, dichiarare il risultato limitato a quel campo.
3. Controlli: segno omesso, indice +1, endianness o tabella diversa, offset adiacente con stessa geometria, Program/layer alternativo, ramo fuori dominio. Lo stimolo fuori dominio verifica solo una guardia che sia stata prima effettivamente ancorata. Se la guardia è ignota, fermarsi prima dell'accesso. GO nativo richiede catena byte → indice → tabella → writer e rifiuto dei controlli pertinenti. Una copia della tabella senza lettore resta evidenza strutturale.
4. Arresto su provenienza ignota, chiamata opaca o assenza di destinazione verificabile. Preregistrazione, report, predizioni e manifest aggregati; indirizzi, immagini e trace local_only. Gate locale applicabile. Nessun hardware, MIDI, firmware modificato, export, Android o promozione. Nessuna formula audio o OS 1.01 per inferenza.
