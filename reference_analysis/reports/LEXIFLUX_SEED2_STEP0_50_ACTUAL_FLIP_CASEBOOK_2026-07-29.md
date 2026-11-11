# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 LexiFlux step50 − seed2 LexiFlux step0`.

Matched identity occurrences: `65` / 128 left and 128 right (left coverage 50.8%, right 50.8%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 29 | 48.3% | 0.0 |
| seed2 LexiFlux step50 gain | 25 | 36.0% | 0.0 |
| seed2 LexiFlux step50 loss | 2 | 50.0% | 1.5 |
| both success | 9 | 66.7% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -13.2154 | [-18.1029, -8.3125] |
| valid_action_rate | +0.000 pp | [-0.154 pp, +0.149 pp] |
| distinct_action_rate | +10.348 pp | [+3.554 pp, +17.138 pp] |
| revisited_action_rate | -10.348 pp | [-17.138 pp, -3.554 pp] |
| consecutive_repeat_rate | +0.197 pp | [-1.371 pp, +1.812 pp] |
| navigation_rate | +11.774 pp | [+7.401 pp, +16.166 pp] |
| observation_rate | -17.292 pp | [-21.176 pp, -13.669 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 LexiFlux step50 gains

#### 1. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 LexiFlux step0`: failure, 50 turns, revisit=0.680
- `seed2 LexiFlux step50`: success, 6 turns, revisit=0.000

`seed2 LexiFlux step0` actual actions:

```text
go to cabinet 1 -> go to countertop 1 -> take plate 3 from countertop 1 -> inventory -> move plate 3 to countertop 1 -> inventory -> go to countertop 1 -> inventory -> go to countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> go to sinkbasin 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 3 -> go to countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 10 -> go to cabinet 2 -> go to countertop 1 -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 2 -> move plate 3 to countertop 1 -> inventory -> inventory -> inventory -> go to countertop 1 -> inventory -> go to cabinet 1 -> examine cabinet 2 -> go to cabinet 3 -> open cabinet 1
```

`seed2 LexiFlux step50` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> move plate 2 to countertop 1
```

#### 2. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed2 LexiFlux step0`: failure, 50 turns, revisit=0.700
- `seed2 LexiFlux step50`: success, 6 turns, revisit=0.167

`seed2 LexiFlux step0` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> examine countertop 1 -> take dishsponge 1 from cabinet 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine ladle 2 -> examine ladle 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 2 -> inventory -> inventory -> examine cabinet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to countertop 1 -> move dishsponge 1 to diningtable 1 -> go to cabinet 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> examine cabinet 1 -> inventory -> examine cabinet 2 -> go to cabinet 2 -> open cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1
```

`seed2 LexiFlux step50` actual actions:

```text
go to diningtable 1 -> take ladle 2 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> go to diningtable 1 -> move ladle 2 to diningtable 1
```

#### 3. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 LexiFlux step0`: failure, 50 turns, revisit=0.640
- `seed2 LexiFlux step50`: success, 6 turns, revisit=0.167

`seed2 LexiFlux step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 8 -> open cabinet 8 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 1 -> examine cabinet 1 -> take bowl 1 from cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> examine cabinet 1 -> examine cabinet 1 -> go to cabinet 5 -> examine cabinet 2 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 1 -> open cabinet 5 -> go to cabinet 1 -> examine countertop 1 -> examine cabinet 2 -> examine bowl 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> inventory -> clean bowl 1 with sinkbasin 1 -> move bowl 1 to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> go to sinkbasin 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1
```

`seed2 LexiFlux step50` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

### seed2 LexiFlux step50 losses

#### 1. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 4
- `seed2 LexiFlux step0`: success, 16 turns, revisit=0.375
- `seed2 LexiFlux step50`: failure, 50 turns, revisit=0.620

`seed2 LexiFlux step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> examine fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to fridge 1 -> move tomato 2 to fridge 1
```

`seed2 LexiFlux step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to fridge 1 -> open fridge 1 -> inventory -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> examine fridge 1 -> take tomato 2 from fridge 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to countertop 1 -> move tomato 2 to stoveburner 1 -> go to stoveburner 1 -> inventory -> go to stoveburner 2 -> go to stoveburner 1 -> go to stoveburner 1 -> go to countertop 1 -> move tomato 2 to stoveburner 1 -> move tomato 2 to stoveburner 1 -> go to stoveburner 1 -> go to stoveburner 2 -> go to countertop 1 -> move tomato 2 to countertop 1 -> go to stoveburner 2 -> go to stoveburner 2 -> go to stoveburner 2 -> examine stoveburner 2 -> go to sinkbasin 1 -> go to countertop 1 -> take tomato 2 from countertop 1 -> go to sinkbasin 1 -> clean tomato 2 with sinkbasin 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1
```

#### 2. `put a cool mug in coffeemachine.`

- task family: `cool`
- first differing action: turn 1
- `seed2 LexiFlux step0`: success, 47 turns, revisit=0.617
- `seed2 LexiFlux step50`: failure, 50 turns, revisit=0.580

`seed2 LexiFlux step0` actual actions:

```text
go to cabinet 1 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 1 -> open coffeemachine 1 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to fridge 1 -> open fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> move mug 1 to coffeemachine 1 -> go to coffeemachine 1 -> inventory -> inventory -> go to coffeemachine 1 -> move mug 1 to countertop 1 -> examine coffeemachine 1 -> go to fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> inventory -> go to coffeemachine 1 -> move mug 1 to coffeemachine 1
```

`seed2 LexiFlux step50` actual actions:

```text
go to countertop 1 -> go to diningtable 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 2 -> go to cabinet 3 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 2 -> take mug 1 from countertop 2 -> go to coffeemachine 1 -> go to sinkbasin 1 -> go to countertop 2 -> move mug 1 to countertop 2 -> go to coffeemachine 1 -> go to countertop 2 -> take mug 1 from countertop 2 -> go to coffeemachine 1 -> inventory -> inventory -> move mug 1 to coffeemachine 1 -> inventory -> go to fridge 1 -> look at coffeemachine 1 -> go to diningtable 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> open cabinet 4 -> go to cabinet 3 -> go to cabinet 2 -> go to cabinet 10 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> examine cabinet 2
```
