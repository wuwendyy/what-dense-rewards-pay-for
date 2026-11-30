# Stage 5 · when do the paired arms stop being the same run? (auto-generated: `python -m analysis.stage5_divergence`)

`N4 C1L` and `N7 C0L` are the same configuration except `beta` (0.25 vs 0.0), launched with the same seed, so they play the same game schedule. If they also land on the same node they generate identical rollouts at step 0 and differ only in the advantage the coupling assigns. Once each has taken its own update the rollouts separate. How fast that happens bounds how literally a small end-of-run difference between the two can be read. Data: `results/babel/stage5/divergence.json`.

## wave 2, seed 1 (same node)

`s5_N4_C1L_s1` vs `s5_N7_C0L_s1`

| step | rollouts | same game | same actions | same states | same success | same outcome part | advantage differs |
|---|---|---|---|---|---|---|---|
| 0 | 128 | 100% | **100%** | 100% | 100% | 100% | 71% |
| 1 | 128 | 100% | **0%** | 0% | 88% | 61% | 100% |

At the first shared step (0) the two arms share 100% of their action sequences and 71% of their per-step advantages already differ. Identity is lost from step 1.

## wave 1, seed 0 (different nodes)

`s5_N4_C1L_s0` vs `s5_N7_C0L_s0`

| step | rollouts | same game | same actions | same states | same success | same outcome part | advantage differs |
|---|---|---|---|---|---|---|---|
| 0 | 128 | 100% | **0%** | 0% | 84% | 54% | 100% |
| 1 | 128 | 100% | **0%** | 0% | 88% | 75% | 100% |
| 2 | 128 | 100% | **0%** | 0% | 80% | 40% | 100% |
| 3 | 128 | 100% | **0%** | 0% | 89% | 71% | 100% |
| 4 | 128 | 100% | **0%** | 0% | 80% | 56% | 100% |
| 5 | 128 | 100% | **0%** | 0% | 88% | 50% | 100% |
| 6 | 128 | 100% | **0%** | 0% | 90% | 48% | 100% |
| 7 | 128 | 100% | **0%** | 0% | 86% | 50% | 100% |
| 8 | 128 | 100% | **0%** | 0% | 72% | 22% | 100% |
| 9 | 128 | 100% | **0%** | 0% | 88% | 52% | 100% |
| 10 | 128 | 100% | **0%** | 0% | 80% | 27% | 100% |
| 11 | 128 | 100% | **0%** | 0% | 78% | 31% | 100% |
| 12 | 128 | 100% | **0%** | 0% | 83% | 44% | 100% |
| 13 | 128 | 100% | **0%** | 0% | 77% | 42% | 100% |
| 14 | 128 | 100% | **0%** | 0% | 77% | 41% | 100% |
| 15 | 128 | 100% | **0%** | 0% | 75% | 23% | 100% |
| 16 | 128 | 100% | **0%** | 0% | 77% | 23% | 100% |
| 17 | 128 | 100% | **0%** | 0% | 83% | 41% | 100% |
| 18 | 128 | 100% | **0%** | 0% | 77% | 38% | 100% |
| 19 | 128 | 100% | **0%** | 0% | 73% | 23% | 100% |
| 20 | 128 | 100% | **0%** | 0% | 84% | 38% | 100% |
| 21 | 128 | 100% | **0%** | 1% | 78% | 25% | 100% |
| 22 | 128 | 100% | **0%** | 0% | 82% | 31% | 100% |
| 23 | 128 | 100% | **0%** | 0% | 62% | 29% | 100% |
| 24 | 128 | 100% | **0%** | 0% | 73% | 16% | 100% |
| 25 | 128 | 100% | **2%** | 2% | 76% | 46% | 100% |
| 26 | 128 | 100% | **0%** | 0% | 75% | 19% | 100% |
| 27 | 128 | 100% | **0%** | 0% | 70% | 13% | 100% |
| 28 | 128 | 100% | **1%** | 1% | 66% | 15% | 100% |
| 29 | 128 | 100% | **0%** | 0% | 80% | 44% | 100% |

At the first shared step (0) the two arms share 0% of their action sequences and 100% of their per-step advantages already differ. Identity is lost from step 0.

## Reading

- Identity at step 0 with differing advantages is the cleanest form this comparison can take: one policy, one rollout stream, two credit assignments.
- Once the action sequences separate, the arms are two different paths through policy space that happen to share a starting point and a game schedule. A difference measured at step 50 is therefore a difference between runs, with run-to-run noise included, which is exactly why the confirmation needs several seeds (PREREG_v2 §4, §7.1).
- Pairs that ran on different nodes never share rollouts at all: temperature-1.0 sampling with no per-request seed diverges after the first token once the arithmetic differs (D44).

