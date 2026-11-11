# ALFWorld matched validation flip-behavior audit

Comparison: `lexiflux_step45 − beta0_step45`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 65 | 50.8% | 1.0 |
| lexiflux_step45 gain | 11 | 27.3% | 0.0 |
| lexiflux_step45 loss | 9 | 44.4% | 0.0 |
| both success | 43 | 44.2% | 0.0 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -1.1484 | [-3.5854, +1.3120] |
| valid_action_rate | +3.372 pp | [+2.693 pp, +4.079 pp] |
| distinct_action_rate | +0.220 pp | [-3.443 pp, +3.859 pp] |
| revisited_action_rate | -0.220 pp | [-3.859 pp, +3.443 pp] |
| consecutive_repeat_rate | +0.626 pp | [-0.342 pp, +1.736 pp] |
| navigation_rate | -1.694 pp | [-4.011 pp, +0.718 pp] |
| observation_rate | -0.040 pp | [-2.502 pp, +2.339 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### lexiflux_step45 gains

#### 1. `put a clean fork in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.680
- `lexiflux_step45`: success, 8 turns, revisit=0.125

`beta0_step45` actual actions:

```text
go to drawer 1 -> go to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 1 -> go to diningtable 1 -> go to drawer 1 -> go to countertop 1 -> go to diningtable 1 -> inventory -> take fork 1 from diningtable 1 -> move fork 1 to countertop 1 -> examine fork 1 -> move fork 1 to countertop 1 -> examine countertop 1 -> inventory -> go to countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> inventory -> go to countertop 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> take fork 1 from diningtable 1 -> go to countertop 1 -> inventory -> take fork 1 from countertop 1 -> look at countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to sinkbasin 1 -> move fork 1 to countertop 1 -> examine sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> take fork 1 from countertop 1 -> put clean fork in countertop -> go to sinkbasin 1 -> go to sinkbasin 1 -> inventory -> move fork 1 to countertop 1 -> move fork 1 to sinkbasin 1 -> inventory
```

`lexiflux_step45` actual actions:

```text
go to diningtable 1 -> take fork 1 from diningtable 1 -> move fork 1 to countertop 1 -> examine fork 1 -> go to sinkbasin 1 -> clean fork 1 with sinkbasin 1 -> go to countertop 1 -> move fork 1 to countertop 1
```

#### 2. `put a clean butterknife in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.600
- `lexiflux_step45`: success, 17 turns, revisit=0.118

`beta0_step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take butterknife 2 from countertop 1 -> go to cabinet 10 -> open cabinet 10 -> go to cabinet 1 -> go to diningtable 1 -> examine butterknife 2 -> move butterknife 1 to diningtable 1 -> examine butterknife 2 -> examine butterknife 2 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 10 -> go to cabinet 2 -> go to diningtable 1 -> move butterknife 2 to diningtable 1 -> examine butterknife 2 -> take butterknife 1 from diningtable 1 -> move butterknife 1 to diningtable 1 -> go to cabinet 1 -> inventory -> go to diningtable 1 -> take butterknife 2 from diningtable 1 -> move butterknife 2 to diningtable 1 -> examine diningtable 1 -> take butterknife 1 from diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> move butterknife 1 to diningtable 1 -> take butterknife 1 from diningtable 1 -> move butterknife 1 to diningtable 1 -> go to sinkbasin 1 -> take apple 2 from sinkbasin 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine diningtable 1 -> examine butterknife 2 -> look diningtable 1 -> look diningtable 1 -> go to countertop 1 -> go to cabinet 1 -> go to diningtable 1 -> examine butterknife 1 -> go to cabinet 1 -> go to cabinet 1
```

`lexiflux_step45` actual actions:

```text
go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> take butterknife 2 from countertop 1 -> go to diningtable 1 -> clean butterknife 2 -> move butterknife 2 to diningtable 1 -> take butterknife 1 from diningtable 1 -> examine cabinet 1 -> examine butterknife 1 -> go to sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> go to diningtable 1 -> move butterknife 1 to diningtable 1
```

#### 3. `cool some tomato and put it in microwave.`

- task family: `cool`
- first differing action: turn 7
- `beta0_step45`: failure, 50 turns, revisit=0.540
- `lexiflux_step45`: success, 18 turns, revisit=0.389

`beta0_step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> move tomato 1 to sinkbasin 1 -> go to fridge 1 -> move tomato 1 to fridge 1 -> go to microwave 1 -> open microwave 1 -> inventory -> go to fridge 1 -> take tomato 1 from fridge 1 -> cool tomato 1 with fridge 1 -> go to microwave 1 -> heat tomato 1 with microwave 1 -> move tomato 1 to microwave 1 -> close microwave 1 -> inventory -> look at microwave 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> take tomato 2 from countertop 1 -> go to fridge 1 -> go to countertop 1 -> examine countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to drawer 1 -> open drawer 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> examine cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 2 -> go to countertop 1
```

`lexiflux_step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> move tomato 1 to fridge 1 -> move tomato 1 to countertop 1 -> go to fridge 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to microwave 1 -> open microwave 1 -> move tomato 1 to microwave 1
```

#### 4. `clean some plate and put it in fridge.`

- task family: `clean`
- first differing action: turn 2
- `beta0_step45`: failure, 50 turns, revisit=0.580
- `lexiflux_step45`: success, 24 turns, revisit=0.333

`beta0_step45` actual actions:

```text
go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 2 -> go to countertop 1 -> go to countertop 2 -> go to countertop 1 -> take potato 2 from countertop 1 -> examine countertop 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to shelf 1 -> go to shelf 2 -> go to countertop 1 -> go to sinkbasin 1 -> clean potato 2 with sinkbasin 1 -> go to garbagecan 1 -> go to countertop 1 -> go to sinkbasin 1 -> clean potato 2 with sinkbasin 1 -> go to countertop 1 -> move potato 2 to sinkbasin 1 -> inventory -> move potato 2 to sinkbasin 1 -> go to countertop 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to countertop 1 -> go to countertop 1 -> inventory -> examine countertop 1 -> inventory -> go to fridge 1 -> move potato 2 to countertop 1 -> cool potato 2 with fridge 1 -> move potato 2 to countertop 1 -> move potato 2 to fridge 1 -> take potato 2 from fridge 1
```

`lexiflux_step45` actual actions:

```text
go to countertop 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> examine countertop 1 -> go to cabinet 2 -> examine cabinet 2 -> open cabinet 2 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to countertop 2 -> go to countertop 1 -> examine countertop 1 -> go to countertop 2 -> go to cabinet 1 -> go to countertop 3 -> take plate 2 from countertop 3 -> inventory -> go to sinkbasin 1 -> clean plate 2 with sinkbasin 1 -> go to fridge 1 -> open fridge 1 -> move plate 2 to fridge 1
```

#### 5. `put a soapbottle in countertop.`

- task family: `place`
- first differing action: turn 5
- `beta0_step45`: failure, 50 turns, revisit=0.740
- `lexiflux_step45`: success, 24 turns, revisit=0.417

`beta0_step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 4 -> open cabinet 3 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> take soapbar 2 from cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 4 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 2 -> move soapbar 2 to cabinet 2 -> take soapbar 2 from cabinet 2 -> inventory
```

`lexiflux_step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 2 -> take soapbar 1 from cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 4 -> go to countertop 1 -> go to cabinet 4 -> move soapbottle 1 to countertop 1 -> go to cabinet 4 -> go to cabinet 4 -> move soapbar 1 to cabinet 3 -> take soapbottle 1 from cabinet 4 -> go to countertop 1 -> move soapbottle 1 to countertop 1
```

#### 6. `look at pillow under the desklamp.`

- task family: `look`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.620
- `lexiflux_step45`: success, 28 turns, revisit=0.500

`beta0_step45` actual actions:

```text
go to bed 1 -> go to desk 1 -> go to bed 1 -> take pillow 1 from bed 1 -> examine pillow 1 -> move pillow 1 to bed 1 -> go to desk 1 -> go to bed 1 -> examine bed 1 -> go to sidetable 1 -> go to bed 1 -> inventory -> look at pillow 1 -> inventory -> inventory -> look pillow 1 -> look pillow 1 -> go to sidetable 1 -> go to bed 1 -> go to desklamp -> go to bed 1 -> look at pillow 1 -> look at pillow 2 -> go to sidetable 1 -> go to desklamp -> look at sidetable 2 -> go to desk 1 -> look at sidetable 1 -> look at sidetable 1 -> go to desk 1 -> go to sidetable 1 -> go to desk 1 -> look at sidetable 1 -> go to sidetable 2 -> go to desk 1 -> go to sidetable 2 -> look -> use desklamp 1 -> look -> go to desk 1 -> go to sidetable 1 -> go to desk 1 -> take pillow from desk 1 -> look at desk 1 -> look at desk 1 -> go to sidetable 1 -> look at sidetable 2 -> go to desk 1 -> look at desk 1 -> go to sidetable 1
```

`lexiflux_step45` actual actions:

```text
go to desk 1 -> go to shelf 1 -> go to desk 1 -> look at desk 1 -> go to shelf 2 -> go to desk 1 -> go to sidetable 1 -> go to desk 1 -> look -> go to sidetable 1 -> go to desk 1 -> go to desk 1 -> go to desk 1 -> examine desk 1 -> go to bed 1 -> examine pillow 1 -> take pillow 1 from bed 1 -> examine pillow 1 -> go to desk 1 -> look -> examine pillow 1 -> go to sidetable 1 -> go to pillow 1 -> examine pillow 1 -> examine sidetable 1 -> go to sidetable 2 -> examine pillow 1 -> use desklamp 1
```

#### 7. `put a clean ladle in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.680
- `lexiflux_step45`: success, 28 turns, revisit=0.500

`beta0_step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to diningtable 1 -> go to cabinet 1 -> inventory -> inventory -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> put ladle 1 on diningtable 1 -> inventory -> look at diningtable 1 -> look at diningtable 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> go to diningtable 1 -> examine ladle 1 -> go to diningtable 1 -> move ladle 1 to diningtable 1 -> examine diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine ladle 1 from diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> inventory -> go to diningtable 1
```

`lexiflux_step45` actual actions:

```text
go to drawer 1 -> open drawer 1 -> open drawer 2 -> go to drawer 4 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> look at ladle on diningtable 1 -> go to diningtable 1 -> take ladle 1 from diningtable 1 -> go to diningtable 1 -> move ladle 1 to diningtable 1 -> examine ladle 1 -> examine ladle 1 -> take ladle 1 from diningtable 1 -> move ladle 1 to diningtable 1 -> go to sinkbasin 1 -> take dishsponge 2 from sinkbasin 1 -> clean dishsponge 2 with sinkbasin 1 -> go to diningtable 1 -> move dishsponge 2 to diningtable 1 -> take ladle 1 from diningtable 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to diningtable 1 -> move ladle 1 to diningtable 1
```

#### 8. `put a clean butterknife in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.580
- `lexiflux_step45`: success, 32 turns, revisit=0.469

`beta0_step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take butterknife 2 from countertop 1 -> go to countertop 2 -> examine butterknife 2 -> move butterknife 2 to diningtable 1 -> move butterknife 2 to diningtable 1 -> examine diningtable 1 -> move butterknife 2 to countertop 2 -> go to cabinet 1 -> go to diningtable 1 -> take butterknife 1 from diningtable 1 -> move butterknife 1 to diningtable 1 -> clean diningtable 1 -> examine diningtable 1 -> take butterknife 1 from diningtable 1 -> examine butterknife 1 -> move butterknife 1 to diningtable 1 -> inventory -> examine diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> take butterknife 1 from diningtable 1 -> examine butterknife 1 -> go to diningtable 1 -> examine diningtable 1 -> go to cabinet 1 -> examine cabinet 2 -> examine diningtable 1 -> examine cabinet 2 -> examine cabinet 1 -> go to diningtable 1 -> go to countertop 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 2 -> go to diningtable 1 -> go to cabinet 3 -> go to cabinet 1 -> go to diningtable 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 2
```

`lexiflux_step45` actual actions:

```text
go to drawer 1 -> open drawer 1 -> open drawer 2 -> go to cabinet 1 -> go to drawer 2 -> open drawer 3 -> go to cabinet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to diningtable 1 -> take butterknife 1 from diningtable 1 -> examine butterknife 1 -> move butterknife 1 to diningtable 1 -> take butterknife 1 from diningtable 1 -> move butterknife 1 to diningtable 1 -> take butterknife 1 from diningtable 1 -> move butterknife 1 to sinkbasin 1 -> examine butterknife 1 -> go to diningtable 1 -> inventory -> move butterknife 1 to diningtable 1 -> inventory -> inventory -> take butterknife 1 from diningtable 1 -> go to sinkbasin 1 -> clean butterknife 1 with sinkbasin 1 -> go to diningtable 1 -> move butterknife 1 to diningtable 1
```

#### 9. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.600
- `lexiflux_step45`: success, 34 turns, revisit=0.382

`beta0_step45` actual actions:

```text
go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> take spraybottle 1 from cabinet 3 -> go to toilet 1 -> move spraybottle 1 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> go to toilet 1 -> go to toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine soapbar 2 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> examine soapbar 1 -> go to cabinet 1 -> close cabinet 1 -> go to cabinet 2 -> go to toilet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to toilet 1 -> examine soapbar 1 from toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> go to sinkbasin 1 -> inventory -> go to toilet 1 -> take soapbar 1 from toilet 1 -> go to sinkbasin 1
```

`lexiflux_step45` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to countertop 1 -> take soapbar 3 from countertop 1 -> go to toilet 1 -> move soapbar 3 to toilet 1 -> examine toilet 1 -> take soapbar 3 from toilet 1 -> examine soapbar 3 -> move soapbar 3 to sinkbasin 1 -> examine soapbar 3 -> go to cabinet 1 -> move soapbar 3 to toilet 1 -> examine soapbar 3 -> go to cabinet 1 -> go to countertop 1 -> move soapbar 3 to countertop 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to countertop 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> go to sinkbasin 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1
```

#### 10. `put a cool bowl in cabinet.`

- task family: `cool`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.660
- `lexiflux_step45`: success, 35 turns, revisit=0.371

`beta0_step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to diningtable 1 -> take bowl 1 from diningtable 1 -> go to cabinet 1 -> move bowl 1 to cabinet 1 -> take bowl 1 from cabinet 1 -> close cabinet 1 -> inventory -> go to cabinet 2 -> open cabinet 2 -> close cabinet 2 -> go to diningtable 1 -> go to diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> inventory -> go to cabinet 2 -> open cabinet 2 -> move bowl 1 to countertop 1 -> go to cabinet 1 -> move bowl 1 to cabinet 1 -> close cabinet 1 -> open cabinet 1 -> take bowl 1 from cabinet 1 -> move bowl 1 to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> close cabinet 2 -> go to fridge 1 -> inventory -> go to cabinet 1 -> take bowl 1 from inventory -> take bowl 1 from cabinet 1 -> close cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 3 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1
```

`lexiflux_step45` actual actions:

```text
go to diningtable 1 -> take bowl 1 from diningtable 1 -> go to cabinet 1 -> open cabinet 1 -> go to diningtable 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to cabinet 1 -> move bowl 1 to cabinet 2 -> go to cabinet 1 -> go to cabinet 1 -> move bowl 1 to cabinet 1 -> close cabinet 1 -> open cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> take bowl 1 from cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> open cabinet 3 -> inventory -> go to cabinet 6 -> examine cabinet 6 -> open cabinet 6 -> move bowl 1 to cabinet 3 -> take bowl 1 from cabinet 3 -> go to fridge 1 -> cool bowl 1 with fridge 1 -> go to cabinet 3 -> move bowl 1 to cabinet 3
```

#### 11. `cool some bread and put it in countertop.`

- task family: `cool`
- first differing action: turn 1
- `beta0_step45`: failure, 50 turns, revisit=0.720
- `lexiflux_step45`: success, 45 turns, revisit=0.600

`beta0_step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to fridge 1 -> inventory -> go to countertop 1 -> examine countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to diningtable 1 -> go to cabinet 1 -> go to diningtable 1 -> go to fridge 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 3 -> go to cabinet 10 -> open cabinet 10 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> go to countertop 1
```

`lexiflux_step45` actual actions:

```text
go to diningtable 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to stoveburner 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to diningtable 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to countertop 1 -> go to fridge 1 -> inventory -> go to countertop 1 -> examine fridge 1 -> go to countertop 1 -> examine stoveburner 2 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> go to cabinet 3 -> go to countertop 1 -> go to countertop 2 -> take bread 1 from countertop 2 -> go to fridge 1 -> cool bread 1 with fridge 1 -> go to fridge 1 -> go to countertop 1 -> move bread 1 to countertop 1
```

### lexiflux_step45 losses

#### 1. `heat some mug and put it in cabinet.`

- task family: `heat`
- first differing action: turn 4
- `beta0_step45`: success, 8 turns, revisit=0.000
- `lexiflux_step45`: failure, 50 turns, revisit=0.520

`beta0_step45` actual actions:

```text
go to diningtable 1 -> take mug 1 from diningtable 1 -> go to coffeemachine 1 -> go to microwave 1 -> open microwave 1 -> heat mug 1 with microwave 1 -> go to cabinet 1 -> move mug 1 to cabinet 1
```

`lexiflux_step45` actual actions:

```text
go to diningtable 1 -> take mug 1 from diningtable 1 -> go to coffeemachine 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to coffeemachine 1 -> go to cabinet 1 -> move mug 1 to microwave 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> move mug 1 to cabinet 1 -> go to stoveburner 1 -> go to stoveburner 2 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to microwave 1 -> go to fridge 1 -> open fridge 1 -> take egg 1 from fridge 1 -> go to microwave 1 -> heat egg 1 with microwave 1 -> go to fridge 1 -> cool egg 1 with fridge 1 -> go to microwave 1 -> examine microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to microwave 1 -> inventory -> go to countertop 1 -> examine mug 3 -> examine mug 3 -> examine countertop 1 -> go to stoveburner 1 -> go to countertop 1 -> examine mug 3 -> go to stoveburner 1 -> go to countertop 1 -> go to cabinet 1 -> move mug 1 to stoveburner 1 -> examine cabinet 1 -> go to stoveburner 1 -> go to cabinet 1 -> go to stoveburner 1 -> examine stoveburner 1 -> go to cabinet 1
```

#### 2. `put two book in desk.`

- task family: `two`
- first differing action: turn 2
- `beta0_step45`: success, 12 turns, revisit=0.333
- `lexiflux_step45`: failure, 50 turns, revisit=0.640

`beta0_step45` actual actions:

```text
go to desk 1 -> inventory -> look -> look -> go to bed 1 -> take book 1 from bed 1 -> go to desk 1 -> move book 1 to desk 1 -> go to bed 1 -> take book 2 from bed 1 -> go to desk 1 -> move book 2 to desk 1
```

`lexiflux_step45` actual actions:

```text
go to desk 1 -> go to shelf 1 -> go to shelf 2 -> take pen 1 from shelf 2 -> go to desk 1 -> move pen 1 to desk 1 -> take pen 2 from desk 1 -> move pen 2 to desk 1 -> inventory -> go to desk 1 -> inventory -> go to shelf 1 -> take pencil 1 from shelf 1 -> go to desk 1 -> move pencil 1 to desk 1 -> go to sidetable 1 -> go to desk 1 -> go to sidetable 1 -> take cd 1 from sidetable 1 -> go to desk 1 -> move cd 1 to desk 1 -> inventory -> take pencil 1 from desk 1 -> go to desk 1 -> examine desk 1 -> go to desk 1 -> examine desk 1 -> go to shelf 1 -> go to desk 1 -> move pencil 1 to desk 1 -> go to shelf 1 -> go to desk 1 -> take pencil 1 from desk 1 -> go to shelf 1 -> go to desk 1 -> go to shelf 1 -> go to desk 1 -> move pencil 1 to desk 1 -> go to sidetable 1 -> go to desk 1 -> take book from shelf 1 to desk 1 -> examine desk 1 -> go to shelf 1 -> take box 1 from shelf 1 -> go to desk 1 -> examine desk 1 -> go to shelf 1 -> examine drawer 1 -> go to desk 1 -> go to shelf 1
```

#### 3. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: success, 14 turns, revisit=0.214
- `lexiflux_step45`: failure, 50 turns, revisit=0.760

`beta0_step45` actual actions:

```text
go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> move soapbar 1 to toilet 1 -> inventory -> move soapbar 1 to sinkbasin 1 -> take soapbar 1 from sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1
```

`lexiflux_step45` actual actions:

```text
go to sinkbasin 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> go to toilet 1 -> examine soapbar 1 -> go to toilet 1 -> go to countertop 1 -> move soapbar 1 to toilet 1 -> examine countertop 1 -> move soapbar 1 to toilet 1 -> examine countertop 1 -> move soapbar 1 to countertop 1 -> go to toilet 1 -> take soapbar 1 from countertop 1 -> take soapbar 1 from toilet 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to sinkbasin 1 -> go to toilet 1 -> go to toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> go to toilet 1 -> go to toilet 1 -> examine toilet 1 -> examine soapbar 1 -> go to sinkbasin 1 -> go to toilet 1 -> go to sinkbasin 1 -> examine toilet 1 -> go to toilet 1 -> examine sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to toilet 1 -> examine toilet 1 -> go to countertop 1 -> go to toilet 1 -> go to countertop 1
```

#### 4. `look at pillow under the desklamp.`

- task family: `look`
- first differing action: turn 1
- `beta0_step45`: success, 19 turns, revisit=0.421
- `lexiflux_step45`: failure, 50 turns, revisit=0.800

`beta0_step45` actual actions:

```text
go to bed 1 -> go to desk 1 -> go to desk 1 -> go to bed 1 -> look at sidetable 1 -> look at bed 1 -> take pillow 1 from bed 1 -> go to sidetable 1 -> go to desk 1 -> go to bed 1 -> go to sidetable 1 -> go to desk 1 -> examine pillow 1 -> inventory -> look sidetable 1 -> look sidetable 1 -> examine pillow 1 -> go to sidetable 2 -> use desklamp 1
```

`lexiflux_step45` actual actions:

```text
go to desk 1 -> go to bed 1 -> go to sidetable 1 -> go to bed 1 -> take pillow 1 from bed 1 -> go to desk 1 -> examine pillow 1 -> go to bed 1 -> examine pillow 1 -> examine pillow 1 -> go to desk 1 -> go to pillow 1 -> examine pillow 1 -> examine desk 1 -> examine pillow 1 -> examine desk 1 -> examine pillow 1 -> go to sidetable 1 -> go to desk 1 -> examine desk 1 -> examine desk 1 -> look -> examine pillow 1 -> go to pillow 1 -> go to desk 1 -> examine desk 1 -> examine sidetable 1 -> examine desk 1 -> go to pillow 1 -> examine desk 1 -> examine pillow 1 -> look -> go to desk 1 -> examine pillow 1 -> go to desk 1 -> examine desk 1 -> examine pillow 1 -> inventory -> inventory -> examine pillow 1 -> go to desk 1 -> go to desk 1 -> examine pillow 1 -> examine desk 1 -> examine pillow 1 -> examine pillow 1 -> examine desk 1 -> look -> examine desk 1 -> look
```

#### 5. `clean some spatula and put it in diningtable.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: success, 22 turns, revisit=0.409
- `lexiflux_step45`: failure, 50 turns, revisit=0.600

`beta0_step45` actual actions:

```text
go to countertop 1 -> go to countertop 1 -> go to countertop 2 -> take spatula 1 from countertop 2 -> move spatula 1 to countertop 2 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> take spatula 2 from diningtable 1 -> go to sinkbasin 1 -> clean spatula 2 with sinkbasin 1 -> move spatula 2 to diningtable 1 -> inventory -> go to diningtable 1 -> move spatula 2 to diningtable 1
```

`lexiflux_step45` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to countertop 1 -> go to drawer 2 -> open drawer 1 -> open drawer 2 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to countertop 1 -> go to cabinet 1 -> take plate 1 from cabinet 1 -> go to stoveburner 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> examine diningtable 1 -> go to cabinet 1 -> go to cabinet 2 -> go to diningtable 1 -> move spatula 2 to sinkbasin 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine spatula 2 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> move spatula 2 to sinkbasin 1 -> clean spatula 2 with sinkbasin 1 -> go to diningtable 1 -> inventory -> go to diningtable 1 -> examine diningtable 1 -> move plate 1 to countertop 1 -> examine diningtable 1 -> move spatula 2 to diningtable 1 -> examine diningtable 1 -> go to sinkbasin 1 -> clean spatula 2 with sinkbasin 1 -> go to diningtable 1 -> move spatula 2 to diningtable 1 -> go to sinkbasin 1 -> go to diningtable 1 -> go to sinkbasin 1 -> inventory -> clean plate 1 with sinkbasin 1 -> go to sinkbasin 1 -> go to diningtable 1
```

#### 6. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0_step45`: success, 25 turns, revisit=0.480
- `lexiflux_step45`: failure, 50 turns, revisit=0.720

`beta0_step45` actual actions:

```text
go to sinkbasin 1 -> go to drawer 1 -> open drawer 1 -> take soapbar 2 from drawer 1 -> go to toilet 1 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> examine toilet 1 -> take soapbar 2 from toilet 1 -> move soapbar 2 to toilet 1 -> inventory -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> examine soapbar 2 -> move soapbar 2 to toilet 1 -> take soapbar 2 from toilet 1 -> examine soapbar 2 -> go to sinkbasin 1 -> move soapbar 2 to sinkbasin 1 -> go to toilet 1 -> go to sinkbasin 1 -> take soapbar 2 from sinkbasin 1 -> clean soapbar 2 with sinkbasin 1 -> go to toilet 1 -> move soapbar 2 to toilet 1
```

`lexiflux_step45` actual actions:

```text
go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> put soapbar 1 in toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take cloth 2 from toilet 1 -> move soapbar 1 to toilet 1 -> examine soapbar 1 -> go to countertop 1 -> go to toilet 1 -> examine soapbar 1 -> move cloth 2 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take cloth 2 from toilet 1 -> go to sinkbasin 1 -> clean cloth 2 with sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> go to sinkbasin 1 -> clean cloth 2 with sinkbasin 1 -> go to toilet 1 -> examine soapbar 1 -> move cloth 2 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> go to toilet 1 -> inventory -> inventory -> go to toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1
```

#### 7. `put a cool plate in cabinet.`

- task family: `cool`
- first differing action: turn 3
- `beta0_step45`: success, 31 turns, revisit=0.484
- `lexiflux_step45`: failure, 50 turns, revisit=0.460

`beta0_step45` actual actions:

```text
go to diningtable 1 -> take plate 1 from diningtable 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> move plate 1 to cabinet 1 -> go to freezer 1 -> take plate 1 from cabinet 1 -> inventory -> go to cabinet 7 -> move plate 1 to cabinet 7 -> go to cabinet 7 -> examine cabinet 7 -> inventory -> go to cabinet 7 -> go to cabinet 7 -> inventory -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to countertop 2 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to cabinet 7 -> examine cabinet 7 -> take plate 1 from cabinet 7 -> go to fridge 1 -> cool plate 1 with fridge 1 -> go to cabinet 1 -> move plate 1 to cabinet 1
```

`lexiflux_step45` actual actions:

```text
go to diningtable 1 -> take plate 1 from diningtable 1 -> go to cabinet 12 -> open cabinet 12 -> move plate 1 to cabinet 12 -> go to fridge 1 -> open fridge 1 -> take plate 1 from cabinet 12 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 2 -> examine cabinet 2 -> examine cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 2 -> go to cabinet 1 -> examine countertop 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 11 -> open cabinet 11 -> go to cabinet 1 -> go to cabinet 7 -> go to cabinet 10 -> open cabinet 10 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> open cabinet 4 -> go to cabinet 1 -> inventory -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 7 -> go to cabinet 2 -> go to cabinet 8 -> open cabinet 8 -> go to cabinet 1 -> examine cabinet 7 -> go to cabinet 1
```

#### 8. `put a cool tomato in microwave.`

- task family: `cool`
- first differing action: turn 1
- `beta0_step45`: success, 45 turns, revisit=0.578
- `lexiflux_step45`: failure, 50 turns, revisit=0.580

`beta0_step45` actual actions:

```text
go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> inventory -> go to garbagecan 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 2 -> go to cabinet 3 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to microwave 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> examine diningtable 1 -> go to microwave 1 -> open microwave 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 10 -> open cabinet 10 -> go to cabinet 1 -> go to fridge 1 -> go to diningtable 1 -> take tomato 2 from diningtable 1 -> go to microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to fridge 1 -> go to microwave 1 -> move tomato 2 to microwave 1
```

`lexiflux_step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 10 -> go to cabinet 11 -> open cabinet 11 -> go to fridge 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 8 -> open cabinet 8 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to fridge 2 -> go to cabinet 11 -> go to countertop 1 -> go to cabinet 12 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 4 -> go to cabinet 3 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 4 -> go to cabinet 5 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 5 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to cabinet 1
```

#### 9. `put a cool tomato in countertop.`

- task family: `cool`
- first differing action: turn 2
- `beta0_step45`: success, 45 turns, revisit=0.622
- `lexiflux_step45`: failure, 50 turns, revisit=0.680

`beta0_step45` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to drawer 1 -> go to countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to stoveburner 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> inventory -> inventory -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> go to garbagecan 1 -> take tomato 2 from garbagecan 1 -> go to countertop 1 -> go to microwave 1 -> examine tomato 2 -> go to countertop 1 -> move tomato 2 to countertop 1 -> inventory -> go to fridge 1 -> look -> go to countertop 1 -> take tomato 2 from countertop 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to countertop 1 -> move tomato 2 to countertop 1
```

`lexiflux_step45` actual actions:

```text
go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> examine countertop 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 3 -> go to fridge 1 -> go to countertop 3 -> take potato 1 from countertop 3 -> go to fridge 1 -> cool potato 1 with fridge 1 -> go to countertop 1 -> move potato 1 to countertop 1 -> examine countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to fridge 1 -> take tomato 1 from countertop 1 -> go to countertop 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> look -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> take tomato 1 from fridge 1 -> go to countertop 1 -> go to fridge 1
```
