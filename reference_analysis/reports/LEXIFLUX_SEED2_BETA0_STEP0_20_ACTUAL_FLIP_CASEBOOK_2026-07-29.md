# ALFWorld matched validation flip-behavior audit

Comparison: `beta0-step20 − beta0-step0`.

Matched identity occurrences: `61` / 128 left and 128 right (left coverage 47.7%, right 47.7%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 40 | 60.0% | 1.0 |
| beta0-step20 gain | 10 | 40.0% | 0.0 |
| beta0-step20 loss | 4 | 50.0% | 0.5 |
| both success | 7 | 85.7% | 2.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.6721 | [-6.5156, +0.7344] |
| valid_action_rate | -0.359 pp | [-0.720 pp, -0.079 pp] |
| distinct_action_rate | +1.415 pp | [-2.801 pp, +6.259 pp] |
| revisited_action_rate | -1.415 pp | [-6.259 pp, +2.801 pp] |
| consecutive_repeat_rate | -0.380 pp | [-1.576 pp, +0.825 pp] |
| navigation_rate | +6.553 pp | [+2.548 pp, +10.470 pp] |
| observation_rate | -5.031 pp | [-7.910 pp, -2.290 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### beta0-step20 gains

#### 1. `put some book on sidetable.`

- task family: `place`
- first differing action: turn 3
- `beta0-step0`: failure, 50 turns, revisit=0.560
- `beta0-step20`: success, 7 turns, revisit=0.000

`beta0-step0` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to drawer 2 -> open drawer 2 -> go to sidetable 2 -> inventory -> go to sidetable 1 -> examine sidetable 2 -> examine sidetable 1 -> inventory -> go to diningtable 1 -> take book 3 from diningtable 1 -> move book 3 to sidetable 1 -> move book 3 to diningtable 1 -> examine diningtable 1 -> go to sidetable 2 -> take book 3 from diningtable 1 -> look at diningtable 1 -> look at drawer 4 -> take cd 2 from drawer 4 -> move cd 2 to sidetable 2 -> go to drawer 1 -> close drawer 1 -> go to sidetable 1 -> go to sidetable 2 -> examine drawer 4 -> examine drawer 1 -> examine drawer 4 -> examine sidetable 1 -> examine diningtable 1 -> examine sidetable 1 -> go to diningtable 1 -> go to sidetable 1 -> examine sidetable 1 -> inventory -> examine sidetable 2 -> examine sidetable 1 -> examine sidetable 2 -> inventory -> look -> inventory -> examine sidetable 1 -> examine sidetable 2 -> inventory -> examine sidetable 1 -> inventory -> examine sidetable 2 -> examine sidetable 1 -> examine sidetable 2
```

`beta0-step20` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to diningtable 1 -> take book 3 from diningtable 1 -> go to sidetable 1 -> examine diningtable 1 -> move book 3 to sidetable 1
```

#### 2. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0-step0`: failure, 50 turns, revisit=0.640
- `beta0-step20`: success, 7 turns, revisit=0.143

`beta0-step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 8 -> open cabinet 8 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 1 -> examine cabinet 1 -> take bowl 1 from cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> examine cabinet 1 -> examine cabinet 1 -> go to cabinet 5 -> examine cabinet 2 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 2 -> go to bowl 1 -> examine cabinet 1 -> open cabinet 5 -> go to cabinet 1 -> examine countertop 1 -> examine cabinet 2 -> examine bowl 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> inventory -> clean bowl 1 with sinkbasin 1 -> move bowl 1 to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> go to sinkbasin 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1
```

`beta0-step20` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> examine ladle 1 -> move ladle 1 to countertop 1
```

#### 3. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 3
- `beta0-step0`: failure, 50 turns, revisit=0.600
- `beta0-step20`: success, 17 turns, revisit=0.294

`beta0-step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> close fridge 1 -> inventory -> open fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> examine tomato 1 -> look -> move tomato 1 to sinkbasin 1 -> look -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> examine tomato 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> examine fridge 1 -> open cabinet 2 -> go to countertop 1 -> examine cabinet 3 -> go to fridge 1 -> go to fridge 1 -> examine fridge 1 -> go to countertop 1 -> go to fridge 1 -> take potato 1 from fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1
```

`beta0-step20` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> close fridge 1 -> go to countertop 1 -> go to sinkbasin 1 -> move tomato 1 to sinkbasin 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> take tomato 1 from sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> go to countertop 1 -> examine tomato 1 -> move tomato 1 to countertop 1
```

### beta0-step20 losses

#### 1. `cool some lettuce and put it in countertop.`

- task family: `cool`
- first differing action: turn 3
- `beta0-step0`: success, 25 turns, revisit=0.400
- `beta0-step20`: failure, 50 turns, revisit=0.760

`beta0-step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> examine lettuce 1 -> inventory -> move lettuce 1 to countertop 1 -> look lettuce 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> move lettuce 1 to fridge 1 -> cool lettuce 1 in fridge 1 -> take lettuce 1 from fridge 1 -> move fridge 1 door -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> go to countertop 1 -> examine lettuce 1 -> move lettuce 1 to countertop 1
```

`beta0-step20` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> take lettuce 1 from fridge 1 -> look in fridge 1 -> go to fridge 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> look at lettuce 1 -> move lettuce 1 to fridge 1 -> take lettuce 1 from fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> look at lettuce 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> inventory -> examine fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> go to fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> go to fridge 1 -> move lettuce 1 to countertop 1
```

#### 2. `put a toiletpaper in toiletpaperhanger.`

- task family: `place`
- first differing action: turn 1
- `beta0-step0`: success, 25 turns, revisit=0.640
- `beta0-step20`: failure, 50 turns, revisit=0.640

`beta0-step0` actual actions:

```text
go to cabinet 1 -> go to toilet 1 -> go to cabinet 1 -> open cabinet 1 -> take toiletpaper 1 from cabinet 1 -> move toiletpaper 1 to toiletpaperhanger 1 -> inventory -> move toiletpaper 1 to cabinet 1 -> go to toiletpaperhanger 1 -> go to cabinet 1 -> go to cabinet 1 -> take toiletpaper 1 from cabinet 1 -> move toiletpaper 1 to toiletpaperhanger 1 -> inventory -> examine toiletpaperhanger 1 -> go to cabinet 1 -> move toiletpaper 1 to cabinet 1 -> go to cabinet 1 -> go to toiletpaperhanger 1 -> examine toiletpaperhanger 1 -> go to toilet 1 -> go to cabinet 1 -> take toiletpaper 1 from cabinet 1 -> go to toiletpaperhanger 1 -> move toiletpaper 1 to toiletpaperhanger 1
```

`beta0-step20` actual actions:

```text
go to countertop 1 -> take spraybottle 1 from countertop 1 -> go to toiletpaperhanger 1 -> examine toiletpaperhanger 1 -> inventory -> go to bathtubbasin 1 -> inventory -> go to cabinet 1 -> examine cabinet 1 -> open cabinet 1 -> move toiletpaper 1 to cabinet 1 -> go to toiletpaperhanger 1 -> inventory -> examine toiletpaperhanger 1 -> go to cabinet 1 -> move spraybottle 1 to cabinet 1 -> go to toiletpaperhanger 1 -> go to cabinet 1 -> go to toiletpaperhanger 1 -> inventory -> go to cabinet 2 -> go to toilet 1 -> take cloth 1 from toilet 1 -> go to cabinet 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to toilet 1 -> examine toilet 1 -> go to toiletpaperhanger 1 -> inventory -> go to toilet 1 -> go to bathtubbasin 1 -> go to countertop 1 -> go to cabinet 1 -> move toiletpaper 1 to toiletpaperhanger 1 -> examine cabinet 1 -> inventory -> go to cabinet 1 -> move cloth 1 to cabinet 1 -> go to toiletpaperhanger 1 -> examine toiletpaperhanger 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to toiletpaperhanger 1 -> examine cabinet 1 -> examine toiletpaperhanger 1 -> examine cabinet 1 -> go to cabinet 1
```

#### 3. `put two toiletpaper in drawer.`

- task family: `two`
- first differing action: turn 2
- `beta0-step0`: success, 29 turns, revisit=0.448
- `beta0-step20`: failure, 50 turns, revisit=0.720

`beta0-step0` actual actions:

```text
go to toiletpaperhanger 1 -> go to toilet 1 -> take toiletpaper 1 from toilet 1 -> go to toiletpaperhanger 1 -> go to drawer 1 -> open drawer 1 -> go to toiletpaperhanger 1 -> examine toiletpaperhanger 2 -> go to drawer 1 -> move toiletpaper 1 to drawer 1 -> inventory -> take toiletpaper 1 from drawer 1 -> move toiletpaper 1 to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to toiletpaperhanger 1 -> inventory -> examine countertop 1 -> go to toiletpaperhanger 1 -> inventory -> go to drawer 1 -> inventory -> go to drawer 2 -> go to drawer 3 -> open drawer 3 -> go to toilet 1 -> take toiletpaper 2 from toilet 1 -> go to drawer 1 -> move toiletpaper 2 to drawer 1
```

`beta0-step20` actual actions:

```text
go to toiletpaperhanger 1 -> go to countertop 1 -> go to drawer 1 -> open drawer 1 -> go to countertop 1 -> go to drawer 2 -> open drawer 2 -> go to toilet 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 1 -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 1 -> inventory -> go to toilet 1 -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to toiletpaperhanger 1 -> go to drawer 1 -> go to toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to drawer 1 -> go to toilet 1 -> take toiletpaper 1 from toilet 1 -> go to drawer 1 -> close drawer 1 -> go to toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to countertop 1 -> inventory -> go to toiletpaperhanger 1 -> go to countertop 1 -> go to countertop 1 -> examine toiletpaperhanger 1 -> go to countertop 1 -> move toiletpaper 1 to drawer 1 -> go to drawer 1 -> open drawer 1 -> go to toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> open drawer 3
```
