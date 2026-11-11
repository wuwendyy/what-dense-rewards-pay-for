# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 beta0 step35 − seed2 beta0 step0`.

Matched identity occurrences: `69` / 128 left and 128 right (left coverage 53.9%, right 53.9%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 39 | 33.3% | 0.0 |
| seed2 beta0 step35 gain | 18 | 33.3% | 0.0 |
| seed2 beta0 step35 loss | 2 | 100.0% | 2.0 |
| both success | 10 | 70.0% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -8.5362 | [-13.0263, -4.1323] |
| valid_action_rate | -1.055 pp | [-1.558 pp, -0.608 pp] |
| distinct_action_rate | +6.574 pp | [+0.692 pp, +12.410 pp] |
| revisited_action_rate | -6.574 pp | [-12.410 pp, -0.692 pp] |
| consecutive_repeat_rate | +0.125 pp | [-1.391 pp, +1.679 pp] |
| navigation_rate | +0.866 pp | [-3.855 pp, +5.616 pp] |
| observation_rate | -5.454 pp | [-9.241 pp, -1.839 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 beta0 step35 gains

#### 1. `put some remotecontrol on armchair.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.600
- `seed2 beta0 step35`: success, 6 turns, revisit=0.167

`seed2 beta0 step0` actual actions:

```text
inventory -> go to armchair 1 -> go to armchair 2 -> inventory -> inventory -> examine armchair 2 -> examine armchair 1 -> go to coffeetable 1 -> take remotecontrol 2 from coffeetable 1 -> move remotecontrol 2 to armchair 1 -> look -> look at armchair 1 -> examine coffeetable 1 -> move remotecontrol 2 to armchair 1 -> examine coffeetable 1 -> inventory remotecontrol 2 -> move remotecontrol 2 to coffeetable 1 -> go to armchair 1 -> take creditcard 1 from armchair 1 -> go to coffeetable 1 -> examine remotecontrol 1 -> examine remotecontrol 1 -> go to armchair 1 -> examine armchair 1 -> examine coffeetable 1 -> inventory -> move creditcard 1 to armchair 1 -> look at armchair 1 -> inventory -> take creditcard 1 from armchair 1 -> go to coffeetable 1 -> go to armchair 2 -> examine armchair 2 -> move creditcard 1 to armchair 2 -> inventory -> inventory -> take creditcard 1 from armchair 2 -> move creditcard 1 to armchair 2 -> examine armchair 2 -> look at armchair 2 -> inventory -> take creditcard 1 from armchair 2 -> examine armchair 2 -> inventory -> move creditcard 1 to armchair 2 -> take creditcard 1 from inventory -> inventory -> look at armchair 2 -> take creditcard 1 from armchair 2 -> examine armchair 2
```

`seed2 beta0 step35` actual actions:

```text
go to sidetable 1 -> go to coffeetable 1 -> go to coffeetable 1 -> take remotecontrol 1 from coffeetable 1 -> go to armchair 1 -> move remotecontrol 1 to armchair 1
```

#### 2. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 4
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.460
- `seed2 beta0 step35`: success, 7 turns, revisit=0.000

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> inventory -> go to stoveburner 1 -> go to stoveburner 2 -> go to stoveburner 3 -> go to cabinet 1 -> open cabinet 2 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 2 -> go to cabinet 10 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> go to microwave 1 -> open microwave 1 -> move tomato 3 to microwave 1 -> close microwave 1 -> examine microwave 1 -> open microwave 1 -> take tomato 3 from microwave 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> look -> examine tomato 3 -> move tomato 3 to diningtable 1 -> look at microwave 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> inventory -> look -> go to fridge 1 -> go to microwave 1 -> go to stoveburner 1 -> examine cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> examine countertop 1 -> go to fridge 1 -> move tomato 3 to microwave 1
```

`seed2 beta0 step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

#### 3. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.540
- `seed2 beta0 step35`: success, 7 turns, revisit=0.143

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 2 -> go to cabinet 5 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 5 -> examine cabinet 2 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> look -> look -> look -> examine cabinet 2 -> examine cabinet 5 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> examine cabinet 5 -> open cabinet 5 -> go to sinkbasin 1 -> inventory -> examine sinkbasin 1 -> go to cabinet 1 -> move soapbottle 1 to cabinet 1 -> go to sinkbasin 1 -> take butterknife 1 from sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> inventory -> move butterknife 1 to countertop 1 -> examine butterknife 1 with sinkbasin 1 -> inventory -> clean butterknife 1 with sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> examine countertop 1 -> move soapbottle 1 to sinkbasin 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> look at countertop 1 -> go to sinkbasin 1
```

`seed2 beta0 step35` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> examine ladle 1 -> move ladle 1 to countertop 1
```

#### 4. `clean some lettuce and put it in fridge.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.540
- `seed2 beta0 step35`: success, 8 turns, revisit=0.000

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 4 -> go to fridge 1 -> go to sinkbasin 1 -> inventory -> go to fridge 1 -> go to sinkbasin 1 -> take cup 1 from sinkbasin 1 -> clean cup 1 with sinkbasin 1 -> go to fridge 1 -> go to countertop 1 -> examine lettuce 1 -> move lettuce 1 to sinkbasin 1 -> move lettuce 1 to countertop 1 -> move lettuce 1 to sinkbasin 1 -> inventory -> inventory -> inventory -> examine countertop 1 -> examine countertop 1 -> examine lettuce 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine countertop 1 -> move lettuce 1 to sinkbasin 1 -> go to fridge 1 -> move lettuce 1 to fridge 1 -> close fridge 1 -> inventory -> go to cabinet 1 -> look -> examine cabinet 2 -> look -> examine cabinet 2 -> look at fridge 1 -> look at fridge 1 -> move to countertop 1 -> move to cabinet 1 -> move to countertop 1
```

`seed2 beta0 step35` actual actions:

```text
go to countertop 1 -> take lettuce 1 from countertop 1 -> go to sinkbasin 1 -> clean lettuce 1 with sinkbasin 1 -> go to fridge 1 -> open fridge 1 -> examine lettuce 1 -> move lettuce 1 to fridge 1
```

#### 5. `put a candle in cart.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.760
- `seed2 beta0 step35`: success, 8 turns, revisit=0.125

`seed2 beta0 step0` actual actions:

```text
go to cart 1 -> go to shelf 1 -> examine shelf 1 -> go to shelf 2 -> go to cart 1 -> inventory -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 2 -> go to shelf 1 -> go to shelf 2 -> examine shelf 1 -> go to shelf 3 -> go to cart 1 -> inventory -> go to shelf 1 -> take cloth 1 from shelf 1 -> examine shelf 1 -> go to cart 1 -> go to shelf 1 -> inventory -> move cloth 1 to shelf 1 -> go to shelf 2 -> go to cart 1 -> inventory -> go to shelf 1 -> go to cart 1 -> examine cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> take cloth 1 from shelf 1 -> go to shelf 1 -> move cloth 1 to cart 1 -> inventory -> move cloth 1 to cart 1 -> examine cloth 1 -> go to cart 1 -> go to shelf 1 -> examine cloth 1 -> examine cloth 1 -> move cloth 1 to cart 1 -> examine cloth 1 -> inventory -> examine shelf 1 -> go to shelf 2 -> examine shelf 1 -> go to shelf 2 -> examine shelf 2
```

`seed2 beta0 step35` actual actions:

```text
go to shelf 1 -> examine shelf 1 -> go to cart 1 -> inventory -> go to toilet 1 -> take candle 1 from toilet 1 -> go to cart 1 -> move candle 1 to cart 1
```

#### 6. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.660
- `seed2 beta0 step35`: success, 8 turns, revisit=0.125

`seed2 beta0 step0` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> examine cabinet 7 -> go to countertop 1 -> examine cabinet 1 -> go to cabinet 7 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 7 -> go to cabinet 8 -> go to cabinet 1 -> examine cabinet 7 -> examine cabinet 1 -> go to diningtable 1 -> go to cabinet 7 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> inventory -> go to cabinet 1 -> go to cabinet 7 -> go to cabinet 7 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> examine cabinet 7 -> inventory -> go to cabinet 1 -> go to cabinet 7 -> take ladle 1 from cabinet 7 -> examine cabinet 1 -> go to cabinet 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> inventory -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> examine ladle 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> inventory -> go to sinkbasin 1
```

`seed2 beta0 step35` actual actions:

```text
go to cabinet 1 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> inventory -> move ladle 1 to diningtable 1
```

### seed2 beta0 step35 losses

#### 1. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 4
- `seed2 beta0 step0`: success, 16 turns, revisit=0.375
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.560

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> examine fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to fridge 1 -> move tomato 2 to fridge 1
```

`seed2 beta0 step35` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> heat tomato 2 with microwave 1 -> close fridge 1 -> examine tomato 2 -> examine fridge 1 -> open fridge 1 -> move tomato 2 to microwave 1 -> move tomato 2 to microwave 1 -> cool tomato 2 with fridge 1 -> move tomato 2 to microwave 1 -> inventory -> move tomato 2 to fridge 1 -> examine fridge 1 -> inventory -> take tomato 2 from fridge 1 -> inventory -> inventory -> go to microwave 1 -> open microwave 1 -> move tomato 2 to microwave 1 -> close microwave 1 -> go to fridge 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> inventory -> go to countertop 1 -> examine cabinet 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> take bowl 1 from countertop 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> go to cabinet 1 -> inventory -> inventory -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to cabinet 1 -> examine cabinet 3
```

#### 2. `put a cool mug in coffeemachine.`

- task family: `cool`
- first differing action: turn 2
- `seed2 beta0 step0`: success, 47 turns, revisit=0.617
- `seed2 beta0 step35`: failure, 50 turns, revisit=0.640

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 1 -> open coffeemachine 1 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to fridge 1 -> open fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> move mug 1 to coffeemachine 1 -> go to coffeemachine 1 -> inventory -> inventory -> go to coffeemachine 1 -> move mug 1 to countertop 1 -> examine coffeemachine 1 -> go to fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> inventory -> go to coffeemachine 1 -> move mug 1 to coffeemachine 1
```

`seed2 beta0 step35` actual actions:

```text
go to cabinet 1 -> examine cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 11 -> open cabinet 11 -> go to cabinet 26 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 10 -> inventory -> inventory -> go to cabinet 11 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 10 -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to countertop 2 -> take mug 1 from countertop 2 -> go to coffeemachine 1 -> examine coffeemachine 1 -> move mug 1 to coffeemachine 1
```
