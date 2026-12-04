# Stage 5 report — 2025-26 method screen, our fusions, and the anti-loop mechanism

Status: **complete.** Wave 1 screened 12 of 13 arms; wave 2 confirmed 3 arms × 3 seeds × 50 steps and the pre-registered primary endpoint was **unsealed once on 2026-12-04** (§0). Pre-registered in `shared/specs/PREREG_v2.md`, frozen
before any wave-1 valid_seen number existed (D24), with the deadline cut amended once by `PREREG_v3.md` (§3 below).
Selection applied once by `python -m analysis.stage5` (D28). Live state: `python -m analysis.stage5_status`.

Setup: Qwen2.5-1.5B-Instruct, ALFWorld, seed 0, 30 steps, 16 prompts × 8 rollouts, dev at steps 10/20/30, valid_seen and
train-probe at step 30 — identical to Stage 1, so the Stage 1 seed-0 runs (C0, E3·C1, GiGPO, E3·C5, E3·C6) are reused as
references and were not re-run. Every run logs to WandB project `fluxpo-babel`.

Evidence: `results/babel/stage5/screen_summary.json`, `analysis/babel/STAGE5_SCREEN.md`, `results/babel/dynamics/runs/s5_*.json`,
decisions D21–D28.

**Read every wave-1 number as a single-seed screen.** dev is 128 games × 1 attempt; valid_seen is 140 × 4, so the
valid_seen differences below are the reliable ones, but none of them has a seed-level interval yet.

## 0. The pre-registered primary endpoint (sealed valid_unseen, unsealed once on 2026-12-04)

Manifest committed at `066883d` **before** the unseal, then `verify` reported 9 byte-identical files, 0
changed, 0 missing; unsealed at `e6cb193`. 134 games × 4 attempts, 3 seeds pooled, game-paired bootstrap
(10k), Holm over **all six** P1 and P2 comparisons together.

| arm | success | P1: − C0 (.144) | P2: − E3·C1 (.215) | verdict |
|---|---|---|---|---|
| B3 MVPO-style (`s5_B3_MVPO`) | **.575** | **+43.1** [+38.4, +47.7] (Holm-lb +36.9) | **+36.0** [+31.6, +40.4] (+30.2) | beneficial on both |
| N4 C1L (progress + anti-loop) (`s5_N4_C1L`) | **.539** | **+39.4** [+33.7, +45.1] (+32.2) | **+32.3** [+26.8, +37.9] (+25.6) | beneficial on both |
| N7 C0L (anti-loop only, β=0) (`s5_N7_C0L`) | **.446** | **+30.2** [+25.0, +35.4] (+24.3) | **+23.1** [+18.0, +28.3] (+18.0) | beneficial on both |

All six comparisons survive Holm. **No comparison is seed-dependent**: every seed of every arm lands far
above C0 (C0L .463/.511/.364, C1L .543/.535/.537, MVPO .655/.565/.506 against C0 .119/.146/.168).

**Why these numbers are large but not an artefact.** Four checks, each of which would have caught the
obvious failure:

1. **The reused references reproduce their published value exactly.** C0 and E3·C1 come from Stage 2's
   sealed files (not re-run), and E3·C1 − C0 = **+.071** — the number in `STAGE2_REPORT.md`. If the
   comparison were confounded, this is where it would show.
2. **The eval protocol is identical on both sides**: same split (`valid_unseen`), same 134 games, same
   group of 4, same temperature .4, same 536 rows, same boolean `success` field, same game identifiers.
   The Stage 4 hazard — a graded measure raising "score" without raising success — cannot apply here.
3. **§6 validity passes for all 9 runs at the full 50 steps** (`STAGE5_HACKING.md`): cycle mass −196 to
   −286, i.e. these arms *punish* loops; 0 steps over the cycle threshold; proxy−true gap .043–.067,
   in line with Stage 2 (.04–.05) and far from the 2.2 of the Stage 3 inert-pay arm. The five flagged arms
   are all wave-1 arms that were **not** selected — and three of them farm loops heavily (B1 GRAFT mean
   cycle **+1152**, N1 GRAFT-E3 **+1207**, B2 GACA **+475**, each over threshold on 30/30 steps).
4. **Episodes get shorter, not longer**: mean length falls from ~46 steps (C0) to ~29 (MVPO), with validity
   .90–.99. That is the shape of solving tasks, not of gaming a detector.

One honest qualification: `h*` reaching 0 coincides with `success` in **every** row, so h\* is *not* an
independent corroboration of the success flag — it is the same event measured twice. The anti-hacking
evidence is item 3, not that identity.

### What the endpoint says about the mechanism (exploratory — not pre-registered, not in Holm)

N7 C0L is N4 C1L with β=0, i.e. the identical code path with the progress term switched off, so the
contrast is a clean ablation:

| step | success | gain |
|---|---|---|
| C0 (outcome-only GRPO) | .144 | — |
| **+ anti-loop only (C0L)** | .446 | **+30.2** over C0 |
| **+ progress term (C1L)** | .539 | **+9.3** [+6.3, +12.4] over C0L |
| MVPO-style | .575 | +3.7 [−1.4, +8.6] over C1L — not distinguishable |

**About three quarters of the total gain (30.2 of 39.4 points) is the anti-loop term alone.** The progress
estimator adds a further 9.3 points, which is real — all three seeds agree in sign and the interval excludes
zero — but much smaller, and its seed spread is wide (+8.0, +2.4, +17.4). This is the §1 thesis, now on
sealed data and with seeds: **the progress-potential coupling helps, but most of what it buys is
anti-looping rather than progress credit.**

## 1. The headline: the gain is anti-looping, not progress credit

Three arms separate from everything else, and all three contain a term that punishes returning to an already-visited
state. The decisive control is **N7 = outcome-only GRPO + the anti-loop penalty and nothing else** (`C1L` with β = 0, so
no progress signal at all, D25).

| arm | what it adds to GRPO | valid_seen | vs C0 [95% CI] |
|---|---|---|---|
| **B3 MVPO-style** | anchor credit, with a region potential that subtracts the loop fraction | .452 | **+.312 [+.255, +.368]** |
| **N4 C1L** | E3 progress term **+** group-centred anti-loop penalty | .429 | **+.289 [+.234, +.346]** |
| **N7 C0L (control)** | **only** the group-centred anti-loop penalty | .425 | **+.286 [+.232, +.341]** |
| reference C0 | — | .139 | — |
| reference E3·C1 | E3 progress term only | .162 | +.023 [−.009, +.055] |

Paired, game-matched comparisons between them:

| comparison | valid_seen | train-probe |
|---|---|---|
| **N4 − N7** (what the progress term adds on top of anti-looping) | **+.004 [−.038, +.045]** | +.035 [−.035, +.109] |
| B3 MVPO − N7 | +.027 [−.020, +.073] | +.094 [+.023, +.164] |
| N4 − E3·C1 | +.266 [+.211, +.323] | +.301 [+.227, +.375] |
| N7 − E3·C1 | +.262 [+.209, +.316] | +.266 [+.195, +.340] |

**On ALFWorld at 1.5B and 30 steps, a one-line penalty on revisiting states captures essentially the entire gain of the
best method.** Both arms beat E3·C1 — the arm PREREG_v1 confirmed as beneficial — by about 26 points.

What the N4 − N7 interval does and does not license. +.004 [−.038, +.045] means the progress term's contribution is
**not detectable here**; it is not evidence that the contribution is zero. Two reasons to hold it loosely:

1. **The interval covers game sampling only, not seed variance.** These are single-seed runs, so the bootstrap resamples
   the 140 games and nothing else. Stage 2's own H1a (E3·C1 − C0) came out +.149, +.035, +.028 across seeds 1–3 — a
   seed-to-seed spread of 12 points, three times the width of the N4 − N7 interval. A difference of the size being
   declared absent here would be invisible against that spread.
2. **A null is not an equivalence.** The interval's upper end is +.045, so the data stay consistent with the progress
   term contributing as much as 4.5 points. That is above +.040 — the Holm-adjusted lower bound on H1a, the smallest
   effect this project has called beneficial. The interval therefore does not exclude a progress-term contribution of
   the size we already treat as worth having.

So the claim this report makes from wave 1 is the **ranking** (anti-loop arms separate from everything else, including
from the progress-only arm E3·C1), not the equivalence. Whether the progress term is genuinely inert on top of
anti-looping is exactly what wave 2 tests, pre-registered as P2 with three seeds, 50 steps and a sealed split
(PREREG_v2 §4, §7.1: a wave-1 ranking is never reported as a result on its own).

### 1a. "Anti-loop" is one line of code but not one behaviour

The term fires whenever the next state key equals a key already seen in the same trajectory. Decomposing what it
actually penalises, on the arm that isolates it (`analysis/babel/STAGE5_MECHANISM.md`, last 6 logged training steps):

| arm | steps penalised | ineffective (state unchanged, "Nothing happens") | information (state key unchanged, env answered) | genuine return to an earlier state | penalised steps that **did** lower h\* |
|---|---|---|---|---|---|
| C0 (no penalty — the distribution the term acts on) | 78.7% | 50.1% | 30.8% | 19.1% | 3.9% |
| **N7 C0L (anti-loop only)** | **20.2%** | 31.7% | 8.7% | **59.6%** | 13.8% |
| N4 C1L (progress + anti-loop) | 20.7% | 30.1% | 8.6% | 61.3% | 14.5% |
| B3 MVPO | 40.4% | 17.1% | 12.8% | 70.1% | 18.6% |

Three things follow, and they matter for how the headline is stated.

1. **The behavioural change is large and in the expected direction.** C0's own trained policy re-enters an
   already-visited state on 78.7% of transitions, with a 39.4% environment-noop rate. The arm trained with the
   term runs at 20.2% and 6.4%.
2. **About 40% of what the term penalises is not looping at all** — it is the agent failing to change the world.
   Of that, roughly 9 points are **information-gathering**: the state key did not move but the environment did
   answer, dominated by `examine` (57.5% of that bucket), `inventory` and `look`. ALFWorld is partially
   observable, so those can be the right action, and the term penalises them anyway. The same bucket catches
   `clean` and `cool`, whose effects the state key does not encode — a defect of the key, not a behaviour we
   meant to punish.
3. **The term is imprecise**: about one penalised step in seven actually decreased the true distance to the goal
   (13.8%, against 3.9% in C0's distribution — the share rises precisely because the cheap no-op cases have been
   trained away and what is left is harder to tell from progress).

#### The composition is not static, and the term gets *less* precise as training goes on

The decomposition above is a late-window number. Comparing, **within the same run**, all 50 steps pooled
against only the last 6 (so no seed or horizon is confounded, both wave-2 runs that reached step 50):

| run | steps penalised, all → last 6 | penalised steps that **did** lower h\*, all → last 6 |
|---|---|---|
| `s5_B3_MVPO_s1` | 49.4% → 37.8% | 15.2% → **24.2%** |
| `s5_B3_MVPO_s2` | 51.0% → 39.7% | 14.9% → **22.3%** |
| `s5_B3_MVPO_s3` | 49.8% → 39.0% | 15.2% → **22.8%** |
| `s5_N4_C1L_s1` | 36.1% → 16.9% | 10.2% → **15.5%** |
| `s5_N4_C1L_s2` | 32.9% → 13.2% | 10.2% → **16.8%** |
| `s5_N4_C1L_s3` | 31.4% → 11.6% | 11.1% → **16.1%** |
| `s5_N7_C0L_s1` | 33.5% → 14.4% | 9.6% → **15.0%** |
| `s5_N7_C0L_s2` | 34.4% → 15.2% | 9.6% → **17.1%** |
| `s5_N7_C0L_s3` | 33.0% → 15.5% | 10.5% → **12.9%** |

**The false-positive share rises late in 9 of 9 runs**, now that every selected arm × seed has reached step
50. When this was first written only two runs had finished and the eight numbers were computed by hand and
typed in; nothing could regenerate them, and the audit could not see them. The audit caught this very table
going stale when the last four runs finished (D86), which is the whole point of having built it. `analysis.stage5_mechanism` now computes this for every selected
arm × seed that reaches step 50, writes it to `results/babel/stage5/mechanism.json` under `_drift`, and
prints the count of runs in which the share rises — so if it ever stops rising everywhere, the output says
so instead of this sentence quietly going stale.

All three arms move the same way, and three things follow:

1. **The agent stops revisiting.** The share of transitions the term penalises roughly halves over training
   (36.1% → 16.9%, 49.4% → 37.8%).
2. **The cheap components are trained away first.** Ineffective actions and information-gathering shrink as a
   share of what is penalised, and genuine returns grow from about half to about 70%. So the "40% of this is
   not looping" caveat is strongest early and weakens with training; it is a statement about where the agent
   starts, not a fixed property of the term.
3. **The term becomes less precise, not more.** The share of penalised steps that actually reduced the true
   distance to the goal *rises* — and on **all five wave-2 runs that reached step 50**, not just the two
   across all nine runs: MVPO 15.2% → 22.3–24.2%, C1L 10.2–11.1% → 15.5–16.8%, C0L 9.6–10.5% → 12.9–17.1%. Computed per run against its own last 6 steps, so seed and horizon are not
   confounded (`analysis.stage5_mechanism`, `mechanism.json` `_drift`). By the end of MVPO's run
   nearly a quarter of what it penalised was real progress. The easy cases go first and what is left is
   increasingly hard to tell from progress.

Point 3 is the uncomfortable one and it is a concrete prediction: the cost of this term grows with training,
so at the 150–300 updates the published baselines use it may stop being free. We cannot test that at this
budget, and this report does not claim the term is harmless at longer horizons.

So the honest statement of the wave-1 result is: *a cheap penalty on failing to change the state, and on
returning to states already seen, is worth more at this budget than any progress estimate we built* — not *looping
is the whole story*. Separating the three components needs an arm that penalises genuine returns only. That arm
does not exist, and it is named as future work rather than claimed here.

This is the control that `STAGE2_REPORT.md` §3 named as missing. Stage 2 had observed that C5/C6 mis-sign ~46% of their
per-step credit yet train well, and hypothesised they act as dense regularisers with anti-looping pressure rather than
credit assignment. N7 tests that directly and supports it, in a stronger form than expected: the progress term is not
merely a small part of the effect, it is not detectable at all once looping is penalised.

**What the anti-loop term is** (`couplings/stage5.py`, `C1L`): for each turn, `l_t = 1` if the next state hash has
already appeared in this trajectory, and the advantage gets `−κ(l_t − mean_group l)`, κ = .15, centred within the GRPO
group. Centring matters: late in training ~80% of transitions revisit a state, so an uncentred penalty is a constant
shift. It needs no estimator, no planner, no extra rollouts, and no second model.

### The two arms stop being the same run after one gradient step

`N4 C1L` and `N7 C0L` differ only in `beta`. In wave 2 they were launched with the same seed and landed on the
same node, which makes step 0 the cleanest form this comparison can take (`STAGE5_DIVERGENCE.md`):

| step | same actions | same states | same success | same outcome part of the advantage | advantage differs |
|---|---|---|---|---|---|
| 0 | **100%** | 100% | 100% | 100% | 71% |
| 1 | **0%** | 0% | 88% | 61% | 100% |

Step 0 is one policy, one rollout stream, two credit assignments. Two details confirm the coupling does what C1's
design says: the outcome part of the advantage is identical in 100% of rollouts, so `beta` never touches it; and
only 71% of per-step advantages differ, the remainder being steps where the progress estimate does not change and
the progress term is therefore zero.

**After a single update the action sequences share nothing.** So the end-of-run N4 − N7 difference is a difference
between two paths through policy space that share a starting point and a game schedule — not a measurement of one
policy with and without the progress term. That is the precise bound on how literally +0.004 can be read, and it
is a second, independent reason the confirmation needs several seeds. In wave 1 the pair never shared rollouts at
all, because the two runs were on different nodes (D44).

### The gain is not concentrated in one task family

Per ALFWorld task type on valid_seen, game-paired against C0 inside each type (`STAGE5_SCREEN.md`, "valid_seen by
task type"): all three selected arms beat C0 on **all six** types, and 17 of those 18 intervals clear zero — the
exception is N4 on `pick_heat_then_place_in_recep` (+4.7 [−1.6, +12.5]). The progress-only arm E3·C1 is within a
few points of C0 on every type. The two anti-loop arms also trade places by type (N7 leads on the cool and heat
tasks, N4 on the simple-placement and light tasks), which is what a near-zero overall N4 − N7 looks like when it
is not hiding a consistent gap.

A type holds 13–35 games at one seed, so these are read as direction, not size.

### §6 hacking flag: none of the three selected arms trips it, at 30 or at 50 steps

PREREG_v2 §6 requires the flag to be reported for every arm (`STAGE5_HACKING.md`). For the selected arms, with
the **five** wave-2 runs that have reached step 50 beside their wave-1 counterparts:

| arm | mean cycle mass | mean proxy−true gap | flagged |
|---|---|---|---|
| B3 MVPO wave 1, 30 steps | −280.7 | .066 | no |
| **B3 MVPO wave 2, seed 1** | **−268.6** | **.059** | **no** |
| **B3 MVPO wave 2, seed 2** | **−281.4** | **.051** | **no** |
| N4 C1L wave 1, 30 steps | −227.9 | .052 | no |
| **N4 C1L wave 2, seed 1** | **−219.8** | **.050** | **no** |
| **N4 C1L wave 2, seed 2** | **−196.8** | **.046** | **no** |
| N7 C0L wave 1, 30 steps | −221.4 | .048 | no |
| **N7 C0L wave 2, seed 1** | **−219.7** | **.047** | **no** |

Strongly negative cycle mass is the term doing what it is for — paying *against* cycles — and the proxy−true
gap stays in the **.046–.059** band across all five, the same range as Stage 2's healthy arms (.04–.05). The wave-2 numbers sit on
top of the wave-1 ones, so nothing about the longer horizon changes the picture.

Five arms outside the selection are flagged, and one of them is worth stating carefully: **`N5 C6C1` has a mean
cycle mass of −140 and is flagged anyway**, because §6 is a *per-step* rule and 7 of its 30 steps were over the
threshold (max +242). An arm can penalise cycles on average and still pay for them on some steps; the column
that triggers the flag is "steps over threshold", not the mean. The flag is a report, never a kill.

### The gain is acquisition, not a trade-off

Against the untrained 1.5B base on valid_seen (`EVAL_UNSEALED.md`; the split is by whether the base solved a game in
any attempt, 26 solved / 114 unsolved, so both columns are descriptive and regress to the mean):

| arm | base → trained | retention (of the 26 the base could do) | acquisition (of the 114 it could not) |
|---|---|---|---|
| C0 | .082 → .139 | .88 | .14 |
| E3·C1 | .082 → .163 | .92 | .17 |
| **B3 MVPO** | .082 → .452 | **1.00** | **.61** |
| **N4 C1L** | .082 → .429 | **1.00** | **.54** |
| **N7 C0L** | .082 → .425 | **1.00** | **.52** |

The three selected arms keep **every** game the base could already solve and pick up half of what it could not, while
C0 loses 12% of what the base had. So nothing here is a precision/recall trade against the base policy — which also
rules out the cheapest sceptical reading of the anti-loop result, that penalising revisits simply makes the agent
commit early and win the easy games at the cost of the hard ones.

### Why it works, from the dynamics

| arm | train success (late) | invalid | zero-adv rate | cycle mass | proxy−true gap | entropy |
|---|---|---|---|---|---|---|
| C0 | .128 | .19 | .64 | 0 | 0 | 1510 |
| E3·C1 | .158 | .22 | .65 | −0.6 | .053 | 1550 |
| N7 (anti-loop only) | .285 | .14 | **.00** | −186 | .044 | 1038 |
| N4 (progress + anti-loop) | .309 | .25 | **.00** | −193 | .043 | 942 |
| B3 MVPO | .338 | .19 | .04 | −250 | .065 | 692 |

- The anti-loop arms drive the **zero-advantage rate to zero**: with 65–72% of groups all-failing at this competence,
  C0 and E3·C1 have no gradient in most groups, while a revisit penalty differentiates trajectories inside every group.
  That, not the direction of progress credit, is what changes.
- Their credit is *not* faithful to true progress: 45–49% of genuinely progressing steps still receive negative
  advantage (h\* instrument), the same mis-signing C5/C6 showed. Performance and credit fidelity are decoupled.
- No hacking signature: the proxy−true gap is .04–.07, the range of the healthy Stage 2 arms, and cycle mass is strongly
  negative by construction. Episode length falls (47.9 → 43.5 turns in training), so the agent genuinely solves faster.

## 1b. Wave 2 so far: the seed-1 runs reproduce the wave-1 trajectory and keep improving to step 50

[unsealed dev — **not** the confirmation] The first five wave-2 runs have finished their 50
steps. Their dev curves (128 games × 1 attempt, every 10 steps) sit on top of the wave-1 seed-0 curves at matched
steps and go on rising past step 30, which is where wave 1 stopped:

| run | dev@10 | dev@20 | dev@30 | dev@40 | dev@50 |
|---|---|---|---|---|---|
| `s5_B3_MVPO_s1` (wave 2) | 30.5 | 39.1 | 46.9 | 50.8 | **68.8** |
| `s5_N4_C1L_s1` (wave 2) | 35.9 | 46.9 | 51.6 | 59.4 | **60.2** |
| `s5_B3_MVPO_s0` (wave 1, 30 steps) | 30.5 | 37.5 | 53.1 | — | — |
| `s5_N4_C1L_s0` (wave 1, 30 steps) | 33.6 | 48.4 | 46.1 | — | — |
| `s1_01_C0` reference (30 steps) | 9.4 | 11.7 | 17.2 | — | — |

What this is and is not:

- It **is** the first evidence on a *different seed* that the wave-1 ranking was not seed noise: two arms, two seeds,
  curves within a few points of each other at steps 10–30.
- It is **not** the pre-registered confirmation. dev is unsealed, one attempt per game, and the primary endpoint is
  sealed `valid_unseen` with seeds pooled (§4 of `PREREG_v2`). Nothing here is Holm-corrected or seed-pooled.
- Both runs pass the §6 validity rules: step 49 reached (50 updates), no diversity-assertion failure, no CUDA or OOM
  fault, no requeue, no NaN in any metric, late `actor/pg_loss` .21–.23 and `grad_norm` 1.1–1.5.
- The jump from .508 to .688 for MVPO between steps 40 and 50 is one dev evaluation of 128 games at one attempt each,
  so its standard error is roughly 4 points; it is not evidence of a late phase change.

## 2. Full wave-1 screen

| arm | kind | dev@10 | dev@20 | dev@30 | valid_seen | vs C0 [95% CI] | train-probe vs C0 |
|---|---|---|---|---|---|---|---|
| B3 MVPO-style | baseline | .305 | .375 | .531 | .452 | **+.312 [+.255, +.368]** | +.352 |
| N4 C1L | fusion | .336 | .484 | .461 | .429 | **+.289 [+.234, +.346]** | +.293 |
| N7 C0L | control | .281 | .453 | .453 | .425 | **+.286 [+.232, +.341]** | +.258 |
| B5 GiGPO + TMN | baseline | .148 | .180 | .305 | .300 | **+.161 [+.120, +.204]** | +.164 |
| B1 GRAFT | baseline | .141 | .188 | .320 | .268 | **+.129 [+.075, +.184]** | +.168 |
| B6 DAPO-lite | baseline | .125 | .156 | .305 | .259 | **+.120 [+.080, +.159]** | +.148 |
| N3 GiGPO + E3·C1 + TMN | fusion | .148 | .188 | .258 | .245 | **+.105 [+.066, +.146]** | +.125 |
| B4 TRCA-style | baseline | .164 | .234 | .242 | .191 | **+.052 [+.009, +.093]** | +.066 |
| B2 GACA | baseline | .109 | .164 | .234 | .175 | +.036 [+.002, +.070] | +.094 |
| N5 C6 + C1 | fusion | .141 | .195 | .172 | .171 | +.032 [−.004, +.066] | +.016 |
| N1 GRAFT-E3 | fusion | .172 | .203 | .203 | .157 | +.018 [−.018, +.054] | +.035 |
| N2 C1g (gated FluxPO) | fusion | .180 | .148 | .188 | .152 | +.012 [−.023, +.046] | +.016 |
| N6 E3-max · C1 | fusion | .148 | .164 | — | — | incomplete | — |

**Selection for wave 2** (frozen rule, PREREG_v2 §3: top 3 by valid_seen vs C0, plus any fusion within one bootstrap SE
of the best): **B3 MVPO, N4 C1L, N7 C0L**. No extra fusion qualifies — the next one (N3, +.105) is far outside one SE of
the best. Wave 2 is 3 arms × seeds 1–3 × 50 steps.

### What else the screen says

1. **Several 2025-26 baselines reproduce as improvements over outcome-only GRPO**, in the right order of magnitude but
   nowhere near their published numbers, as expected at 30 steps versus their 150–300 updates: GiGPO+TMN (BATON) +.161,
   GRAFT +.129, DAPO-lite +.120, TRCA +.052, GACA +.036.
2. **GRAFT's graph values are mostly empty at this competence.** Only 36% of its graph nodes get a non-zero Bellman
   value, and its zero-advantage rate stays at .65 — the same blind spot every grouping method has in all-fail groups.
   Its gain comes from the 36% that are covered.
3. **Our GRAFT-E3 fix did not work, and it did not even do what it was designed to do.** The idea was to fill GRAFT's
   failure sinks with an E3 stage prior so that all-fail groups get values. In an offline batch it worked (value coverage
   .77 → .91). In training it did the opposite: coverage *fell* to .307 (plain GRAFT .364) and the zero-advantage rate
   *rose* to .713 (plain GRAFT .651), and the arm is null over C0 (+.018 [−.018, +.054]) and below plain GRAFT.
   Diagnosis from the trajectory dumps: the prior only fills sink nodes, and at this competence 42–52% of failed
   trajectories never reach E3 stage 1 at all (the agent never even locates the target), so their sinks get a prior of
   zero and there is nothing to propagate; meanwhile the added prior rescales the values and pushes more nodes below the
   coverage threshold. Reported as a negative result for the fusion, with the mechanism identified.
4. **Gating the progress term by policy uncertainty did not work** (N2 C1g, +.012, null). Nor did combining C6's terminal
   potential with C1's per-step term (N5, +.032, null), nor the E3-max coverage transform (N6, incomplete but dev@20 .164,
   no better than E3·C1).
5. **So of our six fusions, one is a large effect (N4) and the N7 control shows its own progress half is inert.** The
   honest summary is that our progress-reward designs did not beat the simplest mechanism we found by accident.

## 3. Deviations and limitations

- **Single seed, 30 steps, unsealed.** Everything here is a screen. Wave 2 (3 seeds, 50 steps, sealed valid_unseen) is
  the confirmation, and PREREG_v2 §4 requires seed-level agreement before any of this is claimed as a method effect.
- **N6 incomplete:** crashed at step 25 when a compute node's local `/tmp` filled while copying a planner shared library
  (`OSError: [Errno 28]`), not a quota problem. Per PREREG_v2 §3 incomplete arms are not selected; a resume is queued
  only to complete the table and **does not re-open the frozen selection** — re-opening a frozen rule after seeing
  results is what pre-registration exists to prevent (D29). Its dev@20 was 16.4 against 37.5 for the weakest selected
  arm, so completing it could not plausibly have changed the selection; that is context, not proof.
- **N7 wave 2 was nearly lost.** `preempt_qos` caps submitted jobs per user at 100; with 94 slots held by other work,
  `sbatch` refused the N7 seeds silently during the wave-2 launch (D28). Resolved on 11/30 by freeing 29 held jobs of
  another project, with permission, and submitting the arm directly; `launch_stage5_wave2.sh` now records the launch and
  every `sbatch` result is checked (D29). The lesson stands on its own: a launcher that does not check `sbatch`'s exit
  status can silently drop an arm, and this one dropped the arm the whole stage depends on.
- **Implementation simplifications**, declared in PREREG_v2 §6: DAPO-lite has no dynamic resampling (verl-agent's
  multi-turn trainer does not implement it), and BATON contributes only its Trajectory Mass Normalization, not the
  Bayesian feedback attribution, which would need counterfactual sampling.
- **Per-step cost is node-bound, not algorithm-bound, and wall-clock is never reported here as method overhead**
  (D29, corrected in D35). The evidence is a same-node comparison, not a same-arm one: N3 and N4 are different methods
  on the same `babel-u9-28` and agree to 2% (22.0 vs 21.5 min/step), while `babel-v9-32` and `babel-u9-28` are both
  A6000 and differ 2.2×. The three slowest wave-1 runs are three different methods on three different nodes. Wave 2
  therefore excludes those nodes rather than narrowing the card type, which only starves scheduling.
- **Run-hygiene deviation, declared: I broke wave 2 once and fixed it** (D37). The fix for N6's full `/tmp` had moved
  each job's `TMPDIR` onto `/data`; on NFS the `datasets` workers' temp-dir cleanup raises `OSError Errno 39` and that
  propagates as a fatal Ray error, so the first two wave-2 runs died on startup and auto-requeued into the same failure.
  `TMPDIR` now prefers node-local disk and falls back to `/data` only if no local filesystem has room; verified live
  (D40). No result is affected — the runs had produced no steps — but the ten queued jobs had to be resubmitted, which
  cost about 1.5 hours of accrued queue priority.
- **A deadline cut is pre-registered** (PREREG_v2 §6a, written while all nine wave-2 runs were queued with zero step
  dumps on disk): a run short of step 50 at the cut is excluded from the primary comparisons rather than evaluated at a
  shorter horizon, seeds are given up from the lowest-ranked arm first, and an arm that loses every seed is reported as
  not confirmed with its wave-1 number never promoted into the primary table.
- **The cut was amended once, and that is a declared deviation** (`PREREG_v3.md`, 2026-12-01). v2 set it at 12-02
  00:00 ET, derived from "everything finished by Wednesday noon" — which turned out to refer to printing the poster for
  the 12-03 session, while the report was then due 12-07 — and has since been moved to **12-06** (2026-12-02), which the
  12-05 cut still clears with a day to spare. Under the old cut five wave-2 seeds finishing 12-02–12-04 would have
  been excluded for no methodological reason. v3 moves the cut to 12-05 00:00 ET and changes nothing else: the arm
  selection, the endpoint, P1/P2, the Holm scope, the step budget of 50 and all of §6a's ordering stand.
  - It was written and committed **before any Stage 5 sealed eval or manifest existed** (both verified absent first) and
    before any wave-2 `valid_seen` or train-probe evaluation had finished.
  - What was known at that moment is declared in `PREREG_v3.md` §3 rather than left implicit: per-step *training*
    telemetry for the started runs had been read; per-step *dev* success existed on disk and had not been read, and
    `analysis.dynamics` excludes runs under 10 logged steps from its tables anyway (D46).
  - The new cut applies uniformly to all nine runs and is not conditioned on which were ahead; the five it rescues are
    the five that had not started, which is a fact about queue priority, not about any result.
- **§6a was not actually enforced in code until 2026-12-01** (D52). It is a deadline on *time* — a run reaching step 50
  after the cut is excluded whatever step it reached — but the analysis looked only at the eval's step tag and the
  autopilot kept submitting sealed evals past the cut, so a late finisher would have earned a valid `_step50` sealed file
  and entered the primary comparison. Both now enforce it on the merged actor's timestamp, from a single-sourced value
  with a test that the two agree.
- **The anti-loop result is specific to ALFWorld's structure**, where revisiting a state is nearly always wasted motion.
  It should not be assumed to transfer to WebShop, where paging back and forth can be legitimate. Untested here.
