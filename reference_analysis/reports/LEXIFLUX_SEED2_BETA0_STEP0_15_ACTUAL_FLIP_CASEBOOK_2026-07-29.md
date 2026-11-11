# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 beta0 step15 − seed2 beta0 step0`.

Matched identity occurrences: `62` / 128 left and 128 right (left coverage 48.4%, right 48.4%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 35 | 37.1% | 0.0 |
| seed2 beta0 step15 gain | 14 | 42.9% | 0.0 |
| seed2 beta0 step15 loss | 3 | 33.3% | 0.0 |
| both success | 10 | 60.0% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -3.9516 | [-7.1877, -0.7418] |
| valid_action_rate | -0.065 pp | [-0.194 pp, +0.065 pp] |
| distinct_action_rate | -1.405 pp | [-5.741 pp, +2.901 pp] |
| revisited_action_rate | +1.405 pp | [-2.901 pp, +5.741 pp] |
| consecutive_repeat_rate | +0.920 pp | [-0.384 pp, +2.171 pp] |
| navigation_rate | +5.341 pp | [+1.829 pp, +9.053 pp] |
| observation_rate | -2.713 pp | [-6.837 pp, +0.760 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 beta0 step15 gains

#### 1. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.580
- `seed2 beta0 step15`: success, 12 turns, revisit=0.333

`seed2 beta0 step0` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to countertop 1 -> go to drawer 1 -> take peppershaker 1 from drawer 1 -> go to countertop 1 -> go to countertop 1 -> go to drawer 1 -> go to countertop 1 -> examine fridge 1 -> go to drawer 2 -> open drawer 3 -> open drawer 2 -> go to cabinet 1 -> open cabinet 1 -> go to drawer 1 -> go to cabinet 2 -> open cabinet 2 -> go to drawer 1 -> go to cabinet 1 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> move peppershaker 1 to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> take dishsponge 1 from cabinet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to diningtable 1 -> inventory -> go to diningtable 1 -> take ladle 2 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> inventory -> move ladle 2 to diningtable 1 -> move ladle 2 to diningtable 1
```

`seed2 beta0 step15` actual actions:

```text
go to countertop 1 -> go to countertop 1 -> go to countertop 2 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 2 -> take ladle 1 from countertop 2 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> examine ladle 1 -> move ladle 1 to diningtable 1
```

#### 2. `put a soapbar in cart.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.600
- `seed2 beta0 step15`: success, 15 turns, revisit=0.467

`seed2 beta0 step0` actual actions:

```text
inventory -> go to shelf 1 -> take soapbottle 2 from shelf 1 -> examine shelf 2 -> go to shelf 1 -> move soapbottle 2 to cart 1 -> examine shelf 1 -> move soapbottle 2 to shelf 1 -> examine shelf 1 -> take soapbottle 2 from inventory -> go to bathtubbasin 1 -> inventory -> examine bathtubbasin 1 -> take cloth 1 from bathtubbasin 1 -> go to bathtubbasin 1 -> go to cart 1 -> go to bathtubbasin 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> move soapbar 1 to cart 1 -> inventory -> examine cart 1 -> inventory -> examine cart 1 -> go to sinkbasin 1 -> clean cloth 1 with sinkbasin 1 -> go to cart 1 -> inventory -> examine cart 1 -> examine cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> go to shelf 2 -> go to cart 1 -> inventory -> move cloth 1 to cart 1 -> look -> inventory -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> take soapbar 1 from shelf 2 -> go to cart 1 -> inventory
```

`seed2 beta0 step15` actual actions:

```text
go to sinkbasin 1 -> examine sinkbasin 1 -> go to shelf 1 -> inventory -> go to shelf 2 -> inventory -> inventory -> take soapbar 1 from shelf 2 -> move soapbar 1 to cart 1 -> inventory -> inventory -> move soapbar 1 to cart 1 -> inventory -> go to cart 1 -> move soapbar 1 to cart 1
```

#### 3. `put two soapbar in garbagecan.`

- task family: `two`
- first differing action: turn 4
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.540
- `seed2 beta0 step15`: success, 16 turns, revisit=0.188

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to garbagecan 1 -> examine garbagecan 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 4 to garbagecan 1 -> move soapbar 1 to garbagecan 1 -> move soapbar 1 to countertop 1 -> go to garbagecan 1 -> inventory -> go to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> examine soapbar 2 -> move soapbar 1 to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> inventory -> move soapbar 2 to garbagecan 1 -> inventory -> inventory -> move soapbar 1 to countertop 1 -> take soapbar 2 from countertop 1 -> go to countertop 1 -> take soapbar 4 from countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> move soapbar 4 to countertop 1 -> examine garbagecan 1 -> move soapbar 4 to garbagecan 1 -> inventory -> take soapbar 4 from garbagecan 1 -> move soapbar 4 to garbagecan 1 -> inventory -> go to countertop 1 -> take soapbottle 2 from countertop 1 -> examine countertop 1 -> move soapbar 1 to garbagecan 1 -> move soapbottle 2 to garbagecan 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> move soapbar 1 to hand -> move soapbar 2 to hand -> move soapbar 2 to hand -> move soapbar 2 to garbagecan 1 -> move soapbar 2 to handtowelholder 1
```

`seed2 beta0 step15` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> open cabinet 2 -> go to sinkbasin 1 -> take soapbar 2 from sinkbasin 1 -> go to sinkbasin 1 -> go to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> inventory -> go to countertop 1 -> inventory -> take soapbar 1 from countertop 1 -> go to garbagecan 1 -> move soapbar 1 to garbagecan 1
```

### seed2 beta0 step15 losses

#### 1. `put a candle in cart.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: success, 30 turns, revisit=0.600
- `seed2 beta0 step15`: failure, 50 turns, revisit=0.680

`seed2 beta0 step0` actual actions:

```text
inventory -> go to shelf 1 -> take cloth 1 from shelf 1 -> go to cart 1 -> examine cart 1 -> go to shelf 1 -> examine shelf 1 -> examine shelf 1 -> go to shelf 2 -> examine shelf 1 -> go to cart 1 -> inventory -> examine cart 1 -> inventory -> move cloth 1 to cart 1 -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 2 -> go to cart 1 -> inventory -> go to shelf 1 -> go to shelf 2 -> go to shelf 3 -> go to toilet 1 -> go to cart 1 -> go to toilet 1 -> take candle 1 from toilet 1 -> go to cart 1 -> move candle 1 to cart 1
```

`seed2 beta0 step15` actual actions:

```text
go to shelf 1 -> go to shelf 2 -> go to shelf 3 -> inventory -> go to shelf 4 -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 3 -> go to cart 1 -> inventory -> go to shelf 1 -> take cloth 1 from shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to cart 1 -> inventory -> examine shelf 1 -> inventory -> go to cart 1 -> move cloth 1 to shelf 1 -> examine cart 1 -> go to shelf 1 -> inventory -> go to shelf 2 -> examine shelf 2 -> inventory -> examine shelf 1 -> go to shelf 2 -> move cloth 1 to cart 1 -> examine cloth 1 -> inventory -> move cloth 1 to shelf 2 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> inventory -> go to shelf 2 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> examine shelf 1 -> examine shelf 1 -> go to shelf 1 -> take toiletpaper 2 from shelf 1 -> move toiletpaper 2 to cart 1 -> examine shelf 1 -> go to shelf 2 -> go to cart 1
```

#### 2. `put some tomato on microwave.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: success, 33 turns, revisit=0.515
- `seed2 beta0 step15`: failure, 50 turns, revisit=0.620

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 10 -> open cabinet 1 -> inventory -> examine countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to countertop 1 -> move tomato 3 to microwave 1 -> inventory -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> move tomato 3 to countertop 1 -> examine tomato 3 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> inventory -> look at microwave 1 -> go to microwave 1 -> look -> go to cabinet 1 -> inventory -> go to microwave 1 -> move tomato 3 to microwave 1
```

`seed2 beta0 step15` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> go to countertop 1 -> go to countertop 1 -> examine tomato 3 -> go to fridge 1 -> go to fridge 1 -> move tomato 3 to countertop 1 -> move tomato 3 to microwave 1 -> go to microwave 1 -> close microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> examine countertop 1 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to microwave 1 -> go to fridge 1 -> close fridge 1 -> open fridge 1 -> move tomato 3 to microwave 1 -> inventory -> look -> go to microwave 1 -> go to fridge 1 -> close fridge 1 -> open fridge 1 -> move tomato 3 to microwave 1 -> go to microwave 1 -> go to microwave 1 -> open microwave 1 -> inventory -> close microwave 1 -> inventory -> go to microwave 1 -> go to microwave 1 -> inventory -> examine countertop 1 -> heat tomato 3 with microwave 1 -> examine tomato 3 -> go to microwave 1
```

#### 3. `put a cool mug in coffeemachine.`

- task family: `cool`
- first differing action: turn 2
- `seed2 beta0 step0`: success, 47 turns, revisit=0.617
- `seed2 beta0 step15`: failure, 50 turns, revisit=0.620

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 1 -> open coffeemachine 1 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to fridge 1 -> open fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> move mug 1 to coffeemachine 1 -> go to coffeemachine 1 -> inventory -> inventory -> go to coffeemachine 1 -> move mug 1 to countertop 1 -> examine coffeemachine 1 -> go to fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to coffeemachine 1 -> inventory -> go to coffeemachine 1 -> move mug 1 to coffeemachine 1
```

`seed2 beta0 step15` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> open cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> go to cabinet 3 -> inventory -> open cabinet 3 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> open cabinet 4 -> inventory -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> inventory -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to drawer 1 -> open drawer 4 -> inventory -> examine drawer 1 -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 3 -> go to drawer 3 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 5 -> go to coffeemachine 1
```
