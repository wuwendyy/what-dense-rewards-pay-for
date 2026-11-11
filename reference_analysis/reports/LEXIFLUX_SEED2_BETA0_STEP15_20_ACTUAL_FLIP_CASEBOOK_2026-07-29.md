# ALFWorld matched validation flip-behavior audit

Comparison: `beta0-step20 − beta0-step15`.

Matched identity occurrences: `62` / 128 left and 128 right (left coverage 48.4%, right 48.4%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 27 | 66.7% | 1.0 |
| beta0-step20 gain | 5 | 40.0% | 0.0 |
| beta0-step20 loss | 11 | 81.8% | 2.0 |
| both success | 19 | 73.7% | 1.5 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | +0.6452 | [-2.7429, +4.2281] |
| valid_action_rate | +0.010 pp | [-0.391 pp, +0.469 pp] |
| distinct_action_rate | -0.219 pp | [-5.452 pp, +4.810 pp] |
| revisited_action_rate | +0.219 pp | [-4.810 pp, +5.452 pp] |
| consecutive_repeat_rate | -1.242 pp | [-2.918 pp, +0.351 pp] |
| navigation_rate | +4.081 pp | [+0.211 pp, +7.830 pp] |
| observation_rate | -3.665 pp | [-6.630 pp, -0.604 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### beta0-step20 gains

#### 1. `put a soapbottle in countertop.`

- task family: `place`
- first differing action: turn 1
- `beta0-step15`: failure, 50 turns, revisit=0.680
- `beta0-step20`: success, 9 turns, revisit=0.111

`beta0-step15` actual actions:

```text
go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> inventory -> go to countertop 1 -> go to cabinet 2 -> take soapbar 1 from cabinet 2 -> go to cabinet 1 -> look at countertop 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> inventory -> go to cabinet 4 -> go to cabinet 4 -> inventory -> look -> go to countertop 1 -> inventory -> examine countertop 1 -> move soapbar 1 to countertop 1 -> inventory -> examine countertop 1 -> go to cabinet 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1
```

`beta0-step20` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 4 -> take soapbottle 2 from cabinet 4 -> go to countertop 1 -> move soapbottle 2 to countertop 1
```

#### 2. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0-step15`: failure, 50 turns, revisit=0.560
- `beta0-step20`: success, 18 turns, revisit=0.500

`beta0-step15` actual actions:

```text
go to cabinet 1 -> go to toaster 1 -> go to countertop 2 -> go to cabinet 1 -> inventory -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> inventory -> look -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to countertop 1 -> inventory -> go to countertop 1 -> inventory -> go to sinkbasin 1 -> go to diningtable 1 -> take plate 2 from diningtable 1 -> inventory -> examine countertop 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 3 -> inventory -> go to cabinet 1 -> move plate 2 to cabinet 2 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 2 -> inventory -> examine cabinet 2 -> take plate 2 from cabinet 2 -> inventory -> move plate 2 to countertop 1 -> look -> inventory -> examine plate 2 -> go to countertop 1 -> inventory -> examine plate 3 -> examine plate 2
```

`beta0-step20` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> examine plate 2 -> move plate 2 to countertop 1 -> inventory -> look at countertop 1 -> inventory -> examine plate 2 -> examine plate 2 -> move plate 2 to countertop 1 -> examine plate 2 -> inventory -> go to countertop 1 -> examine plate 2 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> move plate 2 to countertop 1
```

#### 3. `put a cool tomato in countertop.`

- task family: `cool`
- first differing action: turn 2
- `beta0-step15`: failure, 50 turns, revisit=0.720
- `beta0-step20`: success, 19 turns, revisit=0.316

`beta0-step15` actual actions:

```text
go to fridge 1 -> examine fridge 1 -> go to countertop 3 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> inventory -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to fridge 1 -> take potato 2 from fridge 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> inventory -> go to cabinet 1 -> inventory -> go to cabinet 2 -> inventory -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 2 -> go to fridge 1 -> go to countertop 1 -> examine potato 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to cabinet 3 -> go to fridge 1
```

`beta0-step20` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 1 -> open cabinet 2 -> go to garbagecan 1 -> take tomato 2 from garbagecan 1 -> move tomato 2 to countertop 1 -> inventory -> look countertop 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> move tomato 2 to countertop 1 -> inventory -> go to countertop 1 -> inventory -> move tomato 2 to countertop 1
```

### beta0-step20 losses

#### 1. `put some tomato on microwave.`

- task family: `place`
- first differing action: turn 2
- `beta0-step15`: success, 6 turns, revisit=0.000
- `beta0-step20`: failure, 50 turns, revisit=0.620

`beta0-step15` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> move tomato 3 to microwave 1
```

`beta0-step20` actual actions:

```text
go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> examine countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 10 -> open cabinet 11 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> examine cabinet 1 -> examine fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> inventory -> inventory -> close microwave 1 -> examine tomato 3 -> heat tomato 3 with microwave 1 -> inventory -> examine tomato 3 -> inventory -> go to microwave 1 -> examine microwave 1 -> open microwave 1 -> go to cabinet 1
```

#### 2. `put a toiletpaper in toiletpaperhanger.`

- task family: `place`
- first differing action: turn 1
- `beta0-step15`: success, 10 turns, revisit=0.200
- `beta0-step20`: failure, 50 turns, revisit=0.640

`beta0-step15` actual actions:

```text
go to toilet 1 -> go to cabinet 1 -> open cabinet 1 -> take toiletpaper 1 from cabinet 1 -> move toiletpaper 1 to toiletpaperhanger 1 -> inventory -> move toiletpaper 1 to toilet 1 -> go to toiletpaperhanger 1 -> inventory -> move toiletpaper 1 to toiletpaperhanger 1
```

`beta0-step20` actual actions:

```text
go to countertop 1 -> take spraybottle 1 from countertop 1 -> go to toiletpaperhanger 1 -> examine toiletpaperhanger 1 -> inventory -> go to bathtubbasin 1 -> inventory -> go to cabinet 1 -> examine cabinet 1 -> open cabinet 1 -> move toiletpaper 1 to cabinet 1 -> go to toiletpaperhanger 1 -> inventory -> examine toiletpaperhanger 1 -> go to cabinet 1 -> move spraybottle 1 to cabinet 1 -> go to toiletpaperhanger 1 -> go to cabinet 1 -> go to toiletpaperhanger 1 -> inventory -> go to cabinet 2 -> go to toilet 1 -> take cloth 1 from toilet 1 -> go to cabinet 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to toilet 1 -> examine toilet 1 -> go to toiletpaperhanger 1 -> inventory -> go to toilet 1 -> go to bathtubbasin 1 -> go to countertop 1 -> go to cabinet 1 -> move toiletpaper 1 to toiletpaperhanger 1 -> examine cabinet 1 -> inventory -> go to cabinet 1 -> move cloth 1 to cabinet 1 -> go to toiletpaperhanger 1 -> examine toiletpaperhanger 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to toiletpaperhanger 1 -> examine cabinet 1 -> examine toiletpaperhanger 1 -> examine cabinet 1 -> go to cabinet 1
```

#### 3. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 2
- `beta0-step15`: success, 12 turns, revisit=0.167
- `beta0-step20`: failure, 50 turns, revisit=0.620

`beta0-step15` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> inventory -> inventory -> move tomato 1 to sinkbasin 1 -> take tomato 1 from sinkbasin 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

`beta0-step20` actual actions:

```text
go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to fridge 1 -> look at sinkbasin 1 -> go to countertop 1 -> go to fridge 1 -> examine fridge 1 -> examine fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> examine cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 1 -> open cabinet 2 -> examine cabinet 1 -> open cabinet 2 -> examine cabinet 10 -> open cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> take plate 1 from cabinet 3 -> go to fridge 1 -> open fridge 1 -> move plate 1 to countertop 1 -> go to sinkbasin 1 -> clean plate 1 with sinkbasin 1 -> go to fridge 1 -> go to fridge 1 -> inventory -> go to fridge 1 -> examine fridge 1 -> close fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1 -> examine cabinet 1
```
