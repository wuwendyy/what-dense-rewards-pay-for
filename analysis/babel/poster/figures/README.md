# The two corrected charts, standalone

For dropping into a deck without rebuilding the whole poster: PowerPoint and Keynote import SVG directly.

| file | panel it belongs to | what was wrong before |
|---|---|---|
| `fig_gate_scatter.svg` | "Agreement is a gate, not a dial" | the y axis declared 38.4 px per point while the data was drawn at ~21.6, so **every effect read about half its size** and +6.6 sat outside the ±5 ticks (D117) |
| `fig_endpoint_forest.svg` | "Our own coupling does not beat the best baseline" | the "+10" tick label sat at x=610 instead of 800, reading every effect **1.5× too large**; and two intervals were drawn short, the null row's as [−1.6, +1.3] instead of **[−3.4, +1.3]**, making the null look better determined than it is (D119) |

Both are generated from `../Main.dc.html` by extracting the `<svg>` of the panel and giving it an `xmlns`,
explicit `width`/`height`, a white background sized to the viewBox, and the poster's font stack. Re-export
after changing the poster, and re-run the check:

```bash
python analysis/babel/poster/check_overlap.py analysis/babel/poster/figures/fig_gate_scatter.svg
```

**A caution learned here:** that check matched `<svg viewBox=` with viewBox first, so the standalone export —
which puts `xmlns` and `width` ahead of it — made it find **zero** charts and print "no overlap". A check
switched off by an attribute order reads exactly like a check that passed. It now matches `viewBox`
anywhere in the tag and treats "no charts found" as a failure.
