# ALFWorld matched validation flip-behavior audit

Comparison: `seed1 LexiFlux step50 − seed1 LexiFlux step0`.

Matched identity occurrences: `67` / 128 left and 128 right (left coverage 52.3%, right 52.3%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 29 | 55.2% | 1.0 |
| seed1 LexiFlux step50 gain | 23 | 39.1% | 0.0 |
| seed1 LexiFlux step50 loss | 0 | NA | NA |
| both success | 15 | 46.7% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -14.2090 | [-19.0149, -9.4998] |
| valid_action_rate | -0.030 pp | [-0.091 pp, +0.000 pp] |
| distinct_action_rate | +15.419 pp | [+9.291 pp, +21.632 pp] |
| revisited_action_rate | -15.419 pp | [-21.632 pp, -9.291 pp] |
| consecutive_repeat_rate | -2.509 pp | [-3.802 pp, -1.287 pp] |
| navigation_rate | +7.870 pp | [+3.709 pp, +12.212 pp] |
| observation_rate | -12.895 pp | [-16.662 pp, -9.311 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed1 LexiFlux step50 gains

#### 1. `put a candle in toilet.`

- task family: `place`
- first differing action: turn 3
- `seed1 LexiFlux step0`: failure, 50 turns, revisit=0.680
- `seed1 LexiFlux step50`: success, 4 turns, revisit=0.000

`seed1 LexiFlux step0` actual actions:

```text
go to countertop 1 -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> move candle 3 to countertop 1 -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> inventory -> examine countertop 1 -> move candle 3 to countertop 1 -> inventory -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> examine candle 3 -> move candle 3 to countertop 1 -> take candle 3 from toilet 1 -> take candle 3 from countertop 1 -> move candle 3 to toilet 1 -> move candle 3 to sinkbasin 1 -> inventory -> examine candle 3 -> move candle 3 to toilet 1 -> examine candle 3 -> move candle 3 to countertop 1 -> inventory -> take candle 3 from countertop 1 -> look at toilet 1 -> move candle 3 to countertop 1 -> examine toilet 1 -> take candle 3 from countertop 1 -> examine toilet 1 -> move candle 3 to countertop 1 -> inventory -> go to toilet 1 -> take spraybottle 1 from toilet 1 -> move spraybottle 1 to toilet 1 -> inventory -> take spraybottle 1 from toilet 1 -> move spraybottle 1 to toilet 1 -> inventory -> go to sinkbasin 1 -> go to toilet 1 -> inventory -> take spraybottle 1 from toilet 1 -> look -> inventory -> move spraybottle 1 to toilet 1 -> take spraybottle 1 from toilet 1 -> examine toilet 1 -> inventory -> inventory
```

`seed1 LexiFlux step50` actual actions:

```text
go to countertop 1 -> take candle 3 from countertop 1 -> go to toilet 1 -> move candle 3 to toilet 1
```

#### 2. `put some book on sidetable.`

- task family: `place`
- first differing action: turn 2
- `seed1 LexiFlux step0`: failure, 50 turns, revisit=0.580
- `seed1 LexiFlux step50`: success, 5 turns, revisit=0.000

`seed1 LexiFlux step0` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> examine sidetable 2 -> go to drawer 4 -> examine drawer 4 -> go to sidetable 1 -> go to drawer 4 -> go to sidetable 1 -> go to sidetable 2 -> go to drawer 1 -> examine drawer 1 -> open drawer 1 -> go to sidetable 1 -> inventory -> go to sidetable 2 -> examine sidetable 2 -> go to sidetable 1 -> go to sidetable 2 -> go to sidetable 1 -> go to sidetable 2 -> examine drawer 4 -> inventory drawer 4 -> go to sidetable 1 -> inventory -> go to diningtable 1 -> go to diningtable 1 -> put book 3 on sidetable 1 -> go to diningtable 1 -> go to sidetable 1 -> go to sidetable 2 -> go to sidetable 3 -> go to sidetable 3 -> look at sidetable 1 -> look at sidetable 2 -> inventory -> go to drawer 1 -> take cellphone 1 from drawer 1 -> go to sidetable 1 -> inventory sidetable 1 -> go to drawer 1 -> examine drawer 2 -> look -> look at sidetable 1 -> look at sidetable 2 -> go to sidetable 2 -> look at sidetable 2 -> move cellphone 1 to sidetable 2 -> look at sidetable 2 -> examine sidetable 2 -> take cellphone 1 from sidetable 2
```

`seed1 LexiFlux step50` actual actions:

```text
go to sidetable 1 -> go to diningtable 1 -> take book 3 from diningtable 1 -> go to sidetable 2 -> move book 3 to sidetable 2
```

#### 3. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `seed1 LexiFlux step0`: failure, 50 turns, revisit=0.500
- `seed1 LexiFlux step50`: success, 6 turns, revisit=0.167

`seed1 LexiFlux step0` actual actions:

```text
go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> take bowl 1 from cabinet 1 -> go to sinkbasin 1 -> clean bowl 1 with sinkbasin 1 -> move bowl 1 to countertop 1 -> look -> clean bowl 1 with sinkbasin 1 -> move bowl 1 to countertop 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> inventory -> examine cabinet 5 -> examine cabinet 5 -> move bowl 1 to cabinet 2 -> open cabinet 5 -> take saltshaker 2 from cabinet 5 -> go to sinkbasin 1 -> go to countertop 1 -> examine saltshaker 2 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine ladle 1 -> go to sinkbasin 1 -> go to countertop 1 -> move soapbottle 2 to ladle 1 -> examine ladle 1 -> move soapbottle 2 to countertop 1 -> examine countertop 1 -> examine saltshaker 2 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> look at countertop 1 -> go to sinkbasin 1
```

`seed1 LexiFlux step50` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

### seed1 LexiFlux step50 losses

No trajectories in this flip class.
