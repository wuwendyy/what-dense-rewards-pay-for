# ALFWorld matched validation flip-behavior audit

Comparison: `seed1 beta0 fixed step50 − seed1 beta0 step0`.

Matched identity occurrences: `67` / 128 left and 128 right (left coverage 52.3%, right 52.3%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 39 | 51.3% | 1.0 |
| seed1 beta0 fixed step50 gain | 13 | 30.8% | 0.0 |
| seed1 beta0 fixed step50 loss | 3 | 66.7% | 2.0 |
| both success | 12 | 41.7% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -5.2985 | [-9.1452, -1.7031] |
| valid_action_rate | -0.701 pp | [-1.324 pp, -0.288 pp] |
| distinct_action_rate | +4.914 pp | [-0.434 pp, +10.574 pp] |
| revisited_action_rate | -4.914 pp | [-10.574 pp, +0.434 pp] |
| consecutive_repeat_rate | -1.086 pp | [-2.633 pp, +0.480 pp] |
| navigation_rate | +11.472 pp | [+7.302 pp, +15.833 pp] |
| observation_rate | -9.680 pp | [-12.943 pp, -6.633 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed1 beta0 fixed step50 gains

#### 1. `put a candle in toilet.`

- task family: `place`
- first differing action: turn 1
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.680
- `seed1 beta0 fixed step50`: success, 6 turns, revisit=0.000

`seed1 beta0 step0` actual actions:

```text
go to countertop 1 -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> move candle 3 to countertop 1 -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> inventory -> examine countertop 1 -> move candle 3 to countertop 1 -> inventory -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> examine candle 3 -> move candle 3 to countertop 1 -> take candle 3 from toilet 1 -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> move candle 3 to sinkbasin 1 -> inventory -> examine candle 3 -> move candle 3 to toilet 1 -> examine candle 3 -> move candle 3 to countertop 1 -> inventory -> take candle 3 from countertop 1 -> look at toilet 1 -> move candle 3 to countertop 1 -> examine toilet 1 -> take candle 3 from countertop 1 -> examine toilet 1 -> move candle 3 to countertop 1 -> inventory -> go to toilet 1 -> take spraybottle 1 from toilet 1 -> move spraybottle 1 to toilet 1 -> inventory -> take spraybottle 1 from toilet 1 -> move spraybottle 1 to toilet 1 -> inventory -> go to sinkbasin 1 -> go to toilet 1 -> inventory -> take spraybottle 1 from toilet 1 -> look -> inventory -> move spraybottle 1 to toilet 1 -> take spraybottle 1 from toilet 1 -> examine toilet 1 -> inventory -> inventory
```

`seed1 beta0 fixed step50` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take candle 4 from countertop 1 -> go to toilet 1 -> move candle 4 to toilet 1
```

#### 2. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 4
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.520
- `seed1 beta0 fixed step50`: success, 7 turns, revisit=0.000

`seed1 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> move tomato 1 to countertop 1 -> look at tomato 1 -> close fridge 1 -> examine tomato 1 -> go to countertop 1 -> examine tomato 1 -> look -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to fridge 2 -> go to cabinet 3 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> go to fridge 1 -> go to garbagecan 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 12 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> inventory -> examine tomato 1 -> move tomato 1 to sinkbasin 1 -> take tomato 1 from sinkbasin 1
```

`seed1 beta0 fixed step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

#### 3. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 1
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.620
- `seed1 beta0 fixed step50`: success, 7 turns, revisit=0.000

`seed1 beta0 step0` actual actions:

```text
go to cabinet 1 -> go to fridge 1 -> open cabinet 1 -> look -> open fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> inventory -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 2 -> cool tomato 3 with fridge 1 -> move tomato 3 to stoveburner 2 -> move tomato 3 to stoveburner 3 -> move tomato 3 to stoveburner 3 -> look at stoveburner 3 -> go to fridge 1 -> move tomato 3 to stoveburner 3 -> move tomato 3 to stoveburner 3 -> move tomato 3 to diningtable 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to diningtable 1 -> examine tomato 3 -> go to microwave 1 -> open microwave 1 -> inventory -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> inventory -> inventory -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> examine tomato 3 -> examine tomato 3 -> move tomato 3 to diningtable 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> inventory -> examine tomato 3 -> move tomato 3 to diningtable 1
```

`seed1 beta0 fixed step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

#### 4. `put some book on sidetable.`

- task family: `place`
- first differing action: turn 3
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.580
- `seed1 beta0 fixed step50`: success, 8 turns, revisit=0.125

`seed1 beta0 step0` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> examine sidetable 2 -> go to drawer 4 -> examine drawer 4 -> go to sidetable 1 -> go to drawer 4 -> go to sidetable 1 -> go to sidetable 2 -> go to drawer 1 -> examine drawer 1 -> open drawer 1 -> go to sidetable 1 -> inventory -> go to sidetable 2 -> examine sidetable 2 -> go to sidetable 1 -> go to sidetable 2 -> go to sidetable 1 -> go to sidetable 2 -> examine drawer 4 -> inventory drawer 4 -> go to sidetable 1 -> inventory -> go to diningtable 1 -> go to diningtable 1 -> put book 3 on sidetable 1 -> go to diningtable 1 -> go to sidetable 1 -> go to sidetable 2 -> go to sidetable 3 -> go to sidetable 3 -> look at sidetable 1 -> look at sidetable 2 -> inventory -> go to drawer 1 -> take cellphone 1 from drawer 1 -> go to sidetable 1 -> inventory sidetable 1 -> go to drawer 1 -> examine drawer 2 -> look -> look at sidetable 1 -> look at sidetable 2 -> go to sidetable 2 -> look at sidetable 2 -> move cellphone 1 to sidetable 2 -> look at sidetable 2 -> examine sidetable 2 -> take cellphone 1 from sidetable 2
```

`seed1 beta0 fixed step50` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> examine diningtable 1 -> examine drawer 4 -> go to diningtable 1 -> take book 3 from diningtable 1 -> go to sidetable 1 -> move book 3 to sidetable 1
```

#### 5. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 1
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.580
- `seed1 beta0 fixed step50`: success, 11 turns, revisit=0.273

`seed1 beta0 step0` actual actions:

```text
go to countertop 1 -> take tomato 2 from countertop 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> inventory -> take tomato 2 from countertop 1 -> move tomato 2 to microwave 1 -> inventory -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> move tomato 2 to fridge 1 -> go to fridge 1 -> examine fridge 1 -> go to sinkbasin 1 -> clean tomato 2 with sinkbasin 1 -> go to stoveburner 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 1 -> inventory -> go to microwave 1 -> move tomato 2 to microwave 1 -> go to stoveburner 1 -> go to microwave 1 -> take tomato 2 from microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> inventory -> examine microwave 1 -> move tomato 2 to microwave 1 -> take tomato 2 from microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> examine fridge 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to fridge 1 -> open fridge 1 -> inventory
```

`seed1 beta0 fixed step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to microwave 1 -> examine microwave 1 -> open microwave 1 -> heat tomato 3 with microwave 1 -> go to fridge 1 -> move tomato 3 to fridge 1
```

#### 6. `put a cool apple in garbagecan.`

- task family: `cool`
- first differing action: turn 1
- `seed1 beta0 step0`: failure, 50 turns, revisit=0.720
- `seed1 beta0 fixed step50`: success, 25 turns, revisit=0.520

`seed1 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 1 -> go to cabinet 1 -> close cabinet 1 -> examine countertop 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> examine fridge 1 -> look -> go to fridge 1 -> take apple from fridge 1 -> go to garbagecan 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2
```

`seed1 beta0 fixed step50` actual actions:

```text
go to countertop 1 -> go to fridge 1 -> open fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to garbagecan 1 -> go to countertop 2 -> take apple 1 from countertop 2 -> go to garbagecan 1 -> move apple 1 to garbagecan 1 -> examine garbagecan 1 -> examine garbagecan 1 -> take apple 1 from garbagecan 1 -> examine apple 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to garbagecan 1 -> move apple 1 to garbagecan 1
```

### seed1 beta0 fixed step50 losses

#### 1. `put a spraybottle in cabinet.`

- task family: `place`
- first differing action: turn 1
- `seed1 beta0 step0`: success, 6 turns, revisit=0.000
- `seed1 beta0 fixed step50`: failure, 50 turns, revisit=0.720

`seed1 beta0 step0` actual actions:

```text
go to drawer 1 -> take spraybottle 1 from dresser 1 -> go to cabinet 1 -> open cabinet 1 -> move spraybottle 1 to dresser 1 -> move spraybottle 1 to cabinet 1
```

`seed1 beta0 fixed step50` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> examine countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> open cabinet 2 -> go to garbagecan 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 2 -> go to garbagecan 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> open cabinet 4 -> inventory -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> take spraybottle from countertop 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> inventory -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2
```

#### 2. `cool some lettuce and put it in countertop.`

- task family: `cool`
- first differing action: turn 3
- `seed1 beta0 step0`: success, 40 turns, revisit=0.600
- `seed1 beta0 fixed step50`: failure, 50 turns, revisit=0.760

`seed1 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> examine fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> open cabinet 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 2 -> go to fridge 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> close fridge 1 -> go to shelf 1 -> go to fridge 1 -> open fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> look lettuce 1 -> cool lettuce 1 with fridge 1 -> go to countertop 1 -> examine lettuce 1 -> examine lettuce 1 -> inventory -> move lettuce 1 to countertop 1
```

`seed1 beta0 fixed step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to fridge 2 -> cool tomato 1 with fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> inventory -> go to fridge 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> cool tomato 1 with fridge 1 -> cool lettuce 1 with fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to countertop 1 -> move lettuce 1 to countertop 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> open fridge 1 -> go to fridge 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> inventory -> cool tomato 1 with fridge 1 -> go to fridge 1 -> cool lettuce on countertop 1 -> go to lettuce on countertop 1 -> go to countertop 1 -> examine lettuce 1 -> examine lettuce 1
```

#### 3. `put two soapbar in garbagecan.`

- task family: `two`
- first differing action: turn 3
- `seed1 beta0 step0`: success, 44 turns, revisit=0.545
- `seed1 beta0 fixed step50`: failure, 50 turns, revisit=0.640

`seed1 beta0 step0` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to handtowelholder 1 -> go to handtowelholder 2 -> go to cabinet 1 -> go to garbagecan 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to garbagecan 1 -> move soapbar 1 to garbagecan 1 -> inventory -> go to cabinet 1 -> inventory -> go to cabinet 2 -> look -> inventory -> look at garbagecan 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> examine countertop 1 -> look at countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> examine garbagecan 1 -> go to garbagecan 1 -> take soapbar 1 from garbagecan 1 -> inventory -> go to garbagecan 1 -> inventory -> inventory -> go to garbagecan 1 -> examine garbagecan 1 -> examine soapbar 1 -> move soapbar 1 to garbagecan 1 -> look -> go to countertop 1 -> take soapbar 4 from countertop 1 -> go to cabinet 1 -> go to garbagecan 1 -> examine soapbar 4 -> move soapbar 4 to garbagecan 1
```

`seed1 beta0 fixed step50` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to garbagecan 1 -> move soapbar 1 to garbagecan 1 -> go to countertop 1 -> take soapbar 4 from countertop 1 -> move soapbar 4 to garbagecan 1 -> examine countertop 1 -> go to countertop 1 -> move soapbar 4 to countertop 1 -> go to garbagecan 1 -> take soapbar 1 from garbagecan 1 -> go to countertop 1 -> take soapbar 2 from countertop 1 -> move soapbar 2 to garbagecan 1 -> go to countertop 1 -> inventory -> go to garbagecan 1 -> move soapbar 1 to garbagecan 1 -> inventory -> go to countertop 1 -> take soapbar 4 from countertop 1 -> go to countertop 1 -> move soapbar 4 to garbagecan 1 -> examine garbagecan 1 -> move soapbar 4 to countertop 1 -> inventory -> take soapbar 4 from countertop 1 -> move soapbar 4 to garbagecan 1 -> examine soapbar 4 -> go to garbagecan 1 -> go to countertop 1 -> go to garbagecan 1 -> go to countertop 1 -> go to soapbottle 1 -> go to garbagecan 1 -> go to countertop 1 -> move soapbar 4 to garbagecan 1 -> move soapbar 4 to garbagecan 1 -> examine countertop 1 -> move soapbar 4 to garbagecan 1 -> move soapbar 4 to garbagecan 1 -> go to garbagecan 1
```
