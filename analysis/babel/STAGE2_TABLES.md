# Stage 2 tables — unsealed endpoints (auto-generated: `python -m analysis.stage2`)

Seeds pooled per game; game-paired bootstrap 10k; seed-level differences listed; Holm over H1a/H1b/H2. valid_seen 140 games × 4 attempts; train-probe 128 × 2. Sealed valid_unseen is the primary endpoint and is in `results/babel/stage2/primary_endpoint.json` once unsealed.

## Per arm

| arm | seeds done | dev@50 per seed | dev@50 mean | valid_seen (pooled) | train-probe (pooled) | late train succ | late invalid | late neg-adv on progress | late zero-adv |
|---|---|---|---|---|---|---|---|---|---|
| C0 | [1, 3] | 0.164, —, 0.273 | 0.219 | 0.230 [3] | 0.203 [3] | — | — | — | — |
| E1·C1 | [2, 3] | —, 0.312, 0.328 | 0.320 | 0.271 [2, 3] | 0.223 [2, 3] | — | — | — | — |
| E1~shuffle·C1 | [] | —, —, — | — | —  | —  | — | — | — | — |
| E3·C1 | [2] | —, 0.211, — | 0.211 | 0.223 [2] | 0.230 [2] | — | — | — | — |
| E3~shuffle·C1 | [3] | —, —, 0.180 | 0.180 | 0.179 [3] | 0.188 [3] | — | — | — | — |
| E3·C2 | [] | —, —, — | — | —  | —  | — | — | — | — |
| E3·C8 | [] | —, —, — | — | —  | —  | — | — | — | — |
| E2·C1 | [] | —, — | — | —  | —  | — | — | — | — |
| E3·C5(.5) | [1, 2, 3] | 0.320, 0.312, 0.250 | 0.294 | 0.248 [1, 2, 3] | 0.238 [1, 2, 3] | — | — | — | — |
| E3·C5(.25) | [] | —, — | — | —  | —  | — | — | — | — |
| E3·C6(.25) | [] | —, —, — | — | —  | —  | — | — | — | — |
| E3·C6(.1) | [] | —, — | — | —  | —  | — | — | — | — |
| GiGPO(1) | [1] | 0.312, —, — | 0.312 | 0.264 [1] | 0.305 [1] | — | — | — | — |
| GiGPO(.5) | [] | —, — | — | —  | —  | — | — | — | — |
