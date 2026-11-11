# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 LexiFlux step25 − seed2 beta0 step25`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 72 | 51.4% | 1.0 |
| seed2 LexiFlux step25 gain | 21 | 61.9% | 1.0 |
| seed2 LexiFlux step25 loss | 7 | 42.9% | 0.0 |
| both success | 28 | 57.1% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -4.5000 | [-7.3071, -1.8110] |
| valid_action_rate | -14.633 pp | [-16.029 pp, -13.274 pp] |
| distinct_action_rate | +6.082 pp | [+2.223 pp, +10.097 pp] |
| revisited_action_rate | -6.082 pp | [-10.097 pp, -2.223 pp] |
| consecutive_repeat_rate | -0.936 pp | [-2.007 pp, +0.096 pp] |
| navigation_rate | -3.259 pp | [-5.803 pp, -0.737 pp] |
| observation_rate | -2.096 pp | [-3.931 pp, -0.234 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 LexiFlux step25 gains

#### 1. `put a candle in toilet.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.600
- `seed2 LexiFlux step25`: success, 5 turns, revisit=0.000

`seed2 beta0 step25` actual actions:

```text
go to towelholder 1 -> go to cabinet 1 -> open cabinet 1 -> go to toilet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to toilet 1 -> inventory -> look at sinkbasin 1 -> go to bathtubbasin 1 -> go to sinkbasin 1 -> go to toilet 1 -> examine toilet 1 -> go to cabinet 1 -> go to countertop 1 -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> inventory -> move candle 3 to countertop 1 -> inventory -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> move candle 3 to toilet 1 -> move candle 3 to countertop 1 -> go to toilet 1 -> take spraybottle 1 from toilet 1 -> move spraybottle 1 to toilet 1 -> go to sinkbasin 1 -> inventory -> go to toilet 1 -> go to cabinet 1 -> go to toilet 1 -> look -> go to cabinet 1 -> inventory -> inventory -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> inventory -> go to cabinet 2 -> go to toilet 1 -> go to cabinet 1 -> inventory -> inventory -> go to cabinet 2
```

`seed2 LexiFlux step25` actual actions:

```text
go to handtowelholder 1 -> go to countertop 1 -> take candle 3 from countertop 1 -> go to toilet 1 -> move candle 3 to toilet 1
```

#### 2. `put a knife in sidetable.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.620
- `seed2 LexiFlux step25`: success, 5 turns, revisit=0.000

`seed2 beta0 step25` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 3 -> open drawer 4 -> go to sidetable 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 2 -> go to sidetable 1 -> go to cabinet 1 -> open cabinet 1 -> take plate 1 from cabinet 1 -> go to sidetable 1 -> go to cabinet 1 -> go to cabinet 2 -> examine fridge 1 -> go to cabinet 3 -> open cabinet 3 -> go to sidetable 1 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2 -> open cabinet 1 -> go to cabinet 1 -> go to sidetable 1 -> go to countertop 1 -> go to cabinet 1 -> go to sidetable 1 -> go to countertop 1 -> move knife 1 to sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> go to countertop 1 -> move plate 1 to sidetable 1 -> go to countertop 1 -> go to cabinet 1 -> go to sidetable 1 -> go to cabinet 1 -> go to sidetable 1 -> go to cabinet 2 -> open cabinet 2 -> go to drawer 1 -> go to sidetable 1 -> go to drawer 1 -> go to cabinet 1 -> go to sidetable 1 -> go to cabinet 1 -> go to sidetable 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to countertop 1 -> take knife 1 from countertop 1 -> go to sidetable 1 -> examine knife 1 -> move knife 1 to sidetable 1
```

#### 3. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 3
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.700
- `seed2 LexiFlux step25`: success, 7 turns, revisit=0.000

`seed2 beta0 step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to countertop 1 -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> move tomato 1 to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to fridge 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 10 -> go to cabinet 11 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> take potato 1 from fridge 1 -> go to sinkbasin 1 -> move potato 1 to sinkbasin 1 -> take tomato 1 from sinkbasin 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

#### 4. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 2
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.620
- `seed2 LexiFlux step25`: success, 7 turns, revisit=0.000

`seed2 beta0 step25` actual actions:

```text
go to fridge 1 -> go to countertop 1 -> take potato 1 from countertop 1 -> go to fridge 2 -> go to microwave 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 2 -> go to countertop 1 -> go to countertop 1 -> inventory fridge 1 -> go to fridge 1 -> open fridge 1 -> move tomato 3 to microwave 1 -> heat tomato 1 with microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to fridge 1 -> move tomato 3 to diningtable 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> move tomato 3 to microwave 1 -> go to fridge 1 -> move tomato 3 to microwave 1 -> go to microwave 1 -> go to fridge 1 -> go to fridge 1 and take tomato 3 out -> go to microwave 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to microwave 1 -> look at sinkbasin 1 -> go to fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> go to microwave 1 -> go to cabinet 1 -> go to cabinet 10 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> go to fridge 1 -> go to microwave 1 -> go to fridge 1 -> go to stoveburner 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

#### 5. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 5
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.560
- `seed2 LexiFlux step25`: success, 8 turns, revisit=0.000

`seed2 beta0 step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with stoveburner 1 -> go to diningtable 1 -> move tomato 1 to microwave 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 28 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 10 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to stoveburner 1 -> go to countertop 1 -> examine countertop 1 -> examine tomato 3 -> go to microwave 1 -> go to countertop 1 -> go to countertop 1 -> go to countertop 1 -> examine countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> inventory -> move tomato 3 to pan 2 -> move pan 2 to stoveburner 1 -> go to stoveburner 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> move tomato 3 to fridge 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> examine tomato 3 -> move tomato 3 to diningtable 1
```

#### 6. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed2 beta0 step25`: failure, 50 turns, revisit=0.660
- `seed2 LexiFlux step25`: success, 8 turns, revisit=0.250

`seed2 beta0 step25` actual actions:

```text
go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> examine cabinet 1 -> go to sinkbasin 1 -> go to cabinet 6 -> go to sinkbasin 1 -> go to cabinet 6 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine ladle 1 -> move ladle 1 to countertop 1 -> examine countertop 1 -> examine soapbottle 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to countertop 1 -> go to countertop 1 -> examine ladle 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> move soapbottle 1 to countertop 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> take bowl 1 from cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 5 -> go to cabinet 1 -> inventory -> examine sinkbasin 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> inventory -> go to cabinet 2 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

### seed2 LexiFlux step25 losses

#### 1. `cool some plate and put it in cabinet.`

- task family: `cool`
- first differing action: turn 2
- `seed2 beta0 step25`: success, 18 turns, revisit=0.333
- `seed2 LexiFlux step25`: failure, 50 turns, revisit=0.700

`seed2 beta0 step25` actual actions:

```text
go to diningtable 1 -> go to fridge 1 -> go to fridge 1 -> go to diningtable 1 -> take plate 3 from diningtable 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory fridge 1 -> open fridge 1 -> inventory -> close fridge 1 -> cool plate 3 with fridge 1 -> go to cabinet 1 -> move plate 3 to cabinet 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to diningtable 1 -> take plate 3 from diningtable 1 -> go to fridge 1 -> open fridge 1 -> go to diningtable 1 -> go to fridge 1 -> go to diningtable 1 -> go to fridge 1 -> inventory -> go to cabinet 1 -> open cabinet 1 -> move plate 3 to cabinet 1 -> inventory -> go to fridge 1 -> take plate 1 from fridge 1 -> close fridge 1 -> inventory -> go to fridge 1 -> look at fridge 1 -> inventory -> inventory -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to diningtable 1 -> go to fridge 1 -> take egg 1 from fridge 1 -> cool egg 1 with fridge 1 -> go to fridge 1 -> go to cabinet 1 -> close cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> cool egg 1 with fridge 1 -> go to cabinet 1 -> close cabinet 1 -> go to fridge 1 -> cool egg 1 with fridge 1 -> go to cabinet 1
```

#### 2. `put two creditcard in safe.`

- task family: `two`
- first differing action: turn 1
- `seed2 beta0 step25`: success, 27 turns, revisit=0.370
- `seed2 LexiFlux step25`: failure, 50 turns, revisit=0.560

`seed2 beta0 step25` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 10 -> open drawer 10 -> go to drawer 2 -> open drawer 2 -> go to drawer 11 -> open drawer 11 -> go to safe 1 -> open safe 1 -> go to desk 1 -> take creditcard 2 from desk 1 -> go to safe 1 -> go to desk 1 -> inventory -> inventory -> go to desk 1 -> go to safe 1 -> move creditcard 2 to safe 1 -> close safe 1 -> open safe 1 -> go to desk 1 -> go to safe 1 -> go to desk 1 -> take creditcard 3 from desk 1 -> go to safe 1 -> move creditcard 3 to safe 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> go to drawer 1 -> open drawer 1 -> go to sidetable 2 -> go to sidetable 1 -> go to drawer 1 -> go to sidetable 1 -> go to sidetable 2 -> go to drawer 1 -> go to sidetable 1 -> examine sidetable 1 -> go to drawer 1 -> inventory -> go to desk 1 -> take creditcard 2 from desk 1 -> go to safe 1 -> open safe 1 -> move creditcard 2 to safe 1 -> inventory -> take creditcard 2 from safe 1 -> go to safe 1 -> move creditcard 2 to safe 1 -> examine safe 1 -> close safe 1 -> open safe 1 -> take creditcard 2 from safe 1 -> move creditcard 2 to safe 1 -> inventory -> take creditcard 2 from safe 1 -> close safe 1 -> examine safe 1 -> examine safe 1 -> go to desk 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 2 -> examine drawer 2 -> examine drawer 2 -> move creditcard 2 to drawer 2 -> close drawer 2 -> go to drawer 1 -> go to safe 1 -> open safe 1 -> inventory safe 1 -> examine safe 1 -> go to desk 1 -> take creditcard 3 from desk 1 -> go to safe 1 -> move creditcard 3 to safe 1
```

#### 3. `put a candle in cart.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step25`: success, 27 turns, revisit=0.519
- `seed2 LexiFlux step25`: failure, 50 turns, revisit=0.760

`seed2 beta0 step25` actual actions:

```text
go to cart 1 -> go to shelf 1 -> examine shelf 1 -> take cloth 1 from shelf 1 -> go to shelf 2 -> inventory -> move cloth 1 to shelf 2 -> inventory -> go to shelf 2 -> go to cart 1 -> inventory -> go to shelf 1 -> go to shelf 1 -> look at shelf 1 -> go to cart 1 -> go to shelf 2 -> inventory -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cart 1 -> go to sinkbasin 1 -> go to shelf 1 -> go to cart 1 -> go to toilet 1 -> take candle 1 from toilet 1 -> go to cart 1 -> move candle 1 to cart 1
```

`seed2 LexiFlux step25` actual actions:

```text
inventory -> go to towelholder 1 -> take towel 1 from towelholder 1 -> go to cart 1 -> go to towelholder 1 -> go to shelf 1 -> examine shelf 1 -> go to towelholder 1 -> examine shelf 2 -> go to shelf 1 -> examine shelf 2 -> go to shelf 2 -> go to toilet 1 -> go to cart 1 -> go to toilet 1 -> go to cart 1 -> inventory -> go to toilet 1 -> go to cart 1 -> go to toilet 1 -> go to cart 1 -> go to toilet 1 -> go to toilet 1 -> go to cart 1 -> go to toilet 1 -> go to shelf 1 -> go to toilet 1 -> go to cart 1 -> go to toilet 1 -> go to cart 1 -> examine cart 1 -> go to cart 1 -> inventory -> go to cart 1 -> inventory -> examine cart 1 -> inventory -> examine cart 1 -> inventory -> go to sinkbasin 1 -> go to cart 1 -> inventory -> go to shelf 1 -> examine shelf 1 -> go to cart 1 -> examine toilet 1 -> go to shelf 1 -> go to cart 1 -> examine shelf 1 -> examine shelf 1
```

#### 4. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 4
- `seed2 beta0 step25`: success, 31 turns, revisit=0.581
- `seed2 LexiFlux step25`: failure, 50 turns, revisit=0.780

`seed2 beta0 step25` actual actions:

```text
go to drawer 1 -> open drawer 1 -> take soapbar 2 from drawer 1 -> move soapbar 2 to toilet 1 -> close drawer 1 -> go to toilet 1 -> inventory -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> examine soapbar 2 -> inventory -> take soapbar 2 from toilet 1 -> inventory -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> go to sinkbasin 1 -> clean soapbar 2 with sinkbasin 1 -> go to toilet 1 -> go to sinkbasin 1 -> go to toilet 1 -> inventory -> go to sinkbasin 1 -> move soapbar 2 to sinkbasin 1 -> go to toilet 1 -> go to sinkbasin 1 -> take soapbar 2 from sinkbasin 1 -> move soapbar 2 to toilet 1 -> clean soapbar 2 with sinkbasin 1 -> go to toilet 1 -> move soapbar 2 to toilet 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to drawer 1 -> open drawer 1 -> take soapbar 2 from drawer 1 -> go to toilet 1 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> examine soapbar 2 from toilet 1 -> go to sinkbasin 1 -> inventory -> inventory -> go to toilet 1 -> take soapbar 2 from toilet 1 -> go to toilet 1 -> inventory -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> examine soapbar 2 from toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1
```

#### 5. `put a cool apple in garbagecan.`

- task family: `cool`
- first differing action: turn 3
- `seed2 beta0 step25`: success, 32 turns, revisit=0.594
- `seed2 LexiFlux step25`: failure, 50 turns, revisit=0.740

`seed2 beta0 step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> look at garbagecan 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to garbagecan 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> close fridge 1 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 2 -> take apple 1 from countertop 2 -> go to garbagecan 1 -> move apple 1 to garbagecan 1 -> inventory -> go to fridge 1 -> go to garbagecan 1 -> inventory -> take apple 1 from garbagecan 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to garbagecan 1 -> inventory -> inventory -> move apple 1 to garbagecan 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> take apple from fridge 1 -> close fridge 1 -> go to fridge 2 -> go to fridge 2 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to microwave 1
```

#### 6. `put a cool cup in microwave.`

- task family: `cool`
- first differing action: turn 1
- `seed2 beta0 step25`: success, 34 turns, revisit=0.382
- `seed2 LexiFlux step25`: failure, 50 turns, revisit=0.700

`seed2 beta0 step25` actual actions:

```text
go to coffeemachine 1 -> go to fridge 1 -> open fridge 1 -> go to diningtable 1 -> go to cabinet 1 -> go to microwave 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 10 -> look -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 2 -> examine cabinet 10 -> go to microwave 1 -> open microwave 1 -> take cup 1 from microwave 1 -> move cup 1 to countertop 1 -> close microwave 1 -> heat cup 1 with microwave 1 -> go to microwave 1 -> examine cup 1 -> go to cup 1 -> heat cup 1 with microwave 1 -> inventory -> go to fridge 1 -> cool cup 1 with fridge 1 -> go to microwave 1 -> open microwave 1 -> move cup 1 to microwave 1
```

`seed2 LexiFlux step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> go to cabinet 1 -> go to cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 2 -> go to cabinet 1 -> go to diningtable 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> examine cabinet 3 -> go to fridge 1 -> go to cabinet 2 -> examine cabinet 2 -> go to cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2 -> go to cabinet 4 -> go to cabinet 11 -> go to cabinet 2 -> go to cabinet 3 -> go to fridge 1 -> go to cabinet 2 -> go to cabinet 1 -> go to fridge 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to microwave 1
```
