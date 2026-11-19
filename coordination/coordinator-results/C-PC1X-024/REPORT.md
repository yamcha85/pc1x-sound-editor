# C-PC1X-024 — Documentary domain isolation

A documented controller range is not the domain of its assigned DSP effect. For instance, Knob C may have MIDI range 0–127, but Program 080 low-pass filter has no established cutoff scale or actual value. Keep the generic controller and factory assignment as separate identities. No implicit join by label, no inherited CC, no synthesized current value.

Executed JS projection on all 27 existing documentary records: 5 generic ranges, 22 factory assignments with unknown domains and CC; all 27 current values null and read-only. Unique IDs checked. No Android execution, device read, MIDI or write authorization. Allowlist unchanged 0/56. Source 59479ae07e41798ccdecc3f7d949c2baa1eb5b6c.

Reference projection and reproducible checks below are for Codex handoff, not production Android code.

```js
const project = x=>({id:x.id,context:x.context,kind:x.kind,label:x.label??x.control,documentaryDomain:x.domain,documentaryCC:x.documented_cc??null,currentValue:null,editable:false,writeAuthorized:false,deviceReadVerified:false});
const out = records.map(project);
if (out.length !== 27 || new Set(out.map(x=>x.id)).size !== 27 || out.filter(x=>x.context.type==='factory').length !== 22 || out.some(x=>x.editable || x.writeAuthorized || x.deviceReadVerified || x.currentValue!==null) || out.filter(x=>x.context.type==='factory').some(x=>x.documentaryDomain!==null || x.documentaryCC!==null) || out.filter(x=>x.context.type==='program_dependent').some(x=>x.documentaryDomain?.max!==127)) throw Error('invariant');
```
