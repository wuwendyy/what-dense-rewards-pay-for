# ALFWorld matched validation flip-behavior audit

Comparison: `beta0-step45 − beta0-step0`.

Matched identity occurrences: `65` / 128 left and 128 right (left coverage 50.8%, right 50.8%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 38 | 42.1% | 0.0 |
| beta0-step45 gain | 15 | 53.3% | 1.0 |
| beta0-step45 loss | 1 | 0.0% | 0.0 |
| both success | 11 | 36.4% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -6.4462 | [-10.7424, -2.3077] |
| valid_action_rate | -0.507 pp | [-0.982 pp, -0.130 pp] |
| distinct_action_rate | +7.326 pp | [+2.237 pp, +13.059 pp] |
| revisited_action_rate | -7.326 pp | [-13.059 pp, -2.237 pp] |
| consecutive_repeat_rate | -0.994 pp | [-2.276 pp, +0.204 pp] |
| navigation_rate | +9.574 pp | [+5.599 pp, +13.678 pp] |
| observation_rate | -11.069 pp | [-14.873 pp, -7.532 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### beta0-step45 gains

#### 1. `put some remotecontrol on armchair.`

- task family: `place`
- first differing action: turn 2
- `beta0-step0`: failure, 50 turns, revisit=0.640
- `beta0-step45`: success, 5 turns, revisit=0.000

`beta0-step0` actual actions:

```text
go to sidetable 1 -> take candle 3 from sidetable 1 -> go to coffeetable 1 -> go to armchair 1 -> go to coffeetable 1 -> go to coffeetable 1 -> move remotecontrol 1 to armchair 1 -> inventory remotecontrol 1 -> move remotecontrol 1 to coffeetable 1 -> move remotecontrol 1 to armchair 1 -> examine remotecontrol 1 -> move remotecontrol 1 to armchair 1 -> examine remotecontrol 1 -> go to armchair 1 -> inventory -> examine armchair 1 -> examine coffeetable 1 -> inventory -> examine armchair 1 -> inventory -> inventory -> examine armchair 1 -> inventory -> inventory -> examine armchair 1 -> inventory -> examine armchair 1 -> inventory -> look -> go to coffeetable 1 -> go to armchair 1 -> inventory -> go to coffeetable 1 -> move remotecontrol 1 to armchair 1 -> move candle 3 to coffeetable 1 -> move remotecontrol 2 to armchair 1 -> examine armchair 1 -> go to armchair 1 -> take creditcard 1 from armchair 1 -> go to armchair 2 -> inventory -> go to armchair 1 -> inventory -> move creditcard 1 to armchair 1 -> inventory -> take creditcard 1 from armchair 1 -> move creditcard 1 to armchair 1 -> look at armchair 1 -> take creditcard 1 from armchair 1 -> examine armchair 1
```

`beta0-step45` actual actions:

```text
go to sidetable 1 -> go to coffeetable 1 -> take remotecontrol 2 from coffeetable 1 -> go to armchair 1 -> move remotecontrol 2 to armchair 1
```

#### 2. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 1
- `beta0-step0`: failure, 50 turns, revisit=0.580
- `beta0-step45`: success, 7 turns, revisit=0.143

`beta0-step0` actual actions:

```text
go to countertop 1 -> take tomato 2 from countertop 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> inventory -> take tomato 2 from countertop 1 -> move tomato 2 to microwave 1 -> inventory -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> move tomato 2 to fridge 1 -> go to fridge 1 -> examine fridge 1 -> go to sinkbasin 1 -> clean tomato 2 with sinkbasin 1 -> go to stoveburner 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 1 -> inventory -> go to microwave 1 -> move tomato 2 to microwave 1 -> go to stoveburner 1 -> go to microwave 1 -> take tomato 2 from microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> inventory -> examine microwave 1 -> move tomato 2 to microwave 1 -> take tomato 2 from microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> examine fridge 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to fridge 1 -> open fridge 1 -> inventory
```

`beta0-step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to fridge 1 -> move tomato 3 to fridge 1
```

#### 3. `put some spraybottle on toilet.`

- task family: `place`
- first differing action: turn 1
- `beta0-step0`: failure, 50 turns, revisit=0.720
- `beta0-step45`: success, 8 turns, revisit=0.125

`beta0-step0` actual actions:

```text
go to drawer 1 -> go to toilet 1 -> go to drawer 2 -> open drawer 2 -> inventory -> go to countertop 1 -> take spraybottle 1 from countertop 1 -> move spraybottle 1 to toilet 1 -> examine spraybottle 1 -> move spraybottle 1 to countertop 1 -> inventory -> take spraybottle 1 from countertop 1 -> look at toilet 1 -> move spraybottle 1 to toilet 1 -> move spraybottle 1 to countertop 1 -> inventory -> take spraybottle 1 from countertop 1 -> look at toilet 1 -> inventory -> examine toilet 1 -> examine toilet 1 -> move spraybottle 1 to toilet 1 -> inventory -> look toilet 1 -> move spraybottle 1 to toilet 1 -> examine spraybottle 1 -> move spraybottle 1 to toilet 1 -> examine toilet 1 -> move spraybottle 1 to countertop 1 -> move spraybottle 1 to toilet 1 -> inventory -> go to toilet 1 -> inventory -> go to countertop 1 -> take spraybottle 1 from countertop 1 -> go to toilet 1 -> go to countertop 1 -> move spraybottle 1 to countertop 1 -> inventory -> go to toilet 1 -> inventory -> go to countertop 1 -> take spraybottle 1 from countertop 1 -> move spraybottle 1 to toilet 1 -> examine toilet 1 -> examine toilet 1 -> go to countertop 1 -> go to spraybottle 1 -> examine spraybottle 1 -> move spraybottle 1 to countertop 1
```

`beta0-step45` actual actions:

```text
go to shelf 1 -> go to toilet 1 -> take spraybottle 2 from shelf 1 -> look -> go to countertop 1 -> take spraybottle 1 from countertop 1 -> go to toilet 1 -> move spraybottle 1 to toilet 1
```

### beta0-step45 losses

#### 1. `put a vase in coffeetable.`

- task family: `place`
- first differing action: turn 1
- `beta0-step0`: success, 27 turns, revisit=0.444
- `beta0-step45`: failure, 50 turns, revisit=0.660

`beta0-step0` actual actions:

```text
go to coffeetable 1 -> take creditcard 1 from coffeetable 1 -> go to shelf 1 -> move creditcard 1 to shelf 1 -> go to coffeetable 2 -> go to shelf 1 -> inventory -> go to coffeetable 1 -> go to shelf 1 -> take creditcard 1 from shelf 1 -> inventory -> look -> go to shelf 2 -> move creditcard 1 to shelf 2 -> go to tvstand 1 -> go to tvstand 1 -> inventory -> take vase 1 from tvstand 1 -> move vase 1 to coffeetable 1 -> inventory -> examine coffeetable 1 -> examine shelf 2 -> move vase 1 to coffeetable 1 -> inventory -> inventory -> go to coffeetable 1 -> move vase 1 to coffeetable 1
```

`beta0-step45` actual actions:

```text
go to shelf 1 -> go to shelf 2 -> go to coffeetable 1 -> go to shelf 1 -> go to coffeetable 1 -> go to shelf 2 -> go to shelf 1 -> inventory -> examine shelf 2 -> go to coffeetable 1 -> examine coffeetable 1 -> go to coffeetable 2 -> examine coffeetable 2 -> go to shelf 1 -> go to coffeetable 1 -> go to shelf 1 -> inventory -> go to shelf 2 -> go to tvstand 1 -> go to coffeetable 1 -> go to shelf 1 -> go to coffeetable 1 -> take creditcard 1 from coffeetable 1 -> examine coffeetable 1 -> go to coffeetable 2 -> examine coffeetable 1 -> go to coffeetable 1 -> go to coffeetable 2 -> inventory -> inventory -> move creditcard 1 to coffeetable 2 -> inventory -> go to coffeetable 2 -> go to coffeetable 2 -> examine coffeetable 1 -> inventory -> take box 1 from coffeetable 2 -> go to coffeetable 1 -> move box 1 to coffeetable 2 -> look at coffeetable 1 -> move box 1 to coffeetable 1 -> examine coffeetable 1 -> inventory -> take vase from inventory -> inventory -> go to coffeetable 2 -> inventory -> examine coffeetable 2 -> take creditcard 1 from coffeetable 2 -> go to shelf 1
```
