# How to finish Stage 5 — exact steps, in order

For whoever closes this out: Wendy, Hanyu, or a later agent session. Everything below is written and tested;
this file is the ordering, not new work. `python -m analysis.stage5_status` prints which step you are on.

**The one step that cannot be got wrong:** the sealed manifest must be **committed and pushed before the
unseal runs**. Once it is committed, `manifest` **refuses to rewrite it** (D110) — rewriting would
re-hash whatever the sealed files now contain, so `verify` would pass against the new bytes and a change
would become invisible. If you want to check the files, that is exactly what `verify` is for. That commit is the evidence that the hashes were fixed before anyone saw a number. Unsealing
first and committing after produces the same files and proves nothing.

All commands run from the repo root with `PYTHONPATH=src` and the `fluxpo` conda env active:

```bash
cd /data/user_data/$USER/FluxPO
source /data/user_data/$USER/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo
export PYTHONPATH=src
export GIT_SSH_COMMAND="env -u SSH_AUTH_SOCK ssh -o IdentitiesOnly=yes -i $HOME/.ssh/id_ed25519"   # D-note: the
# forwarded agent key belongs to another account and makes push fail with "Repository not found"
```

## 0. Where things stand

```bash
python -m analysis.stage5_status
```

It lists each selected arm × seed with steps, merged actor, which evals exist, and the single next action. A
run that is neither finished nor queued is flagged `ATTENTION`, and a run crashing in a requeue loop is
flagged `!! N requeue(s) after failure on <node>` — that is a hard failure disguised as queueing (D56), not
something to wait out. The fix is to exclude the node in `src/train/submit_arm.sh` and resubmit.

## 1. Wait for the runs, or let the cut decide

The deadline cut is **2026-12-05 00:00 ET** (`PREREG_v3`, amending `PREREG_v2 §6a`). It is enforced in code
from one place — `analysis.stage5_endpoint.CUT_ISO`, mirrored by `FX_STAGE5_CUT` in `autopilot.sbatch`, with
`test_stage5_cut_is_single_sourced` asserting the two agree. §6a excludes a run that has not reached step 50
by then **whatever step it reached**, so do not extend a run past the cut and do not evaluate a partial
checkpoint as if it were step 50.

If a run is short at the cut: its seed is dropped, seeds are given up from the lowest-ranked selected arm
first, and an arm that loses every seed is reported as **not confirmed** with its wave-1 number **never**
promoted into the primary table. If dropping an arm shrinks the Holm scope, say so in the report, because a
smaller scope flatters the survivors.

## 2. Sealed evals (the autopilot does this; do it by hand only if it is dead)

`PREREG_v2 §5.1` forbids any sealed eval until every selected arm × seed has reached step 50 or been
excluded. The autopilot enforces that gate and submits them. Check it is alive:

```bash
squeue -u $USER -o '%.10i %.14j %.8P %.2t %R' | grep autopilot
```

Two instances run behind a lock file (`$W/autopilot.lock`), one on `lilab`, one on `preempt`. If both are
gone, resubmit — and remember Slurm freezes the script at submit time, so a code change needs a resubmit
(D37):

```bash
sbatch -p lilab --qos=lilab_qos src/train/autopilot.sbatch
sbatch -p preempt --qos=preempt_cpu_qos src/train/autopilot.sbatch
```

## 3. Manifest → **commit** → verify → unseal

**Committing a WRONG manifest is the one mistake with no cheap undo.** Once the file is git-tracked,
`manifest` refuses to rewrite it — by design, because the commit is what dates the hashes — so a
premature or empty manifest would block the real one forever. That happened once on 2026-12-02 and was
reverted within the minute. If it happens again: `git revert` the bad commit, or set `FX_REMANIFEST=1`
and record in DECISIONS why re-sealing was legitimate. Never set that flag to "make it work".

**The autopilot now does the manifest and its commit for you** (D65), as soon as every selected arm × seed
has both a merged actor and its sealed eval. Watch for this line in its log:

```
stage5: MANIFEST COMMITTED AND PUSHED - the unseal is now unblocked (manual)
```

If you see it, skip to `verify`. If it says the commit or push failed, commit the manifest by hand **before**
unsealing. It never runs the unseal. `FX_AUTO_MANIFEST=0` disables it. The manual sequence is still:

```bash
python -m analysis.stage5_endpoint manifest        # hashes only; prints what is still missing
git add results/babel/stage5/sealed_manifest.json && git commit -m "[stage5] sealed manifest" && git push
python -m analysis.stage5_endpoint verify          # must print 0 changed, 0 missing
FLUXPO_UNSEAL=1 python -m analysis.stage5_endpoint unseal
```

`manifest` reads `*.meta.json` and file bytes for sha256 only and never parses a success field, so it is safe
to run at any time. It reports two separate lists and only the first one blocks:

- **`missing`** — the sealed eval has not been written yet. **Wait.**
- **`excluded`** — §6a has excluded that seed (its merged actor appeared after the cut, or its eval is
  tagged at a step other than 50). It will never arrive, so it must **not** block, and the manifest is
  committed without it.

Until 2026-12-02 both landed in `missing`, so one seed missing the cut — the case the pre-registration
explicitly provides for — left the manifest permanently uncommittable and produced no endpoint at all,
with a symptom identical to "still training". The autopilot's own duplicate existence check had the same
blind spot and has been removed; `manifest` is now the single gate. `unseal` re-verifies every hash before reading anything, refuses without
`FLUXPO_UNSEAL=1`, computes P1 (X − C0) and P2 (X − E3·C1) for every selected arm with seeds pooled and a
10k game-paired bootstrap, and applies Holm over **all** P1 and P2 comparisons together. It writes
`results/babel/stage5/primary_endpoint.json` and `analysis/babel/STAGE5_ENDPOINT.md`.

A pooled effect whose seeds disagree in sign is reported as **seed-dependent** and is not claimed as a method
effect, whatever the pooled interval says.

**State which seeds each arm actually pooled.** Excluding a seed can change a verdict: in the end-to-end
test, an arm that flips sign on seed 3 becomes plainly *beneficial* once §6a drops that seed. The
machinery is right — the per-seed entries carry their seed number — but a reader who is not told that the
arm pooled 2 seeds and not 3 has no way to see why it stopped being seed-dependent.

If an arm loses **every** seed, `unseal` now prints `NOT CONFIRMED <arm>`, drops its two comparisons from
the Holm scope, and prints the reduced scope — copy that sentence into the report, because a smaller scope
raises every surviving arm's adjusted threshold and so flatters it. Until 2026-12-02 that case crashed the
unseal with an opaque `TypeError`, which would have happened after the manifest was committed and under
deadline; it is the case `PREREG_v2 §6a` explicitly allows, and there is now a test for it.

## 4. Secondaries, then the write-up

```bash
python -m analysis.stage5                  # screen table, selection, per-task-type, coupling internals
python -m analysis.dynamics extract --runs s5_ && python -m analysis.dynamics report --prefix s5_
python -m analysis.stage5_mechanism        # what the anti-loop term actually penalises
python -m analysis.stage5_divergence       # when the paired arms stop being the same run
python -m analysis.stage5_hacking          # §6 hacking flag + casebook
python -m analysis.eval_unsealed           # retention / acquisition vs the untrained base
python -m analysis.patterns_stage5         # behaviour-pattern families on the winners (§4 secondary)
python -m analysis.export_pergame          # per-game files for collaborators (refuses sealed)
python -m analysis.audit_report_numbers    # every quoted number vs its source json — must print no mismatch
python -m analysis.site_data_stage5 && python -m analysis.site_build && python -m analysis.site_build --check
# then PUBLISH it — `--check` only proves repo-vs-sources, never repo-vs-live (D111):
#   Artifact publish, url https://claude.ai/artifact/8s3Qx3k1S5LWCC2fkLz8Dg, analysis/babel/site/fluxpo_progress.html
```

Then publish the page as a new version of the existing artifact (same URL), and update:

- `STAGE5_REPORT.md` — the primary table, and §3 keeps the declared deviations (including the `PREREG_v3`
  cut amendment and that §6a was not enforced in code until 2026-12-01, D52).
- `FINAL_REPORT.md` — Headline 1, the §5 completion table, and the unfinished-items table.
- `DECISIONS.md` — one entry for the unsealing, naming the manifest commit and the unseal commit.

## 4b. The poster, and the exploratory replication

Neither is on the Stage 5 critical path, but both exist and both have a tool you will not find by guessing:

```bash
python analysis/babel/poster/check_overlap.py     # colliding or clipped chart labels — run before any reprint
python -m analysis.audit_report_numbers           # also covers 15 of the poster's numbers, panel-anchored
python -m analysis.stage3_replication             # the two-false-positives contrast, per seed
```

- **Printing the poster: export the PDF from the artifact, not from `FluxPO_poster.pptx`.** That pptx was
  last modified 16:27 on 12-02 and both chart corrections landed after it (D117, D119), so a print from it
  reproduces a scatter whose axis understates every effect by half and a null row whose interval is drawn
  [−1.6, +1.3] instead of [−3.4, +1.3]. If the deck must be kept, replace just those two panels from
  `poster/figures/*.svg` (PowerPoint imports SVG) — `poster/figures/README.md` says what was wrong with
  each. The audit fails if those figures fall behind the poster.
- **Poster** (`analysis/babel/poster/`, published at <https://claude.ai/artifact/58bWmEQiowbcdZfREAuXno>):
  48 × 36 in, Export PDF from that page. Its README states the two claims it must not be allowed to drift
  back into, the body-text floor of 29px, and why the colours are the progress page's. A 48-inch sheet is
  reviewed as a thumbnail and first seen full size once printed, so run the overlap check, not your eyes.
- **Stage 3 replication** (`s3_E1err_fpi30_s1`, `s3_E1err_fpb30_s1`): a second seed for the contrast the
  poster leads with. Submitted **held** so it cannot take a scheduling window from the four wave-2 runs;
  a background guard releases it once none of those is queued any more, or release by hand with
  `scontrol release`. **Exploratory**: Stage 3 is single-seed by design (`PREREG_v1 §3`), so this never
  enters P1/P2 and must be reported with its n and its origin (D87, D91). With one seed the tool says
  `n=1, no agreement to assess` — that is deliberate; do not read it as a replication.

## 5. What must not happen

- Do not move the cut again without a new frozen `PREREG_v4.md` that declares what was already known.
- Do not report a wave-1 ranking as a result on its own (`PREREG_v2 §7.1`).
- Do not read `N4 − N7 ≈ 0` as equivalence. The wave-1 interval covers game sampling only, carries no seed
  variance, and its upper end exceeds the smallest effect this project has called beneficial
  (`STAGE5_REPORT §1a`). The two arms also stop sharing rollouts after one gradient step
  (`STAGE5_DIVERGENCE.md`).
- Do not describe the anti-loop term as a pure anti-loop mechanism: about 40% of what it penalises is the
  agent failing to change the state and ~9% is information-gathering (`STAGE5_MECHANISM.md`). The arm that
  separates these, `C1Lret`, is exploratory and outside the pre-registered family (D55, D61).
- Do not report wall-clock as a method cost. Per-step time is set by the node, not the coupling (D29, D35,
  D51).
