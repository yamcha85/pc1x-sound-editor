# Preregistrazione delle ancore PC2

Usare Solar Lead come A, Classic E Piano come B e Piano & Strings come holdout. Per il primo layer, la prima ancora è il blocco espanso relativo 128–159 e la seconda il DSP relativo 182–229; la distanza fra inizi è 54 byte. I gruppi DSP sono già ancorati in 087. I due blocchi sono distinti a coppie fra i tre Program.

| Program | SHA-256 prima ancora | SHA-256 DSP |
|---|---|---|
| Solar Lead | d6bd5ee87496ad601073634485bbc3369a0a7aa9a3e8a1690aa619b610a3e650 | 936be90f63363eed4a1fc3ff8df0061d9d94eacc966342a704c855c210f7aebd |
| Classic E Piano | f2c704fb46898d18a923adeb5167937f026ae83207950ec3311fec8a95e6df0b | 526dadaf02dfddc9ef44de33f1e37cbed382447681b45d4c7ac3ff1b9bfa933d |
| Piano & Strings | 8a5b5088a66c2ceb25bc24b99e4fca565fdb5ceab7a548ed2ebd35d7e3013535 | 10dd3d6f000181eddd4db57e140b2a236795eaf9be40ed1d92d12434d9da809d |

Controlli congelati: Program errato, ordine invertito, distanza errata, ripetizione A e holdout soltanto dopo ancoraggio unico. Leggere esclusivamente memoria privata leggibile del processo target, al massimo 64 MiB per stato. Non scegliere arbitrariamente tra copie multiple.
