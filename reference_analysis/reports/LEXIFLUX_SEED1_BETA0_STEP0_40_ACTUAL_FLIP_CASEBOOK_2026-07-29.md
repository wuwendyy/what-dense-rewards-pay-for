# ALFWorld matched validation flip-behavior audit

Comparison: `seed1 beta0 step40 − seed1 beta0 step0`.

Matched identity occurrences: `62` / 128 left and 128 right (left coverage 48.4%, right 48.4%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 34 | 44.1% | 0.0 |
| seed1 beta0 step40 gain | 16 | 43.8% | 0.0 |
| seed1 beta0 step40 loss | 1 | 0.0% | 0.0 |
| both success | 11 | 45.5% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -7.4839 | [-11.8167, -3.4426] |
| valid_action_rate | -0.194 pp | [-0.448 pp, +0.059 pp] |
| distinct_action_rate | +6.229 pp | [+0.655 pp, +12.132 pp] |
| revisited_action_rate | -6.229 pp | [-12.132 pp, -0.655 pp] |
| consecutive_repeat_rate | -2.252 pp | [-3.972 pp, -0.499 pp] |
| navigation_rate | +13.021 pp | [+8.013 pp, +18.187 pp] |
| observation_rate | -10.717 pp | [-14.261 pp, -7.465 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed1 beta0 step40 gains

#### 1. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 3
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.640
- `seed1 beta0 step40`: success, 6 turns, revisit=0.000

`seed1 beta0 step0` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> move plate 2 to countertop 1 -> inventory -> inventory -> move plate 2 to countertop 1 -> inventory -> go to diningtable 1 -> inventory -> move plate 2 to countertop 1 -> inventory -> look -> examine plate 2 -> go to cabinet 1 -> move plate 2 to countertop 1 -> move plate 2 to cabinet 1 -> go to countertop 1 -> go to countertop 1 -> go to countertop 1 -> inventory -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> look in cabinet 1 -> inventory -> inventory -> look at countertop 1 -> look at plate 3 -> look at plate 3 -> take plate 3 from countertop 1 -> inventory -> move plate 3 to countertop 2 -> move plate 3 to countertop 1 -> inventory -> look at countertop 1 -> look at countertop 1 -> look at countertop 1 -> take plate 3 from countertop 1 -> examine countertop 1 -> move plate 3 to countertop 1 -> inventory -> inventory -> inventory -> put plate 3 on countertop 1 -> inventory -> take plate 3 from countertop 1 -> inventory -> move plate 3 to countertop 1 -> go to cabinet 1 -> take plate 2 from cabinet 1
```

`seed1 beta0 step40` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> move plate 2 to countertop 1
```

#### 2. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 3
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.580
- `seed1 beta0 step40`: success, 7 turns, revisit=0.000

`seed1 beta0 step0` actual actions:

```text
go to countertop 1 -> take tomato 2 from countertop 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> inventory -> take tomato 2 from countertop 1 -> move tomato 2 to microwave 1 -> inventory -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> move tomato 2 to fridge 1 -> go to fridge 1 -> examine fridge 1 -> go to sinkbasin 1 -> clean tomato 2 with sinkbasin 1 -> go to stoveburner 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 1 -> inventory -> go to microwave 1 -> move tomato 2 to microwave 1 -> go to stoveburner 1 -> go to microwave 1 -> take tomato 2 from microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> inventory -> examine microwave 1 -> move tomato 2 to microwave 1 -> take tomato 2 from microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> examine fridge 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to fridge 1 -> open fridge 1 -> inventory
```

`seed1 beta0 step40` actual actions:

```text
go to countertop 1 -> take tomato 2 from countertop 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> open fridge 1 -> move tomato 2 to fridge 1
```

#### 3. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 4
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.520
- `seed1 beta0 step40`: success, 7 turns, revisit=0.000

`seed1 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> move tomato 1 to countertop 1 -> look at tomato 1 -> close fridge 1 -> examine tomato 1 -> go to countertop 1 -> examine tomato 1 -> look -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to fridge 2 -> go to cabinet 3 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> go to fridge 1 -> go to garbagecan 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 12 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> inventory -> examine tomato 1 -> move tomato 1 to sinkbasin 1 -> take tomato 1 from sinkbasin 1
```

`seed1 beta0 step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

### seed1 beta0 step40 losses

#### 1. `put a vase in coffeetable.`

- task family: `place`
- first differing action: turn 1
- `seed1 beta0 step0`: success, 27 turns, revisit=0.444
- `seed1 beta0 step40`: failure, 50 turns, revisit=0.660

`seed1 beta0 step0` actual actions:

```text
go to coffeetable 1 -> take creditcard 1 from coffeetable 1 -> go to shelf 1 -> move creditcard 1 to shelf 1 -> go to coffeetable 2 -> go to shelf 1 -> inventory -> go to coffeetable 1 -> go to shelf 1 -> take creditcard 1 from shelf 1 -> inventory -> look -> go to shelf 2 -> move creditcard 1 to shelf 2 -> go to tvstand 1 -> go to tvstand 1 -> inventory -> take vase 1 from tvstand 1 -> move vase 1 to coffeetable 1 -> inventory -> examine coffeetable 1 -> examine shelf 2 -> move vase 1 to coffeetable 1 -> inventory -> inventory -> go to coffeetable 1 -> move vase 1 to coffeetable 1
```

`seed1 beta0 step40` actual actions:

```text
inventory -> go to shelf 1 -> go to coffeetable 1 -> take creditcard 1 from coffeetable 1 -> go to shelf 1 -> move creditcard 1 to shelf 1 -> go to coffeetable 1 -> examine coffeetable 1 -> inventory -> take keychain 2 from coffeetable 1 -> move keychain 2 to coffeetable 2 -> move keychain 2 to coffeetable 1 -> go to coffeetable 1 -> inventory -> examine coffeetable 1 -> inventory -> inventory -> examine coffeetable 1 -> go to shelf 1 -> go to shelf 1 -> examine shelf 1 -> go to shelf 2 -> examine shelf 3 -> go to coffeetable 1 -> examine shelf 1 -> inventory -> examine shelf 1 -> go to shelf 2 -> examine coffeetable 1 -> go to shelf 1 -> examine coffeetable 1 -> go to coffeetable 1 -> go to shelf 1 -> examine shelf 1 -> go to coffeetable 1 -> go to shelf 2 -> go to tvstand 1 -> go to coffeetable 1 -> go to coffeetable 2 -> inventory -> go to shelf 1 -> go to coffeetable 2 -> go to sofa 1 -> go to coffeetable 2 -> go to shelf 1 -> take creditcard 1 from shelf 1 -> go to coffeetable 2 -> examine coffeetable 2 -> go to shelf 1 -> go to shelf 2
```
