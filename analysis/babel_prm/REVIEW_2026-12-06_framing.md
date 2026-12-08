# Reassessing the report's framing: back to the original questions

2026-12-06, PRM track (Hanyu). Compares the current write-up direction with the original plan and the v3 poster, checks it
against the literature, and switches the report to the original-spine framing (§5). **Status: Hanyu's choice; pending
Wendy's confirmation** (`shared/requests/2026-12-06_decisions_for_wendy.md`). Supersedes the claim and research questions
of `REVIEW_2026-12-03.md` §7.1; the presentation rules there still apply except where §5 says otherwise.

## 1. How the direction changed

| | Original design (11/11) + PREREG_v1 | v3 poster | Review §7.1 (12/5) |
|---|---|---|---|
| **Question** | What progress signal, entering the advantage in what way, stably raises held-out success without being hacked? Positioned as controlled measurement, not a new algorithm; negative results get equal space (`docs/RESEARCH_DESIGN.md` §1, §9). | Can a denser reward help a 1.5B agent learn better, stably and on unseen tasks? Can we tell before training whether it will be hacked? | Wasted behavior is the first-order constraint; a revisit penalty gives most of the gain. |
| **Structure** | estimator, coupling and strength axes; H1a/H1b (content helps), H2 (our coupling ≥ others) | RQ1 Better · RQ2 Stably · RQ3 Measurable | RQ1 content · RQ2 mechanism of the revisit penalty · RQ3 measurement · RQ4 scope |
| **Main finding** | — | "same error rate, opposite outcomes" (since retracted) | the revisit penalty, sealed +30.2 |

The revisit penalty was not in the plan. It came from the 11/28 pivot to screening 2025–26 methods (DECISIONS D20b): the
anti-loop-only arm (N7) was added as a mechanism control for the best progress-based arm (D25), and its gain then became
the headline. It is pre-registered through PREREG_v2, not PREREG_v1. The line from the original question to it is
defensible, but §7.1 presented it as the study's subject rather than as what the study found.

## 2. What the data say about the original questions

| original question | answer | sign |
|---|---|---|
| **Better:** does progress content help on unseen games? | Yes, modestly: +7.1 over GRPO and +9.4 over its own shuffled placebo, every seed positive (PREREG_v1, sealed). Adds +9.3 on top of the revisit penalty (sealed, secondary). | positive |
| Is our coupling better than existing ones (H2)? | No: −1.1 [−3.4, +1.3] against the Tev-style baseline. GiGPO, with no estimator, beats the progress arm by +2.7 [+0.1, +5.4]. | negative |
| Does coupling fidelity predict which method trains best? | No: the most faithful coupling (C1) is not the best-training one (`FINAL_REPORT.md` Q2). | negative |
| **Stably:** what makes a dense reward help or fail? | Whether it charges for wasted moves. A revisit penalty alone gives +30.2 (sealed), most of the best method's +39.4. The same penalties on random turns give +1.2. Penalizing only genuine returns teaches the agent to stand still (−7.7, learned gaming). Paying wasted steps at scale gains nothing; at a sixteenth of the volume it is harmless. | positive, mechanistic |
| Does a learned critic or value fix it? | No: E6·C1, PPO and Turn-PPO land 21–28 points below the revisit penalty (one seed). | negative |
| **Measurable:** can we tell before training? | Partly. Accuracy metrics cannot: on moving steps the turn-number placebo agrees with the planner more often (.73) than the real estimator (.50). Loop-closure error separates placebos from real potentials but also flags E4, E4f and E7. The injection arm's signature is present at step 0. Predicting *success* rests on single-seed runs. | mixed; weak on prediction |

Sources: review §8.2, §8.4; `analysis/babel_prm/overview/index.html`.

## 3. Where the literature puts us

**The revisit penalty is not new.**
- Dupty et al. (arXiv 2610.25957, Oct 2026, no venue yet) penalize any step whose observation already appeared in the
  episode (exact string match), on ALFWorld and WebShop with Qwen2.5-1.5B in verl-agent, trained with PPO for 300
  steps. Their ablation at 100 steps: 39.1% → 57.8% success (seen games); repetitive actions fall from 45% to 12%;
  95.3% against a re-trained GiGPO's 89.1% at 300 steps. They have no placebo, no decomposition, no comparison with
  progress rewards, no GRPO and no pre-registered held-out test; WebShop gains were small.
- Classic RL studies the same idea as episodic novelty or count bonuses. Henaff, Jiang & Raileanu (ICML 2023) show
  episodic bonuses work best when episodes share little structure, which describes ALFWorld (a new layout every game).
- Consequence: we cannot claim the method. We can claim controlled evidence for it under GRPO, a pre-registered held-out
  test, mechanism controls no one else has (placebo, non-additive split, learned gaming when one route is closed), and a
  head-to-head against progress rewards. Dupty et al. become corroboration from a different algorithm and budget.

**Process rewards for agents.** Setlur et al. (ICLR 2025): progress measured as advantage under a prover helps RL (5–6×
sample efficiency). ReasonRAG (NeurIPS 2025): process beats outcome rewards for agentic RAG. RLVMR (ICLR 2026):
rule-verified meta-reasoning rewards on ALFWorld, partly by cutting redundant actions. GiGPO (NeurIPS 2025): step-level
credit by grouping repeated states. Our RQ1 agrees that content helps, but a much cheaper term beats it in the same
setting, so progress-reward methods should be compared against a revisit penalty.

**Process-reward hacking.** Gao et al. (arXiv 2024): process rewards farmed by repeating correct but unnecessary steps.
Cheng et al. (NeurIPS 2025): summation credit assignment collapses PRM training. Our loop payout is the agent analogue;
the returns-only arm is a clean case of learned gaming; the 30%-inert arm is not one (a reward wrong from step 0), a
distinction the field often blurs.

**Content versus density.** "Spurious Rewards" (ICML 2026): random rewards improve Qwen2.5-Math in RLVR; a follow-up
attributes this to benchmark contamination. In our agent setting a shuffled progress signal hurts and random-turn
penalties do nothing: content and targeting matter.

**Theory.** Potential-based shaping cannot create positive-reward cycles (Ng, Harada & Russell 1999; the bicycle of
Randløv & Alstrøm 1998). Recent LLM work applies it to process rewards (TIPS 2026, OPRL 2025). Loop-closure error
measures how far a reward is from a potential, which anchors the measurement thread.

## 4. Is the §7.1 framing meaningful?

The mechanism controls, the pre-registered comparison with progress rewards and the measurement angle are informative.
Three risks in leading with "wasted behavior is the first-order constraint":
1. **The headline is a known method.** A reader's first question is "isn't this a count bonus?", and a concurrent paper
   shows the same gain.
2. **It generalizes past the evidence:** 1.5B, ALFWorld, 50 steps. GRPO alone reaches 72.8% on ALFWorld at 150 iterations in the
   GiGPO paper, so the penalty may mainly speed up early learning (Dupty et al.'s 300-step result partly argues against
   this; our 150-step runs land 12/7).
3. **It drops the study we designed and pre-registered.** H2's null and the coupling-fidelity non-result disappear, and
   the course explicitly rewards honest negative results.

Wendy endorsed the wasted-behavior line on 12/4. The framing below keeps that finding as the central answer and changes
where it sits, not whether it leads.

## 5. The framing for the report (Hanyu, 12/6; pending Wendy's confirmation)

**Claim.** We set out to design progress rewards that help a small LLM agent learn under GRPO, and to tell before
training which ones would fail. A task-stage progress reward helps on held-out games, and its content matters (+7.1 over
GRPO, +9.4 over a shuffled placebo, pre-registered). But our coupling is no better than existing ones, and accuracy
against a planner does not predict which rewards help. The deciding property is whether a reward charges for wasted
moves: a plain penalty on revisiting a state, with no progress estimate, gives most of the best method's gain; the same
penalties on random turns give nothing; penalizing only one kind of waste teaches the agent the other. Progress credit
still adds on top.

**Research questions.**
- **RQ1 Better.** Does a progress reward's content improve held-out success, and does our coupling beat existing ones?
  (H1a, H1b, H2; secondary arms including GiGPO; WebShop.)
- **RQ2 What makes a dense reward help or fail?** (The wave-2 decomposition; the invalid-action control; the split of
  the revisit penalty; the placebo; learned gaming; the injection dose result; the critic rungs.)
- **RQ3 Measurable.** Can we tell before training? (The offline audit: accuracy against loop-closure and inert-pay; the
  step-0 signature; honest about weak predictive power.)
- **Robustness** (a subsection plus Limitations, not a fourth question): the standard-baseline control, seed noise,
  training budget (the 30 → 50-step reversal; the 150-step runs on 12/7), one model and one main environment.

**Kept from §7.1:** the name "revisit penalty"; single-seed labelling with the ~10-point bar; GiGPO plainly in RQ1; the
critic rungs in the appendix with one sentence in the text; the budget as a finding (now in Robustness); the injection
experiment as a dose result (now in RQ2); American English in `report/`.

**Changed from §7.1:** the lead claim and the order of questions; RQ4 becomes Robustness; the revisit penalty is
presented as a known idea (episodic novelty; Dupty et al.) that we test under controls, not as our method.

**Related Work must cover:** Dupty et al. 2026 and episodic novelty bonuses (Henaff et al. 2023); process rewards for
agents (Setlur et al. 2025, ReasonRAG, RLVMR, GiGPO); process-reward hacking (Gao et al. 2024, Cheng et al. 2025);
potential-based shaping (Ng et al. 1999); content versus density (Spurious Rewards and its critique).

**Title options.** "What Makes a Progress Reward Work for a Small LLM Agent? Mostly, Charging for Wasted Moves";
"Progress Rewards for Small LLM Agents: What Helps, What Fails, and What You Can Tell Before Training".

## Sources

- Dupty et al. 2026, *Productive State-Space Exploration for Multi-turn RL in LLM Agents*, arXiv 2610.25957.
- Henaff, Jiang & Raileanu, ICML 2023, *A Study of Global and Episodic Bonuses for Exploration in Contextual MDPs*.
- Setlur et al., ICLR 2025, *Rewarding Progress: Scaling Automated Process Verifiers for LLM Reasoning*.
- Cheng et al., NeurIPS 2025, *Stop Summation: Min-Form Credit Assignment Is All Process Reward Model Needs for Reasoning*.
- Feng et al., NeurIPS 2025, *Group-in-Group Policy Optimization for LLM Agent Training* (GiGPO).
- RLVMR, ICLR 2026, *Reinforcement Learning with Verifiable Meta-Reasoning Rewards for Robust Long-Horizon Agents*.
- Zhang et al., NeurIPS 2025, *Process vs. Outcome Reward: Which is Better for Agentic RAG Reinforcement Learning*.
- Shao et al., ICML 2026, *Spurious Rewards: Rethinking Training Signals in RLVR*; critique: *Reasoning or Memorization?*
  (arXiv 2507.10532).
- Gao et al. 2024, *On Designing Effective RL Reward at Training Time for LLM Reasoning*, arXiv 2410.15115.
- Ng, Harada & Russell, ICML 1999; Randløv & Alstrøm, ICML 1998.
- TIPS (arXiv 2603.22293); OPRL (arXiv 2509.19199); RAGEN (arXiv 2504.20073).
