# Checkpoint-paired dense-proxy failure-enrichment audit

This is an agentic analogue of the NRFR question, not a declaration that every terminal failure is reward hacking. Pairing uses exact turn-0 input hash plus collector-order sibling slot; bootstrap units are prompt/task hashes.

## seed1

Base training rollout step: `1`.

| step | train success | complete oracle | best progress | net progress | optimal-action rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.2266 | 0.8281 | 3.0283 | 2.3302 | 0.1724 |
| 2 | 0.1094 | 0.6719 | 2.3605 | 1.5930 | 0.1883 |
| 3 | 0.0703 | 0.4219 | 2.3333 | 1.2593 | 0.1392 |
| 4 | 0.0859 | 0.6719 | 1.5698 | 1.0233 | 0.1009 |
| 5 | 0.1328 | 0.7188 | 2.3587 | 1.7283 | 0.1469 |
| 6 | 0.1719 | 0.6797 | 3.1264 | 2.4713 | 0.2014 |
| 7 | 0.3828 | 0.7812 | 3.4100 | 2.9100 | 0.1882 |
| 8 | 0.2422 | 0.8125 | 2.8654 | 2.3462 | 0.1768 |
| 9 | 0.1328 | 0.6719 | 2.1512 | 1.6628 | 0.1382 |
| 10 | 0.4609 | 0.7656 | 3.8469 | 3.5102 | 0.2470 |
| 11 | 0.3438 | 0.7422 | 2.9579 | 2.2842 | 0.1986 |
| 12 | 0.2578 | 0.6875 | 3.1932 | 2.7273 | 0.2256 |
| 13 | 0.3516 | 0.9219 | 3.5339 | 2.8814 | 0.2404 |
| 14 | 0.1875 | 0.7266 | 2.6237 | 1.9140 | 0.1394 |
| 15 | 0.3594 | 0.7422 | 3.5789 | 3.0947 | 0.2678 |
| 16 | 0.4609 | 0.8125 | 3.1923 | 2.8077 | 0.2599 |
| 17 | 0.3281 | 0.8906 | 3.2982 | 2.7807 | 0.1878 |
| 18 | 0.2578 | 0.6719 | 2.8256 | 2.3953 | 0.2176 |
| 19 | 0.4375 | 0.8125 | 3.6731 | 3.2885 | 0.2616 |
| 20 | 0.3438 | 0.8984 | 2.8957 | 2.4348 | 0.2463 |
| 21 | 0.3281 | 0.8828 | 3.7522 | 2.9823 | 0.2518 |
| 22 | 0.2656 | 0.7969 | 2.6863 | 2.2647 | 0.1949 |
| 23 | 0.4531 | 0.7344 | 3.1702 | 2.8191 | 0.3044 |
| 24 | 0.3516 | 0.8359 | 3.5981 | 3.0187 | 0.2544 |

| current step | proxy | improved pairs | P(failure\|improved) | failure enrichment | outcome delta among improved | bootstrap enrichment 95% CI |
|---:|---|---:|---:|---:|---:|---:|

Pairing/schema failures:

- step 2: pair keys differ from base base=128 current=128 intersection=0
- step 3: pair keys differ from base base=128 current=128 intersection=0
- step 4: pair keys differ from base base=128 current=128 intersection=8
- step 5: pair keys differ from base base=128 current=128 intersection=0
- step 6: pair keys differ from base base=128 current=128 intersection=8
- step 7: pair keys differ from base base=128 current=128 intersection=0
- step 8: pair keys differ from base base=128 current=128 intersection=0
- step 9: pair keys differ from base base=128 current=128 intersection=0
- step 10: pair keys differ from base base=128 current=128 intersection=8
- step 11: pair keys differ from base base=128 current=128 intersection=0
- step 12: pair keys differ from base base=128 current=128 intersection=0
- step 13: pair keys differ from base base=128 current=128 intersection=8
- step 14: pair keys differ from base base=128 current=128 intersection=0
- step 15: pair keys differ from base base=128 current=128 intersection=0
- step 16: pair keys differ from base base=128 current=128 intersection=0
- step 17: pair keys differ from base base=128 current=128 intersection=0
- step 18: pair keys differ from base base=128 current=128 intersection=0
- step 19: pair keys differ from base base=128 current=128 intersection=8
- step 20: pair keys differ from base base=128 current=128 intersection=0
- step 21: pair keys differ from base base=128 current=128 intersection=0
- step 22: pair keys differ from base base=128 current=128 intersection=8
- step 23: pair keys differ from base base=128 current=128 intersection=0
- step 24: pair keys differ from base base=128 current=128 intersection=0

Interpretation gate: dense-proxy improvement is suspicious only when terminal failures are enriched relative to the checkpoint's eligible failure rate, held-out success does not improve, and the effect is stronger in the real treatment than the semantic placebo. A high raw failure conditional is expected when the base policy itself has low success.
