# WebShop anti-loop control — the mechanism transfers, its dominance does not

**Exploratory.** One seed, 40 steps, Stage 4 settings, not pre-registered and not in any Holm family.
Run `s6_N7ws_s0` (`src/train/launch_webshop_antiloop.sh`), submitted 2026-12-04 at Hanyu's request
(`shared/requests/2026-12-03_review_from_hanyu.md` §2): the report's largest generalisation gap was that the
revisit penalty had only ever been tested on ALFWorld.

Arm: N7 on WebShop — C1L with `beta=0, kappa=0.15`, i.e. the revisit penalty with **no** progress term, the same
construction as the ALFWorld control arm. Reference `s4_C0_s0`; both at 40 steps, seed 0, 15 turns, 16×8.

## The penalty fires — this was not guaranteed

WebShop trajectories carry no `state_hash`, so `state_keys()` falls back to the normalised page text. If WebShop
pages did not repeat the way ALFWorld states do, the penalty would land on nothing and the arm would be a **silent
no-op reported as a result**. The coupling logs `loop_rate` per step, so this is checkable rather than assumed:

| | first 3 steps | last 3 steps | mean |
|---|---|---|---|
| `loop_rate` | .523 / .495 / .518 | .232 / .222 / .229 | **.346** |

It fires on about a third of turns and the agent more than halves it over training. The arm tests what it was
meant to test.

## What it did

Training-time, last 10 steps:

| arm | success | revisit rate | mean episode length |
|---|---|---|---|
| `s4_C0_s0` outcome-only | .052 | .374 | 10.1 |
| `s4_W3C1_s0` progress signal (W3·C1) | **.143** | .354 | 9.4 |
| **`s6_N7ws_s0` revisit penalty only** | .090 | **.153** | **6.9** |

Over its own run the penalty arm goes .031 → .090 on success, .376 → .153 on revisits, 11.4 → 6.9 turns.

## What this says, and what it does not

**The mechanism transfers.** The penalty reduces revisiting on WebShop exactly as it does on ALFWorld — the revisit
rate more than halves while episodes get shorter — and success improves over outcome-only. Whatever the penalty is
doing, it is not an ALFWorld artefact.

**Its dominance does not transfer.** On ALFWorld the penalty alone captured about three quarters of the best arm's
gain and the progress term added less. Here the ordering is reversed: the progress signal reaches .143 against the
penalty's .090, and it does so **without** reducing revisits (.354 against C0's .374). The two are improving
different things in this environment.

This is the most useful thing the run tells us, and it cuts against the simplest reading of
`FINAL_REPORT.md` Headline 1. "Most of the gain is the revisit penalty" is a statement about ALFWorld at this
budget, not about dense credit in general.

## Why this is weak evidence, stated plainly

- **One seed, no held-out evaluation.** These are training-time rates from `fx_steps.jsonl`; the `valid_seen` eval
  files for both arms do not exist yet. Stage 2's seed-level spread on a comparable contrast was 12 points, which
  is larger than the gap between .090 and .143.
- **40 steps**, so the same early-training caveat as everything else in this study applies, and more sharply:
  WebShop success is still under 10%.
- **No density-matched placebo on WebShop.** On ALFWorld we know the penalty's effect depends on *where* it lands
  (`C1Lshuf`); here we do not, so "the penalty works on WebShop" is not separated from "any penalty of that size
  works on WebShop".
- The `W3` estimator is WebShop's own page-state rule and is not the same construction as ALFWorld's `E3`, so
  "progress signal" means something slightly different on the two sides.

## What would settle it

A second seed, the sealed/held-out evaluation for both arms, and a `C1Lshuf`-style density-matched control on
WebShop. None of these exists at the time of writing.
