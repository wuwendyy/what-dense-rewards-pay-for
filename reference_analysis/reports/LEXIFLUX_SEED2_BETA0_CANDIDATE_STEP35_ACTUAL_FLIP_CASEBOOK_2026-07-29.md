# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 LexiFlux step35 − seed2 beta0 step35`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 69 | 49.3% | 0.0 |
| seed2 LexiFlux step35 gain | 17 | 52.9% | 1.0 |
| seed2 LexiFlux step35 loss | 7 | 42.9% | 0.0 |
| both success | 35 | 57.1% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.3047 | [-4.6031, -0.0299] |
| valid_action_rate | +0.404 pp | [-0.103 pp, +0.898 pp] |
| distinct_action_rate | +2.925 pp | [-1.052 pp, +7.036 pp] |
| revisited_action_rate | -2.925 pp | [-7.036 pp, +1.052 pp] |
| consecutive_repeat_rate | -1.394 pp | [-2.391 pp, -0.383 pp] |
| navigation_rate | +0.505 pp | [-2.262 pp, +3.319 pp] |
| observation_rate | -3.431 pp | [-5.743 pp, -1.148 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 LexiFlux step35 gains

#### 1. `put some remotecontrol on sofa.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.500
- `seed2 LexiFlux step35`: success, 4 turns, revisit=0.000

`seed2 beta0 step35` actual actions:

```text
go to shelf 1 -> go to shelf 2 -> go to sofa 1 -> go to shelf 3 -> go to sofa 1 -> take creditcard 2 from sofa 1 -> move creditcard 2 to sofa 1 -> take remotecontrol from tvstand 1 -> go to tvstand 1 -> inventory -> take remotecontrol 1 from tvstand 1 -> move remotecontrol 1 to shelf 1 -> move remotecontrol 1 to sofa 1 -> inventory remotecontrol 1 -> move remotecontrol 1 to shelf 2 -> go to sofa 1 -> take remotecontrol 1 from shelf 2 -> look -> go to shelf 2 -> go to sofa 1 -> go to shelf 2 -> go to sofa 1 -> take remotecontrol 1 from shelf 2 -> inventory -> go to sofa 1 -> go to armchair 1 -> inventory -> go to sofa 1 -> look -> inventory -> inventory -> take box 1 from sofa 1 -> move box 1 to sofa 1 -> inventory -> take box 1 from sofa 1 -> look -> go to sofa 1 -> examine sofa 1 -> inventory -> inventory -> examine coffeetable 1 -> go to shelf 1 -> go to sofa 1 -> examine shelf 1 -> go to coffeetable 1 -> move remotecontrol 4 to sofa 1 -> move remotecontrol 3 to sofa 1 -> move remotecontrol 4 to sofa 1 -> inventory -> move remotecontrol 4 to sofa 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to coffeetable 1 -> take remotecontrol 3 from coffeetable 1 -> go to sofa 1 -> move remotecontrol 3 to sofa 1
```

#### 2. `put some bowl on coffeetable.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.780
- `seed2 LexiFlux step35`: success, 5 turns, revisit=0.000

`seed2 beta0 step35` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> look at coffeetable 1 -> look at coffeetable 1 -> go to diningtable 1 -> go to coffeetable 1 -> inventory -> look at diningtable 1 -> go to diningtable 1 -> inventory -> inventory -> examine diningtable 1 -> go to coffeetable 1 -> go to diningtable 1 -> inventory -> go to coffeetable 1 -> inventory -> go to diningtable 1 -> inventory -> go to sidetable 1 -> go to diningtable 1 -> go to sidetable 1 -> go to garbagecan 1 -> go to sidetable 1 -> go to diningtable 1 -> examine diningtable 1 -> go to sidetable 1 -> take bowl from sidetable 2 -> go to coffeetable 1 -> go to sidetable 2 -> go to armchair 1 -> go to sidetable 1 -> go to armchair 1 -> go to sidetable 1 -> go to coffeetable 1 -> go to sidetable 1 -> inventory -> go to coffeetable 1 -> go to sidetable 1 -> go to coffeetable 1 -> go to sidetable 1 -> go to diningtable 1 -> go to sidetable 1 -> inventory -> go to diningtable 1 -> inventory -> go to coffeetable 1 -> inventory -> go to diningtable 1 -> go to diningtable 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to diningtable 1 -> go to diningtable 2 -> take bowl 1 from diningtable 2 -> go to coffeetable 1 -> move bowl 1 to coffeetable 1
```

#### 3. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 5
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.720
- `seed2 LexiFlux step35`: success, 7 turns, revisit=0.000

`seed2 beta0 step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> move tomato 1 to sinkbasin 1 -> inventory -> examine sinkbasin 1 -> take tomato 1 from sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> go to sinkbasin 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> move tomato 1 to countertop 1 -> move tomato 1 to countertop 1 -> inventory -> move tomato 1 to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> look -> inventory -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to sinkbasin 1 -> take tomato 1 from sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> move tomato 1 to countertop 1 -> move tomato 1 to countertop 1 -> move tomato 1 to sinkbasin 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

#### 4. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 4
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.700
- `seed2 LexiFlux step35`: success, 10 turns, revisit=0.200

`seed2 beta0 step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> inventory -> go to microwave 1 -> go to fridge 1 -> go to microwave 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> examine tomato 3 -> move tomato 3 to microwave 1 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> inventory -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> inventory -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> inventory -> inventory -> go to fridge 1 -> move tomato 3 to diningtable 1 -> inventory -> heat tomato 3 with microwave 1 -> inventory -> examine tomato 3 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> inventory -> inventory -> move tomato 3 to microwave 1 -> inventory -> go to diningtable 1 -> inventory
```

`seed2 LexiFlux step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> examine tomato 3 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

#### 5. `put a clean ladle in diningtable.`

- task family: `clean`
- first differing action: turn 2
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.600
- `seed2 LexiFlux step35`: success, 14 turns, revisit=0.357

`seed2 beta0 step35` actual actions:

```text
go to diningtable 1 -> take ladle 1 from diningtable 1 -> inventory -> go to diningtable 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> take bread 1 from diningtable 1 -> inventory -> examine diningtable 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to diningtable 1 -> examine ladle 1 -> examine diningtable 1 -> inventory -> move bread 1 to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 10 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 10 -> go to fridge 1 -> inventory -> go to diningtable 1 -> examine ladle 1 -> inventory -> examine ladle 1 -> go to diningtable 1 -> go to diningtable 1 -> look at diningtable 1 -> inventory -> go to diningtable 1 -> inventory -> take ladle 1 from diningtable 1 -> examine ladle 1 -> move ladle 1 to diningtable 1 -> inventory -> examine ladle 1 -> inventory -> go to diningtable 1 -> look -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3
```

`seed2 LexiFlux step35` actual actions:

```text
go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine ladle 1 from diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to diningtable 1 -> take ladle 1 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> examine ladle 1 -> inventory -> move ladle 1 to diningtable 1
```

#### 6. `cool some apple and put it in microwave.`

- task family: `cool`
- first differing action: turn 1
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.660
- `seed2 LexiFlux step35`: success, 17 turns, revisit=0.353

`seed2 beta0 step35` actual actions:

```text
go to cabinet 1 -> go to fridge 1 -> look at fridge 1 -> examine cabinet 1 -> open fridge 1 -> go to cabinet 1 -> examine countertop 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 10 -> go to fridge 1 -> inventory -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 1 -> go to cabinet 4 -> examine cabinet 4 -> open cabinet 4 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> inventory -> go to cabinet 3 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> close fridge 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to fridge 2
```

`seed2 LexiFlux step35` actual actions:

```text
go to diningtable 1 -> take apple 1 from diningtable 1 -> go to fridge 1 -> open fridge 1 -> cool apple 1 with fridge 1 -> move apple 1 to microwave 1 -> examine microwave 1 -> go to microwave 1 -> open microwave 1 -> go to garbagecan 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to microwave 1 -> move apple 1 to microwave 1
```

### seed2 LexiFlux step35 losses

#### 1. `put a candle in cart.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step35`: success, 8 turns, revisit=0.125
- `seed2 LexiFlux step35`: failure, 50 turns, revisit=0.700

`seed2 beta0 step35` actual actions:

```text
go to shelf 1 -> examine shelf 1 -> go to cart 1 -> inventory -> go to toilet 1 -> take candle 1 from toilet 1 -> go to cart 1 -> move candle 1 to cart 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to cart 1 -> take candle from shelf 1 -> inventory -> go to cart 1 -> go to shelf 1 -> take cloth 1 from shelf 1 -> go to cart 1 -> go to shelf 1 -> go to cart 1 -> examine cart 1 -> move cloth 1 to cart 1 -> inventory -> take spraybottle 2 from cart 1 -> examine cart 1 -> examine shelf 1 -> examine shelf 1 -> move spraybottle 2 to cart 1 -> examine cart 1 -> go to bathtubbasin 1 -> go to shelf 1 -> go to cart 1 -> go to bathtubbasin 1 -> go to shelf 1 -> go to cart 1 -> go to bathtubbasin 1 -> go to cart 1 -> go to bathtubbasin 1 -> go to cart 1 -> examine cart 1 -> inventory -> look -> inventory -> go to cart 1 -> look -> inventory -> go to shelf 1 -> go to cart 1 -> inventory -> go to shelf 2 -> examine shelf 2 -> examine shelf 1 -> go to shelf 2 -> go to cart 1 -> go to shelf 1 -> inventory -> go to shelf 2 -> examine shelf 3 -> go to shelf 1 -> go to shelf 2 -> go to bathtubbasin 1
```

#### 2. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 4
- `seed2 beta0 step35`: success, 12 turns, revisit=0.333
- `seed2 LexiFlux step35`: failure, 50 turns, revisit=0.560

`seed2 beta0 step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to plate 1 -> move tomato 3 to plate 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> go to stoveburner 1 -> inventory -> go to stoveburner 2 -> examine stoveburner 2 -> examine stoveburner 3 -> go to countertop 1 -> inventory -> move tomato 3 to stoveburner 3 -> go to stoveburner 3 -> inventory -> examine stoveburner 2 -> go to stoveburner 1 -> examine stoveburner 1 -> go to stoveburner 2 -> examine stoveburner 3 -> go to tomato 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> examine countertop 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> move tomato 3 to diningtable 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> inventory -> go to microwave 1 -> heat tomato 3 with microwave 1
```

#### 3. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step35`: success, 17 turns, revisit=0.471
- `seed2 LexiFlux step35`: failure, 50 turns, revisit=0.680

`seed2 beta0 step35` actual actions:

```text
go to cabinet 1 -> go to countertop 1 -> take plate 3 from countertop 1 -> go to cabinet 1 -> move plate 3 to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> take plate 3 from cabinet 1 -> move plate 3 to countertop 1 -> inventory -> move plate 3 to countertop 1 -> inventory -> inventory -> go to sinkbasin 1 -> clean plate 3 with sinkbasin 1 -> go to countertop 1 -> move plate 3 to countertop 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> go to countertop 1 -> move plate 2 to countertop 1 -> examine plate 2 -> examine countertop 1 -> take plate 2 from countertop 1 -> examine countertop 1 -> move plate 2 to countertop 1 -> inventory -> examine plate 2 on countertop 1 -> go to countertop 2 -> go to cabinet 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> go to countertop 1 -> move plate 2 to countertop 1 -> examine countertop 1 -> take plate 2 from countertop 1 -> examine countertop 1 -> move plate 2 to countertop 1 -> examine countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> inventory -> go to countertop 1 -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> examine countertop 1 -> move plate 2 to countertop 2 -> go to sinkbasin 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> examine plate 2 -> go to countertop 1 -> go to countertop 1 -> inventory plate 2 -> inventory plate 2 -> move plate 2 to countertop 1 -> inventory -> inventory -> go to countertop 1 -> examine countertop 1 -> take plate 2 from countertop 1 -> examine plate 2 -> move plate 2 to countertop 1 -> inventory
```

#### 4. `put a clean ladle in diningtable.`

- task family: `clean`
- first differing action: turn 3
- `seed2 beta0 step35`: success, 27 turns, revisit=0.481
- `seed2 LexiFlux step35`: failure, 50 turns, revisit=0.560

`seed2 beta0 step35` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to drawer 1 -> open drawer 1 -> go to diningtable 1 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> move ladle 1 to diningtable 1 -> inventory -> inventory -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> move ladle 1 to diningtable 1 -> move ladle 1 to diningtable 1 -> inventory -> move ladle 1 to sinkbasin 1 -> take ladle 1 from sinkbasin 1 -> go to diningtable 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> examine diningtable 1 -> move ladle 1 to sinkbasin 1 -> examine ladle 1 -> move ladle 1 to diningtable 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to diningtable 1 -> examine ladle 1 -> go to cabinet 2 -> inventory -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to drawer 1 -> open drawer 1 -> go to cabinet 4 -> go to cabinet 2 -> go to cabinet 24 -> open cabinet 24 -> go to diningtable 1 -> inventory -> examine ladle 1 from diningtable 1 -> examine ladle 1 from diningtable 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> examine ladle 1 -> move ladle 1 to diningtable 1 -> look -> look -> take ladle 1 from diningtable 1 -> inventory -> go to diningtable 1 -> inventory -> move ladle 1 to diningtable 1 -> examine ladle 1 on diningtable 1 -> examine ladle 1 on diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> take clean ladle from sinkbasin 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> examine ladle 1 -> move ladle 1 to diningtable 1 -> examine ladle 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1
```

#### 5. `cool some plate and put it in countertop.`

- task family: `cool`
- first differing action: turn 3
- `seed2 beta0 step35`: success, 28 turns, revisit=0.536
- `seed2 LexiFlux step35`: failure, 50 turns, revisit=0.680

`seed2 beta0 step35` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> open fridge 1 -> inventory -> go to cabinet 1 -> examine countertop 1 -> go to shelf 1 -> go to shelf 2 -> go to fridge 1 -> inventory -> go to shelf 1 -> go to cabinet 1 -> go to fridge 1 -> go to shelf 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 2 -> take plate 1 from countertop 2 -> go to fridge 1 -> cool plate 1 with fridge 1 -> go to countertop 2 -> move plate 1 to countertop 2
```

`seed2 LexiFlux step35` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to fridge 1 -> inventory fridge 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 2 -> inventory -> go to countertop 1 -> inventory -> go to fridge 1 -> take apple 1 from fridge 1 -> cool apple 1 with fridge 1 -> go to countertop 1 -> examine countertop 1 -> inventory -> move apple 1 to countertop 1 -> go to fridge 1 -> go to fridge 1 -> take plate from fridge 1 -> go to cabinet 1 -> go to fridge 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> take potato 2 from fridge 1
```

#### 6. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 1
- `seed2 beta0 step35`: success, 35 turns, revisit=0.714
- `seed2 LexiFlux step35`: failure, 50 turns, revisit=0.560

`seed2 beta0 step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 4 from fridge 1 -> heat tomato 4 with microwave 1 -> move tomato 4 to fridge 1 -> inventory -> inventory -> take tomato 4 from fridge 1 -> go to microwave 1 -> heat tomato 4 with microwave 1 -> inventory -> go to fridge 1 -> inventory -> move tomato 4 to microwave 1 -> move tomato 4 to microwave 1 -> inventory -> inventory -> inventory -> cool tomato 4 with fridge 1 -> move tomato 4 to fridge 1 -> take tomato 4 from fridge 1 -> move tomato 4 to microwave 1 -> heat tomato 4 with microwave 1 -> move tomato 4 to microwave 1 -> inventory -> inventory -> go to microwave 1 -> open microwave 1 -> heat tomato 4 with microwave 1 -> move tomato 4 to fridge 1 -> inventory -> inventory -> heat tomato 4 with microwave 1 -> go to fridge 1 -> move tomato 4 to fridge 1
```

`seed2 LexiFlux step35` actual actions:

```text
go to countertop 1 -> take tomato 2 from countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> examine fridge 1 -> open fridge 1 -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> move tomato 2 to microwave 1 -> move tomato 2 to microwave 1 -> go to fridge 1 -> inventory -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> examine tomato 2 -> move tomato 2 to countertop 1 -> heat tomato 2 with microwave 1 -> examine tomato 2 -> inventory -> move tomato 2 to microwave 1 -> move tomato 2 to microwave 1 -> go to stoveburner 1 -> go to microwave 1 -> move tomato 2 to microwave 1 -> close microwave 1 -> look at microwave 1 -> open microwave 1 -> take tomato 2 from microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> move tomato 2 to fridge 1 -> take tomato 2 to microwave 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> examine fridge 1 -> go to stoveburner 1 -> go to cabinet 1
```
