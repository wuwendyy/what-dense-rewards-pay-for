# Stage 5 primary endpoint (auto-generated: `python -m analysis.stage5_endpoint unseal`)

Sealed `valid_unseen` after step 50, 4 attempts per game at T = 0.4, seeds pooled by averaging per-game success over seeds [1, 2, 3]; 10,000-replicate game-paired bootstrap; Holm over all 6 comparisons together (PREREG_v2 §4). The C0 and E3·C1 references are Stage 2's sealed runs, reused. Hashes verified against `results/babel/stage5/sealed_manifest.json` before any success field was read. Data: `results/babel/stage5/primary_endpoint.json`.

| comparison | pooled diff | 95% CI | Holm α | Holm lower bound | per-seed diffs | verdict |
|---|---|---|---|---|---|---|
| **MVPO-style** − C0 (GRPO) | +43.1 | [+38.4, +47.7] | 0.0083 | +36.9 | +53.5, +42.0, +33.8 | beneficial |
| **MVPO-style** − E3·C1 (FluxPO) | +36.0 | [+31.6, +40.4] | 0.0100 | +30.2 | +38.6, +38.4, +31.0 | beneficial |
| **C1L (FluxPO + anti-loop)** − C0 (GRPO) | +39.4 | [+33.7, +45.1] | 0.0125 | +32.2 | +42.4, +39.0, +36.9 | beneficial |
| **C1L (FluxPO + anti-loop)** − E3·C1 (FluxPO) | +32.3 | [+26.8, +37.9] | 0.0167 | +25.6 | +27.4, +35.4, +34.1 | beneficial |
| **C0 + anti-loop only** − C0 (GRPO) | +30.2 | [+25.0, +35.4] | 0.0250 | +24.3 | +34.3, +36.6, +19.6 | beneficial |
| **C0 + anti-loop only** − E3·C1 (FluxPO) | +23.1 | [+18.0, +28.3] | 0.0500 | +18.0 | +19.4, +33.0, +16.8 | beneficial |

A pooled effect whose seeds disagree in sign is reported as seed-dependent and is not claimed as a method effect, whatever the pooled interval says. The three evaluation splits overlap 97.9–99.1% in game templates and are not independent replications.
