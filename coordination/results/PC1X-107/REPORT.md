# PC1X-107 — Sezioni opzionali nelle catture storiche PC1X

**GO strutturale circoscritto a due Program.** Le due catture storiche Solar Lead e Piano & Strings riproducono le tre predizioni fissate per tutti gli otto layer. Gli hash dei frame, la struttura 290 + 4×232 e i gruppi DSP completi in ordine sono verificati. OS 1.01 è un'identificazione riferita, non ricavata dall'hash.

| Program | Tag 11 | Tag 15 | Tag 22 |
|---|---:|---:|---:|
| Solar Lead | 4/4 presenti identici | 4/4 presenti identici | 2/2 presenti identici, 2/2 assenti con default |
| Piano & Strings | 1/1 presente identico, 3/3 assenti con default | 3/3 presenti identici, 1/1 assente con default | 4/4 assenti con default |

Sono 24 confronti di sezioni, con 10 controlli di default sulle assenze. Le 14 sezioni presenti sono diverse dal rispettivo default. Lo spostamento di un byte dà 0/4 in ogni combinazione Program/tag. Il Program errato dà rispettivamente 1/4, 0/4 e 2/4 per i tag 11, 15 e 22 in ciascuna direzione. La rotazione dà Solar 2/4, 2/4, 1/4 e Piano & Strings 2/4, 2/4, 4/4. Quest'ultimo controllo è non discriminante, perché le quattro sezioni tag 22 sono uguali.

I risultati PC1 e PC2 precedenti che usano lo stesso archivio espanso non sono conteggiati come repliche. Il confronto collega geometrie e dati dei due contesti storici, senza stabilire il significato sonoro dei payload o una regola universale. Nessuna modifica a campi scrivibili o serializer. Il manifest indica input e helper locali riproducibili.
