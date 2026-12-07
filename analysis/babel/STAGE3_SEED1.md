# The injection contrast reproduces on a second seed

Stage 3's central contrast had one seed, and `08_limitations` said so: injected-error effects sit inside the
$\pm$10-point band that Stage 2's between-seed spread implies. Hanyu ran the second seed
(`s3_E1err_fpi30_s1`, `s3_E1err_fpb30_s1`, both 30 updates, dev split, evaluated 12-04 and 12-06).
This note records what the pair now shows. Still exploratory: dev split, two seeds, 30 updates.

## dev success at update 30

| arm | seed 0 | seed 1 |
|---|---|---|
| C0 (outcome-only) | .139 | — *(not run)* |
| pays 30% of **inert** steps | .125 | .157 |
| pays 30% of **backward** steps | **.205** | **.204** |

## The contrast, paired within each seed

Backward-paying minus inert-paying, game-paired bootstrap over the 140 dev games:

| seed | difference |
|---|---|
| 0 | **+8.0 [+3.8, +12.1]** |
| 1 | **+4.6 [+0.4, +8.9]** |

**Same sign on both seeds and neither interval includes zero.** The magnitude differs by a factor of about two,
which is what the seed-noise caveat predicted, so the claim this supports is the ordering --- *where* the injected
error lands changes the outcome --- and not the size of the gap.

## What it still does not support

- **No C0 on seed 1**, so "gain over outcome-only" remains a single-seed quantity for these arms. Only the
  arm-against-arm contrast has two seeds.
- **Dev split, not sealed.** These are selection-split numbers; nothing here enters a pre-registered family.
- **Two seeds is two.** The interval on seed 1 nearly touches zero (+0.4), so a third seed could plausibly move it.
- It does not revive "gamed within 30 updates". The inert arm still pays for loops the base policy already makes
  from update 0 (`FINAL_REPORT.md` Limitations); reproducing the *ordering* says nothing about *mechanism*.
