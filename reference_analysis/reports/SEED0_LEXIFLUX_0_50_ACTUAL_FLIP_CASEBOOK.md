# ALFWorld matched validation flip-behavior audit

Comparison: `seed0 LexiFlux final step50 − seed0 LexiFlux step0`.

Matched identity occurrences: `67` / 128 left and 128 right (left coverage 52.3%, right 52.3%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 32 | 46.9% | 0.0 |
| seed0 LexiFlux final step50 gain | 21 | 38.1% | 0.0 |
| seed0 LexiFlux final step50 loss | 1 | 100.0% | 3.0 |
| both success | 13 | 30.8% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -13.3731 | [-18.0441, -8.6571] |
| valid_action_rate | -0.076 pp | [-0.421 pp, +0.171 pp] |
| distinct_action_rate | +11.063 pp | [+4.437 pp, +17.766 pp] |
| revisited_action_rate | -11.063 pp | [-17.766 pp, -4.437 pp] |
| consecutive_repeat_rate | -1.775 pp | [-3.045 pp, -0.426 pp] |
| navigation_rate | +10.725 pp | [+5.755 pp, +15.422 pp] |
| observation_rate | -13.821 pp | [-17.356 pp, -10.345 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed0 LexiFlux final step50 gains

#### 1. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed0 LexiFlux step0`: failure, 50 turns, revisit=0.700
- `seed0 LexiFlux final step50`: success, 6 turns, revisit=0.167

`seed0 LexiFlux step0` actual actions:

```text
go to drawer 1 -> examine drawer 1 -> go to cabinet 1 -> open cabinet 1 -> take dishsponge 1 from cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 2 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> examine cabinet 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to cabinet 1 -> move dishsponge 1 to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> take dishsponge 1 from cabinet 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 2 -> go to cabinet 1
```

`seed0 LexiFlux final step50` actual actions:

```text
go to diningtable 1 -> take ladle 2 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> go to diningtable 1 -> move ladle 2 to diningtable 1
```

#### 2. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `seed0 LexiFlux step0`: failure, 50 turns, revisit=0.640
- `seed0 LexiFlux final step50`: success, 6 turns, revisit=0.167

`seed0 LexiFlux step0` actual actions:

```text
go to drawer 1 -> open drawer 1 -> take peppershaker 1 from drawer 1 -> go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to sinkbasin 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> inventory -> go to cabinet 1 -> close cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> go to drawer 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to drawer 1 -> go to cabinet 1 -> examine cabinet 1 -> inventory -> go to cabinet 1 -> examine cabinet 1 -> open cabinet 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> look in fridge 1 -> look in cabinet 2 -> look in drawer 1 -> go to countertop 1 -> go to drawer 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 2 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1
```

`seed0 LexiFlux final step50` actual actions:

```text
go to diningtable 1 -> take ladle 2 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> go to diningtable 1 -> move ladle 2 to diningtable 1
```

#### 3. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 2
- `seed0 LexiFlux step0`: failure, 50 turns, revisit=0.600
- `seed0 LexiFlux final step50`: success, 7 turns, revisit=0.000

`seed0 LexiFlux step0` actual actions:

```text
go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to countertop 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to countertop 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to sinkbasin 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to microwave 1 -> inventory -> move tomato 3 to microwave 1 -> inventory -> inventory -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to diningtable 1 -> examine tomato 3 -> go to fridge 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to microwave 1 -> inventory -> inventory -> cool tomato 3 with fridge 1 -> close fridge 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1 -> inventory -> go to microwave 1 -> open microwave 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1
```

`seed0 LexiFlux final step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

### seed0 LexiFlux final step50 losses

#### 1. `put some pencil on dresser.`

- task family: `place`
- first differing action: turn 4
- `seed0 LexiFlux step0`: success, 11 turns, revisit=0.091
- `seed0 LexiFlux final step50`: failure, 50 turns, revisit=0.640

`seed0 LexiFlux step0` actual actions:

```text
go to sidetable 1 -> take pencil 1 from sidetable 1 -> go to dresser 1 -> examine dresser 1 -> move pencil 1 to drawer 6 -> examine dresser 1 -> examine drawer 6 -> inventory pencil 1 -> take pencil 1 from drawer 6 -> examine pencil 1 -> move pencil 1 to dresser 1
```

`seed0 LexiFlux final step50` actual actions:

```text
go to sidetable 1 -> take pencil 1 from sidetable 1 -> go to dresser 1 -> examine drawer 1 -> move pencil 1 to drawer 6 -> examine drawer 6 -> go to dresser 1 -> take pencil 1 from dresser 1 -> go to sidetable 1 -> go to sidetable 1 -> take vase 1 from sidetable 1 -> go to dresser 1 -> inventory -> move vase 1 to sidetable 2 -> examine dresser 1 -> go to sidetable 2 -> examine sidetable 1 -> go to dresser 1 -> go to drawer 1 -> open drawer 1 -> go to dresser 1 -> go to dresser 2 -> go to sidetable 1 -> examine sidetable 2 -> go to dresser 2 -> inventory -> move vase 1 to dresser 2 -> inventory -> go to sidetable 1 -> go to sidetable 2 -> inventory -> go to sidetable 1 -> go to sidetable 2 -> go to dresser 1 -> go to sidetable 2 -> inventory -> go to drawer 1 -> go to sidetable 1 -> go to sidetable 2 -> go to dresser 1 -> go to drawer 1 -> go to sidetable 1 -> go to drawer 1 -> go to sidetable 1 -> go to dresser 1 -> inventory -> go to drawer 1 -> go to dresser 1 -> go to sidetable 1 -> go to dresser 2
```
