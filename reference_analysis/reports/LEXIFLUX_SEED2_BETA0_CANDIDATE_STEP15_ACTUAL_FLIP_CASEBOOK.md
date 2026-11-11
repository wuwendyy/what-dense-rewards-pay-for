# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 LexiFlux step15 − seed2 beta0 step15`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 63 | 58.7% | 1.0 |
| seed2 LexiFlux step15 gain | 12 | 66.7% | 1.5 |
| seed2 LexiFlux step15 loss | 19 | 52.6% | 1.0 |
| both success | 34 | 47.1% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | +0.6250 | [-1.6818, +2.8607] |
| valid_action_rate | +0.011 pp | [-0.171 pp, +0.228 pp] |
| distinct_action_rate | +1.702 pp | [-1.425 pp, +5.047 pp] |
| revisited_action_rate | -1.702 pp | [-5.047 pp, +1.425 pp] |
| consecutive_repeat_rate | -0.937 pp | [-1.950 pp, +0.083 pp] |
| navigation_rate | -6.287 pp | [-9.534 pp, -2.971 pp] |
| observation_rate | +1.105 pp | [-1.889 pp, +4.026 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 LexiFlux step15 gains

#### 1. `put some tomato on microwave.`

- task family: `place`
- first differing action: turn 6
- `seed2 beta0 step15`: failure, 50 turns, revisit=0.620
- `seed2 LexiFlux step15`: success, 7 turns, revisit=0.000

`seed2 beta0 step15` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> go to countertop 1 -> go to countertop 1 -> examine tomato 3 -> go to fridge 1 -> go to fridge 1 -> move tomato 3 to countertop 1 -> move tomato 3 to microwave 1 -> go to microwave 1 -> close microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> examine countertop 1 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to microwave 1 -> go to fridge 1 -> close fridge 1 -> open fridge 1 -> move tomato 3 to microwave 1 -> inventory -> look -> go to microwave 1 -> go to fridge 1 -> close fridge 1 -> open fridge 1 -> move tomato 3 to microwave 1 -> go to microwave 1 -> go to microwave 1 -> open microwave 1 -> inventory -> close microwave 1 -> inventory -> go to microwave 1 -> go to microwave 1 -> inventory -> examine countertop 1 -> heat tomato 3 with microwave 1 -> examine tomato 3 -> go to microwave 1
```

`seed2 LexiFlux step15` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> move tomato 3 to countertop 1 -> move tomato 3 to microwave 1
```

#### 2. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step15`: failure, 50 turns, revisit=0.680
- `seed2 LexiFlux step15`: success, 17 turns, revisit=0.353

`seed2 beta0 step15` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> open cabinet 2 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to sinkbasin 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> take dishsponge 1 from cabinet 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> inventory -> clean dishsponge 1 with sinkbasin 1 -> go to diningtable 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> go to cabinet 1 -> move dishsponge 1 to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to sinkbasin 1 -> inventory -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> take dishsponge 1 from cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> close cabinet 1 -> go to cabinet 1 -> open cabinet 2 -> inventory -> look -> move dishsponge 1 to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to diningtable 1
```

`seed2 LexiFlux step15` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to countertop 1 -> go to diningtable 1 -> examine ladle 2 -> go to countertop 1 -> go to diningtable 1 -> go to diningtable 1 -> inventory -> examine diningtable 1 -> go to diningtable 1 -> take ladle 2 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> go to diningtable 1 -> inventory -> move ladle 2 to diningtable 1
```

#### 3. `put a newspaper in sofa.`

- task family: `place`
- first differing action: turn 2
- `seed2 beta0 step15`: failure, 50 turns, revisit=0.600
- `seed2 LexiFlux step15`: success, 28 turns, revisit=0.500

`seed2 beta0 step15` actual actions:

```text
go to drawer 1 -> go to cabinet 1 -> go to drawer 2 -> open drawer 2 -> go to sofa 1 -> go to drawer 1 -> go to sofa 1 -> go to drawer 1 -> examine drawer 10 -> inventory -> inventory -> go to sidetable 1 -> examine sidetable 2 -> go to sofa 1 -> go to sidetable 2 -> inventory sidetable 2 -> go to drawer 1 -> go to sofa 1 -> go to drawer 2 -> go to dresser 1 -> go to sidetable 1 -> go to drawer 10 -> open drawer 10 -> examine sidetable 1 -> go to sofa 1 -> go to drawer 1 -> go to sofa 1 -> inventory -> go to sidetable 1 -> take creditcard 1 from sidetable 1 -> go to sidetable 2 -> go to sidetable 1 -> go to sidetable 2 -> go to sidetable 3 -> go to sofa 1 -> move newspaper 1 to sofa 1 -> inventory sofa 1 -> inventory sofa 1 -> go to cabinet 1 -> inventory sofa 1 -> inventory sofa 1 -> go to drawer 1 -> inventory sofa 1 -> go to cabinet 1 -> inventory sofa 1 -> inventory sofa 1 -> inventory sidetable 1 -> inventory -> examine sidetable 1 -> go to sidetable 2
```

`seed2 LexiFlux step15` actual actions:

```text
go to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to sofa 1 -> go to cabinet 1 -> go to sidetable 1 -> go to sidetable 2 -> go to cabinet 1 -> go to sidetable 3 -> go to sofa 1 -> go to sofa 1 -> go to sidetable 3 -> take newspaper 1 from sidetable 3 -> move newspaper 1 to sofa 1 -> examine newspaper 1 -> examine newspaper 1 -> move newspaper 1 to sofa 1 -> inventory -> look -> inventory -> move newspaper 1 to sofa 1 -> inventory -> inventory -> look -> move newspaper 1 to sidetable 1 -> go to sofa 1 -> move newspaper 1 to sidetable 1 -> move newspaper 1 to sofa 1
```

### seed2 LexiFlux step15 losses

#### 1. `put some winebottle on shelf.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step15`: success, 6 turns, revisit=0.000
- `seed2 LexiFlux step15`: failure, 50 turns, revisit=0.660

`seed2 beta0 step15` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> take winebottle 1 from diningtable 1 -> go to shelf 1 -> move winebottle 1 to shelf 1
```

`seed2 LexiFlux step15` actual actions:

```text
go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> inventory -> inventory -> examine cabinet 1 -> take vase 2 from cabinet 1 -> go to shelf 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> look at cabinet 1 -> inventory -> inventory -> look -> inventory -> go to shelf 1 -> go to cabinet 1 -> go to shelf 1 -> move vase 2 to shelf 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> open fridge 1 -> go to shelf 1 -> go to shelf 2 -> go to fridge 1 -> inventory -> go to shelf 1 -> inventory -> examine shelf 1 -> go to cabinet 1 -> go to countertop 1 -> go to shelf 1 -> inventory -> look at countertop 1 -> inventory -> go to shelf 1 -> inventory -> inventory -> look -> go to countertop 1 -> inventory -> go to shelf 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> open cabinet 2
```

#### 2. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step15`: success, 12 turns, revisit=0.333
- `seed2 LexiFlux step15`: failure, 50 turns, revisit=0.580

`seed2 beta0 step15` actual actions:

```text
go to countertop 1 -> go to countertop 1 -> go to countertop 2 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 2 -> take ladle 1 from countertop 2 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> examine ladle 1 -> move ladle 1 to diningtable 1
```

`seed2 LexiFlux step15` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> take dishsponge 1 from cabinet 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to diningtable 1 -> move dishsponge 1 to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to ladle 2 on diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> take ladle 2 from diningtable 1 -> take ladle 2 from sinkbasin 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> take plate 2 from cabinet 1 -> close cabinet 1 -> go to diningtable 1 -> move plate 2 to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to drawer 1 -> go to cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> open cabinet 2 -> take cup 2 from cabinet 2 -> go to sinkbasin 1 -> go to diningtable 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to diningtable 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to diningtable 1 -> go to diningtable 1 -> go to sinkbasin 1
```

#### 3. `put two soapbar in garbagecan.`

- task family: `two`
- first differing action: turn 3
- `seed2 beta0 step15`: success, 16 turns, revisit=0.188
- `seed2 LexiFlux step15`: failure, 50 turns, revisit=0.620

`seed2 beta0 step15` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> open cabinet 2 -> go to sinkbasin 1 -> take soapbar 2 from sinkbasin 1 -> go to sinkbasin 1 -> go to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> inventory -> go to countertop 1 -> inventory -> take soapbar 1 from countertop 1 -> go to garbagecan 1 -> move soapbar 1 to garbagecan 1
```

`seed2 LexiFlux step15` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to cabinet 1 -> close cabinet 1 -> go to countertop 1 -> move soapbar 1 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> move soapbar 1 to countertop 1 -> inventory -> take soapbar 4 from countertop 1 -> move soapbar 4 to garbagecan 1 -> go to countertop 1 -> move soapbar 4 to garbagecan 1 -> examine garbagecan 1 -> move soapbar 4 to countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> go to countertop 1 -> take soapbar 4 from countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> move soapbar 4 to garbagecan 1 -> inventory -> take soapbar 2 from countertop 1 -> take soapbar 2 from countertop 1 -> inventory -> inventory -> inventory -> go to garbagecan 1 -> inventory -> look -> take soapbar 4 from garbagecan 1 -> go to garbagecan 1 -> move soapbar 4 to garbagecan 1 -> inventory -> take soapbar 4 from garbagecan 1 -> move soapbar 4 to garbagecan 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to garbagecan 1 -> go to countertop 1 -> inventory countertop 1 -> examine countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 2 from countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1
```
