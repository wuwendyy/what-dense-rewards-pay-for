# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux_step35 − beta0_step35`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 70 | 48.6% | 0.0 |
| LexiFlux_step35 gain | 21 | 47.6% | 0.0 |
| LexiFlux_step35 loss | 12 | 25.0% | 0.0 |
| both success | 25 | 64.0% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.4219 | [-5.3407, +0.3937] |
| valid_action_rate | +0.172 pp | [-0.047 pp, +0.384 pp] |
| distinct_action_rate | +5.183 pp | [+0.989 pp, +9.772 pp] |
| revisited_action_rate | -5.183 pp | [-9.772 pp, -0.989 pp] |
| consecutive_repeat_rate | +0.126 pp | [-0.937 pp, +1.199 pp] |
| navigation_rate | -10.737 pp | [-14.206 pp, -7.134 pp] |
| observation_rate | +2.062 pp | [-0.419 pp, +4.521 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### LexiFlux_step35 gains

#### 1. `put some remotecontrol on armchair.`

- task family: `place`
- first differing action: turn 1
- `beta0_step35`: failure, 50 turns, revisit=0.700
- `LexiFlux_step35`: success, 4 turns, revisit=0.000

`beta0_step35` actual actions:

```text
go to armchair 1 -> take creditcard 1 from armchair 1 -> examine armchair 1 -> inventory -> go to sofa 1 -> go to armchair 1 -> examine armchair 1 -> go to coffeetable 1 -> examine armchair 1 -> go to armchair 1 -> inventory -> move creditcard 1 to armchair 1 -> examine armchair 1 -> take creditcard 1 from armchair 1 -> examine armchair 1 -> examine armchair 1 -> go to sofa 1 -> go to armchair 2 -> go to armchair 1 -> inventory -> go to armchair 1 -> go to coffeetable 1 -> move remotecontrol 1 to armchair 1 -> examine armchair 1 -> go to armchair 1 -> inventory armchair 1 -> go to sofa 1 -> go to armchair 2 -> inventory -> examine armchair 2 -> inventory -> move creditcard 1 to armchair 2 -> examine armchair 2 -> take creditcard 1 from armchair 2 -> move creditcard 1 to armchair 2 -> examine armchair 2 -> examine armchair 2 -> take creditcard 1 from armchair 2 -> examine armchair 2 -> go to coffeetable 1 -> examine coffeetable 1 -> go to armchair 2 -> go to coffeetable 1 -> go to armchair 1 -> move remotecontrol 1 to armchair 1 -> examine armchair 1 -> examine remotecontrol 1 -> move creditcard 1 to armchair 1 -> inventory armchair 1 -> examine armchair 1
```

`LexiFlux_step35` actual actions:

```text
go to coffeetable 1 -> take remotecontrol 1 from coffeetable 1 -> go to armchair 1 -> move remotecontrol 1 to armchair 1
```

#### 2. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step35`: failure, 50 turns, revisit=0.620
- `LexiFlux_step35`: success, 6 turns, revisit=0.167

`beta0_step35` actual actions:

```text
go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 7 -> go to fridge 1 -> open fridge 1 -> go to sinkbasin 1 -> take apple 1 from sinkbasin 1 -> clean apple 1 with sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> inventory -> inventory -> move apple 1 to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> examine cabinet 7 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 2 -> take peppershaker 1 from cabinet 2 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to fridge 1 -> go to sinkbasin 1 -> inventory -> go to cabinet 1 -> move peppershaker 1 to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 10 -> go to cabinet 1 -> take peppershaker 1 from cabinet 1 -> go to sinkbasin 1 -> examine peppershaker 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3
```

`LexiFlux_step35` actual actions:

```text
go to diningtable 1 -> take ladle 1 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> move ladle 1 to diningtable 1
```

#### 3. `put a spraybottle in cabinet.`

- task family: `place`
- first differing action: turn 3
- `beta0_step35`: failure, 50 turns, revisit=0.700
- `LexiFlux_step35`: success, 7 turns, revisit=0.000

`beta0_step35` actual actions:

```text
inventory -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> look -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> take cloth 1 from cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> inventory -> examine cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to drawer 1 -> examine drawer 1 -> go to cabinet 3 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> move cloth 1 to cabinet 3 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> move cloth 1 to cabinet 1 -> inventory -> go to countertop 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to countertop 1
```

`LexiFlux_step35` actual actions:

```text
inventory -> go to countertop 1 -> go to drawer 1 -> take spraybottle 1 from dresser 1 -> go to cabinet 1 -> open cabinet 1 -> move spraybottle 1 to cabinet 1
```

### LexiFlux_step35 losses

#### 1. `put some watch on sidetable.`

- task family: `place`
- first differing action: turn 1
- `beta0_step35`: success, 7 turns, revisit=0.286
- `LexiFlux_step35`: failure, 50 turns, revisit=0.540

`beta0_step35` actual actions:

```text
go to sidetable 1 -> go to coffeetable 1 -> go to sidetable 1 -> go to coffeetable 1 -> take watch 2 from coffeetable 1 -> go to sidetable 2 -> move watch 2 to sidetable 2
```

`LexiFlux_step35` actual actions:

```text
go to coffeetable 1 -> go to sidetable 1 -> go to sidetable 2 -> take watch 2 from coffeetable 1 -> examine sidetable 2 -> go to sidetable 3 -> go to drawer 1 -> open drawer 1 -> go to sidetable 3 -> take creditcard 3 from sidetable 3 -> go to drawer 1 -> move creditcard 3 to sidetable 1 -> go to sidetable 2 -> go to drawer 1 -> move creditcard 3 to drawer 1 -> go to sidetable 2 -> take remotecontrol 2 from sidetable 2 -> go to drawer 1 -> inventory -> go to coffeetable 1 -> move watch 1 to sidetable 1 -> inventory -> move watch 2 to sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> inventory -> go to sidetable 1 -> inventory -> go to drawer 1 -> go to sidetable 2 -> inventory -> go to drawer 8 -> examine sidetable 1 -> move remotecontrol 2 to sidetable 2 -> examine sidetable 1 -> inventory -> examine sidetable 2 -> take creditcard 1 from sidetable 2 -> move creditcard 1 to sidetable 2 -> take creditcard 1 from sidetable 2 -> go to coffeetable 1 -> move watch 1 to sidetable 1 -> move watch 2 to sidetable 2 -> inventory -> inventory -> examine sidetable 1 -> move creditcard 1 to coffeetable 1 -> go to sidetable 1 -> take newspaper 1 from sidetable 1
```

#### 2. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 2
- `beta0_step35`: success, 8 turns, revisit=0.000
- `LexiFlux_step35`: failure, 50 turns, revisit=0.560

`beta0_step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

`LexiFlux_step35` actual actions:

```text
go to fridge 1 -> go to countertop 1 -> examine countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> go to microwave 1 -> open microwave 1 -> go to diningtable 1 -> take tomato 1 from diningtable 1 -> go to microwave 1 -> heat tomato 1 with microwave 1 -> move tomato 1 to diningtable 1 -> look at tomato 1 -> inventory -> heat tomato 1 with microwave 1 -> move tomato 1 to diningtable 1 -> look at tomato 1 on diningtable 1 -> heat tomato 1 with microwave 1 -> move tomato 1 to diningtable 1 -> examine microwave 1 -> inventory -> heat tomato 1 with microwave 1 -> move tomato 1 to diningtable 1 -> look -> examine microwave 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> examine diningtable 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to stoveburner 1 -> examine stoveburner 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> examine tomato 1 -> go to countertop 1 -> move tomato 1 to diningtable 1 -> inventory -> go to microwave 1 -> examine tomato 1
```

#### 3. `put some tomato on microwave.`

- task family: `place`
- first differing action: turn 1
- `beta0_step35`: success, 8 turns, revisit=0.250
- `LexiFlux_step35`: failure, 50 turns, revisit=0.600

`beta0_step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to microwave 1 -> move tomato 3 to microwave 1
```

`LexiFlux_step35` actual actions:

```text
go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 4 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> look at countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 2 -> go to fridge 1 -> <missing> -> inventory -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> take tomato 4 from fridge 1 -> go to microwave 1 -> heat tomato 4 with microwave 1 -> close microwave 1 -> go to countertop 1 -> move tomato 4 to countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> take tomato 4 from countertop 1 -> go to microwave 1 -> heat tomato 4 with microwave 1 -> close microwave 1 -> go to countertop 1 -> examine tomato 4 -> go to microwave 1
```
