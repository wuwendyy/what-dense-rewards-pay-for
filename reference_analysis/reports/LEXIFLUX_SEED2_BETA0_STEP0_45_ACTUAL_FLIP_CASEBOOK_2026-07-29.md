# ALFWorld matched validation flip-behavior audit

Comparison: `seed2 beta0 step45 − seed2 beta0 step0`.

Matched identity occurrences: `65` / 128 left and 128 right (left coverage 50.8%, right 50.8%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 34 | 50.0% | 0.5 |
| seed2 beta0 step45 gain | 22 | 27.3% | 0.0 |
| seed2 beta0 step45 loss | 0 | NA | NA |
| both success | 9 | 33.3% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -11.9077 | [-16.3913, -7.7187] |
| valid_action_rate | -3.457 pp | [-4.373 pp, -2.592 pp] |
| distinct_action_rate | +9.678 pp | [+4.005 pp, +15.917 pp] |
| revisited_action_rate | -9.678 pp | [-15.917 pp, -4.005 pp] |
| consecutive_repeat_rate | -2.524 pp | [-3.610 pp, -1.443 pp] |
| navigation_rate | +12.010 pp | [+7.860 pp, +16.099 pp] |
| observation_rate | -17.887 pp | [-21.102 pp, -14.668 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed2 beta0 step45 gains

#### 1. `put some cellphone on bed.`

- task family: `place`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.660
- `seed2 beta0 step45`: success, 5 turns, revisit=0.000

`seed2 beta0 step0` actual actions:

```text
inventory -> inventory -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> go to bed 1 -> inventory -> go to drawer 1 -> go to shelf 1 -> examine bed 1 -> examine drawer 2 -> examine shelf 1 -> go to bed 1 -> examine bed 1 -> take book 1 from bed 1 -> inventory -> go to drawer 1 -> examine shelf 1 -> inventory -> go to drawer 10 -> inventory -> go to drawer 1 -> go to bed 1 -> inventory -> go to drawer 1 -> move book 1 to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to bed 1 -> go to drawer 2 -> take cd 2 from drawer 2 -> go to drawer 1 -> go to dresser 1 -> go to dresser 1 -> go to dresser 1 -> go to dresser 1 -> go to bed 1 -> go to drawer 1 -> look -> examine drawer 2 -> go to dresser 1 -> go to bed 1 -> go to dresser 1 -> go to dresser 1 -> move cellphone 1 to bed 1 -> examine bed 1 -> inventory -> go to bed 1 -> inventory -> examine bed 1
```

`seed2 beta0 step45` actual actions:

```text
go to drawer 1 -> go to dresser 1 -> take cellphone 1 from dresser 1 -> go to bed 1 -> move cellphone 1 to bed 1
```

#### 2. `put some remotecontrol on armchair.`

- task family: `place`
- first differing action: turn 2
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.600
- `seed2 beta0 step45`: success, 6 turns, revisit=0.000

`seed2 beta0 step0` actual actions:

```text
inventory -> go to armchair 1 -> go to armchair 2 -> inventory -> inventory -> examine armchair 2 -> examine armchair 1 -> go to coffeetable 1 -> take remotecontrol 2 from coffeetable 1 -> move remotecontrol 2 to armchair 1 -> look -> look at armchair 1 -> examine coffeetable 1 -> move remotecontrol 2 to armchair 1 -> examine coffeetable 1 -> inventory remotecontrol 2 -> move remotecontrol 2 to coffeetable 1 -> go to armchair 1 -> take creditcard 1 from armchair 1 -> go to coffeetable 1 -> examine remotecontrol 1 -> examine remotecontrol 1 -> go to armchair 1 -> examine armchair 1 -> examine coffeetable 1 -> inventory -> move creditcard 1 to armchair 1 -> look at armchair 1 -> inventory -> take creditcard 1 from armchair 1 -> go to coffeetable 1 -> go to armchair 2 -> examine armchair 2 -> move creditcard 1 to armchair 2 -> inventory -> inventory -> take creditcard 1 from armchair 2 -> move creditcard 1 to armchair 2 -> examine armchair 2 -> look at armchair 2 -> inventory -> take creditcard 1 from armchair 2 -> examine armchair 2 -> inventory -> move creditcard 1 to armchair 2 -> take creditcard 1 from inventory -> inventory -> look at armchair 2 -> take creditcard 1 from armchair 2 -> examine armchair 2
```

`seed2 beta0 step45` actual actions:

```text
inventory -> go to sidetable 1 -> go to coffeetable 1 -> take remotecontrol 1 from coffeetable 1 -> go to armchair 1 -> move remotecontrol 1 to armchair 1
```

#### 3. `heat some mug and put it in cabinet.`

- task family: `heat`
- first differing action: turn 1
- `seed2 beta0 step0`: failure, 50 turns, revisit=0.660
- `seed2 beta0 step45`: success, 6 turns, revisit=0.000

`seed2 beta0 step0` actual actions:

```text
go to microwave 1 -> go to countertop 1 -> take mug 2 from countertop 1 -> go to microwave 1 -> go to cabinet 1 -> go to countertop 1 -> move mug 3 to cabinet 10 -> move mug 2 to microwave 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> inventory -> go to coffeemachine 1 -> move mug 2 to microwave 1 -> go to microwave 1 -> examine microwave 1 -> inventory -> heat mug 2 with microwave 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> examine mug 2 -> go to coffeemachine 1 -> go to stoveburner 1 -> go to coffeemachine 1 -> go to stoveburner 1 -> go to coffeemachine 1 -> go to stoveburner 1 -> go to coffeemachine 1 -> go to stoveburner 2 -> go to coffeemachine 1 -> move mug 2 to stoveburner 1 -> examine mug 2 -> examine stoveburner 1 -> inventory -> move mug 2 to microwave 1 -> examine microwave 1 -> inventory -> inventory -> go to stoveburner 1 -> inventory -> go to countertop 1 -> go to stoveburner 1 -> go to countertop 2 -> go to countertop 1 -> go to stoveburner 1
```

`seed2 beta0 step45` actual actions:

```text
go to coffeemachine 1 -> take mug 2 from coffeemachine 1 -> go to microwave 1 -> heat mug 2 with microwave 1 -> go to cabinet 1 -> move mug 2 to cabinet 1
```

### seed2 beta0 step45 losses

No trajectories in this flip class.
