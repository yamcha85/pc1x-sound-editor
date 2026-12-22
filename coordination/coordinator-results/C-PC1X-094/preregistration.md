# C-PC1X-094 — Preregistrazione congelata

**Freeze:** 2026-12-22. **Task start:** `b7e48e598af9bf2b26bebd6c98e3d7808ea23e43`.

## Ipotesi

- **H1:** per la sola immagine PC1X OS 1.01 fissata da PC1X-153, il reader indicizzato famiglia 133 riceve come ID d’indice la word BE16 proveniente dal campo Program-common candidato body `+162/+163`, sui tre testimoni già fissati da PC1X-108.
- **H0/NO-GO:** nessun percorso statico univoco entro il budget collega i due byte d’origine all’ID usato dalla lookup; pattern simile, uguaglianza di valori o solo presenza di una routine non bastano.

## Predizioni e controlli fissi

Un GO richiede: reader 1.01 univoco e già ancorato; provenienza di entrambi i byte `+162/+163`; composizione big-endian; propagazione fino all’indice della lookup con guardia di limite; esito concorde sui tre testimoni PC1X-108; rifiuto/discriminazione del byte order invertito, degli offset adiacenti `+160/+164`, del selettore distinto `+158/+159`, del testimone/layer errato e dell’indice fuori limite quando rappresentabile nello stesso modello.

Non cambiare ipotesi o testimoni dopo l’ispezione. Non trattare la lookup di famiglia 133 come prova che la famiglia rappresenti keymap/campioni.

## Pin, risorse e arresto

- OS 1.01 ufficiale PC1X firmware, PC1X-153: SHA-256 `be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630`, 1.769.472 byte.
- OS 2.02, PC1X-063/108: SHA-256 `36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725`.
- PC1X-153 anchor detail: SHA-256 `bebff216b018a3929e5f5d581fce92aae6a8f3f8d62645ac09441d5941574659`.
- PC1X-108 replay chain: SHA-256 `7143688e80def59497cf097ae6d1b835701d2e5d12175a15e293534f81df2e6d`; summary `details.json`: `613dd99db9c1e9a3d70b53d484ee2399769f891eeadfabd8e98a226d2a161045`.
- I pin sono input di provenienza, non autorizzano a copiare gli artefatti in Git. Verificare prima/dopo.

Budget massimo: **80 nuove istruzioni statiche distinte aggregate**, finestre fino a 256 byte, una catena chiamante e una conferma. STOP su input non disponibile/alterato, reader ambiguo, arco opaco, perdita di provenienza, controlli non discriminanti o budget esaurito. Non cercare root alternativi.

Output Git aggregato, senza firmware, byte, indirizzi, firme, disassembly, Program, frame o trace. Nessuna esecuzione firmware/replay, operazione MIDI, installazione o prova hardware.
