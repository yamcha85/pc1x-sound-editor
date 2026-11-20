# C-PC1X-026 — separazione dei gruppi contestuali nell'ispezione

Il catalogo C-PC1X-025 contiene cinque controlli iniziali generici e 22 assegnazioni factory. La UI non deve fondere i due insiemi per etichetta o CC: un controllo generico non è una mappatura DSP del Program. Selezione esatta per banca numerica e ID Program stringa a tre cifre; gruppi separati, nessun fallback verso altra banca o User Program. Un contesto invalido non restituisce gruppi. Un contesto factory valido senza documentazione restituisce solo il gruppo generico, non prova assenza di controlli.

31 asserzioni JS eseguite sui dati del commit 0a762d62f3040efd7df2f6f6987c8368feb2d38e; 6 Program factory distinti. Nessuna scrittura, nessun test Android/hardware, allowlist 0/56. CI non verificata (il connettore restituisce solo run PR).

```js
(rows,ctx)=>{if(!ctx||typeof ctx!=="object"||Array.isArray(ctx)||Object.keys(ctx).sort().join(",")!=="bank,program,type"||ctx.type!=="factory"||!Number.isInteger(ctx.bank)||ctx.bank<0||typeof ctx.program!=="string"||!/^[0-9]{3}$/.test(ctx.program))return {status:"invalid_context",generic:[],exact:[]};return {status:"ok",generic:rows.filter(r=>r.context.type==="program_dependent").map(r=>r.id),exact:rows.filter(r=>r.context.type==="factory"&&r.context.bank===ctx.bank&&r.context.program===ctx.program).map(r=>r.id)};}
```
