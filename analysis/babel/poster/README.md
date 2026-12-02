# Poster — 48 × 36 in, English, for the 12/03 session

**Layout: two halves, because the work answers two questions.** A (four panels) is what a usable
progress reward needs; B (four panels) is the phenomena we did not expect; the bottom four blocks carry
the remaining results. Every panel is a chart or a matrix — the first draft was prose and was rightly
rejected as too dense to read at poster distance.

**Type is sized for 1.5 m viewing distance.** Body 29–31px, which on a 48in sheet at 96 px/in is 22–23pt.
An earlier draft used 26px = 19.5pt and could not be read when printed. Do not shrink body text below
29px to fit more in; cut content instead.

**Check collisions mechanically before publishing:** `python analysis/babel/poster/check_overlap.py`.
A 48in poster is reviewed as a thumbnail and seen at full size only once it is printed, so a colliding
label survives every human review. It found two real ones on its first run.

Source of the published canvas: <https://claude.ai/artifact/58bWmEQiowbcdZfREAuXno> (private; share from the
page's Share menu). `Main.dc.html` is the artboard, `canvas.json` its index. Export PDF from that page to print.

**Thesis: which *kind* of progress reward works.** Not "our method wins" — the pre-registered comparison against
the strongest baseline came out null and says so on the poster. The poster's spine is the Stage 3 error-injection
result, because it is the one finding that tells a reader what to build:

| injected into the exact planner | precision | gain | cycle mass | proxy−true gap |
|---|---|---|---|---|
| nothing (exact) | 1.00 | +.045 [+.011, +.080] | 1.1 | 0 |
| 30% false positives on **backward** steps | .82 | +.066 [+.027, +.107] | 16.5 | .37 |
| 30% false positives on **inert** steps | .21 | −.014 [−.045, +.016] | **72.2** | **2.22** |
| misses 75% of progress | 1.00 | −.021 | −12.4 | −0.41 |
| shuffled placebo (density held fixed) | .13 | **−.043 [−.079, −.007]** | 4.7 | 0 |

Two equal-sized false-positive rates, opposite outcomes: paying for real backward moves still rewards *acting*;
paying for steps where nothing changes rewards *standing still*, and the policy finds it within a few dozen
updates. Accuracy per se does not predict the gain once a signal clears a floor.

## Two things the poster must not be allowed to drift back into

- **"Damaged beats perfect" is not a claim we can make.** `STAGE3_REPORT` §: *one seed*, and backward steps are
  rare, so a 30% back-pay adds little wrong signal. The intervals overlap. `FINAL_REPORT` says **tolerated**. An
  earlier draft of this poster had promoted it to a headline — fixed, and recorded in D85.
- **Stage 5 wave 1 is not a result.** `PREREG_v2 §7.1` forbids reporting the wave-1 ranking on its own. It appears
  only in the bottom-right "in progress" cell.

## Colours and type are the progress page's, not invented

Taken from `analysis/babel/site/template.html` `:root`: bg `#f3f5f4`, panel `#ffffff`, ink `#172220`, muted
`#5a6866`, rule `#d6dedc`, accent `#1c6a86` / `#dcebf0`, bad `#b02f2a` / `#f7e0de`, warn `#8f5d00` / `#f5ead2`;
IBM Plex Sans Condensed headings, Noto Sans SC body.

One deliberate deviation: the site's `--ok` green (`#18793f`) and `--bad` red (`#b02f2a`) are nearly equal in
lightness, so they are not separable under common colour-vision deficiencies — and "works vs fatal" is this
poster's core contrast. Works is therefore the site's `--accent` blue and fatal its `--bad` red, both from the
same palette, differing in lightness as well as hue, and **every mark is directly labelled** so colour never
carries meaning alone.

## Still open

- **No course number on it.** The header reads "December 2026" only. An earlier draft carried a
  `Course [NUMBER]` placeholder, which is a printing hazard: export the PDF without filling it and those
  words go on the wall. If a course number is wanted, put it in that `<div>` next to the date — a filled
  value is fine, a placeholder is not.
- Hanyu's own version is a Google Slides deck (`poster.md`); it could not be opened from this environment, so
  this is an independent integration rather than an edit of hers.

## What the automated checks do and do not cover

```bash
python analysis/babel/poster/check_overlap.py     # colliding or clipped chart labels
python -m analysis.audit_report_numbers           # the poster's load-bearing numbers vs their source
```

**Coverage is partial, and knowing which part matters.** The poster carries about 49 numbers in visible text.
The audit verifies 14 of them: the four Stage 3 error-injection quantities for each of the two injected arms,
the Stage 0 agreement values where they are shown, and the gate claim's two correlations with their group
sizes. The rest are setup facts (134 held-out games, 1.5B, 50 steps, 3 seeds), axis ticks, or values
restated from report content that `audit_report_numbers` checks in the report instead.

The audit is **unit-aware**: the poster prints effects as percentage points (+5.9) where the report uses
fractions (+.059), and a string-only comparison reads that as "no longer shown" while also hiding a value
that had been edited.

It distinguishes three outcomes, and only the middle one is an error:

| | meaning |
|---|---|
| verified | the source value appears |
| **absent, something similar present** | **likely an edited or stale value — look** |
| absent, nothing similar | the poster no longer shows it; content was cut, which is a normal edit |

It needs no markup. An earlier version anchored on `<!-- A1 -->` comments; a restructure removed them and
the whole check skipped while the summary still read "no mismatch" (D113). Do not reintroduce that coupling.
