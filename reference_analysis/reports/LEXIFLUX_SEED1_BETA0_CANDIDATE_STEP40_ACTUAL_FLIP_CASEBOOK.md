# ALFWorld matched validation flip-behavior audit

Comparison: `seed1 LexiFlux step40 − seed1 beta0 step40`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 59 | 61.0% | 1.0 |
| seed1 LexiFlux step40 gain | 14 | 35.7% | 0.0 |
| seed1 LexiFlux step40 loss | 13 | 61.5% | 1.0 |
| both success | 42 | 54.8% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -0.9766 | [-3.4147, +1.3920] |
| valid_action_rate | +0.208 pp | [-0.082 pp, +0.595 pp] |
| distinct_action_rate | +2.473 pp | [-1.460 pp, +6.500 pp] |
| revisited_action_rate | -2.473 pp | [-6.500 pp, +1.460 pp] |
| consecutive_repeat_rate | -0.118 pp | [-1.098 pp, +0.872 pp] |
| navigation_rate | -6.946 pp | [-10.254 pp, -3.718 pp] |
| observation_rate | +1.427 pp | [-1.747 pp, +4.375 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed1 LexiFlux step40 gains

#### 1. `put some watch on sidetable.`

- task family: `place`
- first differing action: turn 1
- `seed1 beta0 step40`: failure, 50 turns, revisit=0.560
- `seed1 LexiFlux step40`: success, 5 turns, revisit=0.000

`seed1 beta0 step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> take newspaper 1 from sidetable 1 -> go to sidetable 2 -> move newspaper 1 to sidetable 1 -> go to sidetable 1 -> examine sidetable 2 -> inventory -> examine sidetable 1 -> examine drawer 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to sidetable 1 -> go to sidetable 2 -> examine sidetable 2 -> go to sidetable 1 -> inventory -> go to sidetable 2 -> examine sidetable 2 -> go to armchair 1 -> go to sidetable 1 -> go to sidetable 2 -> look -> move newspaper 1 to sidetable 2 -> examine sidetable 2 -> inventory -> examine sidetable 2 -> take remotecontrol 2 from sidetable 2 -> examine sidetable 1 -> go to drawer 1 -> go to coffeetable 1 -> examine sidetable 1 -> go to sidetable 1 -> inventory coffeetable 1 -> examine remotecontrol 2 -> go to sidetable 1 -> move remotecontrol 2 to sidetable 1 -> inventory -> examine sidetable 1 -> take remotecontrol 2 from sidetable 1 -> put remotecontrol 2 on sidetable 1 -> examine remotecontrol 2 -> go to sidetable 1 -> move remotecontrol 2 to sidetable 1 -> inventory -> examine sidetable 1 -> examine sidetable 1 -> go to drawer 1
```

`seed1 LexiFlux step40` actual actions:

```text
inventory -> go to coffeetable 1 -> take watch 1 from coffeetable 1 -> go to sidetable 1 -> move watch 1 to sidetable 1
```

#### 2. `put a cellphone in armchair.`

- task family: `place`
- first differing action: turn 1
- `seed1 beta0 step40`: failure, 50 turns, revisit=0.580
- `seed1 LexiFlux step40`: success, 7 turns, revisit=0.143

`seed1 beta0 step40` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to armchair 1 -> go to drawer 2 -> open drawer 2 -> take keychain 1 from drawer 2 -> go to desk 1 -> go to desk 2 -> examine desk 2 -> go to armchair 1 -> go to desk 1 -> inventory -> go to armchair 1 -> go to drawer 1 -> inventory -> go to armchair 1 -> go to drawer 1 -> move keychain 1 to drawer 1 -> examine drawer 1 -> go to desk 1 -> go to dresser 1 -> examine drawer 1 -> go to desk 1 -> examine desk 1 -> go to dresser 1 -> go to desk 1 -> go to dresser 1 -> go to armchair 1 -> take creditcard 1 from armchair 1 -> go to dresser 2 -> go to dresser 2 -> go to armchair 1 -> move creditcard 1 to armchair 1 -> go to desk 1 -> go to armchair 1 -> take creditcard 3 from armchair 1 -> examine armchair 1 -> go to desk 1 -> go to armchair 1 -> go to desk 1 -> go to armchair 1 -> examine armchair 1 -> go to desk 1 -> go to armchair 1 -> move creditcard 3 to armchair 1 -> go to desk 1 -> go to armchair 1 -> go to desk 1 -> take book 1 from desk 1 -> go to armchair 1
```

`seed1 LexiFlux step40` actual actions:

```text
go to desk 1 -> go to dresser 1 -> go to desk 1 -> go to dresser 2 -> take cellphone 3 from dresser 2 -> go to armchair 1 -> move cellphone 3 to armchair 1
```

#### 3. `cool some plate and put it in cabinet.`

- task family: `cool`
- first differing action: turn 2
- `seed1 beta0 step40`: failure, 50 turns, revisit=0.680
- `seed1 LexiFlux step40`: success, 9 turns, revisit=0.000

`seed1 beta0 step40` actual actions:

```text
go to diningtable 1 -> go to fridge 1 -> go to microwave 1 -> go to diningtable 1 -> go to fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> open fridge 1 -> go to microwave 1 -> go to fridge 1 -> take potato 1 from fridge 1 -> cool potato 1 with fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> go to cabinet 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> cool plate 1 with fridge 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> examine cabinet 1 -> go to fridge 1 -> cool potato 1 with fridge 1 -> go to cabinet 1 -> close cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> cool potato 1 with fridge 1
```

`seed1 LexiFlux step40` actual actions:

```text
go to diningtable 1 -> take plate 3 from diningtable 1 -> go to fridge 1 -> cool plate 3 with fridge 1 -> go to cabinet 1 -> open cabinet 1 -> move plate 3 to cabinet 2 -> examine countertop 1 -> move plate 3 to cabinet 1
```

### seed1 LexiFlux step40 losses

#### 1. `put some watch on sidetable.`

- task family: `place`
- first differing action: turn 2
- `seed1 beta0 step40`: success, 5 turns, revisit=0.000
- `seed1 LexiFlux step40`: failure, 50 turns, revisit=0.540

`seed1 beta0 step40` actual actions:

```text
go to sidetable 1 -> go to coffeetable 1 -> take watch 1 from coffeetable 1 -> go to sidetable 2 -> move watch 1 to sidetable 2
```

`seed1 LexiFlux step40` actual actions:

```text
go to sidetable 1 -> go to drawer 1 -> inventory -> open drawer 1 -> go to sidetable 1 -> inventory -> inventory -> take newspaper 1 from sidetable 1 -> inventory -> go to sidetable 2 -> move newspaper 1 to sidetable 2 -> inventory -> take creditcard 1 from sidetable 2 -> move creditcard 1 to sidetable 2 -> take newspaper 1 from sidetable 2 -> inventory -> move newspaper 1 to sidetable 2 -> inventory -> take newspaper 1 from sidetable 2 -> go to coffeetable 1 -> move newspaper 1 to sidetable 2 -> inventory -> go to sidetable 1 -> move newspaper 1 to sidetable 1 -> take watch from armchair 1 -> go to armchair 1 -> take creditcard 2 from armchair 1 -> go to sidetable 1 -> move creditcard 2 to sidetable 1 -> go to drawer 1 -> go to sidetable 2 -> take creditcard 1 from sidetable 2 -> inventory -> move creditcard 1 to sidetable 1 -> inventory -> inventory -> move creditcard 1 to sidetable 2 -> examine sidetable 2 -> inventory -> take watch from somewhere -> go to sidetable 3 -> inventory -> inventory -> examine sidetable 3 -> go to sidetable 1 -> go to sidetable 3 -> take creditcard 3 from sidetable 3 -> put creditcard 3 on sidetable 1 -> inventory -> examine sidetable 3
```

#### 2. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 3
- `seed1 beta0 step40`: success, 6 turns, revisit=0.000
- `seed1 LexiFlux step40`: failure, 50 turns, revisit=0.700

`seed1 beta0 step40` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> move plate 2 to countertop 1
```

`seed1 LexiFlux step40` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> move plate 2 to countertop 1 -> inventory -> look at countertop 1 -> examine plate 2 -> move plate 2 to diningtable 1 -> go to cabinet 1 -> examine cabinet 2 -> go to diningtable 1 -> take plate 2 from diningtable 1 -> go to countertop 1 -> move plate 2 to countertop 1 -> inventory -> examine countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> inventory -> go to diningtable 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> examine countertop 1 -> take plate 3 from countertop 1 -> inventory -> move plate 3 to countertop 1 -> inventory -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> inventory -> move plate 2 to countertop 1 -> inventory -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to countertop 1
```

#### 3. `put a candle in cart.`

- task family: `place`
- first differing action: turn 1
- `seed1 beta0 step40`: success, 8 turns, revisit=0.000
- `seed1 LexiFlux step40`: failure, 50 turns, revisit=0.800

`seed1 beta0 step40` actual actions:

```text
go to shelf 1 -> go to shelf 2 -> go to shelf 3 -> go to shelf 4 -> go to toilet 1 -> take candle 1 from toilet 1 -> go to cart 1 -> move candle 1 to cart 1
```

`seed1 LexiFlux step40` actual actions:

```text
go to cart 1 -> examine shelf 1 -> examine shelf 1 -> go to shelf 1 -> inventory -> go to shelf 2 -> go to shelf 2 -> go to shelf 1 -> go to shelf 4 -> go to shelf 1 -> go to shelf 2 -> go to shelf 3 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> go to shelf 1 -> go to cart 1 -> go to sinkbasin 1 -> go to cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 3 -> go to cart 1 -> inventory -> inventory -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 4 -> go to shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to shelf 3 -> go to cart 1 -> inventory -> go to shelf 1 -> go to shelf 2 -> inventory -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> take toiletpaper 2 from shelf 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to shelf 3
```
