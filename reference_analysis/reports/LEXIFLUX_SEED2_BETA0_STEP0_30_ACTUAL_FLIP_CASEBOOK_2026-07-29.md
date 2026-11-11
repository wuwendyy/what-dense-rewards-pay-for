# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 beta0 step30 − seed2 beta0 step0`.

Matched identity occurrences: `64` / 128 left and 128 right (left coverage 50.0%, right 50.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 42 | 33.3% | 0.0 |
| seed2 beta0 step30 gain | 13 | 23.1% | 0.0 |
| seed2 beta0 step30 loss | 2 | 50.0% | 1.0 |
| both success | 7 | 57.1% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -3.5000 | [-7.2836, +0.1094] |
| valid_action_rate | -1.772 pp | [-2.475 pp, -1.144 pp] |
| distinct_action_rate | +2.722 pp | [-1.092 pp, +6.320 pp] |
| revisited_action_rate | -2.722 pp | [-6.320 pp, +1.092 pp] |
| consecutive_repeat_rate | -0.532 pp | [-1.798 pp, +0.756 pp] |
| navigation_rate | +2.916 pp | [-2.139 pp, +7.913 pp] |
| observation_rate | -4.157 pp | [-8.042 pp, -0.374 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 beta0 step30 gains

#### 1. `put some spraybottle on toilet.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.640
- `seed2 beta0 step30`: success, 4 turns, revisit=0.000

`seed2 beta0 step0` actual actions:

```text
go to drawer 1 -> examine drawer 1 -> open drawer 1 -> go to toilet 1 -> inventory -> go to drawer 1 -> go to toilet 1 -> go to drawer 2 -> open drawer 2 -> go to sinkbasin 1 -> go to toilet 1 -> go to countertop 1 -> take spraybottle 1 from countertop 1 -> move spraybottle 1 to toilet 1 -> move spraybottle 1 to countertop 1 -> examine countertop 1 -> inventory -> take spraybottle 1 from countertop 1 -> move spraybottle 1 to toilet 1 -> inventory -> inventory -> move spraybottle 1 to toilet 1 -> inventory -> look -> move spraybottle 1 to countertop 1 -> take spraybottle 1 from countertop 1 -> move spraybottle 1 to toilet 1 -> inventory -> inventory -> move spraybottle 1 to toilet 1 -> look -> look toilet 1 -> examine spraybottle 1 -> look toilet 1 -> move spraybottle 1 to countertop 1 -> look countertop 1 -> look countertop 1 -> look toilet 1 -> look toilet 1 -> look toilet 1 -> inventory -> look toilet 1 -> look toilet 1 -> inventory -> take spraybottle 1 from countertop 1 -> move spraybottle 1 to toilet 1 -> examine toilet 1 -> move spraybottle 1 to countertop 1 -> go to toilet 1 -> go to countertop 1
```

`seed2 beta0 step30` actual actions:

```text
go to countertop 1 -> take spraybottle 1 from countertop 1 -> go to toilet 1 -> move spraybottle 1 to toilet 1
```

#### 2. `clean some lettuce and put it in fridge.`

- task family: `clean`
- first differing action: turn 3
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.540
- `seed2 beta0 step30`: success, 12 turns, revisit=0.167

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 4 -> go to fridge 1 -> go to sinkbasin 1 -> inventory -> go to fridge 1 -> go to sinkbasin 1 -> take cup 1 from sinkbasin 1 -> clean cup 1 with sinkbasin 1 -> go to fridge 1 -> go to countertop 1 -> examine lettuce 1 -> move lettuce 1 to sinkbasin 1 -> move lettuce 1 to countertop 1 -> move lettuce 1 to sinkbasin 1 -> inventory -> inventory -> inventory -> examine countertop 1 -> examine countertop 1 -> examine lettuce 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine countertop 1 -> move lettuce 1 to sinkbasin 1 -> go to fridge 1 -> move lettuce 1 to fridge 1 -> close fridge 1 -> inventory -> go to cabinet 1 -> look -> examine cabinet 2 -> look -> examine cabinet 2 -> look at fridge 1 -> look at fridge 1 -> move to countertop 1 -> move to cabinet 1 -> move to countertop 1
```

`seed2 beta0 step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to sinkbasin 1 -> clean lettuce 1 with sinkbasin 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> move lettuce 1 to sinkbasin 1 -> examine fridge 1 -> move lettuce 1 to fridge 1
```

#### 3. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.540
- `seed2 beta0 step30`: success, 12 turns, revisit=0.333

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 2 -> go to cabinet 5 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 5 -> examine cabinet 2 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> look -> look -> look -> examine cabinet 2 -> examine cabinet 5 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> examine cabinet 5 -> open cabinet 5 -> go to sinkbasin 1 -> inventory -> examine sinkbasin 1 -> go to cabinet 1 -> move soapbottle 1 to cabinet 1 -> go to sinkbasin 1 -> take butterknife 1 from sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> inventory -> move butterknife 1 to countertop 1 -> examine butterknife 1 with sinkbasin 1 -> inventory -> clean butterknife 1 with sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> examine countertop 1 -> move soapbottle 1 to sinkbasin 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> look at countertop 1 -> go to sinkbasin 1
```

`seed2 beta0 step30` actual actions:

```text
go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> take ladle 1 from countertop 1 -> go to fridge 1 -> go to countertop 1 -> take ladle 1 from countertop 1 -> examine ladle 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

#### 4. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 3
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.620
- `seed2 beta0 step30`: success, 18 turns, revisit=0.333

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 2 -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 2 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> inventory -> move tomato 3 to microwave 1 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 2 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> check microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> inventory -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> examine tomato 3 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1
```

`seed2 beta0 step30` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 27 -> open cabinet 27 -> go to fridge 1 -> go to cabinet 27 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

#### 5. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.640
- `seed2 beta0 step30`: success, 19 turns, revisit=0.579

`seed2 beta0 step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 8 -> open cabinet 8 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 1 -> examine cabinet 1 -> take bowl 1 from cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> examine cabinet 1 -> examine cabinet 1 -> go to cabinet 5 -> examine cabinet 2 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 1 -> open cabinet 5 -> go to cabinet 1 -> examine countertop 1 -> examine cabinet 2 -> examine bowl 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> inventory -> clean bowl 1 with sinkbasin 1 -> move bowl 1 to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> go to sinkbasin 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1
```

`seed2 beta0 step30` actual actions:

```text
go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> take ladle 1 from sinkbasin 1 -> take ladle 1 from sinkbasin 1 -> examine ladle 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> inventory -> move ladle 1 to countertop 1
```

#### 6. `put two spraybottle in toilet.`

- task family: `two`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.780
- `seed2 beta0 step30`: success, 21 turns, revisit=0.429

`seed2 beta0 step0` actual actions:

```text
go to sinkbasin 1 -> go to shelf 1 -> take spraybottle 2 from shelf 1 -> move spraybottle 2 to toilet 1 -> inventory -> examine toilet 1 -> move spraybottle 2 to shelf 1 -> move spraybottle 2 to toilet 1 -> examine toilet 1 -> examine toilet 1 -> inventory -> go to toilet 1 -> inventory -> go to shelf 1 -> take spraybottle 1 from shelf 1 -> go to toilet 1 -> go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> take spraybottle 2 from toilet 1 -> inventory -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from shelf 1 -> inventory -> inventory -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> go to toilet 1 -> take spraybottle 2 from toilet 1 -> examine toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> examine toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> examine toilet 1 -> inventory -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> inventory -> look -> go to toilet 1
```

`seed2 beta0 step30` actual actions:

```text
go to toiletpaperhanger 1 -> go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to shelf 1 -> go to toilet 1 -> inventory -> inventory -> move spraybottle 2 to toilet 1 -> inventory -> go to shelf 1 -> take candle 1 from shelf 1 -> go to shelf 2 -> go to shelf 3 -> go to shelf 3 -> go to shelf 2 -> inventory -> move candle 1 to shelf 2 -> take spraybottle 1 from shelf 2 -> go to toilet 1 -> go to toilet 1 -> move spraybottle 1 to toilet 1
```

### seed2 beta0 step30 losses

#### 1. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 1
- `seed2 beta0 step0`: success, 16 turns, revisit=0.375
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.540

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> examine fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to countertop 1 -> go to fridge 1 -> move tomato 2 to fridge 1
```

`seed2 beta0 step30` actual actions:

```text
go to diningtable 1 -> go to cabinet 1 -> go to fridge 1 -> go to diningtable 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> open microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> go to fridge 1 -> inventory -> close fridge 1 -> cool tomato 2 with fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> go to stoveburner 1 -> examine stoveburner 1 -> examine tomato 2 -> go to stoveburner 1 -> go to stoveburner 1 -> inventory -> examine stoveburner 2 -> go to stoveburner 1 -> examine stoveburner 1 -> inventory -> go to stoveburner 2 -> go to stoveburner 1 -> go to stoveburner 1 -> go to cabinet 1 -> examine countertop 1 -> go to cabinet 2 -> look at countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> examine cabinet 2 -> go to fridge 1
```

#### 2. `cool some lettuce and put it in countertop.`

- task family: `cool`
- first differing action: turn 3
- `seed2 beta0 step0`: success, 25 turns, revisit=0.400
- `seed2 beta0 step30`: failure, 50 turns, revisit=0.680

`seed2 beta0 step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> examine lettuce 1 -> inventory -> move lettuce 1 to countertop 1 -> look lettuce 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> move lettuce 1 to fridge 1 -> cool lettuce 1 in fridge 1 -> take lettuce 1 from fridge 1 -> move fridge 1 door -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> go to countertop 1 -> examine lettuce 1 -> move lettuce 1 to countertop 1
```

`seed2 beta0 step30` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to fridge 1 -> go to fridge 2 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to fridge 1 -> take lettuce 1 from fridge 1 -> move lettuce 1 to countertop 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> examine lettuce 1 -> look lettuce 1 -> move lettuce 1 to countertop 1 -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> inventory -> cool lettuce 1 with fridge 1 -> inventory -> move lettuce 1 to countertop 1 -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> look at lettuce 1 on countertop 1 -> move lettuce 1 to fridge 1 -> take lettuce 1 from fridge 1 -> move lettuce 1 to countertop 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to fridge 1 -> go to countertop 1 -> take lettuce 1 from fridge 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> inventory
```
