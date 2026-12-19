# PC1X-161 — Ispezione strutturale e brief OS 1.01

L'ispettore esistente riconosce l'immagine ufficiale 1.01 esclusivamente tramite SHA-256 fissato nel 153, applica la grammatica compatta già usata dal 160 e ne indica versione, formato e provenienza nel profilo. L'immagine 2.02 continua a usare il percorso originale. Un input alterato viene respinto. Le predizioni del compilatore 2.02 rimangono UNKNOWN sui profili 1.01.

Il formato strutturale 1.01 è stato aggiunto agli schemi v1/v2. Il pianificatore verifica che il formato factory 1.01 riporti l'OS e l'hash immagine previsti; non considera autenticata la provenienza di un documento soltanto per i suoi metadati. I due profili provengono dalla stessa immagine factory e non costituiscono due acquisizioni hardware. Il catalogo FX 159 riguarda una sessione User e non viene assegnato automaticamente ai Program factory.

Solar Lead, Piano & Strings e il riservato Warm Grand generano profili v2 validi con 4, 4 e 3 layer. I primi due, su brief adattato a OS 1.01, producono quattro intenti, sei requisiti mancanti e zero operazioni autorizzate. Profili, brief e risultato dettagliato rimangono locali. Il campo OS del brief è l'obiettivo dichiarato, non attesta la versione effettivamente installata.

Verifica reale: entrambi gli schemi v1/v2 validano un profilo 1.01; immagine alterata rifiutata. I test sintetici coprono hash e versione rietichettati, OS ignoto, campi mancanti e regressione 2.02. Nessuna UI, scrittura o replay aggiunti.
