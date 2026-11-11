# ALFWorld matched validation flip-behavior audit

Comparison: `beta0-step45 − beta0-step40`.

Matched identity occurrences: `50` / 128 left and 128 right (left coverage 39.1%, right 39.1%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 29 | 41.4% | 0.0 |
| beta0-step45 gain | 1 | 100.0% | 5.0 |
| beta0-step45 loss | 6 | 50.0% | 1.0 |
| both success | 14 | 64.3% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | +3.1600 | [-0.2340, +6.8298] |
| valid_action_rate | -0.316 pp | [-0.645 pp, +0.006 pp] |
| distinct_action_rate | -4.059 pp | [-10.346 pp, +2.382 pp] |
| revisited_action_rate | +4.059 pp | [-2.382 pp, +10.346 pp] |
| consecutive_repeat_rate | +1.382 pp | [+0.241 pp, +2.492 pp] |
| navigation_rate | -0.217 pp | [-4.853 pp, +4.360 pp] |
| observation_rate | +0.181 pp | [-3.272 pp, +3.661 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### beta0-step45 gains

#### 1. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 6
- `beta0-step40`: failure, 50 turns, revisit=0.620
- `beta0-step45`: success, 14 turns, revisit=0.429

`beta0-step40` actual actions:

```text
go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> go to countertop 1 -> examine soapbar 1 -> go to toilet 1 -> go to countertop 1 -> go to toilet 1 -> go to countertop 1 -> go to drawer 1 -> go to drawer 1 -> examine drawer 2 -> examine countertop 1 -> examine drawer 1 -> open drawer 1 -> move soapbar 1 to toilet 1 -> inventory -> go to drawer 1 -> move soapbar 1 to toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> inventory -> go to toilet 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take cloth 2 from toilet 1 -> move cloth 2 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take cloth 2 from toilet 1 -> examine cloth 2 -> examine toilet 1 -> go to handtowelholder 1 -> go to sinkbasin 1 -> go to toilet 1 -> inventory -> move cloth 2 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> examine toilet 1 -> examine soapbar 1
```

`beta0-step45` actual actions:

```text
go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1
```

### beta0-step45 losses

#### 1. `put some creditcard on drawer.`

- task family: `place`
- first differing action: turn 1
- `beta0-step40`: success, 6 turns, revisit=0.000
- `beta0-step45`: failure, 50 turns, revisit=0.620

`beta0-step40` actual actions:

```text
go to diningtable 1 -> take creditcard 1 from diningtable 1 -> go to drawer 1 -> open drawer 1 -> inventory -> move creditcard 1 to drawer 1
```

`beta0-step45` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 3 -> open drawer 3 -> go to drawer 4 -> open drawer 4 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to drawer 4 -> go to drawer 5 -> open drawer 5 -> go to armchair 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to drawer 4 -> go to shelf 1 -> go to cabinet 1 -> open cabinet 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to shelf 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to drawer 4 -> go to drawer 5 -> go to drawer 6 -> open drawer 6 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to drawer 4 -> go to shelf 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to coffeetable 1 -> go to drawer 4 -> go to drawer 5 -> go to drawer 1 -> go to drawer 7 -> open drawer 7 -> go to shelf 1 -> go to drawer 1 -> go to drawer 2
```

#### 2. `put two soapbar in garbagecan.`

- task family: `two`
- first differing action: turn 3
- `beta0-step40`: success, 13 turns, revisit=0.308
- `beta0-step45`: failure, 50 turns, revisit=0.660

`beta0-step40` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> open cabinet 2 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to countertop 1 -> go to garbagecan 1 -> move soapbar 1 to garbagecan 1 -> go to countertop 1 -> take soapbar 4 from countertop 1 -> go to countertop 1 -> go to garbagecan 1 -> move soapbar 4 to garbagecan 1
```

`beta0-step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> examine handtowelholder 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> examine soapbar 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> move soapbar 1 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> examine garbagecan 1 -> inventory -> move soapbar 1 to countertop 1 -> take soapbar 4 from countertop 1 -> go to countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> go to countertop 1 -> move soapbar 1 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> go to countertop 1 -> move soapbar 4 to garbagecan 1 -> examine countertop 1 -> move soapbar 1 to garbagecan 1 -> move soapbar 4 to garbagecan 1 -> move soapbar 4 to garbagecan 1 -> go to garbagecan 1 -> go to countertop 1 -> move soapbar 1 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> examine garbagecan 1 -> move soapbar 2 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> move soapbar 4 to garbagecan 1 -> go to countertop 1 -> move soapbar 4 to garbagecan 1 -> examine countertop 1 -> move soapbar 1 to garbagecan 1 -> examine countertop 1 -> move soapbar 2 to garbagecan 1 -> examine soapbar 2 -> move soapbar 1 to garbagecan 1 -> inventory
```

#### 3. `cool some apple and put it in countertop.`

- task family: `cool`
- first differing action: turn 3
- `beta0-step40`: success, 23 turns, revisit=0.435
- `beta0-step45`: failure, 50 turns, revisit=0.700

`beta0-step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to fridge 1 -> close fridge 1 -> go to countertop 1 -> inventory fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> take apple from fridge 1 -> go to microwave 1 -> open microwave 1 -> take apple 1 from microwave 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to countertop 1 -> examine apple 1 -> examine apple 1 -> move apple 1 to countertop 1
```

`beta0-step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to fridge 2 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> examine tomato 1 -> move tomato 1 to countertop 1 -> take tomato 1 from countertop 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 2 -> look -> go to fridge 1 -> inventory -> examine fridge 1 -> cool tomato 1 with fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to countertop 1 -> move tomato 1 to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> take apple from fridge 1 -> go to fridge 1
```
