# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 LexiFlux step30 − seed2 beta0 step30`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 69 | 55.1% | 1.0 |
| seed2 LexiFlux step30 gain | 20 | 45.0% | 0.0 |
| seed2 LexiFlux step30 loss | 7 | 28.6% | 0.0 |
| both success | 32 | 50.0% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.4922 | [-5.1008, +0.0638] |
| valid_action_rate | -10.075 pp | [-11.205 pp, -8.924 pp] |
| distinct_action_rate | +2.161 pp | [-1.386 pp, +5.793 pp] |
| revisited_action_rate | -2.161 pp | [-5.793 pp, +1.386 pp] |
| consecutive_repeat_rate | -0.338 pp | [-1.250 pp, +0.584 pp] |
| navigation_rate | -4.000 pp | [-7.039 pp, -0.907 pp] |
| observation_rate | -1.203 pp | [-3.313 pp, +0.970 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 LexiFlux step30 gains

#### 1. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 2
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.580
- `seed2 LexiFlux step30`: success, 7 turns, revisit=0.000

`seed2 beta0 step30` actual actions:

```text
go to fridge 1 -> examine countertop 1 -> examine countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 4 -> go to cabinet 1 -> inventory -> open cabinet 1 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 2 -> go to cabinet 3 -> examine cabinet 3 -> go to fridge 1 -> go to fridge 2 -> inventory -> examine countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to stoveburner 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> look at countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> examine cabinet 1 -> take potato 1 from countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to diningtable 1 -> go to microwave 1 -> go to diningtable 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

#### 2. `heat some mug and put it in cabinet.`

- task family: `heat`
- first differing action: turn 2
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.640
- `seed2 LexiFlux step30`: success, 10 turns, revisit=0.400

`seed2 beta0 step30` actual actions:

```text
go to diningtable 1 -> go to microwave 1 -> open microwave 1 -> go to diningtable 1 -> go to cabinet 1 -> go to microwave 1 -> go to diningtable 1 -> take mug 1 from diningtable 1 -> go to microwave 1 -> go to fridge 1 -> go to microwave 1 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> move mug 1 to countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to microwave 1 -> close microwave 1 -> go to countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> inventory -> go to countertop 1 -> take mug 1 from countertop 1 -> go to coffeemachine 1 -> heat mug 2 with coffeemachine 1 -> move mug 2 to countertop 1 -> go to cabinet 1 -> inventory -> examine mug 1 -> inventory -> go to coffeemachine 1 -> examine mug 1 -> move mug 1 to microwave 1 -> move mug 1 to microwave 1 -> examine mug 1 -> go to coffeemachine 1 -> go to coffeemachine 1 -> move mug 1 to stoveburner 1 -> inventory -> look mug 1 -> go to coffeemachine 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> take mug 1 from diningtable 1 -> go to microwave 1 -> heat mug 1 with microwave 1 -> go to cabinet 1 -> move mug 1 to cabinet 1
```

#### 3. `cool some lettuce and put it in countertop.`

- task family: `cool`
- first differing action: turn 3
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.680
- `seed2 LexiFlux step30`: success, 12 turns, revisit=0.417

`seed2 beta0 step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to fridge 1 -> go to fridge 2 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to fridge 1 -> take lettuce 1 from fridge 1 -> move lettuce 1 to countertop 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> examine lettuce 1 -> look lettuce 1 -> move lettuce 1 to countertop 1 -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> inventory -> cool lettuce 1 with fridge 1 -> inventory -> move lettuce 1 to countertop 1 -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> look at lettuce 1 on countertop 1 -> move lettuce 1 to fridge 1 -> take lettuce 1 from fridge 1 -> move lettuce 1 to countertop 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to fridge 1 -> go to countertop 1 -> take lettuce 1 from fridge 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> inventory
```

`seed2 LexiFlux step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> inventory -> cool lettuce 1 with fridge 1 -> go to countertop 1 -> move lettuce 1 to countertop 1
```

#### 4. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 4
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.600
- `seed2 LexiFlux step30`: success, 14 turns, revisit=0.143

`seed2 beta0 step30` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> take ladle 2 from diningtable 1 -> examine ladle 2 -> move ladle 2 to sinkbasin 1 -> move ladle 2 to diningtable 1 -> take plate 3 from diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> move ladle 2 to sinkbasin 1 -> go to sinkbasin 1 -> move ladle 2 to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> look at ladle 2 -> look at ladle 2 -> go to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> move ladle 2 to diningtable 1 -> go to sinkbasin 1 -> move ladle 2 to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> inventory -> go to diningtable 1 -> inventory -> go to sinkbasin 1 -> clean plate 3 with sinkbasin 1 -> move plate 3 to diningtable 1 -> inventory -> clean ladle 1 with sinkbasin 1 -> look -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine ladle 2 -> move ladle 2 to sinkbasin 1 -> move ladle 2 to sinkbasin 1 -> inventory ladle 2 -> go to diningtable 1 -> inventory -> inventory -> inventory -> go to diningtable 1 -> examine plate 3 -> go to cabinet 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> take dishsponge 1 from cabinet 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to diningtable 1 -> move dishsponge 1 to diningtable 1 -> take ladle 2 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> go to diningtable 1 -> move ladle 2 to diningtable 1
```

#### 5. `put some bowl on coffeetable.`

- task family: `place`
- first differing action: turn 4
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.640
- `seed2 LexiFlux step30`: success, 14 turns, revisit=0.357

`seed2 beta0 step30` actual actions:

```text
go to diningtable 1 -> go to diningtable 2 -> take bowl 1 from diningtable 2 -> go to coffeetable 1 -> examine coffeetable 1 -> go to diningtable 2 -> inventory -> examine diningtable 2 -> move bowl 1 to diningtable 2 -> go to coffeetable 1 -> go to diningtable 2 -> inventory -> take bowl 1 from diningtable 2 -> move bowl 1 to coffeetable 1 -> examine bowl 1 -> inventory -> move bowl 1 to coffeetable 1 -> examine bowl 1 -> inventory bowl 1 -> move bowl 1 to coffeetable 1 -> examine bowl 1 -> move bowl 1 to diningtable 1 -> move bowl 1 to coffeetable 1 -> inventory -> inventory -> move bowl 1 to coffeetable 1 -> inventory -> examine bowl 1 -> move bowl 1 to coffeetable 1 -> examine bowl 1 -> move bowl 1 to diningtable 2 -> go to coffeetable 1 -> go to diningtable 1 -> go to diningtable 1 -> go to coffeetable 1 -> inventory -> inventory -> inventory -> go to sidetable 1 -> inventory -> go to drawer 1 -> look at sidetable 1 -> examine drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to coffeetable 1 -> go to drawer 1 -> go to diningtable 1 -> go to coffeetable 1 -> go to drawer 2
```

`seed2 LexiFlux step30` actual actions:

```text
go to diningtable 1 -> go to diningtable 2 -> take bowl 1 from diningtable 2 -> move bowl 1 to coffeetable 1 -> move bowl 1 to diningtable 2 -> examine diningtable 2 -> take bowl 1 from diningtable 2 -> move bowl 1 to coffeetable 1 -> examine bowl 1 -> examine bowl 1 -> go to coffeetable 1 -> go to sidetable 1 -> go to coffeetable 1 -> move bowl 1 to coffeetable 1
```

#### 6. `cool some tomato and put it in microwave.`

- task family: `cool`
- first differing action: turn 1
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.580
- `seed2 LexiFlux step30`: success, 19 turns, revisit=0.316

`seed2 beta0 step30` actual actions:

```text
inventory -> go to fridge 1 -> look at fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to cabinet 2 -> inventory -> go to fridge 1 -> go to cabinet 1 -> examine countertop 1 -> go to cabinet 2 -> look -> inventory -> inventory -> go to fridge 1 -> go to fridge 2 -> go to cabinet 1 -> go to countertop 1 -> go to microwave 1 -> open microwave 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> inventory -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to garbagecan 1 -> take tomato 3 from garbagecan 1 -> go to fridge 1 -> cool tomato 3 with fridge 1 -> go to fridge 1 -> move tomato 3 to microwave 1 -> go to microwave 1 -> inventory -> inventory -> close microwave 1 -> look -> heat tomato 3 with microwave 1 -> go to countertop 1 -> move tomato 1 to microwave 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> move tomato 1 to fridge 1 -> examine tomato 3
```

`seed2 LexiFlux step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> take tomato 2 from countertop 1 -> go to fridge 1 -> move tomato 2 to countertop 1 -> cool tomato 2 with microwave 1 -> cool tomato 2 with microwave 1 -> go to fridge 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to microwave 1 -> open microwave 1 -> move tomato 2 to microwave 1
```

### seed2 LexiFlux step30 losses

#### 1. `put a vase in coffeetable.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step30`: success, 7 turns, revisit=0.000
- `seed2 LexiFlux step30`: failure, 50 turns, revisit=0.760

`seed2 beta0 step30` actual actions:

```text
go to shelf 1 -> go to shelf 2 -> take vase 1 from tvstand 1 -> go to coffeetable 1 -> inventory -> examine vase 1 -> move vase 1 to coffeetable 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to coffeetable 1 -> take vase from shelf 1 -> go to coffeetable 1 -> go to coffeetable 1 -> go to coffeetable 2 -> inventory -> go to shelf 1 -> go to shelf 1 -> inventory -> examine shelf 2 -> go to shelf 1 -> examine coffeetable 1 -> inventory -> go to shelf 1 -> examine shelf 1 -> inventory -> examine shelf 1 -> go to coffeetable 1 -> examine shelf 1 -> examine coffeetable 1 -> go to shelf 1 -> inventory -> go to shelf 1 -> go to shelf 2 -> go to coffeetable 1 -> examine shelf 1 -> examine shelf 1 -> inventory -> examine shelf 1 -> go to coffeetable 1 -> go to sofa 1 -> go to coffeetable 1 -> inventory -> inventory -> inventory -> go to coffeetable 2 -> inventory -> go to shelf 1 -> inventory -> look at coffeetable 1 -> go to coffeetable 1 -> inventory -> inventory -> examine coffeetable 1 -> inventory -> examine coffeetable 1 -> inventory -> take keychain 2 from coffeetable 1 -> examine coffeetable 1 -> go to shelf 1
```

#### 2. `put some mug on dresser.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step30`: success, 13 turns, revisit=0.308
- `seed2 LexiFlux step30`: failure, 50 turns, revisit=0.620

`seed2 beta0 step30` actual actions:

```text
go to diningtable 1 -> take mug 1 from diningtable 1 -> move mug 1 to dresser 1 -> inventory mug 1 -> inventory mug 1 -> move mug 1 to dresser 1 -> move mug 1 to diningtable 1 -> inventory diningtable 1 -> inventory dresser 1 -> take mug 1 from diningtable 1 -> go to dresser 1 -> inventory -> move mug 1 to dresser 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to sidetable 1 -> go to countertop 1 -> take pen 3 from countertop 1 -> go to dresser 1 -> inventory pen 3 -> examine dresser 1 -> inventory -> move pen 3 to dresser 1 -> go to dresser 1 -> inventory -> take mug from countertop 1 -> examine dresser 1 -> examine dresser 1 -> inventory -> go to countertop 1 -> take book 1 from countertop 1 -> go to dresser 1 -> go to countertop 1 -> move book 1 to dresser 1 -> examine countertop 1 -> examine countertop 1 -> go to dresser 1 -> go to diningtable 1 -> go to diningtable 1 -> go to dresser 1 -> examine dresser 1 -> move book 1 to dresser 1 -> examine dresser 1 -> inventory -> go to countertop 1 -> go to dresser 1 -> inventory -> go to countertop 1 -> inventory -> take bowl 1 from countertop 1 -> move bowl 1 to dresser 1 -> inventory -> look -> inventory -> move bowl 1 to dresser 1 -> inventory -> move bowl 1 to dresser 1 -> inventory -> look at dresser 1 -> go to dresser 1 -> examine bowl 1 -> move bowl 1 to dresser 1 -> examine dresser 1 -> take bowl 1 from dresser 1 -> go to diningtable 1
```

#### 3. `cool some plate and put it in cabinet.`

- task family: `cool`
- first differing action: turn 1
- `seed2 beta0 step30`: success, 17 turns, revisit=0.412
- `seed2 LexiFlux step30`: failure, 50 turns, revisit=0.620

`seed2 beta0 step30` actual actions:

```text
go to diningtable 1 -> take plate 3 from diningtable 1 -> go to fridge 1 -> open fridge 1 -> go to fridge 1 -> go to diningtable 1 -> go to fridge 1 -> inventory -> cool plate 3 with fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> cool plate 3 with fridge 1 -> go to cabinet 1 -> move plate 3 to cabinet 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to countertop 1 -> go to fridge 1 -> open fridge 1 -> take plate from countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> take apple 1 from fridge 1 -> go to cabinet 1 -> close cabinet 1 -> examine fridge 1 -> go to fridge 1 -> inventory -> cool apple 1 with fridge 1 -> move apple 1 to cabinet 1 -> inventory -> move apple 1 to fridge 1 -> take plate from fridge 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> inventory -> go to fridge 1 -> take apple 1 from fridge 1 -> cool apple 1 with fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to diningtable 1 -> inventory -> examine diningtable 1 -> move plate 3 to fridge 1 -> inventory -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> cool apple 1 with fridge 1
```

#### 4. `put two spraybottle in toilet.`

- task family: `two`
- first differing action: turn 1
- `seed2 beta0 step30`: success, 21 turns, revisit=0.429
- `seed2 LexiFlux step30`: failure, 50 turns, revisit=0.780

`seed2 beta0 step30` actual actions:

```text
go to toiletpaperhanger 1 -> go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to shelf 1 -> go to toilet 1 -> inventory -> inventory -> move spraybottle 2 to toilet 1 -> inventory -> go to shelf 1 -> take candle 1 from shelf 1 -> go to shelf 2 -> go to shelf 3 -> go to shelf 3 -> go to shelf 2 -> inventory -> move candle 1 to shelf 2 -> take spraybottle 1 from shelf 2 -> go to toilet 1 -> go to toilet 1 -> move spraybottle 1 to toilet 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to shelf 2 -> move spraybottle 2 to toilet 1 -> inventory -> move spraybottle 2 to shelf 2 -> take spraybottle 2 from shelf 2 -> go to toilet 1 -> examine toilet 1 -> inventory -> move spraybottle 2 to toilet 1 -> inventory -> inventory -> take spraybottle 2 from toilet 1 -> go to toilet 1 -> go to toilet 1 -> move spraybottle 2 to toilet 1 -> examine toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> go to toilet 1 -> inventory -> go to toilet 1 -> examine toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> examine toilet 1 -> move spraybottle 2 to toilet 1 -> examine toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 1 from shelf 1 -> take spraybottle 2 from toilet 1 -> examine toilet 1 -> move spraybottle 2 to toilet 1 -> examine toilet 1 -> take spraybottle 2 from toilet 1
```

#### 5. `cool some apple and put it in microwave.`

- task family: `cool`
- first differing action: turn 5
- `seed2 beta0 step30`: success, 21 turns, revisit=0.476
- `seed2 LexiFlux step30`: failure, 50 turns, revisit=0.760

`seed2 beta0 step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 2 -> go to microwave 1 -> go to fridge 1 -> go to diningtable 1 -> take apple 1 from diningtable 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to microwave 1 -> open microwave 1 -> move apple 1 to microwave 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> inventory -> take apple from fridge 1 -> take apple from fridge 1 -> close fridge 1 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> examine cabinet 2 -> take saltshaker 1 from cabinet 2 -> go to fridge 1 -> go to countertop 1 -> examine countertop 1 -> go to fridge 1 -> examine countertop 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> examine fridge 1 -> inventory -> examine fridge 1 -> go to fridge 1 -> examine fridge 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> move saltshaker 1 to cabinet 1 -> go to fridge 1 -> take apple from fridge 1 -> close fridge 1
```

#### 6. `cool some plate and put it in countertop.`

- task family: `cool`
- first differing action: turn 1
- `seed2 beta0 step30`: success, 28 turns, revisit=0.429
- `seed2 LexiFlux step30`: failure, 50 turns, revisit=0.540

`seed2 beta0 step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 2 -> take plate 1 from countertop 2 -> move plate 1 to fridge 1 -> move plate 1 to countertop 2 -> examine countertop 2 -> take plate 1 from countertop 2 -> move plate 1 to fridge 1 -> look -> go to fridge 1 -> cool plate 1 with fridge 1 -> move plate 1 to countertop 1 -> inventory -> move plate 1 to fridge 1 -> take plate 1 from fridge 1 -> move plate 1 to countertop 1 -> examine plate 1 -> inventory -> cool plate 1 with fridge 1 -> go to countertop 1 -> examine plate 1 -> examine plate 1 -> inventory -> move plate 1 to countertop 1
```

`seed2 LexiFlux step30` actual actions:

```text
go to countertop 1 -> go to countertop 2 -> take plate 1 from countertop 2 -> move plate 1 to countertop 2 -> go to fridge 1 -> open fridge 1 -> take potato 2 from fridge 1 -> cool potato 2 with fridge 1 -> move potato 2 to countertop 1 -> inventory -> inventory -> cool potato 2 with fridge 1 -> move potato 2 to countertop 1 -> inventory -> move potato 2 to countertop 1 -> cool potato 2 with fridge 1 -> examine potato 2 -> go to countertop 1 -> move potato 2 to fridge 1 -> examine potato 2 -> examine potato 2 -> move potato 2 to countertop 1 -> examine potato 2 -> take potato 2 from countertop 1 to fridge 1 -> go to fridge 1 -> inventory -> take plate from fridge 1 -> close fridge 1 -> inventory -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to fridge 1 -> open fridge 1 -> take apple 1 from fridge 1 -> cool apple 1 with fridge 1 -> go to countertop 1 -> move apple 1 to countertop 1 -> take apple 1 from countertop 1 -> examine apple 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> move apple 1 to countertop 1 -> inventory -> cool apple 1 with fridge 1 -> go to countertop 1 -> examine countertop 1 -> move apple 1 to countertop 1 -> go to cabinet 1 -> go to countertop 2
```
