# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 beta0 step25 − seed2 beta0 step0`.

Matched identity occurrences: `62` / 128 left and 128 right (left coverage 48.4%, right 48.4%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 42 | 57.1% | 1.0 |
| seed2 beta0 step25 gain | 12 | 33.3% | 0.0 |
| seed2 beta0 step25 loss | 4 | 75.0% | 1.5 |
| both success | 4 | 50.0% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -3.1290 | [-7.1094, +0.5738] |
| valid_action_rate | -0.516 pp | [-0.807 pp, -0.261 pp] |
| distinct_action_rate | -0.024 pp | [-4.488 pp, +4.496 pp] |
| revisited_action_rate | +0.024 pp | [-4.496 pp, +4.488 pp] |
| consecutive_repeat_rate | +0.244 pp | [-1.215 pp, +1.622 pp] |
| navigation_rate | +9.441 pp | [+4.473 pp, +14.542 pp] |
| observation_rate | -6.806 pp | [-10.422 pp, -3.305 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 beta0 step25 gains

#### 1. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.540
- `seed2 beta0 step25`: success, 7 turns, revisit=0.143

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 2 -> go to cabinet 5 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 5 -> examine cabinet 2 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> look -> look -> look -> examine cabinet 2 -> examine cabinet 5 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> examine cabinet 5 -> open cabinet 5 -> go to sinkbasin 1 -> inventory -> examine sinkbasin 1 -> go to cabinet 1 -> move soapbottle 1 to cabinet 1 -> go to sinkbasin 1 -> take butterknife 1 from sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> inventory -> move butterknife 1 to countertop 1 -> examine butterknife 1 with sinkbasin 1 -> inventory -> clean butterknife 1 with sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> examine countertop 1 -> move soapbottle 1 to sinkbasin 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> look at countertop 1 -> go to sinkbasin 1
```

`seed2 beta0 step25` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> inventory -> move ladle 1 to countertop 1
```

#### 2. `put some book on sidetable.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.620
- `seed2 beta0 step25`: success, 12 turns, revisit=0.167

`seed2 beta0 step0` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> examine drawer 1 -> go to sidetable 1 -> examine sidetable 1 -> go to sidetable 2 -> examine drawer 1 -> look -> examine drawer 4 -> look sidetable 1 -> look sidetable 1 -> look sidetable 2 -> examine drawer 1 -> examine drawer 2 -> look at sidetable 1 -> inventory -> examine sidetable 1 -> examine sidetable 2 -> inventory -> go to drawer 4 -> inventory -> look at sidetable 1 -> go to sidetable 1 -> examine sidetable 1 -> inventory -> go to sidetable 2 -> take cd 2 from drawer 4 -> move cd 2 to drawer 4 -> examine drawer 4 -> examine sidetable 1 -> go to bookshelf 1 -> inventory -> take cd 2 from drawer 4 -> move cd 2 to sidetable 2 -> examine sidetable 2 -> examine sidetable 2 -> look -> take cd 2 from sidetable 2 -> move cd 2 to drawer 4 -> examine sidetable 2 -> go to diningtable 1 -> examine sidetable 1 -> go to sidetable 2 -> go to sidetable 1 -> inventory -> go to sidetable 2 -> look -> take cd 2 from drawer 4 -> look -> move cd 2 to drawer 4
```

`seed2 beta0 step25` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to drawer 2 -> open drawer 2 -> go to sidetable 1 -> go to sidetable 2 -> examine drawer 4 -> go to bed 1 -> take book 1 from bed 1 -> go to sidetable 1 -> move book 1 to sidetable 1
```

#### 3. `clean some spatula and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.500
- `seed2 beta0 step25`: success, 12 turns, revisit=0.167

`seed2 beta0 step0` actual actions:

```text
go to microwave 1 -> go to cabinet 1 -> open cabinet 1 -> go to garbagecan 1 -> go to diningtable 1 -> go to sinkbasin 1 -> take spatula 2 from diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> inventory -> take spatula 2 from diningtable 1 -> move spatula 2 to diningtable 1 -> go to sinkbasin 1 -> take spatula 2 from sinkbasin 1 -> examine diningtable 1 -> go to sinkbasin 1 -> inventory -> go to cabinet 1 -> examine cabinet 2 -> open cabinet 2 -> take plate 1 from cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to drawer 1 -> open drawer 1 -> go to cabinet 2 -> go to drawer 1 -> go to drawer 2 -> examine cabinet 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 3 -> open drawer 1 -> open drawer 3 -> go to drawer 2 -> go to countertop 1 -> go to drawer 1 -> go to drawer 3 -> go to drawer 2 -> go to drawer 1 -> go to drawer 3 -> go to drawer 4 -> go to drawer 2 -> go to diningtable 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> clean plate 1 with sinkbasin 1 -> go to diningtable 1 -> go to diningtable 1
```

`seed2 beta0 step25` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to countertop 1 -> go to drawer 1 -> go to diningtable 1 -> take spatula 2 from diningtable 1 -> go to sinkbasin 1 -> clean spatula 2 with sinkbasin 1 -> go to diningtable 1 -> move spatula 2 to diningtable 1
```

#### 4. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 3
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.600
- `seed2 beta0 step25`: success, 12 turns, revisit=0.250

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> close fridge 1 -> inventory -> open fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> examine tomato 1 -> look -> move tomato 1 to sinkbasin 1 -> look -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> examine tomato 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> examine fridge 1 -> open cabinet 2 -> go to countertop 1 -> examine cabinet 3 -> go to fridge 1 -> go to fridge 1 -> examine fridge 1 -> go to countertop 1 -> go to fridge 1 -> take potato 1 from fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1
```

`seed2 beta0 step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> examine tomato 1 -> inventory -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

#### 5. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.640
- `seed2 beta0 step25`: success, 16 turns, revisit=0.375

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 8 -> open cabinet 8 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 1 -> examine cabinet 1 -> take bowl 1 from cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> examine cabinet 1 -> examine cabinet 1 -> go to cabinet 5 -> examine cabinet 2 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 1 -> open cabinet 5 -> go to cabinet 1 -> examine countertop 1 -> examine cabinet 2 -> examine bowl 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> inventory -> clean bowl 1 with sinkbasin 1 -> move bowl 1 to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> go to sinkbasin 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1
```

`seed2 beta0 step25` actual actions:

```text
go to countertop 1 -> take soapbottle 2 from countertop 1 -> go to countertop 1 -> move soapbottle 2 to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to sinkbasin 1 -> inventory -> examine ladle 1 -> move ladle 1 to countertop 1
```

#### 6. `put a candle in cart.`

- task family: `place`
- first differing action: turn 4
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.760
- `seed2 beta0 step25`: success, 27 turns, revisit=0.519

`seed2 beta0 step0` actual actions:

```text
go to cart 1 -> go to shelf 1 -> examine shelf 1 -> go to shelf 2 -> go to cart 1 -> inventory -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 2 -> go to shelf 1 -> go to shelf 2 -> examine shelf 1 -> go to shelf 3 -> go to cart 1 -> inventory -> go to shelf 1 -> take cloth 1 from shelf 1 -> examine shelf 1 -> go to cart 1 -> go to shelf 1 -> inventory -> move cloth 1 to shelf 1 -> go to shelf 2 -> go to cart 1 -> inventory -> go to shelf 1 -> go to cart 1 -> examine cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> take cloth 1 from shelf 1 -> go to shelf 1 -> move cloth 1 to cart 1 -> inventory -> move cloth 1 to cart 1 -> examine cloth 1 -> go to cart 1 -> go to shelf 1 -> examine cloth 1 -> examine cloth 1 -> move cloth 1 to cart 1 -> examine cloth 1 -> inventory -> examine shelf 1 -> go to shelf 2 -> examine shelf 1 -> go to shelf 2 -> examine shelf 2
```

`seed2 beta0 step25` actual actions:

```text
go to cart 1 -> go to shelf 1 -> examine shelf 1 -> take cloth 1 from shelf 1 -> go to shelf 2 -> inventory -> move cloth 1 to shelf 2 -> inventory -> go to shelf 2 -> go to cart 1 -> inventory -> go to shelf 1 -> go to shelf 1 -> look at shelf 1 -> go to cart 1 -> go to shelf 2 -> inventory -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cart 1 -> go to sinkbasin 1 -> go to shelf 1 -> go to cart 1 -> go to toilet 1 -> take candle 1 from toilet 1 -> go to cart 1 -> move candle 1 to cart 1
```

### seed2 beta0 step25 losses

#### 1. `examine the statue with the desklamp.`

- task family: `look`
- first differing action: turn 1
- `seed2 beta0 step0`: success, 7 turns, revisit=0.000
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.620

`seed2 beta0 step0` actual actions:

```text
go to sidetable 1 -> use desklamp 1 -> examine sidetable 1 -> examine statue 2 from sidetable 1 -> inventory -> examine desklamp 1 -> take statue 2 from sidetable 1
```

`seed2 beta0 step25` actual actions:

```text
go to diningtable 1 -> go to sidetable 1 -> use desklamp 1 -> examine statue 2 from sidetable 1 -> examine sidetable 1 -> use desklamp 1 -> examine statue 2 from sidetable 1 -> inventory sidetable 1 -> go to sidetable 2 -> examine sidetable 2 -> take statue 1 from sidetable 2 -> examine statue 1 -> examine sidetable 2 -> examine statue 1 -> move statue 1 to sidetable 2 -> examine sidetable 2 -> take statue 1 from sidetable 2 -> examine statue 1 -> move statue 1 to sidetable 2 -> examine sidetable 2 -> take statue 1 from sidetable 2 -> examine statue 1 -> move statue 1 to sidetable 2 -> take statue 1 from sidetable 2 -> examine statue 1 -> examine sidetable 2 -> move statue 1 to sidetable 2 -> take statue 1 from sidetable 2 -> examine statue 1 -> examine sidetable 2 -> move statue 1 to sidetable 2 -> examine sidetable 2 -> take statue 1 from sidetable 2 -> examine statue 1 -> examine sidetable 2 -> move statue 1 to shelf 1 -> examine statue 1 -> examine sidetable 2 -> examine statue 1 -> inventory -> move statue 1 to sidetable 2 -> examine sidetable 2 -> examine statue 1 from sidetable 2 -> inventory -> go to sidetable 3 -> examine statue 3 from sidetable 3 -> take statue 4 from sidetable 3 -> examine statue 4 -> examine sidetable 1 -> examine sidetable 3
```

#### 2. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 4
- `seed2 beta0 step0`: success, 16 turns, revisit=0.375
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.640

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> examine fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to fridge 1 -> move tomato 2 to fridge 1
```

`seed2 beta0 step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to microwave 1 -> inventory -> go to cabinet 1 -> go to diningtable 1 -> go to microwave 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> move tomato 2 to microwave 1 -> move tomato 2 to fridge 1 -> inventory -> go to microwave 1 -> go to fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> go to fridge 1 -> inventory -> go to countertop 1 -> inventory -> go to countertop 1 -> inventory -> examine tomato 2 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> examine tomato 2 -> move tomato 2 to countertop 1 -> examine tomato 2 -> go to fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to microwave 1 -> go to fridge 1 -> close fridge 1
```

#### 3. `cool some lettuce and put it in countertop.`

- task family: `cool`
- first differing action: turn 3
- `seed2 beta0 step0`: success, 25 turns, revisit=0.400
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.680

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> examine lettuce 1 -> inventory -> move lettuce 1 to countertop 1 -> look lettuce 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> move lettuce 1 to fridge 1 -> cool lettuce 1 in fridge 1 -> take lettuce 1 from fridge 1 -> move fridge 1 door -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> go to countertop 1 -> examine lettuce 1 -> move lettuce 1 to countertop 1
```

`seed2 beta0 step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> inventory -> cool tomato 1 with fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 2 -> open fridge 1 -> go to fridge 3 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> move tomato 1 to fridge 1 -> move tomato 2 to sinkbasin 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> move lettuce 1 to fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> move lettuce 1 to countertop 1
```

#### 4. `put a cool mug in coffeemachine.`

- task family: `cool`
- first differing action: turn 2
- `seed2 beta0 step0`: success, 47 turns, revisit=0.617
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.640

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 1 -> open coffeemachine 1 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to fridge 1 -> open fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> move mug 1 to coffeemachine 1 -> go to coffeemachine 1 -> inventory -> inventory -> go to coffeemachine 1 -> move mug 1 to countertop 1 -> examine coffeemachine 1 -> go to fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> inventory -> go to coffeemachine 1 -> move mug 1 to coffeemachine 1
```

`seed2 beta0 step25` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 4 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 27 -> open cabinet 27 -> inventory -> go to coffeemachine 1 -> inventory -> move mug 1 to coffeemachine 1 -> examine coffeemachine 1 -> examine coffeemachine 1 -> go to countertop 1 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to countertop 1 -> move mug 1 to coffeemachine 1 -> examine mug 1 -> move mug 1 to coffeemachine 1 -> go to coffeemachine 1 -> examine coffeemachine 1 -> move mug 1 to coffeemachine 1 -> examine coffeemachine 1 -> examine coffeemachine 1 -> take mug 1 from coffeemachine 1 -> move mug 1 to sinkbasin 1 -> examine mug 1 -> inventory -> move mug 1 to coffeemachine 1 -> examine coffeemachine 1 -> inventory
```
