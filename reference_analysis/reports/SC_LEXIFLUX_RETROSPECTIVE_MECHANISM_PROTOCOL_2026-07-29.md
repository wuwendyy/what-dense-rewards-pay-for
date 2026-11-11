# SC-LexiFlux: analytic rejection record

Recorded: 2026-07-29 UTC, before computing any SC-LexiFlux audit output or
starting any training run.

Status: **rejected by proof-level counterexample**.

## Motivation

LexiFlux currently masks its process term for an entire trajectory if any
transition lacks an exact planner label.  Across matched seed-1 training steps
1--15, exact-label row coverage was only 71.89% on heat, 63.41% on cool, and
82.50% on two-object tasks; complete-trajectory coverage was 46--69% for those
families.  The rejected proposal tried to use maximal contiguous exact-label
segments without allowing label availability to expose positive process mass.

For raw actor-measure potential flux \(q_t\), action measure \(w_t>0\), and an
observed exact segment \(C\), the proposal was

\[
\bar q_C =
\frac{\sum_{t\in C}w_tq_t}{\sum_{t\in C}w_t}, \qquad
p_t=\frac{1}{2}(q_t-\bar q_C).
\]

It does make the entire segment mass zero:
\(\sum_{t\in C}w_tp_t=0\), and the factor \(1/2\) keeps \(p_t\in[-1,1]\).

## Fatal counterexample

Let \(L\subset C\) be a reversible state cycle.  The raw potential field has
\(\sum_{t\in L}w_tq_t=0\).  The proposed centered coefficient instead has

\[
\sum_{t\in L}w_tp_t
=-\frac{\bar q_C}{2}\sum_{t\in L}w_t.
\]

If the enclosing segment has net regression, then \(\bar q_C<0\) and the
cycle receives strictly positive process mass.  The policy can therefore
profit from a behaviorally useless loop.  Segment-level zero mass is not
enough; the centering operation destroys the conservative-field property on
subcycles.

This version is rejected without spending GPU time.  It must not be described
as reward-hacking safe or advanced to a performance experiment.

The surviving one-sided alternative is specified separately in
`HS_LEXIFLUX_RETROSPECTIVE_MECHANISM_PROTOCOL_2026-07-29.md`.

