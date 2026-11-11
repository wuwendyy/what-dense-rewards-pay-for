# Pre-update treatment/placebo behavior gate

Distributed row order and UUIDs are ignored. Exact padding copies are collapsed before comparing canonical trajectory multisets.

- left/right trajectories: `32/32`
- left/right unique behavior rows: `256/256`
- left/right exact padding copies: `0/0`
- canonical behavior/evidence multiset exact match: `False`
- common canonical trajectories: `31`
- trajectories whose process signature differs: `31`
- gate: `FAIL`

Failures:

- pre-update canonical behavior/evidence multisets differ