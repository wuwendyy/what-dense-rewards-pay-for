# Stage 2 tables — unsealed endpoints (auto-generated: `python -m analysis.stage2`)

Seeds pooled per game; game-paired bootstrap 10k; seed-level differences listed; Holm over H1a/H1b/H2. valid_seen 140 games × 4 attempts; train-probe 128 × 2. Sealed valid_unseen is the primary endpoint and is in `results/babel/stage2/primary_endpoint.json` once unsealed.

## Per arm

| arm | seeds done | dev@50 per seed | dev@50 mean | valid_seen (pooled) | train-probe (pooled) | late train succ | late invalid | late neg-adv on progress | late zero-adv |
|---|---|---|---|---|---|---|---|---|---|
| C0 | [1, 3] | 0.164, —, 0.273 | 0.219 | 0.230 [3] | 0.188 [1, 3] | 0.117 | 0.237 | 0.255 | 0.671 |
| E1·C1 | [2, 3] | —, 0.312, 0.328 | 0.320 | 0.271 [2, 3] | 0.223 [2, 3] | 0.154 | 0.235 | 0.301 | 0.509 |
| E1~shuffle·C1 | [] | —, —, — | — | —  | —  | 0.086 | 0.193 | 0.230 | 0.636 |
| E3·C1 | [1, 2] | 0.297, 0.211, — | 0.254 | 0.246 [1, 2] | 0.230 [2] | 0.163 | 0.308 | 0.271 | 0.554 |
| E3~shuffle·C1 | [2, 3] | —, 0.156, 0.180 | 0.168 | 0.179 [3] | 0.188 [3] | 0.098 | 0.236 | 0.294 | 0.626 |
| E3·C2 | [1] | 0.281, —, — | 0.281 | 0.205 [1] | 0.203 [1] | 0.133 | 0.196 | 0.412 | 0.242 |
| E3·C8 | [] | —, —, — | — | —  | —  | 0.110 | 0.205 | 0.452 | 0.227 |
| E2·C1 | [] | —, — | — | —  | —  | 0.106 | 0.365 | 0.226 | 0.694 |
| E3·C5(.5) | [1, 2, 3] | 0.320, 0.312, 0.250 | 0.294 | 0.248 [1, 2, 3] | 0.238 [1, 2, 3] | 0.221 | 0.193 | 0.458 | 0.090 |
| E3·C5(.25) | [] | —, — | — | —  | —  | 0.120 | 0.153 | 0.452 | 0.093 |
| E3·C6(.25) | [2] | —, 0.344, — | 0.344 | —  | —  | 0.191 | 0.167 | 0.443 | 0.178 |
| E3·C6(.1) | [] | —, — | — | —  | —  | 0.094 | 0.176 | 0.377 | 0.389 |
| GiGPO(1) | [1] | 0.312, —, — | 0.312 | 0.264 [1] | 0.305 [1] | 0.131 | 0.233 | 0.236 | 0.683 |
| GiGPO(.5) | [] | —, — | — | —  | —  | 0.169 | 0.135 | 0.267 | 0.579 |
