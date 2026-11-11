# ALFWorld matched validation flip-behavior audit

Comparison: `beta0_step40 − beta0_step0`.

Matched identity occurrences: `61` / 128 left and 128 right (left coverage 47.7%, right 47.7%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 36 | 41.7% | 0.0 |
| beta0_step40 gain | 13 | 23.1% | 0.0 |
| beta0_step40 loss | 2 | 100.0% | 1.5 |
| both success | 10 | 60.0% | 1.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -6.0164 | [-9.9375, -2.3692] |
| valid_action_rate | -2.040 pp | [-2.704 pp, -1.449 pp] |
| distinct_action_rate | +4.631 pp | [-0.022 pp, +9.421 pp] |
| revisited_action_rate | -4.631 pp | [-9.421 pp, +0.022 pp] |
| consecutive_repeat_rate | -1.325 pp | [-2.724 pp, +0.160 pp] |
| navigation_rate | +11.676 pp | [+6.979 pp, +16.483 pp] |
| observation_rate | -10.950 pp | [-14.196 pp, -7.836 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### beta0_step40 gains

#### 1. `put some remotecontrol on armchair.`

- task family: `place`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.600
- `beta0_step40`: success, 5 turns, revisit=0.000

`beta0_step0` actual actions:

```text
inventory -> go to armchair 1 -> go to armchair 2 -> inventory -> inventory -> examine armchair 2 -> examine armchair 1 -> go to coffeetable 1 -> take remotecontrol 2 from coffeetable 1 -> move remotecontrol 2 to armchair 1 -> look -> look at armchair 1 -> examine coffeetable 1 -> move remotecontrol 2 to armchair 1 -> examine coffeetable 1 -> inventory remotecontrol 2 -> move remotecontrol 2 to coffeetable 1 -> go to armchair 1 -> take creditcard 1 from armchair 1 -> go to coffeetable 1 -> examine remotecontrol 1 -> examine remotecontrol 1 -> go to armchair 1 -> examine armchair 1 -> examine coffeetable 1 -> inventory -> move creditcard 1 to armchair 1 -> look at armchair 1 -> inventory -> take creditcard 1 from armchair 1 -> go to coffeetable 1 -> go to armchair 2 -> examine armchair 2 -> move creditcard 1 to armchair 2 -> inventory -> inventory -> take creditcard 1 from armchair 2 -> move creditcard 1 to armchair 2 -> examine armchair 2 -> look at armchair 2 -> inventory -> take creditcard 1 from armchair 2 -> examine armchair 2 -> inventory -> move creditcard 1 to armchair 2 -> take creditcard 1 from inventory -> inventory -> look at armchair 2 -> take creditcard 1 from armchair 2 -> examine armchair 2
```

`beta0_step40` actual actions:

```text
go to sidetable 1 -> go to coffeetable 1 -> take remotecontrol 1 from coffeetable 1 -> go to armchair 1 -> move remotecontrol 1 to armchair 1
```

#### 2. `clean some tomato and put it in countertop.`

- task family: `clean`
- first differing action: turn 3
- `beta0_step0`: failure, 50 turns, revisit=0.600
- `beta0_step40`: success, 7 turns, revisit=0.000

`beta0_step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> close fridge 1 -> inventory -> open fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> move tomato 1 to countertop 1 -> examine tomato 1 -> look -> move tomato 1 to sinkbasin 1 -> look -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> examine tomato 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> examine fridge 1 -> open cabinet 2 -> go to countertop 1 -> examine cabinet 3 -> go to fridge 1 -> go to fridge 1 -> examine fridge 1 -> go to countertop 1 -> go to fridge 1 -> take potato 1 from fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1
```

`beta0_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 1 from fridge 1 -> go to sinkbasin 1 -> clean tomato 1 with sinkbasin 1 -> go to countertop 1 -> move tomato 1 to countertop 1
```

#### 3. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.660
- `beta0_step40`: success, 7 turns, revisit=0.143

`beta0_step0` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> examine cabinet 7 -> go to countertop 1 -> examine cabinet 1 -> go to cabinet 7 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 7 -> go to cabinet 8 -> go to cabinet 1 -> examine cabinet 7 -> examine cabinet 1 -> go to diningtable 1 -> go to cabinet 7 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> inventory -> go to cabinet 1 -> go to cabinet 7 -> go to cabinet 7 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> examine cabinet 7 -> inventory -> go to cabinet 1 -> go to cabinet 7 -> take ladle 1 from cabinet 7 -> examine cabinet 1 -> go to cabinet 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> inventory -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> examine ladle 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> inventory -> go to sinkbasin 1
```

`beta0_step40` actual actions:

```text
go to diningtable 1 -> take ladle 1 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> examine ladle 1 -> move ladle 1 to diningtable 1
```

#### 4. `put a soapbar in cart.`

- task family: `place`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.600
- `beta0_step40`: success, 11 turns, revisit=0.364

`beta0_step0` actual actions:

```text
inventory -> go to shelf 1 -> take soapbottle 2 from shelf 1 -> examine shelf 2 -> go to shelf 1 -> move soapbottle 2 to cart 1 -> examine shelf 1 -> move soapbottle 2 to shelf 1 -> examine shelf 1 -> take soapbottle 2 from inventory -> go to bathtubbasin 1 -> inventory -> examine bathtubbasin 1 -> take cloth 1 from bathtubbasin 1 -> go to bathtubbasin 1 -> go to cart 1 -> go to bathtubbasin 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> move soapbar 1 to cart 1 -> inventory -> examine cart 1 -> inventory -> examine cart 1 -> go to sinkbasin 1 -> clean cloth 1 with sinkbasin 1 -> go to cart 1 -> inventory -> examine cart 1 -> examine cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> go to shelf 2 -> go to cart 1 -> inventory -> move cloth 1 to cart 1 -> look -> inventory -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> go to shelf 2 -> take soapbar 1 from shelf 2 -> go to cart 1 -> inventory
```

`beta0_step40` actual actions:

```text
go to sinkbasin 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> go to shelf 2 -> take soapbar 1 from shelf 2 -> move soapbar 1 to cart 1 -> inventory -> go to cart 1 -> inventory -> move soapbar 1 to cart 1
```

#### 5. `put a vase in coffeetable.`

- task family: `place`
- first differing action: turn 2
- `beta0_step0`: failure, 50 turns, revisit=0.640
- `beta0_step40`: success, 13 turns, revisit=0.462

`beta0_step0` actual actions:

```text
go to shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to coffeetable 1 -> examine shelf 1 -> inventory -> examine coffeetable 2 -> take creditcard 1 from coffeetable 1 -> examine tvstand 1 -> examine coffeetable 1 -> inventory -> inventory -> inventory -> move creditcard 1 to coffeetable 1 -> inventory -> examine coffeetable 1 -> take vase from shelf 1 -> go to coffeetable 1 -> inventory -> inventory -> go to coffeetable 1 -> go to shelf 1 -> go to coffeetable 1 -> inventory -> go to shelf 1 -> inventory -> examine shelf 1 -> inventory -> take watch 1 from shelf 1 -> go to coffeetable 1 -> inventory -> look -> go to shelf 1 -> move watch 1 to shelf 1 -> go to coffeetable 1 -> inventory -> look -> look -> inventory -> look at coffeetable 1 -> look at shelf 1 -> go to shelf 1 -> inventory -> examine shelf 1 -> go to coffeetable 1 -> inventory -> go to shelf 1 -> examine shelf 1-8 -> go to shelf 2 -> examine tvstand 1
```

`beta0_step40` actual actions:

```text
go to shelf 1 -> go to coffeetable 1 -> go to coffeetable 2 -> inventory -> go to shelf 1 -> inventory -> go to coffeetable 1 -> go to shelf 1 -> go to shelf 2 -> take vase 1 from tvstand 1 -> go to coffeetable 1 -> inventory -> move vase 1 to coffeetable 1
```

#### 6. `clean some spatula and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.500
- `beta0_step40`: success, 16 turns, revisit=0.562

`beta0_step0` actual actions:

```text
go to microwave 1 -> go to cabinet 1 -> open cabinet 1 -> go to garbagecan 1 -> go to diningtable 1 -> go to sinkbasin 1 -> take spatula 2 from diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> inventory -> take spatula 2 from diningtable 1 -> move spatula 2 to diningtable 1 -> go to sinkbasin 1 -> take spatula 2 from sinkbasin 1 -> examine diningtable 1 -> go to sinkbasin 1 -> inventory -> go to cabinet 1 -> examine cabinet 2 -> open cabinet 2 -> take plate 1 from cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to drawer 1 -> open drawer 1 -> go to cabinet 2 -> go to drawer 1 -> go to drawer 2 -> examine cabinet 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 3 -> open drawer 1 -> open drawer 3 -> go to drawer 2 -> go to countertop 1 -> go to drawer 1 -> go to drawer 3 -> go to drawer 2 -> go to drawer 1 -> go to drawer 3 -> go to drawer 4 -> go to drawer 2 -> go to diningtable 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> clean plate 1 with sinkbasin 1 -> go to diningtable 1 -> go to diningtable 1
```

`beta0_step40` actual actions:

```text
go to countertop 1 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 2 -> go to countertop 2 -> take spatula 1 from countertop 2 -> go to sinkbasin 1 -> clean spatula 1 with sinkbasin 1 -> go to diningtable 1 -> move spatula 1 to diningtable 1
```

#### 7. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.680
- `beta0_step40`: success, 18 turns, revisit=0.444

`beta0_step0` actual actions:

```text
go to cabinet 1 -> go to countertop 1 -> take plate 3 from countertop 1 -> inventory -> move plate 3 to countertop 1 -> inventory -> go to countertop 1 -> inventory -> go to countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> go to sinkbasin 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 3 -> go to countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 10 -> go to cabinet 2 -> go to countertop 1 -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 2 -> move plate 3 to countertop 1 -> inventory -> inventory -> inventory -> go to countertop 1 -> inventory -> go to cabinet 1 -> examine cabinet 2 -> go to cabinet 3 -> open cabinet 1
```

`beta0_step40` actual actions:

```text
go to diningtable 1 -> examine diningtable 1 -> go to diningtable 1 -> take plate 2 from diningtable 1 -> go to countertop 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> move plate 2 to countertop 1 -> move plate 2 to countertop 1 -> go to countertop 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> move plate 2 to plate 3 -> inventory -> examine plate 2 -> go to countertop 1 -> move plate 2 to countertop 1
```

#### 8. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.600
- `beta0_step40`: success, 21 turns, revisit=0.333

`beta0_step0` actual actions:

```text
go to cabinet 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> examine toilet 1 -> examine soapbar 1 from toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to sinkbasin 1 -> move soapbar 1 to toilet 1 -> examine soapbar 1 from toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to countertop 1 -> inventory -> examine toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> examine toilet 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> inventory -> go to toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> inventory toilet 1 -> inventory toilet 1 -> inventory -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to countertop 1 -> take soapbar 3 from countertop 1 -> go to toilet 1 -> examine soapbar 3 -> examine soapbar 3 -> move soapbar 3 to toilet 1 -> take soapbar 3 from toilet 1
```

`beta0_step40` actual actions:

```text
go to sinkbasin 1 -> go to sinkbasin 2 -> go to cabinet 1 -> go to toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> go to sinkbasin 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> go to sinkbasin 1 -> move soapbar 1 to toilet 1 -> move soapbar 1 to sinkbasin 1 -> inventory -> inventory -> take soapbar 1 from sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1
```

#### 9. `heat some tomato and put it in diningtable.`

- task family: `heat`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.620
- `beta0_step40`: success, 23 turns, revisit=0.304

`beta0_step0` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> go to fridge 1 -> examine fridge 1 -> go to cabinet 2 -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> heat tomato 3 with microwave 1 -> move tomato 3 to diningtable 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 2 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> inventory -> move tomato 3 to microwave 1 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to diningtable 1 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 2 -> cool tomato 3 with fridge 1 -> move tomato 3 to diningtable 1 -> move tomato 3 to microwave 1 -> check microwave 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1 -> inventory -> move tomato 3 to stoveburner 1 -> move tomato 3 to stoveburner 1 -> examine tomato 3 -> move tomato 3 to fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to stoveburner 1
```

`beta0_step40` actual actions:

```text
go to fridge 1 -> examine fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to stoveburner 1 -> go to stoveburner 2 -> go to stoveburner 4 -> go to countertop 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> <missing> -> open fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> heat tomato 3 with microwave 1 -> go to countertop 1 -> go to diningtable 1 -> move tomato 3 to diningtable 1
```

#### 10. `put a cool apple in garbagecan.`

- task family: `cool`
- first differing action: turn 4
- `beta0_step0`: failure, 50 turns, revisit=0.760
- `beta0_step40`: success, 34 turns, revisit=0.559

`beta0_step0` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to sinkbasin 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> inventory -> inventory -> go to cabinet 1 -> go to garbagecan 1 -> go to fridge 1 -> go to garbagecan 1 -> inventory -> go to fridge 1 -> inventory -> look -> cool lettuce 1 with fridge 1 -> look -> go to garbagecan 1 -> examine countertop 1 -> go to cabinet 1
```

`beta0_step40` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to countertop 2 -> take apple 1 from countertop 2 -> go to garbagecan 1 -> move apple 1 to garbagecan 1 -> inventory -> take apple 1 from garbagecan 1 -> examine apple 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> inventory fridge 1 -> go to fridge 1 -> inventory fridge 1 -> go to countertop 1 -> inventory -> move apple 1 to countertop 1 -> take apple 1 from countertop 1 -> go to garbagecan 1 -> move apple 1 to countertop 1 -> go to countertop 1 -> move apple 1 to window 1 -> move apple 1 to garbagecan 1 -> inventory -> inventory -> go to countertop 1 -> move apple 1 to garbagecan 1 -> examine apple 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to fridge 1 -> go to garbagecan 1 -> move apple 1 to garbagecan 1
```

#### 11. `put two toiletpaper in toilet.`

- task family: `two`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.580
- `beta0_step40`: success, 44 turns, revisit=0.682

`beta0_step0` actual actions:

```text
go to toilet 1 -> go to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to cabinet 1 -> open cabinet 1 -> move toiletpaper 4 to toilet 1 -> go to cabinet 1 -> go to cabinet 1 -> move toiletpaper 4 to toilet 1 -> examine toiletpaper 4 -> go to cabinet 4 -> go to toilet 1 -> move toiletpaper 4 to toilet 1 -> examine toilet 1 -> take toiletpaper 5 from toilet 1 -> inventory -> take toiletpaper 4 from toilet 1 -> inventory -> go to toiletpaperhanger 1 -> inventory -> go to toilet 1 -> move toiletpaper 4 to toiletpaperhanger 1 -> inventory -> examine toiletpaper 4 -> move toiletpaper 4 to toilet 1 -> inventory -> inventory -> take toiletpaper 1 from toiletpaperhanger 1 -> take toiletpaper 2 from toiletpaperhanger 1 -> inventory -> take toiletpaper 4 from toilet 1 -> inventory -> examine toilet 1 -> move toiletpaper 4 to toilet 1 -> inventory -> inventory -> take toiletpaper 5 from cabinet 1 -> inventory -> go to cabinet 1 -> take toiletpaper 3 from cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 4 -> inventory -> go to cabinet 1
```

`beta0_step40` actual actions:

```text
go to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> move toiletpaper 4 to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> take toiletpaper 4 from toiletpaperhanger 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to cabinet 1 -> open cabinet 1 -> move toiletpaper 2 to toilet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to toilet 1 -> inventory -> move toiletpaper 4 to toiletpaperhanger 1 -> move to toilet 1 -> examine toilet 1 -> move toiletpaper 4 to countertop 1 -> examine toilet 1 -> move toiletpaper 4 to toilet 1 -> go to toiletpaperhanger 1 -> go to toiletpaperhanger 1 -> go to cabinet 1 -> go to toilet 1 -> go to cabinet 1 -> take toiletpaper 2 from cabinet 1 -> go to toilet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 4 -> go to cabinet 4 -> open cabinet 1 -> inventory -> go to toilet 1 -> move toiletpaper 2 to toilet 1
```

#### 12. `cool some pan and put it in stoveburner.`

- task family: `cool`
- first differing action: turn 1
- `beta0_step0`: failure, 50 turns, revisit=0.640
- `beta0_step40`: success, 46 turns, revisit=0.630

`beta0_step0` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> examine cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> open cabinet 4 -> go to cabinet 3 -> go to cabinet 4 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 2 -> inventory -> go to cabinet 10 -> inventory -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to fridge 1 -> examine fridge 1 -> open fridge 1 -> examine countertop 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to fridge 1 -> inventory -> go to drawer 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2
```

`beta0_step40` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> inventory -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to stoveburner 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to stoveburner 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to stoveburner 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> inventory -> go to cabinet 1 -> go to stoveburner 1 -> take pan 1 from stoveburner 1 -> go to sinkbasin 1 -> clean pan 1 with sinkbasin 1 -> use towel to dry pan 1 -> use fridge 1 to cool pan 1 -> go to fridge 1 -> close fridge 1 -> examine pan 1 -> cool pan 1 with fridge 1
```

### beta0_step40 losses

#### 1. `put two toiletpaper in drawer.`

- task family: `two`
- first differing action: turn 3
- `beta0_step0`: success, 29 turns, revisit=0.448
- `beta0_step40`: failure, 50 turns, revisit=0.720

`beta0_step0` actual actions:

```text
go to toiletpaperhanger 1 -> go to toilet 1 -> take toiletpaper 1 from toilet 1 -> go to toiletpaperhanger 1 -> go to drawer 1 -> open drawer 1 -> go to toiletpaperhanger 1 -> examine toiletpaperhanger 2 -> go to drawer 1 -> move toiletpaper 1 to drawer 1 -> inventory -> take toiletpaper 1 from drawer 1 -> move toiletpaper 1 to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to toiletpaperhanger 1 -> inventory -> examine countertop 1 -> go to toiletpaperhanger 1 -> inventory -> go to drawer 1 -> inventory -> go to drawer 2 -> go to drawer 3 -> open drawer 3 -> go to toilet 1 -> take toiletpaper 2 from toilet 1 -> go to drawer 1 -> move toiletpaper 2 to drawer 1
```

`beta0_step40` actual actions:

```text
go to toiletpaperhanger 1 -> go to toilet 1 -> go to toilet 1 -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 and take toiletpaper 1 and put it in drawer 2 -> inventory -> go to toilet 1 -> take toiletpaper 1 from toilet 1 -> go to drawer 2 -> move toiletpaper 1 to drawer 2 -> go to drawer 1 -> go to drawer 3 -> open drawer 2 -> open drawer 3 -> go to drawer 1 -> go to toiletpaperhanger 1 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 2 -> close drawer 2 -> go to drawer 1 -> go to toiletpaperhanger 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 3 -> inventory -> go to toiletpaperhanger 1 -> inventory -> examine toiletpaperhanger 2 -> go to drawer 1 -> go to drawer 2 -> go to drawer 1 -> go to drawer 1 -> go to drawer 2
```

#### 2. `put some tomato on microwave.`

- task family: `place`
- first differing action: turn 2
- `beta0_step0`: success, 33 turns, revisit=0.515
- `beta0_step40`: failure, 50 turns, revisit=0.660

`beta0_step0` actual actions:

```text
go to cabinet 1 -> go to cabinet 10 -> open cabinet 1 -> inventory -> examine countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> open fridge 1 -> take tomato 3 from fridge 1 -> move tomato 3 to microwave 1 -> move tomato 3 to countertop 1 -> move tomato 3 to microwave 1 -> inventory -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> move tomato 3 to countertop 1 -> examine tomato 3 -> move tomato 3 to microwave 1 -> move tomato 3 to microwave 1 -> inventory -> look at microwave 1 -> go to microwave 1 -> look -> go to cabinet 1 -> inventory -> go to microwave 1 -> move tomato 3 to microwave 1
```

`beta0_step40` actual actions:

```text
go to cabinet 1 -> inventory -> examine cabinet 1 -> go to stoveburner 1 -> go to countertop 1 -> go to cabinet 1 -> go to microwave 1 -> go to cabinet 2 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> examine countertop 1 -> examine countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to garbagecan 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to microwave 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take tomato 4 from countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to fridge 1 -> take tomato 3 from fridge 1 -> go to microwave 1 -> open microwave 1 -> heat tomato 3 with microwave 1 -> close microwave 1 -> inventory -> heat tomato 3 with microwave 1 -> go to countertop 1
```
