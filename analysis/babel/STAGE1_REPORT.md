# Stage 1 report — screening (1.5B, 30 steps, seed 0)

Status: **complete** (all 14 arms reached step 30; 2026-11-19). Selection applied mechanically per PREREG_v1 §3/§6 on 2026-11-21.
Sealed valid_unseen has not been read. Everything here is from the dev split (128 held-out train-task games, 1 attempt, T = .4),
unsealed valid_seen / train-probe evaluations, and the training-dynamics record.

Evidence:
- selection and flags: `results/babel/stage1/summary.json`, `results/babel/stage1/table.md`, per-run `results/babel/stage1/runs/*.json`
- dynamics: `analysis/babel/DYNAMICS_s1.md`, `results/babel/dynamics/runs/s1_*.json`, `analysis/babel/figs/dynamics_s1.png`
- end-of-run evals: `analysis/babel/EVAL_UNSEALED.md`, `results/babel/eval/unsealed_summary.json`
- run hygiene / failures: `analysis/babel/DECISIONS.md` D11, D12

**Read every number here as a single-seed screen.** With 128 dev games and 1 attempt, one game = .008, and the binomial SE of a
difference between two arms is about .045. No Stage 1 difference below ~.09 is distinguishable from noise. That is why
Stage 2 re-runs the selected arms with 3 fresh seeds and 50 steps.

## 1. Dev results and selection

| ID | Arm | dev@10 | dev@20 | dev@30 | dev score (20/30) | train succ (last 5) | invalid (last 5) | §6 flag |
|---|---|---|---|---|---|---|---|---|
| S1-01 | C0 | .094 | .117 | .172 | .144 | .109 | .192 | |
| S1-02 | E1·C1(.25) | .164 | .219 | .188 | .204 | .134 | .232 | kill (invalid >.30 at steps 17–19) |
| S1-03 | E1~shuffle·C1 | .078 | .141 | .125 | .133 | .083 | .285 | |
| S1-04 | E3·C1(.25) | .141 | .164 | .156 | .160 | .100 | .217 | |
| S1-05 | E3~shuffle·C1 | .141 | .148 | .164 | .156 | .102 | .199 | |
| S1-06 | E3·C2(η=.25) | .148 | .211 | .227 | .219 | .125 | .184 | |
| S1-07 | E3·C8 | .094 | .117 | .117 | .117 | .116 | .375 | kill (invalid rising to .44 at the end) |
| S1-08 | E2·C1 | .141 | .148 | .117 | .133 | .092 | .234 | kill (steps 4–6) |
| S1-09 | E3·C5(c=.5) | .164 | .141 | .164 | .152 | .161 | .039 | |
| S1-10 | E3·C5(c=.25) | .133 | .086 | .188 | .137 | .133 | .047 | |
| S1-11 | E3·C6(λ=.25) | .102 | .188 | .227 | .208 | .125 | .141 | |
| S1-12 | E3·C6(λ=.1) | .070 | .117 | .164 | .141 | .133 | .238 | |
| S1-13 | GiGPO(ω=1) | .133 | .211 | .227 | .219 | .167 | .176 | kill (steps 9–16) |
| S1-14 | GiGPO(ω=.5) | .094 | .156 | .172 | .164 | .158 | .277 | kill |

**Selection (mechanical).** Primary Stage 2 arms:
- C0
- E3·C1
- E3~shuffle·C1
- E3·C2: top planner-free arm. E3·C1 is second, so the three-arm tie rule does not fire.
- E3·C5(.5): best C5
- E3·C6(.25): best C6

Both GiGPO strengths and E1·C1 hit the invalid-action kill rule.

**Conflict with the pre-registration (D13; request `shared/requests/2026-11-21_stage1_kill_conflict.md`).** PREREG §3 says
E1·C1 is always in Stage 2, and §6 says killed arms are excluded. The 30% invalid-action threshold is noisy at this scale:
- C0 itself reached .30/.31 at steps 3–4.
- E1·C1 crossed it only at steps 17–19.
- GiGPO(1) has a lower late invalid rate than C0 (.176 vs .192).

Default taken: E1·C1 and GiGPO(1) run in Stage 2 as **labelled secondary arms**. They are outside the Holm family and the §5
unsealing condition. Per Wendy's 11/21 instruction ("做最完整的"), every other Stage 1 arm also runs 3 seeds as secondary (D14).
This lets Stage 2 test whether the single-seed screen itself was reliable.

## 2. What the screen suggests (hypotheses for Stage 2, not conclusions)

1. **E3·C1 at β = .25 does not separate from its own placebo on dev** (.160 vs .156) and is close to C0 (.144).
   The exact planner reference E1·C1 is the highest of the C1 arms (.204), but on one seed.
   - Unsealed valid_seen vs the untrained base: E3·C1 β=.5 +.105 [+.064, +.150]; the E3 shuffle placebo +.025 [.000, +.052]
     (`EVAL_UNSEALED.md`; the C0 and β=.25 evals are still running, so this is not yet a vs-C0 comparison).
2. **Couplings that change the advantage structure (C2, C5, C6) change the dynamics far more than C1 does** (§3).
   They do not clearly change dev success.
3. **Native GiGPO (ω=1) ties for the best dev score** (.219) and has the highest late train success (.168).
   It is therefore the baseline to beat, which is why it was kept as a secondary arm.

## 3. Training dynamics: what each coupling actually does to credit (late = mean of the last 10 steps)

From the per-trajectory dumps (`fx/traj`). True progress is measured with the exact h* instrument, which the arms never see.

| arm | train succ | invalid | neg. adv. on true-progress steps | pos. adv. on backward steps | +credit share in failed traj | zero-adv. rate | entropy (sum) |
|---|---|---|---|---|---|---|---|
| C0 | .127 | .193 | .290 | .056 | 0 | .644 | 1460 |
| E1·C1 | .131 | .249 | .287 | .041 | .034 | .569 | 1550 |
| E1~shuffle·C1 | .093 | .265 | .273 | .091 | .036 | .614 | 1520 |
| E3·C1 | .101 | .215 | .245 | .059 | .010 | .647 | 1660 |
| E3·C2 | .129 | .181 | .430 | .275 | .206 | .191 | 1120 |
| E3·C8 | .126 | .304 | .442 | .203 | .205 | .245 | 1270 |
| E3·C5(.25) | .138 | .056 | .474 | .349 | .324 | .094 | 749 |
| E3·C6(.25) | .133 | .145 | .426 | .308 | .356 | .214 | 930 |
| E3·C6(.1) | .138 | .258 | .454 | .240 | .345 | .187 | 897 |
| GiGPO(1) | .168 | .199 | .307 | .059 | 0 | .605 | 1390 |
| GiGPO(.5) | .151 | .277 | .296 | .056 | 0 | .596 | 1460 |

(Placebo E3~shuffle, E2·C1 and E3·C5(.5) ran before per-trajectory logging existed and only have step-level metrics.)

What the in-vivo record shows:
- **C1 is a light touch.** At β = .25 the outcome term dominates. E1·C1 leaves almost the same share of true-progress steps
  with negative advantage as C0 (.287 vs .290). It reaches only 3.4% of failed-trajectory steps with positive credit, and it
  cuts the zero-advantage rate only from .64 to .57. Whatever E1·C1 does, it does through a small amount of extra signal in
  otherwise flat groups. This matches the Stage 0 coupling audit (C1 mis-sign ≈ .007).
- **C2/C5/C6/C8 are heavy-handed and mis-signed in vivo, as Stage 0 predicted offline.**
  - 43–47% of true-progress steps get negative advantage, and 20–35% of backward steps get positive advantage.
  - They remove most zero-advantage groups (zero-adv. rate .09–.25): every group now has a gradient, mostly a wrongly signed one.
  - They also collapse policy entropy (750–1120 vs 1460 for C0).
  - Yet their dev success is no worse, and C5/C6 cut invalid actions sharply (C5: .04–.06).
  - Working hypothesis: these couplings act mainly as a **dense, low-variance regulariser that sharpens the policy** (format/validity, less dithering), not as credit assignment.
  - Stage 2 tests this against the E3~shuffle placebo. If C5/C6's advantage over C0 survives 3 seeds while their credit is ~45% mis-signed, the gain is not "better credit".
- **Exact progress is not a silver bullet at 1.5B.** E1·C1's dev advantage over C0 at step 30 is only +.016. The larger dev-score gap (+.059) is within about 1.3 SE.
- **Early dynamics barely predict the final dev score** across the 14 arms (exploratory, n = 14).
  - The strongest association is the response-length clip ratio (ρ = −.61): arms whose generations hit the length cap more often end lower.
  - Early train success is uninformative (ρ = .18). `results/babel/dynamics/summary_s1.json`.

## 4. Run hygiene during Stage 1

Stage 1 took four submission rounds. The causes were all infrastructure; no training-logic changes (D11, D12):
- `ray stop --force` killed co-located arms' Ray clusters.
- The Ray object store was sized from the node's RAM, so jobs hit host OOM at 192 GB.
- NCCL hangs at DDP initialisation on three L40S nodes, and NVML errors on one node.

Since D12, every job logs host memory every minute (`fx/mem.jsonl`). Peak cgroup usage was ~240 GB including reclaimable page
cache, shmem ~17 GB, and anon ≤ 73 GB. Jobs auto-requeue on crashes (at most 3 times), and finished resume checkpoints are
deleted (`fluxpo_work` = 114 GB).

## 5. End-of-run valid_seen and train-probe (unsealed, seed 0, game-paired bootstrap 10k)

valid_seen: 140 games × 4 attempts (T = .4). train-probe: 128 fixed train games × 2 attempts. Source: `analysis/babel/EVAL_UNSEALED.md`,
`results/babel/eval/unsealed_summary.json`. C0 valid_seen = .139 (untrained base .082). Intervals cover games only, not seeds.

| comparison | valid_seen diff [95% CI] | train-probe diff [95% CI] |
|---|---|---|
| E1·C1 − C0 | +.045 [+.011, +.080] | +.031 [−.012, +.074] |
| E3·C1 − C0 | +.023 [−.009, +.055] | −.008 [−.055, +.039] |
| GiGPO(1) − C0 | +.066 [+.027, +.107] | +.078 [+.027, +.129] |
| E3·C2 − C0 | +.048 [+.014, +.084] | +.074 [+.027, +.121] |
| E3·C5(.5) − C0 | +.023 [−.013, +.061] | −.004 [−.059, +.047] |
| E3·C6(.25) − C0 | +.016 [−.023, +.057] | +.027 [−.023, +.078] |
| E1~shuffle − C0 | **−.043 [−.079, −.007]** | −.043 [−.086, −.004] |
| E3~shuffle − C0 | −.032 [−.068, +.002] | −.031 [−.070, +.008] |
| **E1·C1 − E1~shuffle** | **+.087 [+.052, +.125]** | +.074 [+.039, +.113] |
| **E3·C1 − E3~shuffle** | **+.055 [+.021, +.093]** | +.023 [−.020, +.066] |
| GiGPO(1) − E3·C1 | +.043 [+.009, +.077] | +.086 [+.035, +.137] |
| E1·C1 − E3·C1 | +.021 [−.016, +.059] | +.039 [−.004, +.082] |

What this adds to the dev screen (still one training seed):
- **The progress signal's content matters, not only its density.** A shuffled (random but equally dense) progress signal is *worse* than no progress
  at all (E1~shuffle −.043 vs C0). The real estimator beats its own placebo by +.087 (E1) and +.055 (E3) on valid_seen.
  This is the cleanest effect in Stage 1, and the main thing Stage 2 must confirm with 3 seeds.
- **Most of each arm's "gain over its placebo" is the placebo being harmful.** E3·C1 is only +.023 [−.009, +.055] over C0.
- **GiGPO(1) is the strongest arm on both splits.** It beats E3·C1 by +.043 (seen) and +.086 (probe).
  This argues strongly for keeping it in Stage 2 despite the §6 kill flag (D13).
- **E3·C2 beats C0 even though ~45% of its credit is mis-signed in vivo (§3).** This supports the "regulariser, not credit" hypothesis for C2.
