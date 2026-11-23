# Stage 4 report — WebShop (exploratory; 1.5B, 40 steps, seed 0)

Design: DECISIONS D10. Not pre-registered (PREREG_v1 covers ALFWorld Stages 1–3); every result here is exploratory.

**Setup.**
- 16 goals × 8 rollouts per step, 15 turns, 40 steps, seed 0.
- Dev: 128 goals (sessions 500–627), 1 attempt each, every 10 steps. WebShop's standard test goals (0–499) were never touched.
- Seed 1 was queued on 11/21 at the lowest priority (D14). It will very likely not run before the 11/29 freeze, so everything below is **single-seed**.

Evidence:
- `results/babel/stage4/summary.json`, `analysis/babel/STAGE4_TABLES.md` (`python -m analysis.stage4`)
- dynamics: `analysis/babel/DYNAMICS_s4.md`, `results/babel/dynamics/runs/s4_*.json`
- offline audit: `results/babel/stage4/audit_ws_q{15,3b}_*.json`, STAGE0_REPORT Appendix B
- infrastructure fix (shared-server worker pool): D12

## 1. Arms

| arm | progress signal | coupling | outcome |
|---|---|---|---|
| C0 | none | — | success (score = 1) |
| C0graded | none | — | graded task score ∈ [0, 1] |
| W3·C1 | W3 (planner-free page/option progress, `estimators/webshop.py`) | C1, β = .25 | success |
| W3~chrono·C1 | placebo: monotone in turn index only | C1, β = .25 | success |
| W3~shuffle·C1 | placebo: W3's values permuted within trajectory | C1, β = .25 | success |
| GiGPO(1) | native GiGPO step-level grouping | — | success |

## 2. Results (per goal, steps 30 + 40 averaged, game-paired bootstrap 10k; interval covers goals only)

| comparison | Δ success [95% CI] | Δ score [95% CI] |
|---|---|---|
| W3·C1 − C0 | **+.059 [+.016, +.105]** | **+.147 [+.091, +.201]** |
| W3·C1 − W3~chrono·C1 | −.012 [−.059, +.035] | −.026 [−.082, +.029] |
| W3·C1 − W3~shuffle·C1 | +.008 [−.039, +.059] | +.056 [+.006, +.104] |
| W3~chrono·C1 − C0 | +.070 [+.023, +.121] | +.173 [+.110, +.237] |
| W3~shuffle·C1 − C0 | +.051 [+.008, +.094] | +.091 [+.029, +.151] |
| GiGPO(1) − C0 | +.035 [−.008, +.082] | +.152 [+.096, +.207] |
| W3·C1 − GiGPO(1) | +.023 [−.023, +.074] | −.005 [−.059, +.049] |
| C0graded − C0 | −.016 [−.051, +.020] | **+.244 [+.192, +.296]** |

## 3. What this says

1. **W3·C1 beats C0, but not its chrono placebo.**
   - The chrono placebo pays "progress" just for taking another turn. It does as well as W3 on success (W3 − chrono = −.012) and on score (−.026).
   - So on WebShop at 1.5B the gain from adding a C1 progress term is **not attributable to W3's state information**. A dense, position-monotone bonus is enough.
   - This is the outcome the Stage 0 audit warned about: the chrono placebo already reached partial correlation .22 (1.5B) and .37 (3B) offline.
   - W3 does beat the shuffle placebo on score (+.056 [+.006, +.104]), so its per-step *ordering* carries some information beyond density.
2. **Why a turn-count bonus helps on WebShop.**
   - The dominant 1.5B failure is running out of the 15-turn budget before buying (STAGE0 Appendix B).
   - The C1 arms neither shorten episodes (length 9.4–10.3 vs C0 10.1) nor cut invalid actions (invalid rate .67–.76 vs C0 .70), so neither explains the gain.
   - Late train success: W3·C1 .143, chrono .097, shuffle .084, C0 .052.
   - A mechanism we can state but not yet prove [unverified]: any non-zero step reward breaks ties inside all-fail groups (zero-advantage rate W3·C1 .35, chrono .19, vs C0 .75), so the policy gets *some* gradient on every group.
     On WebShop, more gradient on all-fail groups seems to matter more than whether that gradient points at the right step.
3. **The graded outcome is the largest single effect, and it is on score, not success.**
   - C0graded improves score by +.244 but not success (−.016). The policy learns to buy partially matching items.
   - This is a reward-specification effect, not credit assignment. A reported "score" gain on WebShop should always be paired with success.
4. **Credit fidelity in vivo is poor for every progress arm.**
   - The share of positive advantage on Φ_env-backward steps is .43 (W3), .57 (chrono), .26 (shuffle).
   - The share of negative advantage on Φ_env-progress steps is .29–.34.
   - The proxy−true gap is small (.13–.20), but cycle mass is high for the placebos (5.2, 7.9) and not for W3 (.16). The placebos pay for page loops; W3 does not.
   - So W3 is *less hackable* than its placebos while giving the same end performance. That difference may matter at longer horizons [unverified].

## 4. Limitations

- One seed. Dev differences under ~.06 (success) are not distinguishable from training noise, which this design cannot measure.
- 40 steps. The chrono placebo's loop-paying (cycle mass) might turn into hacking with more training, as the "pays inert" arm did on ALFWorld (Stage 3). Not tested.
- 1.5B only. The 3B audit says 3B mostly fails on turn budget (7.2 "Next >" clicks per episode), so a 3B run would need a larger turn budget to be informative.
