# Pre-update treatment/placebo behavior gate

Distributed row order and UUIDs are ignored. Exact padding copies are collapsed before comparing canonical trajectory multisets.

- left/right trajectories: `128/128`
- left/right unique behavior rows: `5665/5665`
- left/right exact padding copies: `223/223`
- canonical behavior/evidence multiset exact match: `False`
- common canonical trajectories: `127`
- trajectories whose process signature differs: `106`
- gate: `FAIL`

Failures:

- pre-update canonical behavior/evidence multisets differ