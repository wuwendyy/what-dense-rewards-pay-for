# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux-step20 − beta0-step20`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 72 | 58.3% | 1.0 |
| lexiflux-step20 gain | 16 | 62.5% | 1.0 |
| lexiflux-step20 loss | 9 | 77.8% | 1.0 |
| both success | 31 | 61.3% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -2.1172 | [-5.0231, +0.6341] |
| valid_action_rate | -31.787 pp | [-34.712 pp, -28.834 pp] |
| distinct_action_rate | +3.438 pp | [-0.183 pp, +7.281 pp] |
| revisited_action_rate | -3.438 pp | [-7.281 pp, +0.183 pp] |
| consecutive_repeat_rate | -0.054 pp | [-0.948 pp, +0.869 pp] |
| navigation_rate | -0.484 pp | [-3.305 pp, +2.440 pp] |
| observation_rate | -5.480 pp | [-7.742 pp, -3.251 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### lexiflux-step20 gains

#### 1. `put some tomato on microwave.`

- task family: `place`
- first differing action: turn 1
- `beta0-step20`: failure, 50 turns, revisit=0.620
- `lexiflux-step20`: success, 10 turns, revisit=0.000

`beta0-step20` actual actions:

```text
go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> examine countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 10 -> open cabinet 11 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> examine cabinet 1 -> examine fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> inventory -> inventory -> close microwave 1 -> examine tomato 3 -> heat tomato 3 with microwave 1 -> inventory -> examine tomato 3 -> inventory -> go to microwave 1 -> examine microwave 1 -> open microwave 1 -> go to cabinet 1
```

`lexiflux-step20` actual actions:

```text
go to cabinet 1 -> go to cabinet 12 -> open cabinet 12 -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> inventory -> move tomato 3 to microwave 1
```

#### 2. `put some winebottle on shelf.`

- task family: `place`
- first differing action: turn 3
- `beta0-step20`: failure, 50 turns, revisit=0.580
- `lexiflux-step20`: success, 11 turns, revisit=0.091

`beta0-step20` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to shelf 1 -> go to cabinet 2 -> open cabinet 2 -> go to diningtable 1 -> go to shelf 1 -> go to shelf 2 -> go to diningtable 1 -> go to shelf 3 -> go to diningtable 1 -> take winebottle 1 from diningtable 1 -> go to shelf 4 -> inventory -> examine shelf 4 -> move winebottle 1 to shelf 4 -> examine shelf 4 -> go to diningtable 1 -> go to diningtable 1 -> examine shelf 1 -> move winebottle 1 to shelf 1 -> inventory shelf 1 -> move winebottle 1 to diningtable 1 -> examine diningtable 1 -> go to countertop 1 -> go to diningtable 1 -> go to shelf 1 -> go to diningtable 1 -> go to shelf 1 -> go to diningtable 1 -> go to shelf 1 -> go to shelf 2 -> go to shelf 3 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> inventory -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to shelf 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 2 -> go to shelf 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 10
```

`lexiflux-step20` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 10 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to diningtable 1 -> take winebottle 1 from diningtable 1 -> go to shelf 1 -> move winebottle 1 to shelf 1
```

#### 3. `put some book on sidetable.`

- task family: `place`
- first differing action: turn 1
- `beta0-step20`: failure, 50 turns, revisit=0.640
- `lexiflux-step20`: success, 11 turns, revisit=0.273

`beta0-step20` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to sidetable 2 -> take cd 2 from drawer 4 -> go to sidetable 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to sidetable 1 -> inventory -> move cd 2 to sidetable 1 -> inventory -> inventory -> go to sidetable 2 -> go to sidetable 1 -> look at desk -> go to sidetable 2 -> examine drawer 1 -> examine sidetable 1 -> go to drawer 1 -> go to sidetable 2 -> inventory -> examine drawer 1 -> go to drawer 2 -> examine sidetable 1 -> go to sidetable 1 -> go to drawer 1 -> go to drawer 2 -> go to sidetable 1 -> go to drawer 1 -> go to sidetable 1 -> inventory -> go to drawer 1 -> inventory -> go to drawer 1 -> go to drawer 1 -> inventory -> go to sidetable 1 -> inventory -> take book from shelf -> look at sidetable 1 -> go to sidetable 2 -> go to sidetable 1 -> take cd 2 from sidetable 1 -> go to sidetable 2 -> look -> go to diningtable 1 -> move book 3 to sidetable 1
```

`lexiflux-step20` actual actions:

```text
go to sidetable 1 -> go to bed 1 -> take book 1 from bed 1 -> go to sidetable 2 -> move book 1 to bed 1 -> go to bed 1 -> move book 1 to bed 1 -> examine bed 1 -> take book 2 from bed 1 -> go to sidetable 1 -> move book 2 to sidetable 1
```

### lexiflux-step20 losses

#### 1. `examine the bowl with the desklamp.`

- task family: `look`
- first differing action: turn 2
- `beta0-step20`: success, 5 turns, revisit=0.200
- `lexiflux-step20`: failure, 50 turns, revisit=0.740

`beta0-step20` actual actions:

```text
go to desk 1 -> go to desk 1 -> take bowl 1 from desk 1 -> examine bowl 1 -> use desklamp 1
```

`lexiflux-step20` actual actions:

```text
go to desk 1 -> take bowl 1 from desk 1 -> examine bowl 1 -> go to sidetable 1 -> examine sidetable 1 -> examine bowl 1 -> go to desk 1 -> go to drawer 1 -> examine bowl 1 -> examine bowl 1 -> examine drawer 1 -> examine bowl 1 -> examine bowl 1 -> examine drawer 1 -> examine bowl 1 -> examine bowl 1 -> examine drawer 1 -> examine bowl 1 -> go to sidetable 1 -> inventory -> examine bowl 1 -> look sidetable 1 -> examine bowl 1 -> move bowl 1 to sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> examine bowl 1 from sidetable 1 -> examine sidetable 1 -> look -> look -> look -> examine sidetable 1 -> examine bowl 1 from sidetable 1 -> examine sidetable 1 -> take bowl 1 from sidetable 1 -> examine bowl 1 -> examine sidetable 1 -> examine bowl 1 -> inventory -> move bowl 1 to sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> take bowl 1 from sidetable 1 -> examine bowl 1 -> examine sidetable 1 -> examine bowl 1 -> examine bowl 1 -> move bowl 1 to sidetable 1 -> examine sidetable 1 -> take bowl 1 from sidetable 1
```

#### 2. `put a soapbottle in countertop.`

- task family: `place`
- first differing action: turn 1
- `beta0-step20`: success, 9 turns, revisit=0.111
- `lexiflux-step20`: failure, 50 turns, revisit=0.700

`beta0-step20` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 4 -> take soapbottle 2 from cabinet 4 -> go to countertop 1 -> move soapbottle 2 to countertop 1
```

`lexiflux-step20` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> take soapbottle 2 from cabinet 1 -> take soapbottle 2 from cabinet 1 -> go to cabinet 1 -> take soapbottle 1 from cabinet 1 -> inventory -> take soapbottle 1 from cabinet 1 -> go to cabinet 1 -> take soapbottle 1 from cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 2 -> take soapbar 1 from cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> examine soapbar 1 -> go to cabinet 1 -> move soapbar 2 to countertop 1 -> move soapbar 1 to countertop 1 -> go to cabinet 1 -> inventory -> examine soapbar 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> move spraybottle 2 to countertop 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to countertop 1
```

#### 3. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 3
- `beta0-step20`: success, 18 turns, revisit=0.500
- `lexiflux-step20`: failure, 50 turns, revisit=0.540

`beta0-step20` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> examine plate 2 -> move plate 2 to countertop 1 -> inventory -> look at countertop 1 -> inventory -> examine plate 2 -> examine plate 2 -> move plate 2 to countertop 1 -> examine plate 2 -> inventory -> go to countertop 1 -> examine plate 2 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> move plate 2 to countertop 1
```

`lexiflux-step20` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> move plate 2 to countertop 1 -> inventory -> move plate 2 to countertop 1 -> clean plate 2 with sinkbasin 1 -> move plate 2 to countertop 1 -> move plate 2 to countertop 1 -> inventory -> examine plate 2 -> move plate 2 to countertop 1 -> clean plate 2 with sinkbasin 1 -> move plate 2 to sinkbasin 1 -> inventory -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 2 -> go to cabinet 1 -> inventory -> go to countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> examine countertop 1 -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 2 -> move plate 3 to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> take plate 1 from fridge 1 -> go to countertop 1 -> examine countertop 1 -> examine plate 1 -> inventory plate 1 -> go to diningtable 1 -> move plate 1 to countertop 1 -> examine plate 1 -> move plate 1 to diningtable 1 -> go to countertop 1 -> inventory -> inventory
```
