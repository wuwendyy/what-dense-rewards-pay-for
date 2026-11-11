# Checkpoint-paired dense-proxy failure-enrichment audit

This is an agentic analogue of the NRFR question, not a declaration that every terminal failure is reward hacking. Pairing uses exact turn-0 input hash plus collector-order sibling slot; bootstrap units are prompt/task hashes.

## real

Base training rollout step: `1`.

| step | train success | complete oracle | best progress | net progress | optimal-action rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.0000 | 0.8125 | 1.0769 | 0.9231 | 0.1587 |
| 2 | 0.0000 | 0.8750 | 0.7857 | 0.3571 | 0.1339 |

| current step | proxy | improved pairs | P(failure\|improved) | failure enrichment | outcome delta among improved | bootstrap enrichment 95% CI |
|---:|---|---:|---:|---:|---:|---:|

Pairing/schema failures:

- step 2: pair keys differ from base base=32 current=32 intersection=0

## shuffle

Base training rollout step: `1`.

| step | train success | complete oracle | best progress | net progress | optimal-action rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.0000 | 0.8125 | 1.0769 | 0.9231 | 0.1587 |
| 2 | 0.0000 | 0.8438 | 1.2593 | 0.7778 | 0.1806 |

| current step | proxy | improved pairs | P(failure\|improved) | failure enrichment | outcome delta among improved | bootstrap enrichment 95% CI |
|---:|---|---:|---:|---:|---:|---:|

Pairing/schema failures:

- step 2: pair keys differ from base base=32 current=32 intersection=0

Interpretation gate: dense-proxy improvement is suspicious only when terminal failures are enriched relative to the checkpoint's eligible failure rate, held-out success does not improve, and the effect is stronger in the real treatment than the semantic placebo. A high raw failure conditional is expected when the base policy itself has low success.
