# PREREG_v3 — Stage 5 wave 2: the §6a cut only

Status: **frozen on commit.** This document changes exactly one thing in `PREREG_v2.md` and leaves everything
else in force. Any further change needs a `PREREG_v4.md`.

## 1. What changes, and nothing else

`PREREG_v2 §6a` set the deadline cut at **2026-12-02 00:00 ET**. This version moves it to
**2026-12-05 00:00 ET**. Every other clause of v2 — the frozen arm selection, the primary endpoint, the P1/P2
comparisons, the Holm scope over 2 × arms, the seed-pooling, the sealing procedure, the kill rules, the
no-extension stopping rule at step 50, and the whole of §6a's *ordering* (seeds given up from the lowest-ranked
arm first; an arm that loses every seed reported as not confirmed; its wave-1 number never promoted into the
primary table; a shrunken Holm scope stated in the report) — stands exactly as written in v2.

The step budget does **not** change. Wave 2 still ends at step 50 per arm and seed. This is only a change to
how long the queue is allowed to take.

## 2. Why

§6a's 12-02 00:00 cut was derived from "everything finished by Wednesday noon". That instruction referred to
**printing the poster for the 2026-12-03 poster session**. The **report deadline is 2026-12-07**
(`shared/requests/2026-12-01_stage5_cut_and_autopilot_zh.md` §1, raised by Hanyu; confirmed by Wendy on
2026-12-01). The cut was therefore calibrated against a deadline that does not apply to the report it governs,
and under it five wave-2 seeds that would finish on 12-02–12-04 would have been excluded from the primary
comparison for no methodological reason.

2026-12-05 00:00 ET leaves the sealed evals (~1.5 h), the one-shot unseal and the §4 statistics (~0.5 h) and the
writing comfortably inside 12-07.

## 3. What I knew when I wrote this (declared, not minimised)

A cut moved after seeing results is not a pre-registration, so here is exactly what existed and what was read.

**Did not exist** at this commit, and so could not have been read:
- any Stage 5 `valid_unseen` sealed eval file (`eval/sealed_s5_*` is empty);
- any Stage 5 sealed manifest (`results/babel/stage5/sealed_manifest.json` absent);
- any wave-2 `valid_seen` or train-probe evaluation (the first four were queued, not finished).

**Did exist and was read:** per-step training telemetry for the wave-2 runs that had started — step counts,
`timing_s/*`, and train-set `episode/success_rate` for individual steps (for example `s5_N4_C1L_s1` at .188 and
`s5_N7_C0L_s1` at .047 on single steps). Two runs had reached step 50 (`s5_B3_MVPO_s1`, `s5_N4_C1L_s1`), one was
at step 28 and one had a step-25 checkpoint.

**Did exist and was not read:** per-step `dev` success for the wave-2 runs. The dumps are on disk
(`runs/s5_*/fx/val/`, 2–5 files per run) and `analysis.dynamics` deliberately excludes runs under 10 logged
steps from its tables (D46), so no wave-2 dev number has entered any report or table.

**Why this does not make the new cut outcome-selected:** the new cut applies uniformly to all nine runs of all
three arms; it is not conditioned on which runs are ahead. The five runs it rescues are the five that had not
started, and which runs those were is a consequence of queue priority, not of any result. Nothing read above
distinguishes the arms on the primary endpoint, which is sealed and untouched. The report states this deviation
in `STAGE5_REPORT.md` §3 rather than presenting v3's cut as if it had been the plan all along.

## 4. Enforcement

The cut is enforced in code, single-sourced, with a test that the two users of it agree
(`test_stage5_cut_is_single_sourced`):
- `src/analysis/stage5_endpoint.py` `CUT_ISO` — excludes from the manifest any run whose merged actor
  (`final_hf`) appeared after the cut, printing why;
- `src/train/autopilot.sbatch` `FX_STAGE5_CUT` — refuses to submit a sealed eval for such a run.

§6a is a deadline on **time**: a run that reaches step 50 after the cut is excluded whatever step it reached.
Before 2026-12-01 neither file enforced that, so a late finisher would have earned a valid `_step50` sealed file
and entered the primary comparison (D52). That is fixed independently of this version's cut time.

## 5. Unchanged from v2, restated because it is what the deadline pressure would bend

- Wave 2 ends at **step 50**. No extension, no reporting a shorter horizon alongside runs that reached 50.
- A wave-1 ranking is **never** reported as a result on its own (v2 §7.1).
- A pooled effect whose seeds disagree in sign is reported as **seed-dependent** and not claimed as a method
  effect, whatever the pooled interval says (v2 §4).
- The sealed split is opened **once**, by one script, after the manifest is committed and its hashes verified.
