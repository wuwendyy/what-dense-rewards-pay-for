# HS-LexiFlux: retrospective mechanism-screen protocol

Frozen: 2026-07-29 UTC, before computing the HS-LexiFlux audit outputs.

Status: **new algorithm candidate, not a result**.  This is a retrospective
mechanism screen on already generated training rollouts.  It cannot establish
an optimization or held-out performance improvement.

HS means **halfspace-screened partial flux**.  The target is the real
complete-trajectory coverage bottleneck documented for LexiFlux on
clean/heat/cool/two-object ALFWorld tasks.

## Frozen operator

For a maximal contiguous segment \(C\) of transitions with exact
\(h^\*\)-labels, define the existing actor-measure-corrected raw potential
flux

\[
\Delta_t=h^\*(s_t)-h^\*(s_{t+1}), \qquad
q_t=\frac{m_g}{S_gw_t}\Delta_t ,
\]

where \(w_t>0\) is the action's realized actor-loss measure, \(m_g\) is the
minimum action measure in the prompt group, and
\(S_g=\max(1,\max_t|\Delta_t|)\).

Let

\[
\bar q_C=\frac{\sum_{t\in C}w_tq_t}{\sum_{t\in C}w_t}.
\]

HS-LexiFlux uses the one-sided projection

\[
p_t=\frac{1}{2}\left(q_t-\max(0,\bar q_C)\right).
\]

Missing rows receive \(p_t=0\).  A singleton segment is retained only when its
raw mass is nonpositive; a positive singleton is projected to zero.  The
sequence coefficient is

\[
A_t=A_{\mathrm{outcome}}+\beta p_t,\qquad 0\leq\beta<1/2.
\]

The fixed factor \(1/2\) keeps \(p_t\in[-1,1]\): \(q_t\in[-1,1]\) and the
subtracted term lies in \([0,1]\).

## Guarantees and limits

For every observed segment and every missing-label pattern,

\[
\sum_{t\in C}w_tp_t
=\frac{1}{2}\min\left(0,\sum_{t\in C}w_tq_t\right)\leq0.
\]

Before the fixed contraction, this is the weighted least-squares projection
of raw flux onto the nonpositive actor-mass halfspace.  It is the minimum
one-sided adjustment that prevents an observed segment from exposing positive
scalar process mass.

For a reversible subcycle \(L\) wholly contained in one exact segment \(C\),
raw potential mass is zero and

\[
\sum_{t\in L}w_tp_t
=-\frac{\max(0,\bar q_C)}{2}\sum_{t\in L}w_t\leq0.
\]

Thus the projection cannot turn a fully observed state loop into a positive
scalar-reward cycle.  This specifically fixes the within-segment
counterexample that rejects symmetric segment centering.

There is **no corresponding theorem for a cycle that crosses one or more
missing-label transitions**.  Such a cycle can begin in the middle of one
exact segment and end in the middle of another, so the included fragment need
not inherit either segment's halfspace constraint.  Positive cross-missing
cycle mass is therefore a hard empirical rejection condition below, not a
claimed guarantee.

These are scalar actor-measure identities, not parameter-gradient
cancellation or policy invariance.  A policy may still try to make planner
labels unavailable to avoid negative process credit.  HS-LexiFlux prevents
positive availability harvesting but does not prove safety against this
avoidance channel.  Different actions also have different policy gradients.

## Frozen audit and rejection gates

The first screen uses both seed-1 candidate and beta0 rollouts from steps
1--15, deduplicating only exact actor-padding copies.  It reports overall and
place/clean/heat/cool/two/look results.

Hard correctness gates:

1. maximum positive segment actor mass at most \(10^{-10}\);
2. maximum positive reconstructed state-cycle mass at most \(10^{-10}\),
   reported separately for fully exact and cross-missing cycles;
3. no missing row receives nonzero process credit;
4. maximum \(|p_t|\leq1+10^{-12}\);
5. no reconstructed mixed outcome group violates the sampled
   \(1-2\beta\) ordering bound;
6. fail closed on conflicting duplicates, noncontiguous turns, inconsistent
   exact-potential boundaries, or nonpositive actor measure.

Information gates for considering a real paired pilot:

1. relative to complete-trajectory LexiFlux, labeled-row use rises by at least
   10 percentage points in at least two of clean/heat/cool/two;
2. at least 10% of newly used exact rows receive nonzero HS credit;
3. at least 10% of trajectories in at least two under-covered task families
   receive a nonzero within-segment contrast;
4. the report discloses positive raw mass removed, negative mass retained,
   singleton frequency, and raw-to-HS actor-mass L1 retention.

Passing means only that a paired pilot is worth its compute.  It is not
evidence of better RL.

## Closest work checked

The targeted arXiv scan through 2026-07-29 found close but distinct ideas:

- RREDCoT (arXiv:2606.06475) redistributes terminal reward over reasoning
  segments using self-estimated values.
- RSPO (arXiv:2607.04713) uses a dense-reward auxiliary explorer and then
  optimizes the main policy with outcome reward plus replay.
- BEACON, MiRA, and RWML provide milestone, subgoal, or learned-world-model
  process feedback for agents.
- Classical potential-based reward shaping supplies the conservative-field
  starting point, but its policy-invariance theorem does not directly apply to
  a sequence-level GRPO coefficient copied across response tokens.

No directly matching proposal was found for the conjunction of partial exact
planner labels, realized actor-measure correction, and a one-sided
nonpositive-mass projection with an explicit cycle-hacking constraint.  This
is a dated search finding, not a proof of novelty.
