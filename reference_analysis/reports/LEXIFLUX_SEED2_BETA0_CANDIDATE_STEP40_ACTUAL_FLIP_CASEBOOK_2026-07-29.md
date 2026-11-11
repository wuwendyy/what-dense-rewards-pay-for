# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux_step40 − beta0_step40`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 55 | 50.9% | 1.0 |
| lexiflux_step40 gain | 21 | 42.9% | 0.0 |
| lexiflux_step40 loss | 16 | 56.2% | 1.0 |
| both success | 36 | 52.8% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -3.6484 | [-6.8615, -0.4885] |
| valid_action_rate | +1.752 pp | [+1.198 pp, +2.341 pp] |
| distinct_action_rate | +6.334 pp | [+2.267 pp, +10.438 pp] |
| revisited_action_rate | -6.334 pp | [-10.438 pp, -2.267 pp] |
| consecutive_repeat_rate | -0.752 pp | [-1.737 pp, +0.159 pp] |
| navigation_rate | -9.080 pp | [-12.016 pp, -6.316 pp] |
| observation_rate | +0.415 pp | [-2.534 pp, +3.028 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### lexiflux_step40 gains

#### 1. `put some watch on sidetable.`

- task family: `place`
- first differing action: turn 2
- `beta0_step40`: failure, 50 turns, revisit=0.620
- `lexiflux_step40`: success, 5 turns, revisit=0.200

`beta0_step40` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> go to sidetable 3 -> inventory -> go to sidetable 1 -> go to sidetable 4 -> inventory -> examine sidetable 1 -> inventory -> look at coffeetable 1 -> take newspaper 1 from sidetable 1 -> go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to sidetable 2 -> go to drawer 1 -> go to sidetable 3 -> go to drawer 2 -> open drawer 2 -> go to sidetable 1 -> move newspaper 1 to sidetable 1 -> go to sidetable 2 -> take creditcard 1 from sidetable 2 -> go to sidetable 1 -> go to sidetable 2 -> move creditcard 1 to sidetable 2 -> go to sidetable 1 -> inventory sidetable 1 -> inventory sidetable 1 -> go to tvstand 1 -> go to sidetable 1 -> take newspaper 1 from sidetable 1 -> go to sidetable 2 -> inventory -> go to sidetable 1 -> examine sidetable 1 -> inventory -> move newspaper 1 to sidetable 1 -> examine sidetable 1 -> inventory -> take newspaper 1 from sidetable 1 -> go to sidetable 2 -> inventory -> go to sidetable 1 -> examine sidetable 1 -> go to sidetable 2 -> examine sidetable 1 -> inventory sidetable 1 -> examine sidetable 3 -> move newspaper 1 to sidetable 2
```

`lexiflux_step40` actual actions:

```text
go to sidetable 1 -> go to coffeetable 1 -> take watch 1 from coffeetable 1 -> go to sidetable 1 -> move watch 1 to sidetable 1
```

#### 2. `put some watch on sidetable.`

- task family: `place`
- first differing action: turn 1
- `beta0_step40`: failure, 50 turns, revisit=0.640
- `lexiflux_step40`: success, 7 turns, revisit=0.143

`beta0_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to sidetable 2 -> go to armchair 1 -> go to sidetable 1 -> go to sidetable 3 -> go to armchair 1 -> inventory -> go to armchair 1 -> go to sidetable 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 3 -> go to sidetable 1 -> go to sidetable 2 -> inventory -> go to sidetable 3 -> inventory -> go to sidetable 1 -> inventory -> go to sidetable 2 -> go to sidetable 1 -> go to drawer 1 -> go to sidetable 2 -> examine sidetable 1 -> go to drawer 1 -> inventory sidetable 2 -> inventory sidetable 3 -> go to coffeetable 1 -> go to sidetable 1 -> go to sidetable 2 -> go to coffeetable 2 -> go to sidetable 1 -> go to sidetable 2 -> go to armchair 1 -> inventory sidetable 2 -> go to sidetable 1 -> inventory sidetable 2 -> inventory sidetable 2 -> examine sidetable 1 -> take newspaper 1 from sidetable 1 -> examine sidetable 1 -> go to garbagecan 1 -> go to sidetable 2 -> inventory -> examine sidetable 1 -> examine newspaper 1 -> go to sidetable 1 -> move newspaper 1 to sidetable 1
```

`lexiflux_step40` actual actions:

```text
go to coffeetable 1 -> take watch 1 from coffeetable 1 -> move watch 1 to sidetable 1 -> go to sidetable 1 -> examine sidetable 1 -> examine watch 1 -> move watch 1 to sidetable 1
```

#### 3. `put a cool cup in sidetable.`

- task family: `cool`
- first differing action: turn 1
- `beta0_step40`: failure, 50 turns, revisit=0.620
- `lexiflux_step40`: success, 7 turns, revisit=0.143

`beta0_step40` actual actions:

```text
go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to fridge 1 -> open fridge 1 -> go to sidetable 1 -> go to fridge 1 -> go to sidetable 1 -> go to diningtable 1 -> inventory -> go to fridge 1 -> go to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> go to sidetable 1 -> inventory -> go to fridge 1 -> cool mug 1 with fridge 1 -> go to sidetable 1 -> inventory -> go to fridge 1 -> cool mug 1 with fridge 1 -> move mug 1 to sidetable 1 -> inventory -> inventory -> go to cabinet 1 -> go to diningtable 1 -> go to sidetable 1 -> go to fridge 1 -> go to cabinet 1 -> go to microwave 1 -> go to countertop 1 -> examine mug 1 -> move mug 1 to countertop 1 -> go to sidetable 1 -> go to fridge 1 -> go to cabinet 1 -> inventory sidetable 1 -> go to sidetable 1 -> inventory cup 2 from sidetable 1 -> go to fridge 1 -> go to sidetable 1 -> examine cup 2 from sidetable 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to sidetable 1 -> take cup 2 from sidetable 1 -> go to cabinet 1
```

`lexiflux_step40` actual actions:

```text
go to sidetable 1 -> take cup 2 from sidetable 1 -> examine sidetable 1 -> go to fridge 1 -> cool cup 2 with fridge 1 -> go to sidetable 1 -> move cup 2 to sidetable 1
```

#### 4. `put a candle in cart.`

- task family: `place`
- first differing action: turn 1
- `beta0_step40`: failure, 50 turns, revisit=0.640
- `lexiflux_step40`: success, 8 turns, revisit=0.000

`beta0_step40` actual actions:

```text
inventory -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 3 -> go to shelf 1 -> take cloth 1 from shelf 1 -> go to shelf 2 -> inventory -> go to shelf 1 -> go to shelf 2 -> move cloth 1 to shelf 2 -> go to cart 1 -> take dishsponge 1 from cart 1 -> move dishsponge 1 to cart 1 -> move dishsponge 1 to shelf 1 -> take dishsponge 1 from cart 1 -> go to sinkbasin 1 -> go to cart 1 -> look -> examine cart 1 -> go to bathtubbasin 1 -> examine cart 1 -> examine bathtubbasin 1 -> go to shelf 1 -> go to sinkbasin 1 -> go to bathtubbasin 1 -> inventory -> examine bathtubbasin 1 -> move dishsponge 1 to sinkbasin 1 -> go to cart 1 -> go to bathtubbasin 1 -> examine cart 1 -> go to cart 1 -> inventory -> go to shelf 1 -> inventory -> go to shelf 2 -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 1 -> move dishsponge 1 to shelf 1 -> go to cart 1 -> take spraybottle 2 from cart 1 -> go to cart 1 -> examine cart 1 -> examine cart 1 -> inventory -> move spraybottle 2 to cart 1
```

`lexiflux_step40` actual actions:

```text
go to shelf 1 -> examine shelf 2 -> go to shelf 2 -> go to toilet 1 -> take candle 1 from toilet 1 -> go to shelf 3 -> go to cart 1 -> move candle 1 to cart 1
```

#### 5. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 1
- `beta0_step40`: failure, 50 turns, revisit=0.580
- `lexiflux_step40`: success, 9 turns, revisit=0.000

`beta0_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> go to fridge 1 -> go to diningtable 1 -> go to microwave 1 -> go to fridge 1 -> cool tomato 3 with fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to microwave 1 -> go to diningtable 1 -> go to sinkbasin 1 -> move tomato 3 to sinkbasin 1 -> go to microwave 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 2 -> go to fridge 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> take cup 3 from fridge 1 -> go to fridge 1 -> go to diningtable 1 -> go to diningtable 1 -> examine tomato 1 -> go to cabinet 1 -> go to fridge 1 -> go to stoveburner 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> inventory -> go to fridge 1 -> inventory
```

`lexiflux_step40` actual actions:

```text
go to countertop 1 -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> inventory -> move tomato 3 to diningtable 1
```

#### 6. `put some creditcard on drawer.`

- task family: `place`
- first differing action: turn 3
- `beta0_step40`: failure, 50 turns, revisit=0.540
- `lexiflux_step40`: success, 10 turns, revisit=0.100

`beta0_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 3 -> open drawer 3 -> inventory -> go to drawer 4 -> open drawer 4 -> go to armchair 1 -> go to armchair 2 -> go to drawer 1 -> go to shelf 1 -> go to drawer 2 -> go to diningtable 1 -> go to drawer 1 -> go to drawer 3 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> open cabinet 2 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to coffeetable 1 -> go to drawer 4 -> go to shelf 1 -> go to drawer 8 -> inventory -> go to drawer 1 -> go to coffeetable 1 -> go to drawer 2 -> go to drawer 3 -> go to drawer 4 -> go to drawer 5 -> open drawer 5 -> inventory -> go to shelf 1 -> examine shelf 2 -> go to drawer 1 -> go to drawer 2 -> go to shelf 1 -> examine shelf 1 -> go to shelf 2 -> inventory -> go to shelf 1 -> go to drawer 1 -> go to drawer 2 -> go to shelf 1 -> go to drawer 3
```

`lexiflux_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> examine drawer 2 -> go to drawer 2 -> open drawer 2 -> go to diningtable 1 -> inventory -> take creditcard 1 from diningtable 1 -> go to drawer 1 -> move creditcard 1 to drawer 1
```

#### 7. `put a clean butterknife in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step40`: failure, 50 turns, revisit=0.620
- `lexiflux_step40`: success, 10 turns, revisit=0.400

`beta0_step40` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to drawer 1 -> go to diningtable 1 -> take butterknife 1 from diningtable 1 -> examine butterknife 1 -> move butterknife 1 to diningtable 1 -> examine diningtable 1 -> go to cabinet 1 -> close cabinet 1 -> go to diningtable 1 -> take butterknife 1 from diningtable 1 -> examine butterknife 1 -> go to cabinet 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to cabinet 3 -> go to drawer 1 -> open drawer 1 -> inventory -> go to diningtable 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> examine cabinet 5 -> go to cabinet 2 -> inventory -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to diningtable 1 -> go to drawer 1 -> go to drawer 4 -> inventory -> go to cabinet 19
```

`lexiflux_step40` actual actions:

```text
go to diningtable 1 -> take butterknife 1 from diningtable 1 -> go to sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> move butterknife 1 to diningtable 1 -> move butterknife 1 to diningtable 1 -> inventory -> clean butterknife 1 with sinkbasin 1 -> go to diningtable 1 -> move butterknife 1 to diningtable 1
```

#### 8. `put a knife in sidetable.`

- task family: `place`
- first differing action: turn 3
- `beta0_step40`: failure, 50 turns, revisit=0.680
- `lexiflux_step40`: success, 13 turns, revisit=0.077

`beta0_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to sidetable 1 -> go to cabinet 1 -> open cabinet 1 -> go to sidetable 1 -> go to sidetable 1 -> go to fridge 1 -> open fridge 1 -> go to sidetable 1 -> go to cabinet 1 -> go to cabinet 2 -> go to drawer 1 -> go to drawer 1 -> go to sidetable 1 -> take tomato 1 from sidetable 1 -> examine sidetable 1 -> go to cabinet 1 -> go to sidetable 1 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> go to sidetable 1 -> go to cabinet 1 -> go to countertop 1 -> go to countertop 1 -> go to countertop 1 -> move knife 1 to sidetable 1 -> examine sidetable 1 -> go to drawer 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to sidetable 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> close cabinet 2 -> go to sidetable 1 -> go to cabinet 1 -> go to sidetable 1 -> go to garbagecan 1 -> go to coffeemachine 1 -> go to cabinet 1 -> go to sidetable 1
```

`lexiflux_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to drawer 2 -> open drawer 2 -> go to fridge 1 -> examine countertop 1 -> inventory -> open fridge 1 -> go to countertop 1 -> take knife 1 from countertop 1 -> go to sidetable 1 -> move knife 1 to sidetable 1
```

#### 9. `put some tissuebox on toilet.`

- task family: `place`
- first differing action: turn 2
- `beta0_step40`: failure, 50 turns, revisit=0.700
- `lexiflux_step40`: success, 14 turns, revisit=0.286

`beta0_step40` actual actions:

```text
go to towelholder 1 -> go to towelholder 2 -> go to towelholder 1 -> go to toilet 1 -> go to towelholder 1 -> go to towelholder 2 -> inventory -> go to toilet 1 -> go to drawer 1 -> open drawer 1 -> go to toilet 1 -> go to drawer 1 -> inventory -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to sinkbasin 1 -> inventory -> go to toilet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to countertop 1 -> take tissuebox 3 from countertop 1 -> inventory tissuebox 3 -> examine tissuebox 3 -> go to toilet 1 -> inventory -> go to drawer 1 -> go to toiletpaperhanger 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to toilet 1 -> go to countertop 1 -> go to toilet 1 -> go to countertop 1 -> go to drawer 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to drawer 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 3 -> go to drawer 2 -> inventory -> open drawer 2 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 2
```

`lexiflux_step40` actual actions:

```text
go to towelholder 1 -> go to drawer 1 -> open drawer 1 -> go to toilet 1 -> inventory -> go to drawer 2 -> open drawer 1 -> go to toilet 1 -> go to drawer 2 -> examine toilet 1 -> open drawer 2 -> take tissuebox 1 from drawer 2 -> go to toilet 1 -> move tissuebox 1 to toilet 1
```

#### 10. `look at laptop under the desklamp.`

- task family: `look`
- first differing action: turn 2
- `beta0_step40`: failure, 50 turns, revisit=0.660
- `lexiflux_step40`: success, 14 turns, revisit=0.571

`beta0_step40` actual actions:

```text
go to desk 1 -> look at laptop under desklamp -> look at laptop 1 on desk 1 -> take laptop 1 from desk 1 -> examine laptop 1 -> go to sidetable 1 -> move laptop 1 to desk 1 -> move laptop 1 to sidetable 1 -> examine sidetable 1 -> take laptop 1 from sidetable 1 -> examine laptop 1 -> examine sidetable 1 -> move laptop 1 to sidetable 1 -> take laptop 1 from sidetable 1 -> examine laptop 1 -> examine sidetable 1 -> inventory sidetable 1 -> examine laptop 1 -> inventory shelf 1 -> inventory drawer 1 -> examine laptop 1 -> move laptop 1 to sidetable 1 -> examine sidetable 1 -> take laptop 1 from sidetable 1 -> examine laptop 1 -> examine sidetable 1 -> move laptop 1 to sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> examine laptop 1 -> take laptop 1 from sidetable 1 -> move laptop 1 to sidetable 1 -> examine sidetable 1 -> go to desk 1 -> go to sidetable 1 -> go to desk 1 -> look -> go to sidetable 1 -> look -> examine sidetable 1 -> take laptop 1 from sidetable 1 -> examine laptop 1 -> examine sidetable 1 -> go to shelf 1 -> go to desk 1 -> look -> examine desk 1 -> look at sidetable 1 -> examine laptop 1 -> examine laptop 1
```

`lexiflux_step40` actual actions:

```text
go to desk 1 -> use desklamp 1 -> use desklamp 1 -> examine laptop 1 -> look at laptop 1 -> use desklamp 1 -> examine desk 1 -> examine laptop 1 -> examine laptop 1 -> look at laptop 1 -> use desklamp 1 -> look at laptop 1 -> examine desk 1 -> take laptop 1 from desk 1
```

#### 11. `put two toiletpaper in drawer.`

- task family: `two`
- first differing action: turn 2
- `beta0_step40`: failure, 50 turns, revisit=0.720
- `lexiflux_step40`: success, 16 turns, revisit=0.250

`beta0_step40` actual actions:

```text
go to toiletpaperhanger 1 -> go to toilet 1 -> go to toilet 1 -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 and take toiletpaper 1 and put it in drawer 2 -> inventory -> go to toilet 1 -> take toiletpaper 1 from toilet 1 -> go to drawer 2 -> move toiletpaper 1 to drawer 2 -> go to drawer 1 -> go to drawer 3 -> open drawer 2 -> open drawer 3 -> go to drawer 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 2 -> close drawer 2 -> go to drawer 1 -> go to toiletpaperhanger 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 3 -> inventory -> go to toiletpaperhanger 1 -> inventory -> examine toiletpaperhanger 2 -> go to drawer 1 -> go to drawer 2 -> go to drawer 1 -> go to drawer 1 -> go to drawer 2
```

`lexiflux_step40` actual actions:

```text
go to toiletpaperhanger 1 -> examine toiletpaperhanger 1 -> go to toilet 1 -> take toiletpaper 1 from toilet 1 -> go to drawer 1 -> open drawer 1 -> move toiletpaper 1 to drawer 1 -> go to countertop 1 -> go to countertop 2 -> go to countertop 2 -> go to countertop 2 -> take toiletpaper 3 from countertop 2 -> go to countertop 2 -> examine toiletpaper 3 -> go to drawer 1 -> move toiletpaper 3 to drawer 1
```

#### 12. `put a hot mug in sidetable.`

- task family: `heat`
- first differing action: turn 1
- `beta0_step40`: failure, 50 turns, revisit=0.580
- `lexiflux_step40`: success, 19 turns, revisit=0.316

`beta0_step40` actual actions:

```text
go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to microwave 1 -> examine microwave 1 -> open microwave 1 -> go to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> go to cabinet 2 -> go to coffeemachine 1 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 2 -> examine cabinet 2 -> go to diningtable 2 -> go to cabinet 1 -> go to cabinet 2 -> go to coffeemachine 1 -> go to sidetable 1 -> go to cabinet 1 -> go to coffeemachine 1 -> inventory -> go to sidetable 1 -> move mug 1 to sidetable 1 -> go to countertop 1 -> go to sidetable 2 -> go to sidetable 1 -> inventory -> take mug 1 from sidetable 1 -> move mug 1 to sidetable 1 -> go to coffeemachine 1 -> inventory -> go to cabinet 1 -> go to coffeemachine 1 -> go to cabinet 2 -> open cabinet 2 -> go to sidetable 1 -> go to sidetable 2 -> go to sidetable 2 -> take mug 1 from sidetable 1 -> go to sidetable 2 -> move mug 1 to sidetable 1 -> go to sidetable 1 -> examine sidetable 1 -> take mug 1 from sidetable 1 -> move mug 1 to sidetable 1 -> go to fridge 1 -> open fridge 1 -> go to sidetable 1
```

`lexiflux_step40` actual actions:

```text
go to diningtable 1 -> examine diningtable 1 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to sidetable 1 -> move mug 1 to sidetable 1 -> inventory -> go to sidetable 2 -> take mug 1 from sidetable 1 -> move mug 1 to sidetable 2 -> move mug 1 to sidetable 1 -> go to sidetable 1 -> examine sidetable 1 -> take mug 1 from sidetable 1 -> go to microwave 1 -> heat mug 1 with microwave 1 -> go to sidetable 1 -> inventory -> move mug 1 to sidetable 1
```

### lexiflux_step40 losses

#### 1. `clean some spatula and put it in diningtable.`

- task family: `clean`
- first differing action: turn 2
- `beta0_step40`: success, 11 turns, revisit=0.273
- `lexiflux_step40`: failure, 50 turns, revisit=0.640

`beta0_step40` actual actions:

```text
go to countertop 1 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 1 -> go to countertop 2 -> take spatula 1 from countertop 2 -> go to sinkbasin 1 -> clean spatula 1 with sinkbasin 1 -> go to diningtable 1 -> inventory -> move spatula 1 to diningtable 1
```

`lexiflux_step40` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to drawer 1 -> open drawer 1 -> look at diningtable 1 -> go to countertop 1 -> go to drawer 1 -> go to countertop 1 -> take potato 1 from countertop 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to sinkbasin 1 -> move potato 1 to diningtable 1 -> clean potato 1 with sinkbasin 1 -> go to diningtable 1 -> move spatula 2 to sinkbasin 1 -> go to diningtable 1 -> go to diningtable 1 -> inventory -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine spatula 2 -> move spatula 2 to sinkbasin 1 -> move spatula 2 to sinkbasin 1 -> go to diningtable 1 -> move spatula 2 to sinkbasin 1 -> go to diningtable 1 -> examine diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine spatula 2 -> go to diningtable 1 -> examine spatula 2 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> move potato 1 to countertop 1 -> go to countertop 1 -> go to drawer 1 -> go to sinkbasin 1
```

#### 2. `cool some pan and put it in stoveburner.`

- task family: `cool`
- first differing action: turn 1
- `beta0_step40`: success, 14 turns, revisit=0.214
- `lexiflux_step40`: failure, 50 turns, revisit=0.560

`beta0_step40` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to stoveburner 1 -> take pan 1 from stoveburner 1 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> move pan 1 to countertop 1 -> cool pan 1 with sinkbasin 1 -> inventory -> cool pan 1 with fridge 1
```

`lexiflux_step40` actual actions:

```text
go to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> examine cabinet 1 -> examine cabinet 1 -> examine cabinet 1 -> go to cabinet 10 -> inventory -> go to countertop 1 -> go to cabinet 10 -> take glassbottle 2 from cabinet 10 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> examine glassbottle 2 -> inventory -> go to cabinet 1 -> go to countertop 1 -> examine countertop 1 -> go to cabinet 1 -> inventory -> go to stoveburner 1 -> cool glassbottle 2 -> go to stoveburner 1 -> go to stoveburner 1 -> go to stoveburner 2 -> go to pan 1 -> examine stoveburner 2 -> go to fridge 1 -> go to stoveburner 2 -> go to fridge 1 -> go to stoveburner 2 -> examine pan 1 -> inventory -> go to sinkbasin 1 -> examine glassbottle 2 -> inventory -> go to countertop 1 -> examine glassbottle 2 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> inventory cabinet 2
```

#### 3. `look at cd under the desklamp.`

- task family: `look`
- first differing action: turn 1
- `beta0_step40`: success, 17 turns, revisit=0.294
- `lexiflux_step40`: failure, 50 turns, revisit=0.680

`beta0_step40` actual actions:

```text
go to desk 1 -> go to desk 1 -> look at cd 1 from desk 1 -> examine desk 1 -> take cd 1 from desk 1 -> examine cd 1 -> move cd 1 to desk 1 -> look at desk 1 -> take cd 1 from desk 1 -> examine cd 1 -> go to shelf 1 -> examine cd 2 -> go to shelf 1 -> move cd 1 to desk 1 -> examine shelf 1 -> go to shelf 2 -> use desklamp 1
```

`lexiflux_step40` actual actions:

```text
go to shelf 1 -> take cd 2 from shelf 1 -> look at cd 2 -> examine cd 2 -> move cd 2 to shelf 1 -> examine shelf 1 -> examine shelf 1 -> take cd 2 from shelf 1 -> examine cd 2 -> go to desk 1 -> move cd 2 to desk 1 -> take cd 1 from desk 1 -> examine cd 1 -> go to desklamp -> move cd 1 to desk 1 -> examine desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> move cd 2 to desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> move cd 2 to desk 1 -> examine desk 1 -> go to shelf 1 -> look at shelf 2 -> go to desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> inventory -> examine desk 1 -> examine cd 2 -> examine desk 1 -> move cd 2 to desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> move cd 2 to desk 1 -> take cd 1 from desk 1 -> go to desklamp -> examine cd 1 -> move cd 1 to desk 1 -> examine desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> move cd 2 to desk 1 -> examine desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> move cd 2 to desk 1 -> examine desk 1 -> take cd 2 from desk 1
```

#### 4. `put a cool tomato in countertop.`

- task family: `cool`
- first differing action: turn 3
- `beta0_step40`: success, 18 turns, revisit=0.444
- `lexiflux_step40`: failure, 50 turns, revisit=0.680

`beta0_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 3 -> take tomato 2 from countertop 3 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to countertop 1 -> move tomato 2 to countertop 1
```

`lexiflux_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 2 -> take tomato 1 from countertop 2 -> examine tomato 1 -> move tomato 1 to fridge 1 -> go to countertop 2 -> inventory -> move tomato 1 to countertop 2 -> examine countertop 2 -> take tomato 1 from countertop 2 -> examine countertop 2 -> move tomato 1 to fridge 1 -> examine countertop 2 -> examine countertop 2 -> examine tomato 1 -> move tomato 1 to countertop 2 -> examine countertop 2 -> take tomato 1 from countertop 2 -> inventory -> go to fridge 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to countertop 1 -> move tomato 1 to fridge 1 -> inventory tomato 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> move tomato 1 to countertop 1 -> move tomato 1 to countertop 2 -> move tomato 1 to countertop 1 -> cool tomato 1 with fridge 1 -> go to countertop 1 -> inventory -> inventory -> examine countertop 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to countertop 1 -> inventory
```

#### 5. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step40`: success, 21 turns, revisit=0.333
- `lexiflux_step40`: failure, 50 turns, revisit=0.640

`beta0_step40` actual actions:

```text
go to sinkbasin 1 -> go to sinkbasin 2 -> go to cabinet 1 -> go to toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> go to sinkbasin 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> go to sinkbasin 1 -> move soapbar 1 to toilet 1 -> move soapbar 1 to sinkbasin 1 -> inventory -> inventory -> take soapbar 1 from sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1
```

`lexiflux_step40` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 3 -> go to countertop 1 -> take soapbar 3 from countertop 1 -> go to toilet 1 -> examine soapbar 3 -> go to toilet 1 -> examine toilet 1 -> move soapbar 3 to toilet 1 -> take soapbar 3 from toilet 1 -> move soapbar 3 to toilet 1 -> take soapbar 3 from toilet 1 -> move soapbar 3 to sinkbasin 1 -> move soapbar 3 to toilet 1 -> go to toilet 1 -> take soapbar 3 from toilet 1 -> move soapbar 3 to toilet 1 -> examine toilet 1 -> take soapbar 3 from toilet 1 -> examine soapbar 3 -> go to soapbar 2 -> move soapbar 3 to toilet 1 -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to countertop 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1
```

#### 6. `put a clean cloth in cabinet.`

- task family: `clean`
- first differing action: turn 2
- `beta0_step40`: success, 23 turns, revisit=0.348
- `lexiflux_step40`: failure, 50 turns, revisit=0.720

`beta0_step40` actual actions:

```text
go to handtowelholder 1 -> go to cabinet 1 -> open cabinet 1 -> go to handtowelholder 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to bathtubbasin 1 -> take cloth 2 from bathtubbasin 1 -> go to cabinet 1 -> move cloth 2 to towelholder 1 -> close cabinet 1 -> inventory -> open cabinet 1 -> move cloth 2 to cabinet 1 -> inventory -> take cloth 2 from cabinet 1 -> go to sinkbasin 1 -> clean cloth 2 with sinkbasin 1 -> go to cabinet 1 -> move cloth 2 to cabinet 1
```

`lexiflux_step40` actual actions:

```text
go to handtowelholder 1 -> go to towelholder 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 4 -> go to cabinet 4 -> go to countertop 1 -> go to cabinet 1 -> go to towelholder 1 -> go to countertop 1 -> examine countertop 1 -> go to cabinet 1 -> take soapbottle 1 from cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to handtowelholder 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to towelholder 1 -> go to towelholder 1 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to handtowelholder 1 -> go to cabinet 2 -> go to countertop 1 -> go to towelholder 1 -> go to countertop 1 -> examine countertop 1 -> go to handtowelholder 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> inventory -> move soapbottle 1 to cabinet 2 -> go to countertop 1 -> inventory -> examine countertop 1 -> go to towelholder 1 -> go to countertop 1 -> go to handtowelholder 1 -> go to towelholder 1 -> go to countertop 1
```

#### 7. `put a cool tomato in countertop.`

- task family: `cool`
- first differing action: turn 2
- `beta0_step40`: success, 27 turns, revisit=0.481
- `lexiflux_step40`: failure, 50 turns, revisit=0.740

`beta0_step40` actual actions:

```text
go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to countertop 2 -> go to countertop 1 -> go to countertop 2 -> take tomato 1 from countertop 2 -> inventory -> go to fridge 1 -> cool tomato 1 with fridge 1 -> move tomato 1 to countertop 1 -> inventory -> examine fridge 1 -> cool tomato 1 with fridge 1 -> move tomato 1 to countertop 1 -> inventory -> move tomato 1 to countertop 1 -> cool tomato 1 with fridge 1 -> close fridge 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

`lexiflux_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> look at sinkbasin 1 -> look at sinkbasin 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to fridge 1 -> inventory -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> look -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> take tomato from fridge 1 -> take tomato from fridge 1 -> go to countertop 1 -> take tomato from fridge 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 2 -> go to countertop 1 -> take fork 1 from countertop 1 -> examine countertop 2 -> go to fridge 1
```

#### 8. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step40`: success, 27 turns, revisit=0.630
- `lexiflux_step40`: failure, 50 turns, revisit=0.780

`beta0_step40` actual actions:

```text
go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> go to sinkbasin 1 -> go to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> move soapbar 1 to sinkbasin 1 -> examine soapbar 1 -> go to toilet 1 -> inventory -> go to toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to countertop 1 -> examine soapbar 1 -> go to toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1
```

`lexiflux_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> take soapbar 2 from drawer 1 -> go to toilet 1 -> move soapbar 2 to toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> inventory -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> put soapbar 2 in toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> go to sinkbasin 1 -> go to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> take soapbar 2 from toilet 1
```

#### 9. `put a book in sofa.`

- task family: `place`
- first differing action: turn 1
- `beta0_step40`: success, 28 turns, revisit=0.357
- `lexiflux_step40`: failure, 50 turns, revisit=0.600

`beta0_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to sofa 1 -> go to drawer 1 -> go to drawer 4 -> examine drawer 4 -> go to coffeetable 1 -> go to sofa 1 -> go to armchair 1 -> go to drawer 1 -> inventory -> go to drawer 2 -> open drawer 2 -> go to sofa 1 -> go to sidetable 1 -> examine sidetable 1 -> examine sidetable 2 -> go to sidetable 2 -> go to coffeetable 1 -> go to sidetable 1 -> go to coffeetable 1 -> go to armchair 1 -> go to sidetable 3 -> take book 1 from sidetable 3 -> go to sofa 1 -> examine book 1 -> inventory -> move book 1 to sofa 1
```

`lexiflux_step40` actual actions:

```text
go to coffeetable 1 -> examine coffeetable 1 -> go to sidetable 1 -> go to coffeetable 1 -> go to sofa 1 -> go to sidetable 1 -> go to coffeetable 1 -> take box 1 from coffeetable 1 -> go to sofa 1 -> move box 1 to sofa 1 -> go to coffeetable 1 -> go to sofa 1 -> inventory -> take book from coffeetable 1 -> take book to sofa 1 -> take book from coffeetable 1 to sofa 1 -> go to coffeetable 1 -> go to sofa 1 -> go to coffeetable 1 -> inventory -> go to sofa 1 -> inventory -> inventory -> look -> inventory -> examine sofa 1 -> take keychain 2 from sofa 1 -> move keychain 2 to sofa 1 -> take keychain 3 from sofa 1 -> examine sofa 1 -> go to coffeetable 1 -> go to sofa 1 -> move keychain 3 to sofa 1 -> inventory -> examine sofa 1 -> take keychain 2 from sofa 1 -> go to sofa 1 -> move keychain 2 to sofa 1 -> go to coffeetable 1 -> examine coffeetable 1 -> examine sidetable 1 -> go to sofa 1 -> take keychain 2 from sofa 1 -> examine keychain 2 -> examine box 1 -> examine sofa 1 -> go to coffeetable 1 -> examine sofa 1 -> go to armchair 1 -> go to sofa 1
```

#### 10. `put two creditcard in safe.`

- task family: `two`
- first differing action: turn 1
- `beta0_step40`: success, 29 turns, revisit=0.345
- `lexiflux_step40`: failure, 50 turns, revisit=0.640

`beta0_step40` actual actions:

```text
go to sidetable 1 -> go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to drawer 2 -> examine drawer 2 -> open drawer 2 -> go to safe 1 -> open safe 1 -> go to drawer 1 -> go to desk 1 -> go to safe 1 -> go to desk 1 -> take creditcard 2 from desk 1 -> go to safe 2 -> go to desk 1 -> examine safe 2 -> go to dresser 1 -> move creditcard 2 to dresser 1 -> take creditcard 1 from dresser 1 -> go to dresser 1 -> move creditcard 1 to dresser 1 -> take creditcard 2 from dresser 1 -> go to safe 1 -> move creditcard 2 to safe 1 -> go to dresser 1 -> take creditcard 1 from dresser 1 -> go to safe 1 -> move creditcard 1 to safe 1
```

`lexiflux_step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> examine drawer 1 -> go to drawer 2 -> open drawer 2 -> go to safe 1 -> open safe 1 -> examine safe 1 -> close safe 1 -> examine sidetable 1 -> examine sidetable 1 -> open safe 1 -> go to desk 1 -> take creditcard 2 from desk 1 -> go to desk 1 -> go to safe 1 -> examine safe 1 -> move creditcard 2 to safe 1 -> examine safe 1 -> take creditcard 2 from safe 1 -> move creditcard 2 to safe 1 -> take creditcard 2 from safe 1 -> go to safe 1 -> close safe 1 -> examine safe 1 -> examine safe 1 -> open safe 1 -> examine safe 2 -> move creditcard 2 to safe 1 -> examine safe 1 -> take creditcard 2 from safe 1 -> close safe 1 -> go to safe 2 -> examine safe 2 -> examine creditcard 2 -> open safe 1 -> move creditcard 2 to safe 1 -> inventory -> inventory -> inventory -> examine safe 1 -> take creditcard 2 from safe 1 -> move creditcard 2 to safe 1 -> go to safe 1 -> take creditcard 2 from desk 1 -> take creditcard 2 from safe 1 -> close safe 1 -> open safe 1 -> move creditcard 2 to safe 1 -> examine safe 1
```

#### 11. `put a cool apple in garbagecan.`

- task family: `cool`
- first differing action: turn 4
- `beta0_step40`: success, 34 turns, revisit=0.559
- `lexiflux_step40`: failure, 50 turns, revisit=0.560

`beta0_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to countertop 2 -> take apple 1 from countertop 2 -> go to garbagecan 1 -> move apple 1 to garbagecan 1 -> inventory -> take apple 1 from garbagecan 1 -> examine apple 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> inventory fridge 1 -> go to fridge 1 -> inventory fridge 1 -> go to countertop 1 -> inventory -> move apple 1 to countertop 1 -> take apple 1 from countertop 1 -> go to garbagecan 1 -> move apple 1 to countertop 1 -> go to countertop 1 -> move apple 1 to window 1 -> move apple 1 to garbagecan 1 -> inventory -> inventory -> go to countertop 1 -> move apple 1 to garbagecan 1 -> examine apple 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to fridge 1 -> go to garbagecan 1 -> move apple 1 to garbagecan 1
```

`lexiflux_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to fridge 2 -> go to fridge 2 -> examine countertop 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to stoveburner 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> take egg 3 from countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory fridge 1 -> go to countertop 2 -> move apple 1 to garbagecan 1 -> move apple 1 to garbagecan 1 -> inventory -> go to garbagecan 1 -> inventory -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> examine cabinet 2 -> go to countertop 2 -> examine apple 1 -> move apple 1 to fridge 1 -> move apple 1 to garbagecan 1 -> inventory -> examine countertop 2 -> go to countertop 2 -> move egg 3 to countertop 2 -> take apple 1 from countertop 2 -> go to garbagecan 1 -> examine garbagecan 1 -> move apple 1 to countertop 2 -> examine garbagecan 1
```

#### 12. `put two toiletpaper in toilet.`

- task family: `two`
- first differing action: turn 1
- `beta0_step40`: success, 43 turns, revisit=0.628
- `lexiflux_step40`: failure, 50 turns, revisit=0.700

`beta0_step40` actual actions:

```text
go to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> inventory -> move toiletpaper 4 to toiletpaperhanger 1 -> inventory -> go to toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 1 -> take toiletpaper 2 from cabinet 1 -> go to cabinet 1 -> move toiletpaper 2 to toilet 1 -> go to toilet 1 -> examine toilet 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> move toiletpaper 2 to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> examine toiletpaper 4 -> go to toiletpaperhanger 1 -> move toiletpaper 4 to toiletpaperhanger 1 -> take toiletpaper 2 from toiletpaperhanger 1 -> go to toilet 1 -> move toiletpaper 2 to toiletpaperhanger 1 -> move toiletpaper 2 to sinkbasin 1 -> move toiletpaper 2 to toilet 1 -> inventory -> go to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toiletpaperhanger 2 -> examine toiletpaper 4 -> move toiletpaper 4 to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> inventory -> go to toilet 1 -> move toiletpaper 2 to toilet 1 -> move toiletpaper 4 to toilet 1
```

`lexiflux_step40` actual actions:

```text
go to toilet 1 -> inventory -> go to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> move toiletpaper 4 to toilet 1 -> look -> inventory -> take toiletpaper 5 from toiletpaperhanger 1 -> take toiletpaper 5 from toiletpaperhanger 1 -> go to toilet 1 -> take toiletpaper 1 from toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> inventory -> go to toilet 1 -> take toiletpaper 4 from toilet 1 -> move toiletpaper 4 to toilet 1 -> inventory -> take toiletpaper 5 from toilet 1 -> inventory -> inventory -> take toiletpaper 1 from toilet 1 -> look at toilet 1 -> look at toilet 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> take toiletpaper 4 from toilet 1 -> go to toiletpaperhanger 1 -> move toiletpaper 4 to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> move toiletpaper 4 to toilet 1 -> move toiletpaper 4 to toilet 1 -> examine toiletpaperhanger 1 -> move toiletpaper 4 to toilet 1 -> examine toiletpaperhanger 1 -> move toiletpaper 5 to toilet 1 -> examine toiletpaperhanger 1 -> inventory -> go to toilet 1 -> go to toiletpaperhanger 1 -> move toiletpaper 4 to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1
```
