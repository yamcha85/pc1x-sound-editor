# C-PC1X-025
C-PC1X-024 illustrative DTO omitted effect/mapping and provenance. Preserve these to explain actual documented assignments, not DSP values. Executed 110 JS assertions on 27 records: IDs, effect, source/page, evidence, unknown values, factory CC/domain and read-only. No Android, hardware or MIDI test. Allowlist 0/56. Reference code:
```js
const project = x=>({id:x.id,label:x.label??x.control,context:x.context,kind:x.kind,documentedEffect:x.effect??x.mapping??null,source:x.source,sourcePage:x.source_page??null,evidence:x.evidence,documentaryDomain:x.domain??null,documentaryCC:x.documented_cc??null,os:x.os??null,currentValue:null,binaryOffset:null,editable:false,writeAuthorized:false,deviceReadVerified:false});
```
