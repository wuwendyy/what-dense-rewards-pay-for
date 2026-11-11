# Pre-update behavior / planner-label decomposition

**This does not override the strict pre-update gate, which remains FAIL.**

- exact sampled-behavior multiset match: `True`
- common behavior trajectories: `128/128`
- trajectories with planner-label differences: `1/128`
- turns with planner-label differences: `6`
- turns with oracle-valid disagreement: `5`
- left/right oracle-valid rows: `5112/5111` of `5665` unique behavior rows
- decomposition audit: `PASS`

The strict gate included planner status and therefore correctly failed. After separating the channels, every model output, environment state transition, outcome, episode length, and response length matches for all 128 pre-update trajectories. The mismatch is limited to planner timeout/exact status on six turns of one otherwise identical failed trajectory.

Causal implication: common-random-number behavior matching is intact, but exact label availability is not perfectly common. The endpoint comparison must retain this as runtime nuisance and rely on the second seed plus sealed paired evaluation; it cannot claim an exact common-evidence intervention.
