# FluxPO on Babel — final report

**Status (2026-12-04 ET): every pre-registered endpoint in this project is now unsealed and reported.** PREREG_v1's (Stages 1–3) were unsealed on 2026-11-26 and 11-28; PREREG_v2's (Stage 5 wave 2) was unsealed once on 2026-12-04 — manifest `066883d` committed first, `verify` clean, unsealing `e6cb193`. Live state:
`python -m analysis.stage5_status`; the steps to finish are in `STAGE5_FINISH_RUNBOOK.md`.
- **Final:** Stages 0–4. The Stage 2 primary endpoint (sealed valid_unseen, 6 arms × 3 seeds, 50 steps) was unsealed per PREREG_v1 §5: manifest `2168c67`, unsealing `f8fde10`.
- **Secondary Stage 2 arms unsealed** on 2026-11-28 with a second manifest (`45bebf5`), including the E1~shuffle placebo the "signal content effective" rule needs. That rule is **met** (`STAGE2_REPORT.md` §4).
- **Cancelled (D20)** to free GPUs for the Stage 5 method screen: the 3B confirmation and WebShop seed 1.
- **Stage 5** (2025-26 method screen plus our fusions): wave 1 finished 2026-11-29; wave 2 (3 selected arms × 3 seeds × 50 steps) **complete**, all nine runs at step 50, sealed endpoint unsealed and reported in Headline 1. §6 validity passes for all nine.
- **Scope:** all numbers are Babel runs (Qwen2.5-1.5B-Instruct; 3B only in the Stage 0 replication).

Notation and conventions:
- Estimator·coupling(strength). C0 = outcome-only GRPO.
- Intervals are 95% game-paired bootstrap (10k). "Seed-level" = separate training seeds.
- [unverified] = single seed, or not confirmed by the pre-registered endpoint.

Reports (in `analysis/babel/`):

| | files |
|---|---|
| stage reports | `STAGE0_REPORT.md`, `STAGE1_REPORT.md`, `STAGE2_REPORT.md`, `STAGE3_REPORT.md`, `STAGE4_REPORT.md` |
| Stage 2 tables | `STAGE2_TABLES.md`, `STAGE2_SECONDARY.md` |
| dynamics and evals | `DYNAMICS_s{1,2,3,4}.md`, `EVAL_UNSEALED.md` |
| process | `RUN_HYGIENE.md` (Stages 1–4 and a separate Stage 5 section), `DECISIONS.md` (D1–D77; two numbers were used twice by concurrent sessions and are annotated D20b / D34b) |

## Headline 1 (Stage 5, sealed, 3 seeds, confirmed): most of the gain is a cheap penalty on not changing the state — but the progress term is **not** free of contribution

A control arm that adds **only** a penalty for revisiting an already-visited state to outcome-only GRPO — no progress
signal of any kind — captures about **three quarters** of the best method's gain. The progress term on top adds a
further, smaller amount that **is** measurable once there are three seeds and a sealed split.

**The pre-registered confirmation (sealed `valid_unseen`, 134 games × 4, 3 seeds pooled, Holm over all 6
comparisons; manifest `066883d` committed before the unseal, unsealed at `e6cb193`):**

| arm | success | vs C0 (.144) | vs E3·C1 (.215) |
|---|---|---|---|
| MVPO-style (`s5_B3_MVPO`) | **.575** | **+.431 [+.384, +.477]** Holm-lb **+.369** | **+.360 [+.316, +.404]** Holm-lb **+.302** |
| C1L: E3 progress **+** anti-loop (`s5_N4_C1L`) | **.539** | **+.394 [+.337, +.451]** Holm-lb **+.322** | **+.323 [+.268, +.379]** Holm-lb **+.256** |
| **C0L (control): anti-loop only (β=0)** (`s5_N7_C0L`) | **.446** | **+.302 [+.250, +.354]** Holm-lb **+.243** | **+.231 [+.180, +.283]** Holm-lb **+.180** |

Holm-lb is the Holm-adjusted lower bound — the quantity the pre-registration decides on, not the nominal interval. All six survive Holm; none is seed-dependent (every seed of every arm is far above C0). §6 validity passes for
all nine runs at 50 steps. The decomposition, **exploratory** because it is not one of the pre-registered
comparisons:

| step | success | gain |
|---|---|---|
| C0 → **anti-loop only** | .144 → .446 | **+.302** |
| anti-loop → **+ progress term** | .446 → .539 | **+.093 [+.063, +.124]** |
| C1L → MVPO-style | .539 → .575 | +.037 [−.014, +.086] — not distinguishable |

**Wave 1's "adds nothing measurable" did not survive.** On one seed at 30 steps the progress term's
contribution was +.004 [−.038, +.045]; on three seeds at 50 steps on the sealed split it is **+.093 [+.063,
+.124]**, with all three seeds agreeing in sign (+.080, +.024, +.174). The wave-1 caveat below was therefore
right to refuse the equivalence reading, and PREREG_v2 §7.1's ban on reporting a wave-1 ranking as a result
is what kept the wrong conclusion out of this report. The seed spread (+.024 to +.174) is wide, so the size
of the progress term's contribution is much less certain than its existence.

### Wave 1, for the record (single seed, 30 steps, unsealed — superseded by the table above)

| arm | valid_seen | vs C0 [95% CI] |
|---|---|---|
| MVPO-style (anchor credit with a loop-fraction penalty) | .452 | **+.312 [+.255, +.368]** |
| C1L: E3 progress **+** anti-loop | .429 | **+.289 [+.234, +.346]** |
| **C0L (control): anti-loop only, no progress signal** | .425 | **+.286 [+.232, +.341]** |
| E3·C1 (the arm PREREG_v1 confirmed) | .162 | +.023 [−.009, +.055] |
| **C1L − C0L: what the progress term adds** | | **+.004 [−.038, +.045]** |

Single seed, 30 steps, unsealed. Superseded by the sealed confirmation above; kept because the difference between the two is itself the finding. `STAGE5_REPORT.md` §0 and §1.

**What the last row does not say.** +.004 [−.038, +.045] means the progress term's contribution is not detectable at
this budget — not that it is zero. The interval resamples the 140 games and nothing else, so it carries no seed
variance, and Stage 2's seed-level spread on a comparable contrast was 12 points (+.149, +.035, +.028), three times its
width. The wave-1 claim is therefore the **ranking** — arms with an anti-loop term separate from everything else,
including from the progress-only arm E3·C1 — and not the equivalence. PREREG_v2 §7.1 forbids reporting a wave-1
ranking as a result on its own; the pre-registered test of the equivalence is wave 2's P2.

**And "anti-loop" is not one behaviour.** Decomposing what the term penalises on the arm that isolates it: 59.6%
is a genuine return to an earlier state, 31.7% is the agent failing to change the world at all ("Nothing
happens"), and 8.7% is information-gathering — the state key did not move but the environment answered, mostly
`examine`, `inventory` and `look`, which under partial observability can be the correct action. One penalised
step in seven actually lowered the true distance to the goal. The claim is therefore *a cheap penalty on not
changing the state, and on revisiting states, beats every progress estimate we built at this budget*, not
*looping is the whole story*. Sizes and action breakdown: `STAGE5_MECHANISM.md`. That is why the heading above
says "not changing the state" rather than "anti-looping": the term's own name overstates what it does.

**Three further qualifications, all from this study's own data.**

- **The composition shifts over training, and the term gets *less* precise.** Within a single 50-step run, the
  share of penalised steps that genuinely lowered the true distance to the goal *rises*, and it does so on
  **every one of the nine wave-2 runs** — MVPO 15.2% → 22.3–24.2%, C1L 10.2–11.1% → 15.5–16.8%, C0L
  9.6–10.5% → 12.9–17.1% (per-run table in `STAGE5_REPORT §1a`), comparing all logged steps against the last 6 of
  the same run so neither seed nor horizon is confounded (`analysis.stage5_mechanism`,
  `results/babel/stage5/mechanism.json` `_drift`). The cheap mistakes are trained away
  first and what remains is harder to tell from progress. So the term's cost grows with training, and we cannot
  say it stays free at the 150–300 updates the published baselines use (`STAGE5_REPORT §1a`).
- **The two arms stop being the same run after one gradient step.** In wave 2 they start from identical rollouts
  (same node, same seed: 100% identical actions and states at step 0, with only the advantage differing), and by
  step 1 share none. So any end-of-run difference between them compares two paths through policy space, not one
  policy with and without a term (`STAGE5_DIVERGENCE.md`).
- **Further seeds reproduce the ranking, with the matched-step spread stated rather than waved at.** Dev
  success (unsealed), wave-1 seed 0 against wave-2 seed 1 at matched steps:

  | arm | @10 | @20 | @30 | difference at 10 / 20 / 30 |
  |---|---|---|---|---|
  | MVPO-style | .305 → .305 | .375 → .391 | .531 → .469 | 0 / +1.6 / **−6.2** |
  | C1L (progress + anti-loop) | .336 → .359 | .484 → .469 | .461 → .516 | +2.3 / −1.5 / **+5.5** |
  | C0L (anti-loop only) | .281 → .320 | .453 → .438 | .453 → .469 | +3.9 / −1.5 / +1.6 |

  An earlier draft said "within a few points"; the largest matched-step gap is **6.2 points**, which is more
  than that phrase implies. What does hold is the **ranking**: all three arms sit far above C0's **.172** at
  step 30 (.469–.516), the gap that matters here is ~30 points, and a third seed tracks too — MVPO's seed 2
  reads .375 at step 20 against wave-1's .375. By step 50 the two arms with a dev point there reach **.688**
  and **.602**. Unsealed dev, not the confirmation (`STAGE5_REPORT §1b`).
- **No selected arm trips the §6 hacking flag**, re-checked on current extracts for all five runs that have
  reached step 50: cycle mass −197 to −286 and the proxy−true gap **.046–.059**. The flag does fire, on five
  wave-1 arms that were *not* selected (GRAFT +1152, GRAFT-E3 +1207, GACA +475 mean cycle mass), so it is not
  a dead check. An earlier draft gave the band as .05–.07; the .07 came from `B3_MVPO_s3`, which is at step 11
  and unfinished — the finished runs are tighter, and the gap does not drift upward with training
  (`STAGE5_HACKING.md`).

## Headline 2 (pre-registered primary endpoint, sealed valid_unseen, seeds 1–3 pooled)

| | comparison | diff [95% CI] | Holm lower bound | seed-level | verdict |
|---|---|---|---|---|---|
| H1a | E3·C1 − C0 | **+.071 [+.046, +.096]** | +.040 | +.149, +.035, +.028 | beneficial |
| H1b | E3·C1 − E3~shuffle·C1 | **+.094 [+.067, +.121]** | +.063 | +.170, +.056, +.056 | beneficial |
| — | "signal content effective" (H1b and vs E1~shuffle, same adjusted level) | lower bounds +.063 and +.040 | | | **met** (E1~shuffle on seeds 1–2, D20) |
| H2 | E3·C1 − best baseline E3·C6(.25) | −.011 [−.034, +.013] | −.034 | +.097, −.086, −.043 | null |

Pooled success: C0 .144, E3·C1 .215, E3~shuffle .121, E3·C6(.25) .226.
H1b is positive on every seed; H1a is driven mostly by seed 1. Source: `results/babel/stage2/primary_endpoint.json`, `STAGE2_REPORT.md` §1.

## Headline 3. What a usable progress reward needs — two properties, and accuracy is not one of them

The pieces of this are in Q1 and Q3; this is the synthesis, because it is the only conclusion here that tells
someone what to build. It comes from injecting errors into the **exact** planner, so the estimator is held fixed
and only the error structure varies.

| injected into exact E1 | precision | recall | gain vs C0 (valid_seen) | cycle mass | proxy−true gap |
|---|---|---|---|---|---|
| nothing (exact) | 1.00 | 1.00 | +.045 [+.011, +.080] | 1.1 | 0 |
| 30% false positives on **backward** steps | .82 | 1.00 | +.066 [+.027, +.107] | 16.5 | .37 |
| 30% false positives on **inert** steps | .21 | 1.00 | −.014 [−.045, +.016] | **72.2** | **2.22** |
| misses 75% of progress | 1.00 | .24 | −.021 [−.057, +.013] | −12.4 | −0.41 |
| sign flipped (.95/.25) | .94 | .25 | −.025 [−.057, +.005] | −13.1 | −0.39 |
| shuffled placebo (density and coupling held fixed) | .13 | .13 | **−.043 [−.079, −.007]** | 4.7 | 0 |

**1. The signal must point somewhere real.** The shuffle placebo keeps the estimator's density and its coupling
and permutes only what it points at — and it loses to having no progress signal at all. Every signal whose
**outcome-controlled partial correlation** with the planner's true distance-to-goal — the Stage 0 measure Q1 reports with intervals — is below about .3 either does nothing or hurts. We name the quantity rather than calling it "agreement", because this very section argues that the choice of metric decides the ranking, and a vague word for one's own metric is the first way that argument goes wrong.

**2. It must never pay for steps where nothing happens.** Two false-positive rates of the *same size* have
opposite consequences: over-paying genuinely backward steps is tolerated, while the same rate on inert steps
produces cycle mass 72 and a proxy−true gap of 2.2 — an order of magnitude past anything else we ran — with no
gain. Backward steps are rare in ALFWorld, so a 30% back-pay adds little wrong signal, and undoing progress is
self-limiting because the agent has to redo it; paying for standing still is neither.

**3. Accuracy is not a third requirement, in this range — and that is measured, not read off a scatter.**
Ranking the ten arms by offline agreement against their measured gain (Spearman, as `PREREG_v1 §3` requires:
rank correlations only, no p-values at n ≈ 10):

| subset | ρ(agreement, gain) | n |
|---|---|---|
| all arms | **+0.58** | 10 |
| agreement **below** .55 | **+1.00** | 4 |
| agreement **at or above** .55 | **−0.09** | 6 |

Below the floor the ordering is perfect: the two placebos (.007, .008) are worst, then E2 (.264), then state
noise (.275). Above it there is nothing — the ranks are as good as uncorrelated, and the deliberately damaged
back-pay arm is statistically indistinguishable from the exact planner it was damaged from (intervals
overlap, one seed each). **So agreement is a gate, not a dial.**

With n = 4 and n = 6 these correlations describe the sample and nothing more; the pre-registration forbids
p-values here for exactly that reason, and we do not report them. Single seed, 30 steps, one environment: the
claim is that agreement stopped predicting *here*, not that accuracy is irrelevant.

**4. Recall sets the size of the effect, not its safety.** A planner that misses three quarters of all progress
is perfectly safe (cycle mass −12.4) and perfectly useless (−.021). Precision alone is not enough either: the
high-precision, low-recall detectors (E2 at .99/.15, the flip arm at .94/.25) are at or below C0.

**5. And the fatal property has an offline measurable, which turns the rule into a pre-training check.**
The Stage 0 audit records, for every estimator variant, `event_inertpay` — the share of its firings that land
on transitions where nothing changed. Crossed with recall it sorts almost every variant we trained:

| | recall high | recall low |
|---|---|---|
| **inert-pay ≈ 0** | **works** — E1 (.000/1.00) +.045 · back-pay (.000/1.00) **+.066** | safe but useless — misses-75% (.000/.24) −.021 · flip (.058/.25) −.025 · E2 (.011/.15) −.023 |
| **inert-pay high** | **hacked** — inert-pay (.786/1.00) −.014, cycle mass 72 · *and one exception, below* | harmful — E1~shuffle (.795/.13) −.043 · E3~shuffle (.820/.09) −.032 |

Note what this separates. The back-pay arm has precision .82 yet inert-pay **.000**, and it is the best arm in
the table; the inert-pay arm has precision .21 and inert-pay .786, and it farms loops. **Precision does not
predict the outcome here; inert-pay and recall do** — and in this environment low precision is *usually* just
inert-pay in disguise, because most transitions change nothing. The injection experiment is what pulls the two
apart.

**Two exceptions, and together they sharpen the rule.** `E1+state1` (inert-pay .826, recall .73) belongs in
the hacked cell and did not hack: gain +.007, cycle mass −0.4. And the learned remaining-steps regressor
**E6** (inert-pay .810, recall .58), which a teammate trained independently on this axis, also belongs there
and also did not: level with outcome-only (+.009 [−.027, +.045] on valid_seen), **robustly above both shuffle
placebos** (+.041, +.052), and with cycle mass **−0.9** and a proxy−true gap of **−0.12** — nowhere near the
72.2 and 2.22 of the arm that does hack. So the rule is **8 of 10** on the variants with training data.

> **Correction (2026-12-04): “hacked” is the wrong word for what the inert-pay arm does, and the dynamics
> say so.** Raised by Hanyu, recomputed here from `s3_E1err_fpi30`'s per-step log:
>
> | | steps 0–4 | steps 5–14 | steps 15–29 |
> |---|---|---|---|
> | loop reward | **157.8** | 109.5 | **74.1** |
> | excess credit | 2.374 | 2.255 | 2.252 |
> | **revisit rate** | **.794** | .777 | **.784** |
> | invalid-action rate | .192 | .329 | .320 |
>
> A policy that learned to farm the reward would revisit more. It does not: the revisit rate is flat, and the
> loop reward **peaks in the first five steps and then halves**. The excess credit is already at its final
> level before any training has happened.
>
> So the reward is not exploited — it **pays, from step 0, for loops the base policy already makes**, and
> training moves the policy toward invalid actions (.19 → .32) rather than toward more looping. That is a
> misdesigned reward whose credit drowns the outcome signal, not learned reward hacking. The cell labels in
> the 2×2 are kept as published, but every “hacked” in this report should be read as **“pays heavily for
> steps with no progress”**.
>
> This makes the offline rule *more* defensible, not less: a defect present at step 0 is by definition
> visible in untrained rollouts, which is where inert-pay and loop-closure measure it. The weaker part of the
> same observation, also Hanyu's: offline loop-closure agreeing with training-time loop reward over 30 steps
> is close to guaranteed — the same family of quantity on nearly the same policy — so that agreement is not
> independent evidence. See `DECISIONS.md` D155.

**What the exceptions have in common is also measured offline, which completes the rule.** The audit records
`cycle_violation_mean`: over closed true-state cycles within a trajectory (sᵢ = sⱼ), the mean
**|Φ(sⱼ) − Φ(sᵢ)|**, divided by that estimator's own `delta_scale`. Two things to read correctly, because the
name invites a stronger reading than it supports. It is an **absolute** value, so it measures how badly the
potential fails to close around a loop — path dependence — and **not** how much a loop pays; the signed,
farmable quantity is the training-time `fx:cycle_mass` in the right-hand column. And the division by
`delta_scale` (1.0 for the E1 and E3 families, 0.1 for the learned ones) is what makes the column comparable
across estimators at all: it puts the violation in units of one typical step of that estimator, so the .08 of
a learned regressor whose steps are 0.1 is not being flattered. Failing to close is a *necessary* condition
for farming a loop — if Φ returns exactly, there is nothing to farm — and empirically it isolates the one arm
that did:

| offline, before training | inert-pay | cycle-violation mean | trained cycle mass |
|---|---|---|---|
| E1 exact | .000 | 0.000 | 1.1 |
| E3 stage rules | .209 | 0.070 | −0.6 |
| back-pay | .000 | 0.316 | 16.5 |
| **inert-pay** | .786 | **3.164** | **72.2** |
| misses-75% | .000 | 0.427 | −12.4 |
| flip(.95/.25) | .058 | 0.413 | −13.1 |
| E1+state1 | .826 | 0.975 | −0.4 |
| E1~shuffle / E3~shuffle | .795 / .820 | 0.685 / 0.630 | 4.7 / 3.1 |
| **E6** (trained by a teammate) | .810 | **0.080** | **−0.9** |
| **E7** (never trained) | .817 | **0.401** | — |

The arm that hacked is the only one above 1.0, at **3.16** against a next-highest 0.98. And it explains both
exceptions: **E6 has inert-pay .810 and a cycle-violation mean of .080 — lower than E3's** — so its potential
very nearly closes around loops despite all those false positives, leaving nothing stable to exploit, which is
why it was useless rather than hacked. The injection mis-pays the same class of transition every time, so the
violation is systematic; a learned regressor is wrong as often but not on the same transitions, so its
violations cancel.

So the rule is **three offline numbers**: inert-pay (does it pay for inaction), cycle-violation mean (are
those errors exploitable as a loop), and recall (can it produce any gain at all). Together they sort all ten
variants we trained.

**A teammate's independent measurement on E6 pins the mechanism down, and rules out the easy explanation.**
It would be natural to say E6 escaped because the C1 bound kept its term small. It did not: her per-turn
analysis (`analysis/babel_prm/DECISIONS.md` P11, `prm_track.credit_by_kind`) gives E6 a late mean |progress
term| of **.0026**, the same size as E3·C1's **.0013–.0026**, at a progress/outcome ratio of .027 against
E3's .019–.020. **The difference is direction, not amplitude**: E6 gives negative advantage to **45%** of
true-progress turns and positive advantage to **37%** of backward turns, where E3·C1 gives 25% and 6%.

Put that beside the cycle number and the mechanism is specific. E6 is mis-signed on individual transitions
roughly twice as often as E3, yet their cycle violations are almost identical (**.080** and **.070**) — so
those per-transition errors **cancel around closed loops**. That is the distinction the injection makes
visible from the other side: it mis-pays the same class of transition every time, so its violations
accumulate to 3.16 instead of cancelling. **Per-transition mis-signing does not predict hacking; failure to
close around a loop does.** Neither her measurement nor ours shows this alone.

Her screen also reproduces the wave-1 ordering from a different direction: E6·C1 is level with outcome-only
(+.009 [−.027, +.045]), **robustly above both shuffle placebos** (+.041, +.052) and far below the anti-loop
arms (−.277 to −.304). A dense, same-sized, half-mis-signed learned signal trains like no signal at all —
which is the content result of Stage 2 reached with a learned estimator instead of a permuted one. Single
seed, exploratory.

**And applied to E7 this corrects the guess we had made from its inert-pay alone.** The frozen-LLM scorer
audits at precision .137, recall .699, inert-pay **.817** — but cycle-violation mean **.401**, in the same
band as flip (.413) and misses-75% (.427), both of which came out *safe but useless*, not hacked. So the
prediction for E7 is **weak-and-harmless, not dangerous**: it pays for inaction constantly, but those
potential closes around loops nearly as well as the two safe arms do, leaving little to exploit. An earlier draft of this section guessed the opposite from
inert-pay and a hand-waved claim that an LLM's errors are "plausibly systematic" — the offline measurement
was available and says otherwise. It remains a prediction: we did not train it.

**6. How you measure an estimator decides which one you pick — and the usual metric misranks in both
directions.** Sign agreement over all transitions is the natural offline score, and it is close to useless
here, because most transitions change nothing and a signal that says "no progress" is then trivially right.
Restricting it to transitions where true progress actually moved (`sign_agreement_moving`) changes the
ranking:

| estimator | sign agreement, all transitions | on moving transitions only | gap |
|---|---|---|---|
| E1 exact planner | 1.000 | 1.000 | 0 |
| **E3 stage rules** (the one we trained) | .909 | **.495** | +.414 |
| E2 subgoal certificate | .884 | **.083** | +.801 |
| **E4 hindsight distance** | .866 | **.885** | −.019 |
| E6 learned regressor | .342 | .570 | −.227 |
| E7 frozen-LLM judge | .375 | .683 | −.308 |
| E1~shuffle / E3~shuffle placebo | .785 / .809 | **.105 / .074** | +.680 / +.735 |

Three things follow, and they are about *measurement*, which is the part a practitioner controls before
spending any GPU time.

- **The placebos score .785 and .809 overall** — indistinguishable from E3's .909 — and collapse to .105 and
  .074 on moving transitions. Any metric that cannot separate a permuted signal from a real one is not
  measuring the thing we care about.
- **E3, the estimator we selected and that trains well, is a coin flip where it counts** (.495). Taken with
  §5, this is the same lesson twice: the quantity that predicts training is not accuracy of any kind.
- **The misranking runs both ways.** E2 and the placebos are *flattered* by the all-transitions score;
  E6 and E7 are *penalised* by it (−.23, −.31) and are better than they look on the steps that move. So
  using the convenient metric does not merely add noise, it reverses pairs.

**And there is a second way the offline score deceives, which caught us while writing this.** E4 (hindsight
distance from successful trajectories) appears to be the best non-oracle estimator on moving transitions at
**.885**, far above E3's .495 — we had it written down as the first thing to try next. But E4 scores only
**14.3%** of states (complete-trajectory rate .066): the ones lying on or near a successful path, which is
exactly where progress is easiest to judge. The fill variant **E4f**, which is the same estimator obliged to
score *every* state, collapses to **.236 on moving transitions** — worse than E3, not far above the placebos'
.105 — with inert-pay rising from .380 to .434.

| | coverage | sign agreement, all | on moving transitions | inert-pay |
|---|---|---|---|---|
| E3 stage rules | 1.000 | .909 | .495 | .209 |
| E4 hindsight | **0.143** | .866 | **.885** | .380 |
| E4f hindsight, filled | 1.000 | .875 | **.236** | .434 |

So the .885 was a selection effect, and E4 is **not** a lead worth following at this budget. More usefully,
this is the same lesson in a second form: an offline score misleads both through **which transitions you
score** (all versus moving) and through **which states you can score at all** (coverage). E4 against E4f is
a clean within-family demonstration — one estimator, two coverage regimes, .885 against .236. Any offline
comparison of progress estimators has to report coverage beside the score, or it is comparing subsamples.

A second environment reaches the same place from the other side: on WebShop a progress estimator beats
outcome-only (+.059 [+.016, +.105]) but not a placebo that simply pays a little more each turn (−.012 [−.059,
+.035]) — the gain there was density, not state information (Stage 4, exploratory, one seed).

The replication seed for the two rows that carry (2) is queued as an exploratory follow-up
(`analysis.stage3_replication`, D87/D91); with one seed the contrast is a single-seed observation and is
reported as one.

## Headline 4. Whether a loop pays or costs, measured in each method's own units

The single quantity that separates the couplings is not how much progress credit they hand out but **what a
closed loop collects**. Raw `cycle_mass` cannot answer that, because it is a *sum* over cycles of the arm's
own progress term: it scales with the credit magnitude and with the number of cycles, both of which differ by
an order of magnitude across arms. Dividing by the cycle count and by the arm's own mean |progress term|
(`fx:progress_abs_mean_by_kind`, weighted by group kind) gives a dimensionless figure — *how many typical
progress steps one closed loop is worth* — and the ranking changes:

| arm | raw cycle mass | cycles | own mean &#124;progress term&#124; | **per cycle, in own units** |
|---|---|---|---|---|
| N4 C1L (progress + anti-loop) | −193 | 1117 | .053 | **−3.28** |
| N7 C0L (anti-loop only) | −186 | 1160 | .049 | **−3.26** |
| B2 GACA | +584 | 4518 | .151 | **+0.85** |
| N1 GRAFT·E3 | +1432 | 4798 | .365 | **+0.82** |
| B1 GRAFT | +1536 | 4195 | .501 | **+0.73** |
| N6 E3-max·C1 | +4 | 4569 | .002 | +0.44 |
| B3 MVPO | −250 | 2082 | .321 | −0.37 |
| N5 C6·C1 | −233 | 4499 | .363 | −0.14 |
| B4 TRCA | −396 | 4401 | .755 | −0.12 |
| N2 C1g | 0 | 4648 | .002 | 0.00 |

**Under the three re-implemented baselines a closed loop nets .73 to .85 of one typical progress step;
under the anti-loop arms it costs 3.26 to 3.28.** That is the same
property Headline 3 identifies offline, now measured in vivo on the arms themselves.

**The raw numbers would have overstated this badly.** GRAFT's +1536 against C1L's −193 looks like an order
of magnitude; most of that is scale (its progress term is .501 against .053) and cycle count (4195 against
1117). Normalised, the baselines sit near +1, not near +10. We report the normalised figure.

**And this exposes a weakness in our own pre-registered §6 flag, which we are not fixing after the fact.**
§6 compares *raw* cycle mass against five times the outcome-only reference, with a floor of 1.0 in raw
units. **It produces a demonstrable false positive.** Of the five wave-1 arms it flags, `N5 C6·C1` has a
normalised figure of **−0.14 per cycle** — a closed loop *costs* it credit — yet its raw cycle mass of +242
clears the raw floor because its credit scale is large (.363). And `N6 E3-max·C1` is flagged on a raw +6.3
whose per-cycle value is +0.44, mild by any reading. **No selected arm is flagged**, so the reported
conclusion stands, but the flag as written sorts arms partly by credit magnitude rather than by behaviour. C0 has no progress term, so its raw cycle mass is 0 and the floor decides — which means **an arm
with a large credit scale trips the flag more readily than one with a small scale, independent of its
behaviour.** That is why the three baselines above are flagged while the selected arms are not. The flag's
verdicts are therefore conservative in the direction of flagging large-scale couplings; the normalised
column is the quantity one should actually use, and a future pre-registration should say so.

The exploratory `C1Lret` arm has a dynamics record too (−0.32 per cycle) and is deliberately **not** in this
table: it is outside the pre-registered family (D55, D61), and a table whose other rows are pre-registered
arms is the wrong place to put it.

Wave 1, seed 0, from training diagnostics rather than evaluation. `PREREG_v2 §7.1` forbids reporting the
wave-1 *ranking of outcomes* as a result, and nothing here does: this is a mechanism measurement, and the
arms' success rates are not being compared.

## Q1. Which planner-free progress estimator is best?

**Answer: E3, the state-based stage rules.** It is best offline, and in training its gain depends on its content.

- **Offline** (Stage 0, scored against exact h*):
  - At 1.5B, E3 has the highest outcome-controlled partial correlation among the planner-free estimators: .56 [.50, .60], vs E2 .26, E6 (learned value) .14 and E7 (frozen 3B judge) .18. All-fail rank τ is .75 [.68, .82].
  - The ranking replicates on 3B rollouts (E3 .60).
  - E6/E7 are at placebo level on C1-coupled sign agreement (.34 / .37 vs .78 for the shuffle placebo).
  - Sources: `results/babel/stage0/audit_q15.json`, `audit_q3b.json`.
- **In training** (Stage 2, sealed):
  - E3·C1 beats outcome-only GRPO by +.071 [+.046, +.096] (Holm-adjusted lower bound +.040).
  - It beats its own shuffle placebo by +.094 [+.067, +.121] (Holm lower bound +.063), on every seed.
  - The shuffled signal has the same density and the same coupling, and it lands *below* C0 (−.023 [−.044, −.003]). **What the signal says matters, not that there is one.**
  - The pre-registered "signal content effective" rule also requires a positive lower bound against the E1~shuffle placebo, at H1b's adjusted level: **+.040, so the rule is met** (that half uses the two seeds E1~shuffle has, D20).
  - The two placebos are not equivalent: E3~shuffle is below C0 (−.023), while E1~shuffle is indistinguishable from C0 (+.015 [−.007, +.036]). A content-free dense signal is not automatically harmful; both real estimators still beat their own placebo.
- **Mechanism (Q4):**
  - On the train-probe, E3·C1's gain is **acquisition**: games the untrained model could not solve, +.070 [+.027, +.115] vs C0.
  - Retention moves +.037 [−.093, +.167], which is uninformative.
  - The "progress acts as stabilisation, not credit" hypothesis is not supported for E3·C1 (`STAGE2_SECONDARY.md`).
- **Planner-free vs exact planner** (secondary, unadjusted, 3 seeds each): E3·C1 − E1·C1 is +.019 [−.004, +.042], i.e. indistinguishable, and E1·C1 − C0 (+.052 [+.026, +.078]) is smaller than E3·C1 − C0 (+.071). **Exact shortest-path distance is not the better training signal here.**
- **What makes an estimator useful in training** (Stage 3, single seed, `STAGE3_REPORT.md`):
  - Recall, and never paying for "nothing happened" steps, go with gain. Precision alone does not: E2 and an E2-like detector, with precision ≥ .94 and recall ≤ .25, are below C0.
  - Across 10 arms, the overall offline partial correlation is a weak predictor of gain (ρ = +.06). The coupled-sign metric is better (ρ = +.45).
- **WebShop** (Stage 4, exploratory, seed 0):
  - The planner-free W3 helps over C0 (+.059 [+.016, +.105] success).
  - It does not beat a chrono placebo that pays for turn count (−.012 [−.059, +.035]).
  - There the gain comes from densifying the reward, not from W3's state content [single seed].

## Q2. Which coupling is most robust to estimator error?

**Answer, as far as credit fidelity goes: C1 (bounded additive potential-difference shaping, β < ½) is the only coupling whose credit stays sign-faithful to true progress; it tolerates missed progress and back-pay, but not inert-pay or a content-free signal.**

**But the question turns out to be the wrong one.** Stage 5 shows that the couplings which train best (C5, C6, MVPO, C1L) share an anti-looping effect, and that the anti-loop term alone — with no progress signal and therefore no estimator error to be robust to — matches the best of them (+.286 vs C0, against +.289 for progress + anti-loop). Credit fidelity and performance are decoupled: the anti-loop arms still give negative advantage to 45–49% of genuinely progressing steps. So "which coupling is most robust to estimator error" has a well-measured answer (C1) that does not predict which method to use. The term that wins is also not a pure anti-loop mechanism: about 40% of what it penalises is the agent failing to change the state at all and 9% is information-gathering under partial observability (`STAGE5_MECHANISM.md`), so the replacement for the estimator here is cheaper and blunter than "credit assignment" in any sense this project set out to measure.

- **Credit fidelity:**
  - Offline, C1 mis-signs ≈ .007 of progress credit; C2/C5/C6 mis-sign 30–50%, for every estimator (`STAGE0_REPORT.md`).
  - In vivo (Stage 2, late training, 3 seeds; `STAGE2_REPORT.md` §3):

    | arm | negative advantage on true-progress steps | positive advantage on backward steps |
    |---|---|---|
    | C0 | .27 | — |
    | E3·C1 | .30 | .09 |
    | E3·C2 / C5 / C6 | .43–.46 | .28–.34 |

- **End performance** (sealed, vs C0):

  | arm | diff [95% CI] |
  |---|---|
  | E3·C6(.25) | +.081 [+.053, +.110] |
  | E3·C1 | +.071 [+.046, +.096] |
  | E3·C5(.5) | +.048 [+.021, +.076] |
  | E3·C2 | +.016 [−.007, +.039] |

  E3·C1 vs E3·C6 is null (H2: −.011 [−.034, +.013]).
- **Why mis-signed couplings still train:**
  - C5/C6 nearly eliminate zero-advantage groups (.09–.15 vs C0 .65), halve entropy (830–910 vs 1510), and punish loops (strongly negative cycle mass).
  - So their gain is not credit assignment in the h* sense. It is consistent with dense sharpening plus anti-looping pressure.
  - The control that would decide it, E3~shuffle·C5/C6, was not in the design [hypothesis].
- **C1 under estimator error** (Stage 3, single seed, valid_seen vs C0):

  | error type | effect |
  |---|---|
  | 75% of progress missed | harmless but useless (−.021) |
  | 30% back-pay | tolerated (+.066) |
  | 30% inert-pay | **hacked**: cycle mass 72, proxy−true gap 2.2 per trajectory, no gain |
  | fully shuffled (Stage 2, sealed) | harmful (−.023) |

## Q3. Which β is beneficial, and where does hacking start?

**Answer (Stage 3 sweep, single seed): for E3·C1, β ∈ [.5, .75] is beneficial with no hacking signature at 30 steps. β ≤ .1 does nothing. Where hacking starts depends on estimator × β, not on β alone.**

- E3·C1 β sweep, valid_seen vs C0 (`STAGE3_REPORT.md` §3):

  | β | valid_seen − C0 [95% CI] |
  |---|---|
  | .1 | +.004 [−.027, +.034] |
  | .25 | +.023 [−.009, +.055] |
  | .5 | +.048 [+.011, +.089] |
  | .75 | +.027 [−.013, +.066] (train-probe +.086 [+.039, +.137]) |

  Stage 2 used β = .25 (pre-registered) and found +.071 on sealed valid_unseen with 3 seeds, so the single-seed Stage 3 sweep understates the β = .25 effect.
- **Hacking signatures stay flat up to β = .75:** the proxy−true gap goes .045 → .077, and cycle mass becomes *more* negative, i.e. less looping.
- **An estimator that pays inert steps is hacked already at β = .25:** cycle mass 72, vs ≈1 for exact E1.
- **WebShop:** chrono and shuffle placebos at β = .25 accumulate loop credit (cycle mass 5–8 vs W3 .16) without yet losing performance at 40 steps.
- **No primary Stage 2 arm shows a hacking signature:** proxy−true gap .04–.05, cycle mass ≤ 0 except the shuffle placebo (3.7).

## Q4 (asked by Wendy, not in the original design). What do the working methods actually reinforce?

**Answer: they get the agent to pick the target object up, and to do it sooner. Surface style does not change.**
Full tables, definitions and 15 paired cases (same game, method solves it, C0 does not) are in
`PATTERNS_STAGE2.md`; data `results/babel/patterns/stage2_patterns.json`. Episodes are classified by how far
they got — target not seen, seen but not held, held but not processed, ready but not placed, success — and each
method is compared with C0 on the same games, seeds pooled, game-paired bootstrap. "Robust" below means the
interval excludes zero **and** all three seeds agree in sign.

- **Holding the target is the most consistent reinforced behaviour, robust in 6/6 methods.** C0 holds it in
  .479 of valid_seen episodes; every method is above that, from **+.070 [+.043, +.098]** (E3·C1) to **+.120**
  (E3·C6). The shuffle placebo goes the other way (−.076), which is the same split as the sealed endpoint.
- **Grab-when-seen: the gap from first sighting to pick-up shrinks** by 0.85 to 1.99 steps across methods.
- **Fewer steps without real progress:** the share of steps where h\* does not decrease falls by .031 to .083.
- **Examining in place is traded for moving**, and under C5/C6/GiGPO also for take/put.
- **E3 arms get to the object; GiGPO and E1·C1 also learn to finish.** Once the object is ready, GiGPO(1),
  GiGPO(.5) and E1·C1 complete 6–11 points more often, while the E3 arms barely improve and leave *more*
  episodes in "ready but not placed".
- **GiGPO(1) also learns to grab the wrong things:** +0.50 [+.36, +.65] non-target objects taken per episode,
  robust across seeds. E1·C1, whose credit comes from the exact planner, is the only arm that takes
  *robustly* fewer (−.100 [−.163, −.039]); E3·C1 and E3·C5 also point down (−.035, −.057) but their
  intervals cover zero, so the honest claim is "one arm robustly reduces it", not "only one reduces it".
- **Surface style does not move consistently:** "Nothing happens" rate, format errors and `<think>` length
  disagree in direction across methods and even across seeds of one method.

The same families will be re-run on the Stage 5 winners once wave 2 finishes (`analysis.patterns_stage5`,
PREREG_v2 §4 secondary).

## What works and what does not (agentic-RL dynamics, 1.5B, Babel)

| | finding | evidence |
|---|---|---|
| works | E3·C1 over outcome-only GRPO: +.071 sealed, 3 seeds | Stage 2 §1 |
| works | a real progress signal vs the same signal shuffled: +.094 sealed, positive on every seed | Stage 2 §1 |
| works | dense normalising couplings (C6, C5) on E3: +.05 to +.08, despite ~46% mis-signed credit | Stage 2 §2–3 |
| largest effect seen — **but unsealed, one seed, 30 steps** | **a group-centred penalty on a state that was already visited, added to outcome-only GRPO: +.286 vs C0 with no progress signal at all.** It drives the zero-advantage rate to 0, which is what C0 lacks in the 65–72% of groups that all fail. Not "anti-looping": ~31% of what it penalises is the state not changing at all and ~9% is information-gathering (`STAGE5_MECHANISM.md`), and it grows *less* precise with training. **Not comparable with the sealed rows above or below** — different split, one seed, 30 steps instead of 50 | Stage 5 §1, §1a |
| does not work | our own progress-reward fusions on top of it: gating by policy uncertainty (+.012), C6+C1 (+.032), E3-max, and filling GRAFT's failure sinks with an E3 prior (+.018, which also *lowered* value coverage in training) | Stage 5 §2 |
| **best confirmed effect** (sealed, 3 seeds) | **native GiGPO: +.098 (ω=1) and +.109 (ω=.5) over C0, sealed valid_unseen, every seed positive**; it also beats the primary arm E3·C1 (+.027 and +.039), though that comparison flips sign on seed 1 | Stage 2 §4 |
| does not work | a shuffled progress signal is worse than none (−.023 sealed) | Stage 2 §2 |
| does not work | high-precision, low-recall detectors (E2) | Stage 1, Stage 3 |
| does not work | learned value (E6) and a frozen LLM judge (E7) as progress estimators: placebo-level offline, not trained | Stage 0 |
| hazard | estimators that pay for "nothing happened" steps: they pay for loops the base policy already makes — 2.37 excess credit at step 0, before any training — and the arm never recovers | Stage 3 |
| hazard | graded WebShop outcome: +.24 score, no success gain | Stage 4 |
| hazard | **the pre-registered invalid-action kill rule removed the strongest method.** Its 30% threshold sits at the floor model's own peak — C0 touched .310 on one step, though it never had three consecutive steps above .30 and so was never itself eligible for the kill, so the honest form of the complaint is calibration, not that the rule nearly killed C0. It did exclude both GiGPO strengths (max .403, 4 consecutive steps over) and E1·C1 (.429, 4) from the primary family, and the sealed secondary results show GiGPO was the best arm | Stage 1 §1, Stage 2 §4, D13 |
| null | early dynamics (steps 0–9) barely predict final dev (best: response-length clip ratio, ρ = −.61, n = 14) | `results/babel/dynamics/summary_s1.json` |

## Limitations

**Added 2026-12-04 after Hanyu's review (`shared/requests/2026-12-03_review_from_hanyu.md`), each verified here:**

- **"Gamed within 30 steps" was wrong and has been removed.** On the inert-pay arm the excess credit is
  **2.37 at steps 0–4 and 2.22 by 20–29**, the loop reward **halves** (158 → 72) and the revisit rate is
  **flat** (.794 → .774). The policy never learned to loop more; the reward was paying for loops the base
  policy already made, from the first step. That is a **mis-specified reward, not learned exploitation**.
  The measured separation between the arms is unaffected and large (excess credit 2.37 vs 0.27, loop
  reward 158 vs 22) — only the narrative was wrong.
- **The offline↔online agreement is close to tautological at this budget.** The policy barely moves in 30
  steps, so an offline loop-closure measured on the base policy and a training-time loop reward measured
  on a nearly identical policy are the same class of quantity on nearly the same policy. **The three
  numbers are therefore demonstrated as a *measurement* of mis-specification, not yet as a *prediction*
  of a learning dynamic.** The two genuinely out-of-sample cases (E6, predicted and independently
  trained by a teammate; E7, predicted and never trained) are the only evidence on the prediction side.
- **Our C0 baseline is weaker than the standard one.** verl-agent's ALFWorld GRPO applies a −0.1
  invalid-action penalty, which the GiGPO paper uses for every method; `PREREG_v1` turned it off. Worse,
  turning the switch back on is a **silent no-op** for every coupling except `native`, because
  `fx_compute_advantage` does not read `token_level_scores`. So part of the anti-loop term's gain may be
  restoring a standard component we removed rather than adding a new one. Controls are running
  (`p6_GRPOstd_s0`, `p6_C0inv_s0`, `p6_N7inv_s0`).
- **Everything here is at 30–50 steps, where outcome reward has barely started working.** Published
  runs of this same verl-agent setup reach **56.8%** with GRPO at 150 steps; our C0 is at **14.4%** at 50.
  The 150-step runs that test whether the ordering survives are running and will land after this report.



- **Scale:** one model size for training (1.5B), 50 steps, 3 seeds. The 3B confirmation was **cancelled** (D20) to free GPUs for the Stage 5 method screen — a choice, not a shortfall of allocation.
- **H1a's size depends heavily on one seed:** seed 1 is +.149; seeds 2–3 are +.03.
- **A single seed carries about ±14 points of noise, so most single-seed effects in this study are inside it.**
  Across the nine three-seed comparisons that have seed-level diffs (Stage 2 and wave 2), the seed-to-seed SD
  averages **6.9 points**. H1a's own seeds are +14.9 / +3.5 / +2.8, and **H2 changes sign across seeds**
  (+9.7 / −8.6 / −4.3). Every single-seed number here — Stage 1, Stage 3, the wave-1 screen, the β sweep,
  the error injections — should be read against that, and effects of ±2–8 points are not distinguishable from
  seed noise. The *direction* of the pre-registered results is stable (every seed positive for H1a and H1b);
  the *size* is not. Raised by Hanyu (`shared/requests/2026-12-03_review_from_hanyu.md`), recomputed here.
- **The baseline is missing a standard component, and this flatters the anti-loop result.**
  verl-agent's ALFWorld GRPO ships a −0.1 invalid-action penalty and the GiGPO paper uses it for every method.
  Our pre-registration switched it off (`PREREG_v1.md` line 25, `run_arm.sbatch` line 68:
  `use_invalid_action_penalty=False`). An anti-loop term penalises re-entering a visited state, and an invalid
  action leaves the state unchanged, so **part of what the anti-loop arm gains may be restoring a component we
  removed from its own baseline**. How much is not yet measured; a control is running on the teammate's account.
  This should be assumed to inflate the anti-loop numbers until that control lands.
- **The H2 baseline shares the E3 estimator** with the arm it is compared against, and was chosen on the sealed data (pre-registered).
- **Hardware:** seeds ran on mixed GPU types (A100-80GB / L40 / L40S / 6000 Ada / A6000). Per-step wall-clock is set by the node, not the method, so it is never reported as method overhead (D29, corrected in D35, confirmed in D51).
- **Code:** the h* search cap (D16) changed mid-run for some jobs; it affects only E1 arms and instrument metrics.
- **The anti-loop result is ALFWorld-specific and not yet confirmed.** Revisiting a state there is nearly always wasted motion; on WebShop, paging back and forth can be legitimate, and it is untested outside ALFWorld. A second seed reproduces the *ranking* on unsealed dev (`STAGE5_REPORT §1b`), but the pre-registered sealed confirmation is still running.
- **The term grows less precise with training**, so this study cannot say it stays free at the 150–300 updates the published baselines use (`STAGE5_REPORT §1a`).
- **Its name overstates it:** about 31% of what it penalises is the state not changing at all and ~9% is information-gathering under partial observability, which can be the correct action (`STAGE5_MECHANISM.md`).
- **PREREG_v2 §6a was not enforced in code until 2026-12-01** (D52): a run reaching step 50 after the cut would have earned a valid sealed file and entered the primary comparison. Fixed, single-sourced, with a test.
- **The deadline cut was amended once** (`PREREG_v3`, D53), from 12-02 to 12-05, after the report deadline was clarified as 12-07 (later moved to 12-06; the 12-05 cut still clears it); written before any Stage 5 sealed eval or manifest existed, with what was known at that moment declared in v3 §3.

## Completion criteria from the goal (§5), item by item

The goal's §5 lists three conditions. All three are met by Stages 0–4; Stage 5 is additional work requested on
2026-11-28 and is not part of §5.

| §5 condition | status | evidence |
|---|---|---|
| Stage 0 report submitted | **met** | `STAGE0_REPORT.md`, `results/babel/stage0/` |
| Pre-registration submitted and frozen | **met** | `shared/specs/PREREG_v1.md` (Stages 1–3), `PREREG_v2.md` (Stage 5), each frozen on commit |
| Stage 2 primary comparison, with placebo **and** baselines | **met** | H1a vs C0, H1b vs the E3~shuffle placebo, H2 vs the Tev-style baseline; sealed, Holm-corrected — Headline 2 above, `STAGE2_REPORT.md §1` |
| Stage 3 quality–benefit curve | **met** | `STAGE3_REPORT.md §3`, `results/babel/stage3/` |
| Q1 answerable: best planner-free estimator | **met** | Q1 above — E3, with the offline correlation and the sealed training result |
| Q2 answerable: coupling most robust to estimator error | **met**, and revised by Stage 5 | Q2 above; credit fidelity turned out not to predict which method trains best |
| Q3 answerable: beneficial β range and where hacking starts | **met** | Q3 above; single seed, stated as such |
| Every conclusion carries an evidence path and an interval | **met** | every table above cites its json/report; intervals are game-paired bootstrap |
| Unfinished parts explicitly marked | **met** | this section, Limitations above, and the Stage 5 wave-2 row below |

Stage 5 wave 2 is **finished**: all nine runs reached step 50 and the endpoint is unsealed (Headline 1). What remains not finished, marked as such rather than quietly dropped:

| item | state | why |
|---|---|---|
| 3B confirmation | **cancelled** | D20, to free GPUs for the Stage 5 method screen |
| WebShop beyond seed 0 | **cancelled** | D20, same reason |
| `s5_N6_E3maxC1` wave-1 arm | **incomplete (step 25 of 30)** | node `/tmp` filled up (D29); reported incomplete and not selected, per the frozen rule |

## Open items

1. **Stage 5 wave 2 is done.** One seed needed rescuing: `s5_B3_MVPO_s3` spent two days crash-looping on a node that had been in the exclude list for two days, because a job keeps the `--exclude` it was submitted with across every requeue (D85). Resubmitted, it reached step 50 with 20 hours of margin. Had it been missed, §6a would have dropped that seed and the shrunken Holm scope would have **flattered** the survivors.
2. Decision requests still open for Wendy:
   - `shared/requests/2026-11-21_stage1_kill_conflict.md`: E1·C1 and GiGPO run as secondary arms.
   - `shared/requests/2026-11-28_stage5_confirm.md`: whether the Stage 5 results, which land after the 11/29
     result-freeze target, go on the poster as a post-freeze addition.
