# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux_step50 − beta0_step50`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 54 | 51.9% | 1.0 |
| lexiflux_step50 gain | 31 | 41.9% | 0.0 |
| lexiflux_step50 loss | 4 | 50.0% | 1.0 |
| both success | 39 | 48.7% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -6.9531 | [-10.3209, -3.5920] |
| protocol_valid_rate (legacy `audit_action_valid`) | +2.865 pp | [+2.369 pp, +3.367 pp] |
| distinct_action_rate | +3.794 pp | [-0.778 pp, +8.475 pp] |
| revisited_action_rate | -3.794 pp | [-8.475 pp, +0.778 pp] |
| consecutive_repeat_rate | +0.655 pp | [-0.388 pp, +1.719 pp] |
| navigation_rate | +9.305 pp | [+6.655 pp, +11.933 pp] |
| observation_rate | -8.743 pp | [-10.852 pp, -6.628 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

`audit_action_valid` is a historical framework name: it checks output tags/protocol and rejects Chinese characters; it does **not** check whether the projected action belongs to the advertised admissible set. The independent fixed50 audit gives true action-in-set rates `.8330` for LexiFlux and `.8443` for beta0.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### lexiflux_step50 gains

#### 1. `put a candle in toilet.`

- task family: `place`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.640
- `lexiflux_step50`: success, 4 turns, revisit=0.000

`beta0_step50` actual actions:

```text
go to bathtubbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to toilet 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to toilet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 2 -> go to toilet 1 -> <missing> -> inventory -> go to cabinet 1 -> go to toilet 1 -> examine toilet 1 -> go to cabinet 1 -> inventory -> look at toilet 1 -> go to toilet 1 -> take spraybottle 1 from toilet 1 -> go to cabinet 1 -> go to toilet 1 -> go to cabinet 2 -> move spraybottle 1 to cabinet 2 -> look at toilet 1 -> inventory -> go to cabinet 1 -> take soapbar 1 from cabinet 1 -> go to toilet 1 -> move soapbar 1 to countertop 1 -> inventory -> look -> go to cabinet 1 -> move soapbar 1 to countertop 1 -> go to toilet 1 -> inventory -> look -> inventory -> move soapbar 1 to toilet 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> go to toilet 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to toilet 1
```

`lexiflux_step50` actual actions:

```text
go to countertop 1 -> take candle 3 from countertop 1 -> go to toilet 1 -> move candle 3 to toilet 1
```

#### 2. `put some mug on dresser.`

- task family: `place`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.640
- `lexiflux_step50`: success, 5 turns, revisit=0.000

`beta0_step50` actual actions:

```text
go to sidetable 1 -> go to countertop 1 -> go to dresser 1 -> go to dresser 1 -> inventory -> take television 1 from dresser 1 -> inventory -> examine dresser 1 -> look -> go to countertop 1 -> go to dresser 1 -> go to countertop 1 -> examine countertop 1 -> examine countertop 1 -> go to dresser 1 -> look at countertop 1 -> examine dresser 1 -> look at countertop 1 -> look at countertop 1 -> go to countertop 1 -> examine countertop 1 -> look -> look -> go to dresser 1 -> go to countertop 1 -> go to dresser 1 -> go to countertop 1 -> take book 1 from countertop 1 -> move book 1 to countertop 1 -> take bowl 1 from countertop 1 -> move bowl 1 to countertop 1 -> take bowl 1 from countertop 1 -> move bowl 1 to dresser 1 -> go to dresser 1 -> examine dresser 1 -> go to countertop 1 -> examine countertop 1 -> move bowl 1 to countertop 1 -> go to dresser 1 -> take mug 1 from countertop 1 -> go to dresser 1 -> inventory -> inventory -> take mug 1 from dresser 1 -> examine dresser 1 -> go to diningtable 1 -> go to dresser 1 -> go to diningtable 1 -> take mug 1 from diningtable 1 -> go to dresser 1
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> take mug 1 from diningtable 1 -> go to dresser 1 -> examine dresser 1 -> move mug 1 to dresser 1
```

#### 3. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 3
- `beta0_step50`: failure, 50 turns, revisit=0.660
- `lexiflux_step50`: success, 6 turns, revisit=0.000

`beta0_step50` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> go to countertop 1 -> move plate 2 to countertop 1 -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to cabinet 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> take plate 3 from countertop 1 -> go to cabinet 1 -> move plate 3 to countertop 1 -> move plate 3 to countertop 1 -> examine plate 3 -> examine countertop 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to cabinet 2 -> move plate 3 to cabinet 1 -> take plate 3 from cabinet 1 -> go to countertop 1 -> move plate 3 to countertop 1 -> inventory -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> move plate 2 to countertop 2 -> examine countertop 1 -> inventory -> take plate 3 from countertop 1 -> move plate 3 to sinkbasin 1 -> move plate 3 to countertop 1 -> inventory -> inventory -> examine countertop 1 -> take plate 2 from countertop 1 -> move plate 2 to countertop 2 -> examine plate 2 -> go to countertop 1 -> inventory -> move plate 2 to countertop 1 -> inventory -> take plate 3 from countertop 1 -> inventory
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> move plate 2 to countertop 1
```

#### 4. `clean some ladle and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.520
- `lexiflux_step50`: success, 6 turns, revisit=0.167

`beta0_step50` actual actions:

```text
go to cabinet 1 -> open cabinet 2 -> open drawer 1 -> go to sinkbasin 1 -> examine cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> take dishsponge 1 from cabinet 1 -> go to diningtable 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> move dishsponge 1 to diningtable 1 -> inventory -> move dishsponge 1 to diningtable 1 -> clean dishsponge 1 with sinkbasin 1 -> move dishsponge 1 to diningtable 1 -> inventory -> clean dishsponge 1 with sinkbasin 1 -> move dishsponge 1 to sinkbasin 1 -> take dishsponge 1 from sinkbasin 1 -> move dishsponge 1 to diningtable 1 -> clean dishsponge 1 with sinkbasin 1 -> move dishsponge 1 to diningtable 1 -> inventory -> clean ladle 1 with sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to countertop 2 -> move ladle 1 to diningtable 1 -> examine countertop 2 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to countertop 2 -> move ladle 1 to countertop 2 -> move ladle 1 to diningtable 1 -> inventory -> look at diningtable 1 -> move dishsponge 1 to countertop 2 -> take ladle 1 from countertop 2 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> move ladle 1 to diningtable 1 -> inventory
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> take ladle 2 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 2 with sinkbasin 1 -> go to diningtable 1 -> move ladle 2 to diningtable 1
```

#### 5. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.620
- `lexiflux_step50`: success, 6 turns, revisit=0.167

`beta0_step50` actual actions:

```text
go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> take bowl 1 from cabinet 1 -> examine cabinet 1 -> inventory -> go to sinkbasin 1 -> clean bowl 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1 -> go to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> look -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> go to countertop 1 -> examine ladle 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> go to countertop 2 -> go to countertop 1 -> go to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> inventory -> go to countertop 1 -> move bowl 1 to countertop 1 -> take ladle 1 from countertop 1 -> examine ladle 1 -> go to countertop 2 -> move ladle 1 to countertop 2 -> inventory -> examine countertop 2 -> go to sinkbasin 1 -> take ladle 1 from countertop 2 -> take ladle 1 from countertop 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to countertop 1 -> go to countertop 2 -> take ladle 1 from countertop 2 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> move ladle 1 to countertop 1 -> inventory -> move ladle 1 to sinkbasin 1 -> take ladle 1 from sinkbasin 1
```

`lexiflux_step50` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

#### 6. `put some tissuebox on toilet.`

- task family: `place`
- first differing action: turn 3
- `beta0_step50`: failure, 50 turns, revisit=0.660
- `lexiflux_step50`: success, 7 turns, revisit=0.000

`beta0_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> take tissuebox 1 from drawer 2 -> move tissuebox 1 to drawer 2 -> go to toilet 1 -> take tissuebox 1 from drawer 2 -> take tissuebox 1 from drawer 2 -> inventory -> examine toilet 1 -> go to countertop 1 -> take tissuebox 3 from countertop 1 -> move tissuebox 3 to toilet 1 -> examine tissuebox 3 -> go to toilet 1 -> go to countertop 1 -> move tissuebox 3 to countertop 1 -> go to toilet 1 -> take tissuebox 3 from countertop 1 -> take tissuebox 3 from countertop 1 -> take tissuebox 3 from countertop 1 -> take tissuebox 1 from toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 1 -> go to toilet 1 -> go to drawer 1 -> go to countertop 1 -> take tissuebox 3 from countertop 1 -> move tissuebox 3 to toilet 1 -> examine tissuebox 3 -> move tissuebox 3 to countertop 1 -> go to toilet 1 -> go to countertop 1 -> go to toilet 1 -> go to countertop 1 -> take tissuebox 3 from countertop 1 -> move tissuebox 3 to toilet 1 -> move tissuebox 3 to toilet 1 -> inventory -> move tissuebox 3 to countertop 1 -> examine countertop 1 -> go to toilet 1 -> take tissuebox 3 from countertop 1 -> inventory -> take tissuebox 3 from inventory -> go to countertop 1 -> take tissuebox 3 from inventory -> examine toilet 1
```

`lexiflux_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to toilet paper holder 1 -> go to countertop 1 -> take tissuebox 3 from countertop 1 -> go to toilet 1 -> move tissuebox 3 to toilet 1
```

#### 7. `put some tissuebox on toilet.`

- task family: `place`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.620
- `lexiflux_step50`: success, 7 turns, revisit=0.000

`beta0_step50` actual actions:

```text
go to countertop 1 -> take tissuebox 3 from countertop 1 -> move tissuebox 3 to toilet 1 -> examine tissuebox 3 -> go to countertop 1 -> move tissuebox 3 to toilet 1 -> examine countertop 1 -> move tissuebox 3 to toilet 1 -> examine tissuebox 3 -> go to toilet 1 -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to toilet 1 -> go to drawer 2 -> go to toilet 1 -> go to drawer 2 -> move tissuebox 3 to toilet 1 -> move tissuebox 3 to toilet 1 -> open drawer 2 -> open drawer 6 -> go to toilet 1 -> go to drawer 1 -> go to countertop 1 -> go to toilet 1 -> go to drawer 1 -> go to drawer 2 -> move tissuebox 3 to toilet 1 -> close drawer 2 -> open drawer 2 -> move tissuebox 3 to toilet 1 -> inventory -> move tissuebox 3 to toilet 1 -> look -> move tissuebox 3 to drawer 2 -> take tissuebox 3 from drawer 2 -> move tissuebox 3 to toilet 1 -> examine tissuebox 3 -> examine drawer 2 -> move tissuebox 3 to toilet 1 -> move tissuebox 3 to drawer 2 -> take tissuebox 3 from drawer 2 -> go to drawer 6 -> close drawer 6 -> go to toilet 1 -> go to drawer 1 -> go to drawer 1 -> go to countertop 1 -> go to drawer 1
```

`lexiflux_step50` actual actions:

```text
go to garbagecan 1 -> go to drawer 1 -> open drawer 1 -> go to countertop 1 -> take tissuebox 3 from countertop 1 -> go to toilet 1 -> move tissuebox 3 to toilet 1
```

#### 8. `put a clean fork in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.580
- `lexiflux_step50`: success, 7 turns, revisit=0.000

`beta0_step50` actual actions:

```text
go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> take fork from fridge 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take bread 1 from countertop 1 -> move bread 1 to countertop 1 -> take knife 2 from countertop 1 -> go to diningtable 1 -> examine diningtable 1 -> move knife 2 to diningtable 1 -> go to countertop 1 -> take bread 1 from countertop 1 -> inventory -> inventory -> move bread 1 to countertop 1 -> take bread 1 from countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to diningtable 1 -> move bread 1 to diningtable 1 -> take fork 1 from diningtable 1 -> go to countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> look -> move fork 1 to countertop 1 -> examine countertop 1 -> take fork 1 from countertop 1 -> examine countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> examine countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> inventory
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> examine diningtable 1 -> take fork 1 from diningtable 1 -> go to sinkbasin 1 -> clean fork 1 with sinkbasin 1 -> go to countertop 1 -> move fork 1 to countertop 1
```

#### 9. `cool some apple and put it in microwave.`

- task family: `cool`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.720
- `lexiflux_step50`: success, 7 turns, revisit=0.000

`beta0_step50` actual actions:

```text
go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> take bowl 1 from fridge 1 -> go to cabinet 1 -> go to cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 1 -> look fridge 1 -> go to cabinet 3 -> go to countertop 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to countertop 2 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> move bowl 1 to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> take apple 1 from diningtable 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to microwave 1 -> open microwave 1 -> move apple 1 to microwave 1
```

#### 10. `put some box on dresser.`

- task family: `place`
- first differing action: turn 2
- `beta0_step50`: failure, 50 turns, revisit=0.600
- `lexiflux_step50`: success, 7 turns, revisit=0.143

`beta0_step50` actual actions:

```text
go to drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 3 -> open drawer 3 -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> go to dresser 1 -> inventory -> go to drawer 1 -> go to drawer 1 -> go to dresser 1 -> inventory -> go to drawer 1 -> go to drawer 1 -> go to wardrobe 1 -> go to drawer 10 -> open drawer 10 -> inventory -> go to drawer 1 -> go to dresser 1 -> go to drawer 1 -> go to drawer 1 -> go to drawer 1 -> examine drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to drawer 1 -> inventory -> go to dresser 1 -> inventory -> go to garbagecan 1 -> go to garbagecan 1 -> examine drawer 1 -> go to dresser 1 -> inventory -> take box from inventory -> look at dresser 1 -> take box from inventory -> go to dresser 1 -> examine dresser 1 -> inventory -> take book 1 from dresser 1 -> move book 1 to dresser 1 -> take book 1 from dresser 1 -> move book 1 to garbagecan 1 -> go to drawer 1 -> move book 1 to drawer 1 -> go to sidetable 1
```

`lexiflux_step50` actual actions:

```text
go to drawer 1 -> go to drawer 1 -> go to sidetable 1 -> go to sidetable 2 -> take box 2 from sidetable 2 -> go to dresser 1 -> move box 2 to dresser 1
```

#### 11. `put two spraybottle in garbagecan.`

- task family: `two`
- first differing action: turn 4
- `beta0_step50`: failure, 50 turns, revisit=0.560
- `lexiflux_step50`: success, 9 turns, revisit=0.222

`beta0_step50` actual actions:

```text
go to drawer 1 -> go to sidetable 1 -> take spraybottle 1 from sidetable 1 -> go to sidetable 1 -> go to sidetable 1 -> go to garbagecan 1 -> examine spraybottle 1 -> go to garbagecan 2 -> examine garbagecan 1 -> go to toilet 1 -> move spraybottle 1 to toilet 1 -> go to garbagecan 1 -> examine garbagecan 1 -> go to toilet 1 -> take spraybottle 1 from toilet 1 -> go to garbagecan 1 -> move spraybottle 1 to garbagecan 1 -> examine garbagecan 1 -> take spraybottle 2 from garbagecan 1 -> go to garbagecan 1 -> inventory -> inventory -> go to garbagecan 1 -> go to bathtubbasin 1 -> inventory -> go to garbagecan 1 -> take spraybottle 1 from garbagecan 1 -> go to garbagecan 1 -> go to bathtubbasin 1 -> inventory -> go to garbagecan 1 -> examine garbagecan 1 -> move spraybottle 1 to garbagecan 1 -> take spraybottle 1 from garbagecan 1 -> move spraybottle 2 to garbagecan 1 -> move spraybottle 2 to garbagecan 1 -> inventory -> inventory -> go to garbagecan 1 -> move spraybottle 1 to garbagecan 1 -> go to bathtubbasin 1 -> inventory -> take spraybottle 1 from bathtubbasin 1 -> examine bathtubbasin 1 -> go to sinkbasin 1 -> go to drawer 1 -> take toiletpaper 1 from drawer 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> examine toiletpaper 1
```

`lexiflux_step50` actual actions:

```text
go to drawer 1 -> go to sidetable 1 -> take spraybottle 1 from sidetable 1 -> go to garbagecan 1 -> move spraybottle 1 to garbagecan 1 -> go to sidetable 1 -> take spraybottle 2 from sidetable 1 -> go to garbagecan 1 -> move spraybottle 2 to garbagecan 1
```

#### 12. `put two spraybottle in toilet.`

- task family: `two`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.720
- `lexiflux_step50`: success, 9 turns, revisit=0.222

`beta0_step50` actual actions:

```text
inventory -> go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to toilet 1 -> move spraybottle 2 to toilet 1 -> go to toilet 1 -> go to shelf 1 -> inventory -> examine shelf 1 -> go to toilet 1 -> take spraybottle 2 from toilet 1 -> go to shelf 1 -> move spraybottle 2 to toilet 1 -> examine shelf 1 -> move spraybottle 2 to toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> inventory -> examine shelf 1 -> move spraybottle 2 to shelf 1 -> go to shelf 2 -> take spraybottle 1 from shelf 2 -> go to shelf 1 -> go to shelf 1 -> go to toilet 1 -> examine spraybottle 1 -> go to shelf 1 -> move spraybottle 1 to shelf 1 -> take spraybottle 2 from shelf 1 -> move spraybottle 2 to toilet 1 -> move spraybottle 2 to shelf 1 -> inventory -> take spraybottle 2 from shelf 1 -> go to toilet 1 -> move spraybottle 2 to toilet 1 -> examine toilet 1 -> take spraybottle 2 from toilet 1 -> take spraybottle 2 from toilet 1 -> go to shelf 1 -> examine toilet 1 -> move spraybottle 2 to toilet 1 -> examine spraybottle 2 -> move spraybottle 2 to shelf 1 -> take spraybottle 2 from shelf 1 -> move spraybottle 2 to toilet 1 -> move spraybottle 2 to toilet 1 -> move spraybottle 2 to shelf 1 -> take spraybottle 2 from shelf 1 -> inventory -> go to shelf 2
```

`lexiflux_step50` actual actions:

```text
go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from shelf 1 -> go to shelf 2 -> take spraybottle 1 from shelf 2 -> go to toilet 1 -> move spraybottle 1 to toilet 1
```

#### 13. `put a candle in toilet.`

- task family: `place`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.520
- `lexiflux_step50`: success, 10 turns, revisit=0.400

`beta0_step50` actual actions:

```text
go to toilet 1 -> inventory -> take spraybottle 1 from toilet 1 -> look -> inventory -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to toilet 1 -> inventory -> move spraybottle 1 to toilet 1 -> examine toilet 1 -> take spraybottle 1 from toilet 1 -> examine spraybottle 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to toilet 1 -> go to cabinet 1 -> move spraybottle 1 to cabinet 1 -> go to toilet 1 -> take spraybottle 2 from toilet 1 -> examine spraybottle 2 -> examine bathtubbasin 1 -> look at toilet 1 -> move spraybottle 2 to toilet 1 -> look at toilet 1 -> examine toilet 1 -> take spraybottle 2 from toilet 1 -> go to countertop 1 -> move spraybottle 2 to countertop 1 -> take candle 4 from countertop 1 -> move candle 4 to toilet 1 -> move candle 4 to toilet 1 -> go to countertop 1 -> examine countertop 1 -> examine candle 4 -> move candle 4 to toilet 1 -> examine toilet 1 -> move candle 4 to countertop 1 -> take candle 4 from countertop 1 -> move candle 4 to toilet 1 -> inventory -> move candle 4 to countertop 1 -> look -> take candle 4 from countertop 1 -> move candle 4 to toilet 1 -> move candle 4 to countertop 1 -> take candle 4 from countertop 1
```

`lexiflux_step50` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take candle 3 from countertop 1 -> go to toilet 1 -> go to countertop 1 -> move candle 3 to toilet 1 -> move candle 3 to toilet 1 -> go to toilet 1 -> move candle 3 to toilet 1
```

#### 14. `put some creditcard on drawer.`

- task family: `place`
- first differing action: turn 3
- `beta0_step50`: failure, 50 turns, revisit=0.520
- `lexiflux_step50`: success, 11 turns, revisit=0.182

`beta0_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to shelf 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 2 -> go to cabinet 1 -> open cabinet 1 -> go to drawer 1 -> examine drawer 1 -> inventory -> go to drawer 2 -> go to drawer 1 -> go to diningtable 1 -> take creditcard 1 from diningtable 1 -> examine creditcard 1 -> move creditcard 1 to diningtable 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> open drawer 3 -> go to drawer 5 -> examine drawer 5 -> open drawer 1 -> open drawer 5 -> go to drawer 2 -> go to drawer 1 -> inventory -> go to drawer 2 -> go to drawer 3 -> go to diningtable 1 -> go to drawer 8 -> go to drawer 2 -> go to drawer 1 -> go to armchair 1 -> go to coffeetable 1 -> go to drawer 2 -> close drawer 2 -> go to diningtable 1 -> go to drawer 1 -> go to drawer 2 -> open drawer 2 -> inventory -> go to drawer 8 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to drawer 4 -> open drawer 4
```

`lexiflux_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 3 -> go to diningtable 1 -> take creditcard 1 from diningtable 1 -> go to drawer 3 -> open drawer 3 -> move creditcard 1 to drawer 3
```

#### 15. `put a candle in cart.`

- task family: `place`
- first differing action: turn 2
- `beta0_step50`: failure, 50 turns, revisit=0.620
- `lexiflux_step50`: success, 13 turns, revisit=0.231

`beta0_step50` actual actions:

```text
go to shelf 1 -> go to shelf 2 -> go to cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> take toiletpaper 2 from shelf 1 -> go to cart 1 -> move toiletpaper 2 to cart 1 -> go to shelf 1 -> take cloth 1 from shelf 1 -> go to shelf 2 -> go to shelf 3 -> examine shelf 4 -> go to cart 1 -> examine shelf 1 -> go to shelf 1 -> examine shelf 2 -> inventory -> inventory -> examine cloth 1 -> go to cart 1 -> move cloth 1 to cart 1 -> <missing> -> look at shelf 1-4 -> take cloth 1 from cart 1 -> examine shelf 1-4 -> move cloth 1 to cart 1 -> examine cart 1 -> take cloth 1 from cart 1 -> move cloth 1 to cart 1 -> take cloth 1 from cart 1 -> move cloth 1 to cart 1 -> take cloth 1 from cart 1 -> move cloth 1 to cart 1 -> go to shelf 1 -> go to shelf 2 -> go to cart 1 -> go to shelf 1 -> go to shelf 3 -> examine shelf 3 -> go to shelf 2 -> go to cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> go to cart 1 -> go to shelf 1 -> inventory -> go to shelf 2
```

`lexiflux_step50` actual actions:

```text
go to shelf 1 -> examine shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to shelf 1 -> go to shelf 3 -> go to shelf 3 -> go to shelf 4 -> go to shelf 1 -> go to toilet 1 -> take candle 1 from toilet 1 -> go to cart 1 -> move candle 1 to cart 1
```

#### 16. `put some winebottle on shelf.`

- task family: `place`
- first differing action: turn 4
- `beta0_step50`: failure, 50 turns, revisit=0.600
- `lexiflux_step50`: success, 14 turns, revisit=0.214

`beta0_step50` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to shelf 1 -> go to garbagecan 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to cabinet 1 -> take vase 2 from cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> inventory -> go to shelf 1 -> go to countertop 1 -> go to shelf 1 -> go to countertop 1 -> inventory -> go to shelf 1 -> move vase 2 to shelf 1 -> go to shelf 2 -> take statue 1 from shelf 2 -> move statue 1 to shelf 1 -> go to shelf 2 -> examine shelf 2 -> inventory -> move statue 1 to shelf 2 -> go to fridge 1 -> go to shelf 3 -> go to countertop 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to shelf 1 -> go to shelf 2 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to shelf 1 -> go to countertop 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3
```

`lexiflux_step50` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to shelf 1 -> go to cabinet 2 -> open cabinet 2 -> go to shelf 1 -> go to shelf 2 -> go to shelf 3 -> go to cabinet 1 -> go to diningtable 1 -> take winebottle 1 from diningtable 1 -> go to shelf 1 -> inventory -> move winebottle 1 to shelf 1
```

#### 17. `put a cool apple in microwave.`

- task family: `cool`
- first differing action: turn 3
- `beta0_step50`: failure, 50 turns, revisit=0.600
- `lexiflux_step50`: success, 16 turns, revisit=0.438

`beta0_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> open cabinet 1 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 2 -> go to cabinet 10 -> open cabinet 10 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to countertop 2 -> take apple 1 from countertop 2 -> go to microwave 1 -> close microwave 1 -> open microwave 1 -> go to cabinet 1 -> inventory -> close microwave 1 -> examine apple 1 -> go to microwave 1 -> inventory -> move apple 1 to microwave 1 -> close microwave 1 -> open microwave 1 -> close microwave 1 -> inventory -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> take egg 1 from fridge 1 -> cool egg 1 with fridge 1 -> go to fridge 2 -> cool egg 1 with fridge 1 -> go to countertop 1
```

`lexiflux_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 2 -> take apple 1 from countertop 2 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to microwave 1 -> open microwave 1 -> move apple 1 to microwave 1
```

#### 18. `put a cool apple in microwave.`

- task family: `cool`
- first differing action: turn 2
- `beta0_step50`: failure, 50 turns, revisit=0.700
- `lexiflux_step50`: success, 17 turns, revisit=0.353

`beta0_step50` actual actions:

```text
go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to shelf 1 -> go to fridge 1 -> go to countertop 1 -> go to shelf 1 -> go to countertop 1 -> take lettuce 2 from countertop 1 -> go to countertop 2 -> go to countertop 2 -> examine apple 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> examine shelf 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> move lettuce 2 to countertop 1 -> go to microwave 1 -> close microwave 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1
```

`lexiflux_step50` actual actions:

```text
go to countertop 1 -> take apple 1 from countertop 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 2 -> take apple 1 from countertop 2 -> go to microwave 1 -> open microwave 1 -> go to countertop 2 -> examine apple 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to microwave 1 -> move apple 1 to microwave 1
```

#### 19. `put two spraybottle in garbagecan.`

- task family: `two`
- first differing action: turn 2
- `beta0_step50`: failure, 50 turns, revisit=0.720
- `lexiflux_step50`: success, 19 turns, revisit=0.368

`beta0_step50` actual actions:

```text
go to bathtubbasin 1 -> go to garbagecan 1 -> go to drawer 1 -> examine drawer 2 -> go to bathtubbasin 1 -> examine bathtubbasin 1 -> inventory -> take cloth 1 from bathtubbasin 1 -> examine bathtubbasin 1 -> go to sinkbasin 1 -> go to bathtubbasin 1 -> go to sinkbasin 1 -> go to garbagecan 1 -> go to bathtubbasin 1 -> inventory -> examine bathtubbasin 1 -> inventory -> examine bathtubbasin 1 -> inventory -> go to drawer 1 -> move cloth 1 to drawer 1 -> go to sinkbasin 1 -> go to garbagecan 1 -> go to drawer 1 -> examine drawer 1 -> go to toilet 1 -> go to drawer 1 -> examine drawer 2 -> take soapbar 1 from drawer 2 -> go to bathtubbasin 1 -> move soapbar 1 to bathtubbasin 1 -> go to drawer 1 -> inventory -> go to sinkbasin 1 -> go to drawer 2 -> examine drawer 2 -> go to garbagecan 1 -> examine bathtubbasin 1 -> go to drawer 1 -> go to bathtubbasin 1 -> go to drawer 1 -> go to bathtubbasin 1 -> go to drawer 2 -> go to garbagecan 1 -> go to drawer 1 -> examine drawer 2 -> go to bathtubbasin 1 -> go to drawer 1 -> inventory -> examine drawer 1
```

`lexiflux_step50` actual actions:

```text
go to bathtubbasin 1 -> go to drawer 1 -> go to garbagecan 1 -> go to sinkbasin 1 -> go to toilet 1 -> go to garbagecan 1 -> inventory -> go to garbagecan 1 -> examine garbagecan 1 -> go to bathtubbasin 1 -> go to garbagecan 1 -> go to sidetable 1 -> take spraybottle 1 from sidetable 1 -> go to garbagecan 1 -> move spraybottle 1 to garbagecan 1 -> go to sidetable 1 -> take spraybottle 2 from sidetable 1 -> go to garbagecan 1 -> move spraybottle 2 to garbagecan 1
```

#### 20. `put two creditcard in safe.`

- task family: `two`
- first differing action: turn 3
- `beta0_step50`: failure, 50 turns, revisit=0.540
- `lexiflux_step50`: success, 19 turns, revisit=0.421

`beta0_step50` actual actions:

```text
go to desk 1 -> take creditcard 2 from desk 1 -> go to safe 1 -> open safe 1 -> examine safe 1 -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> examine drawer 2 -> go to drawer 1 -> examine drawer 2 -> examine drawer 1 -> examine drawer 2 -> move creditcard 2 to drawer 1 -> go to safe 1 -> examine safe 1 -> close safe 1 -> look -> examine safe 1 -> open safe 1 -> examine safe 1 -> inventory -> go to desk 1 -> take creditcard 3 from desk 1 -> go to desk 1 -> go to safe 1 -> examine safe 1 -> examine desk 1 -> move creditcard 3 to safe 1 -> examine safe 1 -> take creditcard 2 from safe 2 -> close safe 1 -> open safe 1 -> go to drawer 1 -> take creditcard 2 from drawer 1 -> move creditcard 2 to safe 1 -> go to drawer 1 -> go to drawer 1 -> move creditcard 2 to drawer 1 -> examine drawer 1 -> take creditcard 2 from drawer 1 -> close drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 1 -> go to drawer 1 -> go to safe 1 -> examine creditcard 2 -> look
```

`lexiflux_step50` actual actions:

```text
go to desk 1 -> take creditcard 2 from desk 1 -> go to sidetable 1 -> go to sidetable 2 -> go to safe 1 -> examine safe 1 -> open safe 1 -> go to desk 1 -> move creditcard 2 to desk 1 -> take creditcard 3 from desk 1 -> go to safe 1 -> go to desk 1 -> go to desk 1 -> go to safe 1 -> move creditcard 3 to safe 1 -> go to desk 1 -> take creditcard 2 from desk 1 -> go to safe 1 -> move creditcard 2 to safe 1
```

#### 21. `heat some apple and put it in diningtable.`

- task family: `heat`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.640
- `lexiflux_step50`: success, 24 turns, revisit=0.417

`beta0_step50` actual actions:

```text
go to countertop 1 -> examine diningtable 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> open fridge 1 -> go to diningtable 1 -> go to cabinet 1 -> examine fridge 1 -> inventory -> examine cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to diningtable 1 -> go to fridge 1 -> go to cabinet 1 -> go to microwave 1 -> open microwave 1 -> take apple from fridge 1 -> take apple from fridge 1 -> go to stoveburner 1 -> take apple from fridge 1 -> take apple from fridge 1 -> take apple from fridge 1 -> examine stoveburner 1 -> go to microwave 1 -> take apple from fridge 1 -> go to fridge 1 -> go to microwave 1 -> go to stoveburner 1 -> go to diningtable 1 -> go to fridge 1 -> go to cabinet 1 -> go to diningtable 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 10 -> go to diningtable 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2
```

`lexiflux_step50` actual actions:

```text
go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to diningtable 1 -> go to fridge 1 -> take apple from diningtable 1 -> go to microwave 1 -> go to fridge 1 -> go to microwave 1 -> go to diningtable 1 -> go to diningtable 2 -> take apple 1 from diningtable 2 -> go to microwave 1 -> heat apple 1 with microwave 1 -> go to diningtable 2 -> move apple 1 to diningtable 2
```

#### 22. `put some egg on microwave.`

- task family: `place`
- first differing action: turn 3
- `beta0_step50`: failure, 50 turns, revisit=0.640
- `lexiflux_step50`: success, 24 turns, revisit=0.417

`beta0_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to grocery store -> go to cabinet 1 -> go to grocery store -> take plate 1 from cabinet 1 -> go to grocery store -> move plate 1 to microwave 1 -> move plate 1 to sinkbasin 1 -> move plate 1 to microwave 1 -> move plate 1 to cabinet 1 -> go to cabinet 1 -> take plate 1 from cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to microwave 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to diningtable 1 -> go to garbagecan 1 -> go to microwave 1 -> move plate 1 to microwave 1 -> take egg 1 from garbagecan 1 -> examine microwave 1 -> take egg 1 from garbagecan 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> go to fridge 1 -> go to cabinet 1
```

`lexiflux_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> close cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> open cabinet 3 -> inventory -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to microwave 1 -> go to sinkbasin 1 -> take egg 2 from sinkbasin 1 -> go to microwave 1 -> open microwave 1 -> move egg 2 to microwave 1
```

#### 23. `put two book in desk.`

- task family: `two`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.740
- `lexiflux_step50`: success, 25 turns, revisit=0.520

`beta0_step50` actual actions:

```text
go to shelf 1 -> go to desk 1 -> go to shelf 2 -> go to shelf 1 -> go to shelf 1 -> examine shelf 1 -> go to desk 1 -> go to shelf 1 -> go to shelf 2 -> take pen 1 from shelf 2 -> go to shelf 1 -> go to shelf 1 -> go to shelf 2 -> go to desk 1 -> examine desk 1 -> go to shelf 1 -> examine shelf 1 -> examine desk 1 -> go to shelf 1 -> inventory -> go to desk 1 -> move pen 1 to desk 1 -> inventory -> inventory -> go to desk 1 -> look -> examine desk 1 -> examine shelf 1 -> look at desk 1 -> take pen 1 from desk 1 -> examine desk 1 -> examine shelf 1 -> move pen 1 to desk 1 -> examine desk 1 -> examine desk 1 -> go to shelf 1 -> go to shelf 2 -> go to desk 1 -> go to shelf 1 -> examine shelf 1 -> go to desk 1 -> go to shelf 2 -> go to desk 1 -> go to shelf 1 -> go to shelf 2 -> take alarmclock 1 from shelf 2 -> go to desk 1 -> examine desk 1 -> move alarmclock 1 to desk 1 -> examine desk 1
```

`lexiflux_step50` actual actions:

```text
go to sidetable 1 -> go to shelf 1 -> go to bed 1 -> go to bed 1 -> take book 1 from bed 1 -> go to desk 1 -> move book 1 to bed 1 -> go to bed 1 -> go to desk 1 -> move book 1 to desk 1 -> go to bed 1 -> take book 2 from bed 1 -> go to desk 1 -> go to bed 1 -> go to desk 1 -> go to shelf 1 -> examine book 2 -> move book 2 to desk 1 -> examine shelf 1 -> examine shelf 1 -> move book 2 to desk 1 -> move book 2 to desk 1 -> look -> go to desk 1 -> move book 2 to desk 1
```

#### 24. `look at pillow under the desklamp.`

- task family: `look`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.620
- `lexiflux_step50`: success, 25 turns, revisit=0.640

`beta0_step50` actual actions:

```text
go to desk 1 -> take pen 1 from desk 1 -> go to sidetable 1 -> go to desk 1 -> examine desk 1 -> go to sidetable 1 -> inventory -> move pen 1 to sidetable 1 -> inventory -> go to sidetable 1 -> look -> go to desk 1 -> look under desk 1 -> inventory -> look sidetable 1 -> look under desklamp 1 -> take pillow 1 from desk 1 -> go to shelf 1 -> inventory -> go to desk 1 -> look -> go to sidetable 1 -> go to desk 1 -> look at desk 1 -> go to sidetable 1 -> look at desk 1 -> inventory -> look at shelf 1 -> go to bed 1 -> look at pillow 1 -> take pillow 1 from bed 1 -> examine pillow 1 -> go to desk 1 -> examine desk 1 -> examine pillow 1 -> inventory -> go to sidetable 1 -> go to desk 1 -> go to sidetable 1 -> examine pillow 1 -> inventory -> examine sidetable 1 -> examine pillow 1 -> go to desk 1 -> inventory -> examine pillow 1 -> examine desk 1 -> inventory -> examine pillow 1 -> look
```

`lexiflux_step50` actual actions:

```text
go to bed 1 -> go to desk 1 -> go to bed 1 -> take pillow 1 from bed 1 -> examine pillow 1 -> go to bed 1 -> go to sidetable 1 -> go to desk 1 -> go to sidetable 1 -> examine pillow 1 -> examine pillow 1 -> go to desk 1 -> examine desk 1 -> go to sidetable 1 -> go to desk 1 -> examine desk 1 -> go to desk 1 -> go to bed 1 -> go to desk 1 -> examine desk 1 -> go to pillow 1 -> go to sidetable 1 -> examine pillow 1 -> go to sidetable 2 -> use desklamp 1
```

#### 25. `put two spraybottle in garbagecan.`

- task family: `two`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.760
- `lexiflux_step50`: success, 28 turns, revisit=0.536

`beta0_step50` actual actions:

```text
go to garbagecan 1 -> examine garbagecan 1 -> go to drawer 1 -> inventory -> examine drawer 1 -> go to sinkbasin 1 -> inventory -> go to drawer 2 -> go to drawer 1 -> examine drawer 1 -> go to bathtubbasin 1 -> examine bathtubbasin 1 -> go to drawer 1 -> go to bathtubbasin 1 -> go to sinkbasin 1 -> go to garbagecan 1 -> examine garbagecan 1 -> go to bathtubbasin 1 -> examine bathtubbasin 1 -> go to sinkbasin 1 -> go to garbagecan 1 -> examine garbagecan 1 -> inventory -> examine garbagecan 1 -> examine garbagecan 1 -> go to bathtubbasin 1 -> go to garbagecan 1 -> go to bathtubbasin 1 -> inventory -> examine bathtubbasin 1 -> go to drawer 2 -> go to bathtubbasin 1 -> take cloth 1 from bathtubbasin 1 -> go to sinkbasin 1 -> go to bathtubbasin 1 -> move cloth 1 to bathtubbasin 1 -> look -> go to sinkbasin 1 -> inventory -> go to garbagecan 1 -> examine garbagecan 1 -> go to bathtubbasin 1 -> inventory -> go to garbagecan 1 -> go to bathtubbasin 1 -> inventory -> go to bathtubbasin 1 -> look -> inventory -> go to garbagecan 1
```

`lexiflux_step50` actual actions:

```text
go to drawer 1 -> go to bathtubbasin 1 -> go to sidetable 1 -> take spraybottle 1 from sidetable 1 -> go to sidetable 1 -> go to sidetable 1 -> go to sidetable 1 -> move spraybottle 1 to sidetable 1 -> take spraybottle 2 from sidetable 1 -> move spraybottle 1 to sidetable 1 -> go to garbagecan 1 -> move spraybottle 2 to garbagecan 1 -> examine garbagecan 1 -> examine garbagecan 1 -> inventory -> go to garbagecan 1 -> go to garbagecan 1 -> go to garbagecan 1 -> examine garbagecan 1 -> inventory -> go to garbagecan 2 -> take spraybottle 2 from garbagecan 1 -> move spraybottle 2 to garbagecan 1 -> go to garbagecan 1 -> go to sidetable 1 -> take spraybottle 1 from sidetable 1 -> go to garbagecan 1 -> move spraybottle 1 to garbagecan 1
```

#### 26. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.620
- `lexiflux_step50`: success, 33 turns, revisit=0.576

`beta0_step50` actual actions:

```text
go to fridge 1 -> go to diningtable 1 -> take plate 2 from diningtable 1 -> go to countertop 1 -> move plate 2 to countertop 1 -> inventory -> take plate 3 from countertop 1 -> examine plate 3 -> move plate 3 to countertop 1 -> inventory -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> inventory -> go to countertop 2 -> take plate 1 from countertop 1 -> inventory -> inventory -> go to diningtable 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> examine plate 2 -> move plate 2 to countertop 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> inventory -> go to cabinet 1 -> go to countertop 1 -> examine countertop 1 -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> inventory -> go to countertop 2 -> inventory -> go to fridge 1 -> go to diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> examine diningtable 1 -> go to cabinet 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> inventory -> take plate 3 from countertop 1 -> examine plate 3 -> move plate 3 to countertop 1 -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> take plate 3 from diningtable 1
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> take plate 2 from diningtable 1 -> examine plate 2 -> move plate 2 to countertop 1 -> examine plate 2 -> move plate 2 to countertop 1 -> go to diningtable 1 -> go to countertop 1 -> go to diningtable 1 -> go to countertop 1 -> inventory -> move plate 2 to countertop 1 -> inventory -> inventory -> inventory -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> examine cabinet 1 -> go to cabinet 2 -> examine countertop 1 -> go to countertop 2 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> take plate 2 from countertop 1 -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to countertop 1 -> examine plate 2 -> move plate 2 to countertop 1
```

#### 27. `cool some lettuce and put it in countertop.`

- task family: `cool`
- first differing action: turn 2
- `beta0_step50`: failure, 50 turns, revisit=0.640
- `lexiflux_step50`: success, 34 turns, revisit=0.559

`beta0_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> look -> open cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> inventory -> go to fridge 1 -> go to fridge 2 -> go to fridge 2 -> go to countertop 1 -> inventory -> look at fridge 1 -> go to fridge 1 -> look at shelf 1 -> look at shelf 1 -> look at shelf 1 -> go to countertop 1 -> inventory -> take lettuce 1 from countertop 1 go to fridge 1 -> inventory -> go to fridge 1 -> inventory -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> move lettuce 1 to countertop 1 -> inventory -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> examine fridge 1 -> cool lettuce 1 with fridge 1 -> move lettuce 1 to countertop 1 -> inventory -> examine lettuce 1 -> move lettuce 1 to countertop 1 -> look
```

`lexiflux_step50` actual actions:

```text
go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from fridge 1 -> go to fridge 1 -> close fridge 1 -> inventory -> go to fridge 1 -> inventory -> look at fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> examine fridge 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> go to countertop 1 -> move lettuce 1 to countertop 1
```

#### 28. `put a clean ladle in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.680
- `lexiflux_step50`: success, 36 turns, revisit=0.722

`beta0_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> open cabinet 3 -> go to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> inventory -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> inventory -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> inventory -> examine ladle 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> inventory -> examine ladle 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> examine ladle 1 -> examine diningtable 1 -> inventory -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> examine ladle 1 -> examine ladle 1 -> examine ladle 1 -> inventory -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> examine ladle 1 -> go to countertop 1 -> go to countertop 1 -> go to cabinet 1
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> take ladle 1 from diningtable 1 -> go to diningtable 1 -> move ladle 1 to diningtable 1 -> examine ladle 1 -> go to countertop 1 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> clean ladle 1 -> examine diningtable 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> examine ladle 1 -> move ladle 1 to diningtable 1 -> go to diningtable 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> move ladle 1 to diningtable 1 -> examine ladle 1 -> examine ladle 1 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> take ladle 1 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> move ladle 1 to diningtable 1 -> inventory -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> move ladle 1 to diningtable 1
```

#### 29. `find two soapbar and put them in garbagecan.`

- task family: `two`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.620
- `lexiflux_step50`: success, 38 turns, revisit=0.605

`beta0_step50` actual actions:

```text
go to handtowelholder 1 -> go to countertop 1 -> take soapbar 2 from countertop 1 -> examine countertop 1 -> go to countertop 2 -> go to countertop 1 -> go to countertop 1 -> go to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> go to cabinet 1 -> open cabinet 1 -> look at countertop 1 -> open cabinet 2 -> inventory -> go to garbagecan 1 -> go to cabinet 1 -> go to garbagecan 1 -> take soapbar 2 from garbagecan 1 -> go to cabinet 1 -> go to garbagecan 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> inventory -> go to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> go to countertop 1 -> take soapbar 3 from countertop 1 -> move soapbar 3 to garbagecan 1 -> go to countertop 1 -> go to countertop 1 -> examine countertop 1 -> move soapbar 3 to countertop 1 -> take soapbar 3 from countertop 1 -> examine countertop 1 -> go to garbagecan 1 -> go to countertop 1 -> move soapbar 3 to countertop 1 -> go to garbagecan 1 -> go to garbagecan 1 -> take soapbar 2 from garbagecan 1 -> go to garbagecan 1 -> go to garbagecan 1 -> go to garbagecan 2 -> examine countertop 1 -> examine soapbar 2 -> move soapbar 2 to garbagecan 1 -> go to countertop 1 -> take soapbar 3 from countertop 1 -> go to countertop 1
```

`lexiflux_step50` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 2 -> examine cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> take soapbottle 1 from cabinet 2 -> go to countertop 1 -> examine countertop 1 -> move soapbottle 1 to countertop 1 -> take soapbar 2 from countertop 1 -> go to countertop 1 -> go to cabinet 1 -> go to garbagecan 1 -> go to cabinet 2 -> go to garbagecan 1 -> go to cabinet 1 -> inventory -> go to cabinet 1 -> go to cabinet 1 -> go to garbagecan 1 -> move soapbar 2 to garbagecan 1 -> examine countertop 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> take soapbar 3 from countertop 1 -> go to countertop 1 -> go to countertop 1 -> go to garbagecan 1 -> examine countertop 1 -> move soapbar 3 to garbagecan 1
```

#### 30. `clean some cloth and put it in drawer.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.680
- `lexiflux_step50`: success, 42 turns, revisit=0.524

`beta0_step50` actual actions:

```text
go to towelholder 1 -> go to countertop 1 -> go to towelholder 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to toilet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to drawer 1 -> open drawer 1 -> take cloth 1 from drawer 1 -> move cloth 1 to drawer 1 -> inventory -> inventory -> go to drawer 1 -> go to countertop 1 -> inventory -> go to sinkbasin 1 -> go to countertop 1 -> inventory -> go to drawer 1 -> take cloth 1 from drawer 1 -> move cloth 1 to drawer 1 -> inventory -> take cloth 1 from drawer 1 -> go to drawer 1 -> move cloth 1 to drawer 1 -> look -> examine drawer 1 -> take cloth 1 from drawer 1 -> move cloth 1 to drawer 1 -> take cloth 1 from drawer 1 -> move cloth 1 to drawer 1 -> close drawer 1 -> inventory -> examine drawer 1 -> open drawer 1 -> take cloth 1 from drawer 1 -> clean cloth 1 -> close drawer 1 -> inventory -> inventory -> go to bathtubbasin 1 -> examine cloth 1 -> go to sinkbasin 1 -> move cloth 1 to drawer 1 -> clean cloth 1 with sinkbasin 1 -> move cloth 1 to drawer 1 -> inventory -> go to drawer 1
```

`lexiflux_step50` actual actions:

```text
go to countertop 1 -> go to bathtubbasin 1 -> go to countertop 1 -> take toiletpaper 1 from countertop 1 -> go to bathtubbasin 1 -> go to countertop 1 -> go to bathtubbasin 1 -> examine bathtubbasin 1 -> go to countertop 1 -> move toiletpaper 1 to countertop 1 -> go to bathtubbasin 1 -> go to countertop 1 -> take toiletpaper 1 from countertop 1 -> go to bathtubbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> examine countertop 1 -> go to sinkbasin 1 -> go to countertop 2 -> go to sinkbasin 1 -> go to countertop 2 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 2 -> move cloth 4 to countertop 2 -> examine countertop 2 -> go to toiletpaperhanger 1 -> go to countertop 2 -> move toiletpaper 1 to countertop 2 -> take cloth 4 from countertop 2 -> move cloth 4 to drawer 1 -> go to countertop 2 -> go to drawer 1 -> open drawer 1 -> move cloth 1 to drawer 1 -> go to sinkbasin 1 -> examine cloth 4 -> clean cloth 4 with sinkbasin 1 -> go to drawer 1 -> move cloth 4 to drawer 1
```

#### 31. `put two creditcard in safe.`

- task family: `two`
- first differing action: turn 1
- `beta0_step50`: failure, 50 turns, revisit=0.560
- `lexiflux_step50`: success, 50 turns, revisit=0.680

`beta0_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> look -> go to safe 1 -> go to desk 1 -> go to safe 1 -> open safe 1 -> inventory -> go to desk 1 -> take creditcard 2 from desk 1 -> take creditcard 3 from desk 1 -> go to safe 1 -> go to desk 1 -> examine desk 1 -> move creditcard 2 to desk 1 -> take creditcard 3 from desk 1 -> go to safe 1 -> move creditcard 3 to safe 1 -> look at safe 1 -> take creditcard 3 from safe 1 -> move creditcard 3 to safe 1 -> look -> go to sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> go to drawer 1 -> go to drawer 1 -> go to sidetable 1 -> take alarmclock 1 from sidetable 1 -> go to safe 1 -> close safe 1 -> go to sidetable 1 -> move alarmclock 1 to sidetable 1 -> go to sidetable 2 -> examine sidetable 2 -> go to safe 1 -> examine safe 1 -> open safe 1 -> look -> take creditcard 3 from safe 1 -> inventory -> move creditcard 3 to safe 1 -> close safe 1 -> go to desk 1 -> go to safe 1 -> open safe 1 -> go to desk 1 -> take creditcard 2 from desk 1 -> examine desk 1 -> examine safe 1
```

`lexiflux_step50` actual actions:

```text
inventory -> go to drawer 1 -> open drawer 1 -> go to desk 1 -> take creditcard 3 from desk 1 -> go to safe 1 -> open safe 1 -> move creditcard 3 to safe 1 -> examine safe 1 -> take creditcard 2 from desk 1 -> take creditcard 1 from desk 1 -> take creditcard 3 from safe 1 -> move creditcard 3 to safe 1 -> go to safe 1 -> go to safe 1 -> go to safe 1 -> examine safe 1 -> take creditcard 3 from safe 1 -> go to safe 1 -> move creditcard 3 to safe 1 -> go to safe 1 -> go to safe 1 -> inventory -> examine safe 1 -> take creditcard 3 from safe 1 -> examine safe 1 -> move creditcard 3 to safe 1 -> close safe 1 -> examine safe 1 -> open safe 1 -> take creditcard 3 from safe 1 -> go to safe 1 -> go to safe 1 -> examine safe 1 -> go to desk 1 -> move creditcard 3 to safe 1 -> go to desk 1 -> go to desk 1 -> examine desk 1 -> go to safe 1 -> move creditcard 3 to safe 1 -> go to desk 1 -> take creditcard 2 from desk 1 -> go to safe 1 -> go to desk 1 -> go to desk 1 -> examine desk 1 -> go to dresser 1 -> go to safe 1 -> move creditcard 2 to safe 1
```

### lexiflux_step50 losses

#### 1. `heat some tomato and put it in fridge.`

- task family: `heat`
- first differing action: turn 1
- `beta0_step50`: success, 8 turns, revisit=0.000
- `lexiflux_step50`: failure, 50 turns, revisit=0.620

`beta0_step50` actual actions:

```text
go to countertop 1 -> go to countertop 2 -> take tomato 1 from countertop 2 -> go to microwave 1 -> heat tomato 1 with microwave 1 -> go to fridge 1 -> open fridge 1 -> move tomato 1 to fridge 1
```

`lexiflux_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to fridge 1 -> open fridge 1 -> inventory -> move tomato 2 to microwave 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> examine fridge 1 -> take tomato 2 from fridge 1 -> heat tomato 2 with microwave 1 -> move tomato 2 to fridge 1 -> inventory -> take tomato 2 from fridge 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to countertop 1 -> move tomato 2 to stoveburner 1 -> go to stoveburner 1 -> inventory -> go to stoveburner 2 -> go to stoveburner 1 -> go to stoveburner 1 -> go to countertop 1 -> move tomato 2 to stoveburner 1 -> move tomato 2 to stoveburner 1 -> go to stoveburner 1 -> go to stoveburner 2 -> go to countertop 1 -> move tomato 2 to countertop 1 -> go to stoveburner 2 -> go to stoveburner 2 -> go to stoveburner 2 -> examine stoveburner 2 -> go to sinkbasin 1 -> go to countertop 1 -> take tomato 2 from countertop 1 -> go to sinkbasin 1 -> clean tomato 2 with sinkbasin 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1
```

#### 2. `put a clean lettuce in countertop.`

- task family: `clean`
- first differing action: turn 3
- `beta0_step50`: success, 24 turns, revisit=0.375
- `lexiflux_step50`: failure, 50 turns, revisit=0.620

`beta0_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 2 -> inventory -> go to fridge 1 -> go to fridge 1 -> go to diningtable 1 -> take lettuce 1 from diningtable 1 -> go to countertop 1 -> examine lettuce 1 -> examine lettuce 1 -> move lettuce 1 to sinkbasin 1 -> go to sinkbasin 1 -> clean lettuce 1 with sinkbasin 1 -> go to countertop 1 -> move lettuce 1 to countertop 1
```

`lexiflux_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 1 -> go to fridge 1 -> go to diningtable 1 -> take lettuce 1 from diningtable 1 -> move lettuce 1 to countertop 1 -> examine lettuce 1 -> go to diningtable 1 -> examine lettuce 1 -> move lettuce 1 to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 2 -> open cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> move lettuce 1 to sinkbasin 1 -> move lettuce 1 to countertop 1 -> examine countertop 1 -> take lettuce 1 from countertop 1 -> go to countertop 1 -> move lettuce 1 to sinkbasin 1 -> go to countertop 1 -> move lettuce 1 to countertop 1 -> examine countertop 1 -> examine countertop 1 -> take lettuce 1 from countertop 1 -> put lettuce 1 on countertop 1 -> move lettuce 1 to sinkbasin 1 -> examine lettuce 1 -> go to countertop 1 -> move lettuce 1 to countertop 1 -> go to sinkbasin 1 -> take apple 2 from sinkbasin 1 -> clean apple 2 with sinkbasin 1 -> go to countertop 1 -> move apple 2 to countertop 1 -> take lettuce 1 from countertop 1 -> move lettuce 1 to countertop 1 -> take lettuce 1 from countertop 1 -> examine lettuce 1
```

#### 3. `clean some lettuce and put it in fridge.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step50`: success, 26 turns, revisit=0.500
- `lexiflux_step50`: failure, 50 turns, revisit=0.720

`beta0_step50` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> take lettuce 1 from countertop 1 -> go to sinkbasin 1 -> clean lettuce 1 with sinkbasin 1 -> go to fridge 1 -> close fridge 1 -> examine lettuce 1 -> cool lettuce 1 with fridge 1 -> go to fridge 1 -> go to fridge 1 -> examine lettuce 1 -> inventory -> go to fridge 1 -> go to fridge 1 -> examine fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to sinkbasin 1 -> clean lettuce 1 with sinkbasin 1 -> go to fridge 1 -> move lettuce 1 to fridge 1
```

`lexiflux_step50` actual actions:

```text
go to diningtable 1 -> go to fridge 1 -> open fridge 1 -> go to diningtable 1 -> inventory -> go to sinkbasin 1 -> go to diningtable 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to diningtable 1 -> take apple 1 from diningtable 1 -> go to sinkbasin 1 -> clean apple 1 with sinkbasin 1 -> go to diningtable 1 -> go to countertop 1 -> examine countertop 1 -> move lettuce 1 to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> move lettuce 1 to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> move lettuce 1 to sinkbasin 1 -> go to fridge 1 -> go to fridge 1 -> close fridge 1 -> go to countertop 1 -> move lettuce 1 to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> move lettuce 1 to sinkbasin 1 -> go to sinkbasin 1 -> clean lettuce 1 with sinkbasin 1 -> go to sinkbasin 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> move lettuce 1 to sinkbasin 1 -> examine lettuce 1
```

#### 4. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 6
- `beta0_step50`: success, 39 turns, revisit=0.641
- `lexiflux_step50`: failure, 50 turns, revisit=0.700

`beta0_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> take soapbar 2 from drawer 1 -> go to toilet 1 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> inventory -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> move soapbar 2 to sinkbasin 1 -> examine soapbar 2 -> go to toilet 1 -> inventory -> examine soapbar 2 -> go to toilet 1 -> inventory -> go to sinkbasin 1 -> clean soapbar 2 with sinkbasin 1 -> move soapbar 2 to toilet 1 -> examine soapbar 2 at toilet 1 -> move soapbar 2 to toilet 1 -> move soapbar 2 to sinkbasin 1 -> inventory -> inventory -> take soapbar 2 from sinkbasin 1 -> clean soapbar 2 with sinkbasin 1 -> go to toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1
```

`lexiflux_step50` actual actions:

```text
go to drawer 1 -> open drawer 1 -> take soapbar 2 from drawer 1 -> go to toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> go to countertop 1 -> move soapbar 2 to toilet 1 -> examine countertop 1 -> go to countertop 1 -> move soapbar 1 to toilet 1 -> go to countertop 1 -> go to countertop 1 -> move soapbar 2 to countertop 1 -> take soapbar 2 from countertop 1 -> move soapbar 2 to toilet 1 -> move soapbar 2 to countertop 1 -> examine countertop 1 -> take soapbar 2 from countertop 1 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> go to toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> go to toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to sinkbasin 1 -> inventory -> go to toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> go to toilet 1 -> examine soapbar 2 -> go to toilet 1 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> examine toilet 1
```
