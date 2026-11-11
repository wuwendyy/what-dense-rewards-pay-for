# LexiFlux exact-planner overhead bounds

| arm | planner work/update | work/128 lower bound | turn-max critical path | generation wall | critical/gen | timeout actions | timeout turns | cache hit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| candidate | 4480.9s | 35.0s | 251.8s | 467.9s | 0.538 | 0.169 | 0.999 | 0.475 |
| beta0 | 4567.6s | 35.7s | 252.6s | 471.8s | 0.535 | 0.178 | 0.997 | 0.485 |

The sum of per-turn maxima is a synchronous critical-path bound, not a measured counterfactual speedup: planner calls, environment work and model generation can overlap differently. The matched beta=0 arm keeps planner computation for causal comparability, so its wall time is not an optimized plain-GRPO runtime.

LexiFlux is a planner-available environment specialization. These bounds do not support calling it a zero-overhead generic GRPO change.
