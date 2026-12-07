# Long-horizon runs, partial — the ordering does not reverse, and the penalty arm is still climbing at 112 updates

**Exploratory, single seed, training-task success, runs incomplete.** Not pre-registered, not in any Holm family.
Written 2026-12-07 because the report's largest open question — whether a 50-update ordering survives — now has
partial evidence, and "we do not know" is no longer the most accurate thing to say.

`src/train/launch_horizon.sh`, 150 updates requested. None has finished. Status at 2026-12-07 14:51:

| run | updates reached |
|---|---|
| `h150_C0L_s0` anti-loop only | **112** |
| `h150_C1L_s0` progress + anti-loop | 77 |
| `h150_E3C1_s0` progress only | 69 |
| `h150_MVPO_s0` | 39 |
| `h150_E3C6_s0` (Tev baseline) | 14 |
| `h150_GiGPOTMN_s0` | 11 |

The two that would settle the most — the Tev baseline our arm is null against, and MVPO — are the least far along,
so the question "is the 50-update null against Tev real or budget-limited" is **still open**.

## What the three furthest runs show

Training-task success, matched step windows, so no run is compared against another at a different point in training:

| window | C0L | C1L | E3C1 | **C1L − C0L** |
|---|---|---|---|---|
| 0–24 | .190 | .190 | .095 | **0.000** |
| 25–49 | .365 | .383 | .167 | **+0.018** |
| 50–69 | .453 | .536 | .208 | **+0.083** |

**The progress term's contribution grows with horizon rather than vanishing.** At 50–69 updates it is +.083, close to
the +.093 [+.063, +.124] the sealed held-out confirmation measured at 50. Two readings are consistent with this and
we cannot separate them here: the contribution is roughly constant and the windows are noisy, or it genuinely grows.
Either way it does not shrink, which is what the single-seed 30-update screen had implied.

**The ordering does not reverse.** E3C1 — progress signal, no penalty — is far behind both at every window
(.208 against .453 and .536 at 50–69). Whatever changes past 50 updates, it is not that the penalty stops mattering.

## The penalty arm alone, to 112 updates

| window | success | revisit rate | mean episode length |
|---|---|---|---|
| 0–24 | .190 | .446 | 45.4 |
| 25–49 | .365 | .175 | 39.9 |
| 50–74 | .471 | .124 | 36.8 |
| 75–99 | .564 | .095 | 33.4 |
| **100–119** | **.595** | **.077** | **31.9** |

Still rising at 112 updates, with the revisit rate down 83% from where it started and episodes a third shorter. The
mechanism keeps working rather than saturating, and our 50-update numbers understate where this arm goes.

## Why this is weak, stated plainly

- **Training-task success, not held-out.** The sealed numbers in `STAGE5_REPORT.md` §0 are the ones to quote; these
  are the rollout success rates the trainer logs, on tasks drawn from the training split.
- **One seed.** Stage 2's between-seed spread on a comparable contrast is 5.1 points, larger than the 0.018 in the
  middle window and comparable to the 0.083 in the last.
- **Incomplete runs on contended nodes.** Measured rate is 23–40 min per update against the 17 we planned for, and
  each run has been preempted and requeued; C1L's last window holds only three updates and is not used above.
- **It does not answer the question that matters most.** The Tev baseline is at 14 of 150 updates. Nothing here
  says whether our arm's null against it at 50 updates survives.
