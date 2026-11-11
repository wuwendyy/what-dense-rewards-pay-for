# ALFWorld matched validation flip-behavior audit

Comparison: `seed1-step25 − seed1-step20`.

Matched identity occurrences: `56` / 128 left and 128 right (left coverage 43.8%, right 43.8%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 31 | 67.7% | 1.0 |
| seed1-step25 gain | 2 | 100.0% | 2.5 |
| seed1-step25 loss | 7 | 71.4% | 2.0 |
| both success | 16 | 62.5% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | +1.3214 | [-1.8846, +4.7222] |
| valid_action_rate | -0.008 pp | [-0.286 pp, +0.341 pp] |
| distinct_action_rate | +0.900 pp | [-4.952 pp, +6.536 pp] |
| revisited_action_rate | -0.900 pp | [-6.536 pp, +4.952 pp] |
| consecutive_repeat_rate | -0.574 pp | [-2.168 pp, +1.044 pp] |
| navigation_rate | +1.278 pp | [-2.946 pp, +5.650 pp] |
| observation_rate | -1.134 pp | [-4.061 pp, +1.755 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### seed1-step25 gains

#### 1. `put a clean ladle in countertop.`

- task family: `clean`
- first differing action: turn 3
- `seed1-step20`: failure, 50 turns, revisit=0.680
- `seed1-step25`: success, 28 turns, revisit=0.321

`seed1-step20` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> open cabinet 3 -> go to countertop 1 -> go to cabinet 4 -> go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> go to fridge 1 -> inventory -> go to countertop 1 -> inventory -> examine countertop 1 -> go to cabinet 1 -> go to drawer 1 -> go to countertop 1 -> take apple 1 from countertop 1 -> go to drawer 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 10
```

`seed1-step25` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 3 -> open cabinet 2 -> go to cabinet 1 -> go to drawer 1 -> go to drawer 1 -> go to drawer 1 -> open drawer 1 -> examine drawer 2 -> go to cabinet 1 -> go to fridge 1 -> go to drawer 1 -> go to cabinet 1 -> go to cabinet 10 -> open cabinet 10 -> go to cabinet 2 -> go to cabinet 3 -> go to countertop 3 -> take ladle 1 from countertop 3 -> examine ladle 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

#### 2. `put a cool tomato in countertop.`

- task family: `cool`
- first differing action: turn 4
- `seed1-step20`: failure, 50 turns, revisit=0.580
- `seed1-step25`: success, 28 turns, revisit=0.357

`seed1-step20` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> take tomato 2 from fridge 1 -> look at countertop 1 -> look at countertop 1 -> inventory -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 10 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to fridge 2 -> go to cabinet 1 -> go to countertop 2 -> inventory -> examine countertop 2 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 3 -> go to fridge 1 -> take potato 2 from fridge 1 -> go to fridge 2 -> go to countertop 1 -> move potato 2 to countertop 1 -> examine countertop 1 -> take potato 2 from countertop 1 -> go to fridge 1 -> cool potato 2 with fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> examine cabinet 2
```

`seed1-step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to drawer 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 10 -> open cabinet 10 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 2 -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to countertop 2 -> take tomato 1 from countertop 2 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> move tomato 1 to countertop 2 -> look tomato 1 -> go to countertop 3 -> move tomato 1 to countertop 3
```

### seed1-step25 losses

#### 1. `put some box on dresser.`

- task family: `place`
- first differing action: turn 1
- `seed1-step20`: success, 5 turns, revisit=0.000
- `seed1-step25`: failure, 50 turns, revisit=0.700

`seed1-step20` actual actions:

```text
inventory -> go to sofa 1 -> take box 3 from sofa 1 -> go to dresser 1 -> move box 3 to dresser 1
```

`seed1-step25` actual actions:

```text
go to drawer 1 -> go to drawer 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 3 -> open drawer 3 -> go to drawer 4 -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to drawer 1 -> inventory -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to drawer 1 -> examine drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to drawer 1 -> examine drawer 2 -> examine sidetable 1 -> <missing> -> go to dresser 1 -> go to sofa 1 -> go to drawer 1 -> go to drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to drawer 2 -> go to dresser 2 -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> inventory -> go to dresser 1 -> inventory -> inventory -> examine dresser 1 -> go to drawer 1 -> inventory -> go to drawer 1 -> go to drawer 1
```

#### 2. `put some egg on microwave.`

- task family: `place`
- first differing action: turn 3
- `seed1-step20`: success, 9 turns, revisit=0.000
- `seed1-step25`: failure, 50 turns, revisit=0.720

`seed1-step20` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> open cabinet 2 -> go to sinkbasin 1 -> take egg 2 from sinkbasin 1 -> go to microwave 1 -> open microwave 1 -> move egg 2 to microwave 1
```

`seed1-step25` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to diningtable 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to stoveburners 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> take plate 1 from cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to diningtable 1 -> go to fridge 1 -> go to countertop 1 -> go to microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to microwave 1 -> heat plate 1 with microwave 1 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1
```

#### 3. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 2
- `seed1-step20`: success, 9 turns, revisit=0.111
- `seed1-step25`: failure, 50 turns, revisit=0.560

`seed1-step20` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> examine tomato 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

`seed1-step25` actual actions:

```text
go to fridge 1 -> examine fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to garbagecan 1 -> go to stoveburner 1 -> go to fridge 1 -> open fridge 1 -> go to sinkbasin 1 -> take tomato 1 from fridge 1 -> go to countertop 1 -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to countertop 1 -> move tomato 1 to countertop 1 -> examine countertop 1 -> take soapbottle 1 from countertop 1 -> move tomato 1 to sinkbasin 1 -> go to faucet 1 -> go to faucet 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> move tomato 1 to countertop 1 -> examine countertop 1 -> examine countertop 1 -> move soapbottle 1 to countertop 1 -> take tomato 1 from countertop 1 -> go to sinkbasin 1 -> move tomato 1 to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> take tomato 1 from sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> move tomato 1 to countertop 1 -> move tomato 1 to countertop 1 -> move tomato 1 to sinkbasin 1 -> go to countertop 1 -> go to countertop 1
```
