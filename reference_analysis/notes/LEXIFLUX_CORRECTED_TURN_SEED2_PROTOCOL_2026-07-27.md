# LexiFlux vs corrected chronological-turn：conditional seed-2 replication

冻结时间：2026-07-27 15:55 UTC；早于 seed-1 smoke、formal 或任何 seed-1
post-update validation。

> **17:42 UTC fail-closed status**：seed-1 的 per-request vLLM seed 使
> `env.rollout.n=8` 的同 prompt samples 完全复制；两个 arm 的 step-1
> action-diverse prompt-turn groups 均为 `0/686`，corrected-turn update 1/2
> advantage 全为 0。因此 seed-1 已构成 technical failure，不能授权本协议。
> gate 现已在 endpoint 条件之外强制检查真实 rollout diversity；完整审计见
> `LEXIFLUX_SEED1_SAMPLER_SEED_AUDIT_2026-07-27.md`。本文件下文保留原预注册规则，
> 不把事后发现回写成事前规则。

## Why this is queued prospectively

Seed 1 is the first strictly matched comparison between LexiFlux and the
chronological-turn baseline under the same synchronized global-optimizer-mini
token loss measure. A positive seed-1 point estimate alone is not enough to
spend another pair of runs. Seed 2 is authorized only if the frozen update-50
seed-1 endpoint is positive and at least one of its two preregistered bootstrap
intervals has a lower bound above zero.

This replication changes no reward, estimator, mask, clip, task allocation,
model, optimizer, or stopping rule. It changes only the common environment,
data, and vLLM rollout seed from `1` to `2`.

## Fail-closed launch gate

The queue exits without logging into a worker unless all conditions hold:

1. the seed-1 prelaunch gate passed and both seed-1 formal runs completed with
   `rc=0`;
2. seed-1 matched validation has no pairing failure and reaches update 50;
3. `SR_LexiFlux,50 - SR_corrected-turn,50 > 0`;
4. the position-bootstrap or equal-unique-task bootstrap 95% interval has a
   strictly positive lower bound;
5. fresh exact-evidence audits pass for both seed-1 runs;
6. the worker-side launcher confirms no existing experiment, launcher lock, or
   GPU allocation over 1 GB on `1018186/1018192`.

Workers `1018223/1018195/1018194/1018193` are never logged into or modified.

## Frozen seed-2 comparison

| field | LexiFlux | corrected chronological-turn |
|---|---|---|
| worker | `1018186` | `1018192` |
| model / environment | Qwen2.5-3B-Instruct / ALFWorld | same |
| env/data/vLLM seed | `2` | `2` |
| train / validation | `16 / 128` | same |
| group / horizon | `8 / 50` | same |
| optimizer / LR / beta | AdamW / `1e-6` / `.25` | same |
| actor loss measure | corrected global optimizer-mini token mean | same |
| updates / validation cadence | `50 / 5` | same |
| process operator | exact `h*` conservative flux + complete mask | chronological-turn trajectory-mass LOO |

Two 2-update seed-2 smoke runs must first prove the seed marker, actor-measure
marker, exact-evidence schema, and collector-position input pairing. Smoke
scores are not used for selection.

## Endpoint and stopping rule

The seed-2 primary endpoint remains the paired update-50 held-out success
difference. Position and equal-unique-task bootstrap intervals, wins/losses,
length, action-set membership, exact regret, cycles, and oracle missingness are
reported without changing the decision rule.

- seed-2 difference `<= 0`: the two corrected seeds disagree; stop this
  expansion;
- seed-2 difference `> 0`: both corrected seeds point the same way, but the
  result still requires a second environment and cannot be called an
  algorithm-level claim;
- any technical or pairing failure: report technical failure, do not replace
  the seed or alter the method.

The seed-2 result is reported separately before any across-seed summary. Two
training seeds do not justify treating 256 validation rows as independent.
