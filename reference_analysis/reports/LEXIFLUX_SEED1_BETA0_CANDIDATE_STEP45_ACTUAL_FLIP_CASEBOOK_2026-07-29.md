# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux-step45 − beta0-step45`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 69 | 44.9% | 0.0 |
| lexiflux-step45 gain | 15 | 40.0% | 0.0 |
| lexiflux-step45 loss | 14 | 28.6% | 0.0 |
| both success | 30 | 46.7% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -1.8516 | [-4.9704, +1.1579] |
| valid_action_rate | +0.452 pp | [+0.244 pp, +0.692 pp] |
| distinct_action_rate | +1.636 pp | [-2.584 pp, +6.126 pp] |
| revisited_action_rate | -1.636 pp | [-6.126 pp, +2.584 pp] |
| consecutive_repeat_rate | +1.480 pp | [+0.232 pp, +2.767 pp] |
| navigation_rate | -10.614 pp | [-14.388 pp, -6.811 pp] |
| observation_rate | +4.469 pp | [+1.053 pp, +7.767 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### lexiflux-step45 gains

#### 1. `put a spraybottle in garbagecan.`

- task family: `place`
- first differing action: turn 1
- `beta0-step45`: failure, 50 turns, revisit=0.720
- `lexiflux-step45`: success, 4 turns, revisit=0.000

`beta0-step45` actual actions:

```text
go to handtowelholder 1 -> go to countertop 1 -> go to countertop 1 -> take spraybottle 2 from countertop 1 -> go to garbagecan 1 -> inventory -> go to countertop 1 -> move spraybottle 2 to countertop 1 -> go to garbagecan 1 -> go to countertop 1 -> go to spraybottle 2 on countertop 1 -> take spraybottle 2 from countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> go to countertop 1 -> examine countertop 1 -> examine countertop 1 -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> go to drawer 2 -> inventory -> examine drawer 2 -> go to garbagecan 1 -> examine drawer 2 -> go to countertop 1 -> examine countertop 1 -> go to drawer 1 -> go to countertop 1 -> examine spraybottle 2 -> go to garbagecan 1 -> go to countertop 1 -> go to countertop 1 -> examine garbagecan 1 -> go to countertop 1 -> move spraybottle 2 to countertop 1 -> go to garbagecan 1 -> go to countertop 1 -> go to garbagecan 1 -> inventory -> go to countertop 1 -> take spraybottle 2 from countertop 1 -> go to garbagecan 1 -> examine garbagecan 1 -> go to countertop 1 -> go to drawer 1 -> go to countertop 1 -> go to countertop 1 -> go to countertop 1 -> examine spraybottle 2
```

`lexiflux-step45` actual actions:

```text
go to countertop 1 -> take spraybottle 2 from countertop 1 -> go to garbagecan 1 -> move spraybottle 2 to garbagecan 1
```

#### 2. `examine the bowl with the desklamp.`

- task family: `look`
- first differing action: turn 2
- `beta0-step45`: failure, 50 turns, revisit=0.800
- `lexiflux-step45`: success, 5 turns, revisit=0.000

`beta0-step45` actual actions:

```text
go to desk 1 -> take desklamp 1 from desk 1 -> examine bowl 1 from desk 1 -> use desklamp 1 -> examine bowl 1 from desk 1 -> use desklamp 1 -> examine desk 1 -> examine bowl 1 -> examine desk 1 -> use desklamp 1 -> examine bowl 1 -> examine desk 1 -> examine bowl 1 -> examine desk 1 -> examine bowl 1 -> examine desk 1 -> examine desklamp 1 -> examine bowl 1 -> examine desk 1 -> examine bowl 1 -> use desklamp 1 -> examine bowl 1 -> inventory -> inventory -> examine bowl 1 -> examine desk 1 -> use desklamp 1 -> examine bowl 1 -> inventory -> examine desk 1 -> examine bowl 1 -> use desklamp 1 -> examine desk 1 -> examine bowl 1 -> use desklamp 1 -> examine bowl 1 -> examine desk 1 -> examine bowl 1 -> inventory -> inventory -> examine bowl 1 from desk 1 -> examine bowl 1 from desk 1 -> examine desk 1 -> examine desklamp 1 -> examine bowl 1 -> use desklamp 1 -> examine bowl 1 -> go to sidetable 1 -> inventory -> examine sidetable 1
```

`lexiflux-step45` actual actions:

```text
go to desk 1 -> take bowl 1 from desk 1 -> examine bowl 1 -> examine desk 1 -> use desklamp 1
```

#### 3. `heat some mug and put it in cabinet.`

- task family: `heat`
- first differing action: turn 1
- `beta0-step45`: failure, 50 turns, revisit=0.580
- `lexiflux-step45`: success, 7 turns, revisit=0.000

`beta0-step45` actual actions:

```text
go to cabinet 1 -> go to countertop 1 -> examine stoveburner 1 -> go to stoveburner 1 -> go to stoveburner 3 -> take pan 1 from stoveburner 3 -> examine pan 1 -> go to fridge 1 -> open fridge 1 -> go to stoveburner 1 -> examine stoveburner 1 -> go to fridge 1 -> go to stoveburner 1 -> go to fridge 1 -> go to countertop 1 -> go to stoveburner 1 -> go to fridge 1 -> go to stoveburner 2 -> move pan 1 to stoveburner 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> take mug 2 from countertop 1 -> go to microwave 1 -> heat mug 2 with microwave 1 -> go to cabinet 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> inventory -> go to microwave 1 -> heat mug 2 with microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> go to countertop 1 -> go to stoveburner 1 -> go to countertop 1 -> go to stoveburner 1 -> go to countertop 1 -> move mug 2 to stoveburner 1 -> move mug 2 to stoveburner 1 -> heat stoveburner 1 -> heat stoveburner 1 -> inventory -> heat stoveburner 1 -> inventory -> examine mug 2 -> go to microwave 1 -> go to fridge 1 -> cool mug 2 with fridge 1
```

`lexiflux-step45` actual actions:

```text
go to countertop 1 -> take mug 2 from countertop 1 -> go to microwave 1 -> open microwave 1 -> heat mug 2 with microwave 1 -> go to cabinet 1 -> move mug 2 to cabinet 1
```

### lexiflux-step45 losses

#### 1. `clean some dishsponge and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0-step45`: success, 9 turns, revisit=0.111
- `lexiflux-step45`: failure, 50 turns, revisit=0.700

`beta0-step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to shelf 1 -> take dishsponge 1 from shelf 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to countertop 1 -> move dishsponge 1 to countertop 1
```

`lexiflux-step45` actual actions:

```text
go to handtowelholder 1 -> go to cabinet 1 -> open cabinet 1 -> take cloth 2 from cabinet 1 -> go to countertop 1 -> go to sinkbasin 1 -> clean cloth 2 with sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> inventory -> examine cloth 2 -> go to sinkbasin 1 -> clean cloth 2 with sinkbasin 1 -> move cloth 2 to countertop 1 -> inventory -> go to countertop 1 -> inventory -> examine towelholder 1 -> go to sinkbasin 1 -> clean cloth 2 with sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to towelholder 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> inventory -> examine countertop 1 -> go to cabinet 1 -> move cloth 2 to countertop 1 -> inventory -> go to cabinet 2 -> inventory -> inventory
```

#### 2. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0-step45`: success, 13 turns, revisit=0.154
- `lexiflux-step45`: failure, 50 turns, revisit=0.780

`beta0-step45` actual actions:

```text
go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> take soapbar 3 from countertop 1 -> go to toilet 1 -> go to sinkbasin 1 -> clean soapbar 3 with sinkbasin 1 -> go to toilet 1 -> move soapbar 3 to toilet 1
```

`lexiflux-step45` actual actions:

```text
go to countertop 1 -> take soapbar 3 from countertop 1 -> go to toilet 1 -> move soapbar 3 to toilet 1 -> inventory -> take soapbar 3 from toilet 1 -> move soapbar 3 to toilet 1 -> take soapbar 3 from toilet 1 -> inventory soapbar 3 -> move soapbar 3 to toilet 1 -> examine toilet 1 -> take soapbar 1 from countertop 1 -> go to countertop 1 -> go to toilet 1 -> take soapbar 3 from toilet 1 -> move soapbar 3 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1
```

#### 3. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0-step45`: success, 14 turns, revisit=0.429
- `lexiflux-step45`: failure, 50 turns, revisit=0.780

`beta0-step45` actual actions:

```text
go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1
```

`lexiflux-step45` actual actions:

```text
go to bathtubbasin 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to sinkbasin 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> inventory -> examine soapbar 1 -> go to countertop 1 -> move soapbar 1 to toilet 1 -> go to toilet 1 -> examine soapbar 1 -> go to countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> examine soapbar 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> take soapbar 1 from toilet 1 -> inventory -> go to toilet 1 -> move soapbar 1 to toilet 1
```
