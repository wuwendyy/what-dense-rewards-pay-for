# ALFWorld matched validation flip-behavior audit

Comparison: `LexiFlux − beta0`.

Matched identity occurrences: `128` / 128 left and 128 right (left coverage 100.0%, right 100.0%).

| outcome class | pairs | first action same | first divergence turn |
|---|---:|---:|---:|
| both fail | 53 | 49.1% | 0.0 |
| LexiFlux gain | 26 | 53.8% | 1.0 |
| LexiFlux loss | 8 | 25.0% | 0.0 |
| both success | 41 | 51.2% | 0.5 |

| overall paired metric | mean delta | identity-cluster CI95 |
|---|---:|---:|
| episode_length | -7.3359 | [-10.5242, -4.1393] |
| valid_action_rate | +0.497 pp | [+0.267 pp, +0.794 pp] |
| distinct_action_rate | +8.600 pp | [+4.351 pp, +12.808 pp] |
| revisited_action_rate | -8.600 pp | [-12.808 pp, -4.351 pp] |
| consecutive_repeat_rate | -1.127 pp | [-2.074 pp, -0.221 pp] |
| navigation_rate | -4.460 pp | [-7.312 pp, -1.549 pp] |
| observation_rate | -1.891 pp | [-4.435 pp, +0.606 pp] |

The comparison uses only matched initial-state occurrences. Action sequence divergence is expected under stochastic decoding; the table is useful for behavioral localization, not proof that the first differing action caused the final outcome.

Flip-class summaries condition on a post-treatment variable. They must not be reported as causal mediation or mechanism effect sizes.

## Actual matched flip trajectories

Selection rule: shortest successful trajectory on the side that succeeds, then lowest revisit rate, with a deterministic identity tie-break. These are auditable examples, not manually selected success stories.

### LexiFlux gains

#### 1. `put a candle in toilet.`

- task family: `place`
- first differing action: turn 1
- `beta0`: failure, 50 turns, revisit=0.600
- `LexiFlux`: success, 4 turns, revisit=0.000

`beta0` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to garbagecan 1 -> go to toilet 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> go to toilet 1 -> go to cabinet 1 -> go to toilet 1 -> go to cabinet 1 -> take soapbar 1 from cabinet 1 -> go to toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> take spraybottle 1 from toilet 1 -> examine toilet 1 -> inventory -> examine toilet 1 -> examine toilet 1 -> move spraybottle 1 to toilet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> go to countertop 1 -> move soapbar 1 to toilet 1 -> examine countertop 1 -> move soapbar 1 to toilet 1 -> examine countertop 1 -> move candle 4 to toilet 1 -> examine countertop 1 -> go to toilet 1 -> go to countertop 1 -> move candle 4 to toilet 1 -> examine countertop 1 -> examine toilet 1 -> go to cabinet 1 -> go to toilet 1 -> examine spraybottle 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine toilet 1 -> move soapbar 1 to toilet 1 -> go to countertop 1 -> take candle 3 from countertop 1 -> go to toilet 1 -> go to toiletpaperhanger 1 -> go to cabinet 1
```

`LexiFlux` actual actions:

```text
go to countertop 1 -> take candle 3 from countertop 1 -> go to toilet 1 -> move candle 3 to toilet 1
```

#### 2. `put a cool cup in sidetable.`

- task family: `cool`
- first differing action: turn 1
- `beta0`: failure, 50 turns, revisit=0.560
- `LexiFlux`: success, 6 turns, revisit=0.000

`beta0` actual actions:

```text
go to sidetable 1 -> examine sidetable 1 -> go to fridge 1 -> inventory sidetable 1 -> go to sidetable 1 -> go to fridge 1 -> go to cabinet 1 -> go to sidetable 1 -> take cup 2 from sidetable 1 -> go to fridge 1 -> open fridge 1 -> go to sidetable 1 -> examine cup 2 -> move cup 2 to sidetable 1 -> go to fridge 1 -> go to sidetable 1 -> go to fridge 1 -> take cup 2 from fridge 1 -> go to fridge 1 -> go to sidetable 1 -> go to fridge 1 -> go to sidetable 1 -> take cup 2 from sidetable 1 -> put cup 2 in sidetable 1 -> go to sidetable 1 -> go to cabinet 1 -> open cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> move cup 2 to cabinet 1 -> go to sidetable 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to countertop 1 -> examine sidetable 1 -> take cup 1 from countertop 1 -> move cup 1 to sidetable 1 -> examine sidetable 1 -> examine countertop 1 -> examine cup 1 -> go to fridge 1 -> go to countertop 1 -> inventory -> go to sidetable 1 -> move cup 1 to sidetable 1 -> examine sidetable 1 -> examine sidetable 1 -> take cup 1 from sidetable 1
```

`LexiFlux` actual actions:

```text
go to countertop 1 -> take cup 1 from countertop 1 -> go to fridge 1 -> cool cup 1 with fridge 1 -> go to sidetable 1 -> move cup 1 to sidetable 1
```

#### 3. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0`: failure, 50 turns, revisit=0.660
- `LexiFlux`: success, 6 turns, revisit=0.167

`beta0` actual actions:

```text
go to fridge 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> take bowl 1 from cabinet 1 -> go to sinkbasin 1 -> clean bowl 1 with sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine ladle 1 -> go to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> clean bowl 1 with sinkbasin 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> go to countertop 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> go to sinkbasin 1 -> go to bowl 1 -> go to ladle 1 -> clean bowl 1 with sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> clean bowl 1 with sinkbasin 1 -> go to cabinet 2 -> examine cabinet 2 -> go to sinkbasin 1 -> inventory -> clean bowl 1 with sinkbasin 1 -> go to countertop 1 -> clean ladle 1 with sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> move ladle 1 to countertop 1 -> inventory -> inventory -> move bowl 1 to countertop 1 -> go to sinkbasin 1 -> take ladle 1 from sinkbasin 1 -> go to countertop 1 -> examine ladle 1 -> go to sinkbasin 1 -> take ladle 1 from sinkbasin 1 -> inventory -> go to countertop 1 -> go to sinkbasin 1
```

`LexiFlux` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

#### 4. `clean some ladle and put it in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0`: failure, 50 turns, revisit=0.620
- `LexiFlux`: success, 6 turns, revisit=0.167

`beta0` actual actions:

```text
go to cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 2 -> take soapbottle 1 from cabinet 2 -> go to sinkbasin 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 5 -> go to cabinet 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to fridge 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> move soapbottle 1 to countertop 1 -> go to sinkbasin 1 -> take ladle 1 from countertop 1 -> examine sinkbasin 1 -> take ladle 1 from sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to cabinet 1 -> take bowl 1 from cabinet 1 -> go to sinkbasin 1 -> clean bowl 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1 -> go to sinkbasin 1 -> move ladle 1 to sinkbasin 1 -> clean bowl 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1 -> examine ladle 1 -> inventory -> inventory
```

`LexiFlux` actual actions:

```text
go to countertop 1 -> take ladle 1 from countertop 1 -> go to sinkbasin 1 -> clean ladle 1 with sinkbasin 1 -> go to countertop 1 -> move ladle 1 to countertop 1
```

#### 5. `put some watch on sidetable.`

- task family: `place`
- first differing action: turn 1
- `beta0`: failure, 50 turns, revisit=0.620
- `LexiFlux`: success, 7 turns, revisit=0.143

`beta0` actual actions:

```text
go to sidetable 1 -> go to sidetable 2 -> go to sidetable 1 -> inventory -> go to sidetable 2 -> take creditcard 1 from sidetable 2 -> inventory -> move creditcard 1 to sidetable 2 -> go to sidetable 1 -> go to sidetable 2 -> take remotecontrol 2 from sidetable 2 -> go to sidetable 1 -> inventory -> go to tvstand 1 -> go to sidetable 2 -> examine remotecontrol 2 -> go to sidetable 1 -> move remotecontrol 2 to sidetable 1 -> examine sidetable 1 -> inventory -> take remotecontrol 2 from sidetable 1 -> put remotecontrol 2 to sidetable 1 -> examine remotecontrol 2 -> go to sidetable 2 -> move remotecontrol 2 to sidetable 2 -> take creditcard 1 from sidetable 2 -> go to sidetable 1 -> go to drawer 1 -> go to sidetable 2 -> go to sidetable 3 -> examine sidetable 3 -> go to sidetable 1 -> go to sidetable 3 -> examine sidetable 3 -> go to sidetable 1 -> inventory -> move creditcard 1 to sidetable 1 -> examine sidetable 1 -> inventory -> take creditcard 1 from sidetable 1 -> move creditcard 1 to sidetable 1 -> go to sidetable 1 -> go to sidetable 1 -> inventory -> go to sidetable 2 -> inventory -> go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to drawer 1
```

`LexiFlux` actual actions:

```text
go to coffeetable 1 -> take watch 1 from coffeetable 1 -> move watch 1 to sidetable 1 -> inventory -> examine watch 1 -> go to sidetable 1 -> move watch 1 to sidetable 1
```

#### 6. `put two alarmclock in dresser.`

- task family: `two`
- first differing action: turn 1
- `beta0`: failure, 50 turns, revisit=0.660
- `LexiFlux`: success, 8 turns, revisit=0.250

`beta0` actual actions:

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> inventory -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> open drawer 3 -> go to dresser 1 -> go to drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to drawer 3 -> take pencil 1 from drawer 3 -> go to dresser 1 -> examine dresser 1 -> go to drawer 1 -> go to dresser 1 -> examine dresser 1 -> go to drawer 1 -> examine drawer 2 -> go to drawer 2 -> go to dresser 1 -> go to drawer 1 -> close drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to dresser 1 -> go to drawer 1 -> open drawer 1 -> go to drawer 2 -> close drawer 2 -> go to dresser 1 -> go to drawer 1 -> go to dresser 1 -> go to drawer 2 -> open drawer 2 -> go to dresser 1 -> go to dresser 1 -> examine desk 1 -> go to dresser 2 -> examine dresser 1 -> examine dresser 1 -> go to desk 1 -> move alarmclock 1 to dresser 1
```

`LexiFlux` actual actions:

```text
go to desk 1 -> take alarmclock 1 from desk 1 -> go to dresser 1 -> move alarmclock 1 to dresser 1 -> go to desk 1 -> take alarmclock 2 from desk 1 -> go to dresser 1 -> move alarmclock 2 to dresser 1
```

### LexiFlux losses

#### 1. `put two spraybottle in toilet.`

- task family: `two`
- first differing action: turn 3
- `beta0`: success, 18 turns, revisit=0.500
- `LexiFlux`: failure, 50 turns, revisit=0.760

`beta0` actual actions:

```text
go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to toilet 1 -> go to shelf 1 -> move spraybottle 2 to shelf 1 -> go to shelf 2 -> go to shelf 1 -> go to shelf 2 -> go to toilet 1 -> inventory -> go to shelf 2 -> take spraybottle 1 from shelf 2 -> go to toilet 1 -> move spraybottle 1 to toilet 1 -> go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to toilet 1 -> move spraybottle 2 to toilet 1
```

`LexiFlux` actual actions:

```text
go to shelf 1 -> take spraybottle 2 from shelf 1 -> go to shelf 2 -> go to shelf 2 -> go to toilet 1 -> move spraybottle 2 to toilet 1 -> examine toilet 1 -> go to shelf 1 -> go to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> go to shelf 1 -> inventory -> inventory -> inventory -> go to toilet 1 -> inventory -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> go to toilet 1 -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> take spraybottle 1 from inventory -> examine toilet 1 -> inventory -> take spraybottle 2 from toilet 1 -> move spraybottle 2 to toilet 1 -> go to toilet 1 -> inventory -> take spraybottle 2 from toilet 1 -> look at toilet 1 -> move spraybottle 2 to toilet 1 -> inventory -> look toilet 1 -> take spraybottle 2 from toilet 1 -> go to toilet 1 -> examine spraybottle 2 -> move spraybottle 2 to toilet 1 -> take spraybottle 2 from toilet 1
```

#### 2. `cool some apple and put it in microwave.`

- task family: `cool`
- first differing action: turn 1
- `beta0`: success, 19 turns, revisit=0.526
- `LexiFlux`: failure, 50 turns, revisit=0.680

`beta0` actual actions:

```text
go to diningtable 1 -> take apple 1 from diningtable 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to fridge 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to diningtable 1 -> go to fridge 1 -> cool apple 1 with fridge 1 -> go to diningtable 1 -> go to diningtable 1 -> move apple 1 to microwave 1 -> examine apple 1 -> go to fridge 1 -> go to microwave 1 -> move apple 1 to microwave 1
```

`LexiFlux` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> look -> go to cabinet 1 -> go to countertop 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 3 -> examine cabinet 20 -> go to microwave 1 -> inventory -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> examine cabinet 2 -> take saltshaker 1 from cabinet 2 -> examine cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 2 -> go to fridge 1 -> go to fridge 2 -> go to fridge 2 -> go to cabinet 1 -> look -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 2 -> go to countertop 1 -> inventory -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 3 -> go to fridge 1
```

#### 3. `put a clean soapbar in toilet.`

- task family: `clean`
- first differing action: turn 1
- `beta0`: success, 32 turns, revisit=0.594
- `LexiFlux`: failure, 50 turns, revisit=0.800

`beta0` actual actions:

```text
go to sinkbasin 1 -> go to sinkbasin 2 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> inventory -> inventory -> move soapbar 1 to toilet 1 -> examine toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> examine toilet 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> move soapbar 1 to toilet 1 -> move soapbar 1 to toilet 1 -> clean soapbar 1 with sinkbasin 1 -> move soapbar 1 to toilet 1 -> clean soapbar 1 with sinkbasin 1 -> move soapbar 1 to toilet 1 -> clean soapbar 1 with sinkbasin 1 -> move soapbar 1 to sinkbasin 1 -> take soapbar 1 from sinkbasin 1 -> move soapbar 1 to toilet 1 -> move soapbar 1 to sinkbasin 1 -> go to sinkbasin 2 -> go to toilet 1 -> go to sinkbasin 1 -> take soapbar 1 from sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to toilet 1 -> move soapbar 1 to toilet 1
```

`LexiFlux` actual actions:

```text
go to countertop 1 -> take soapbar 1 from countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to countertop 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> go to countertop 1 -> go to toilet 1 -> go to countertop 1 -> go to toilet 1 -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> inventory -> move soapbar 1 to toilet 1 -> inventory -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to toilet 1 -> take soapbar 1 from toilet 1 -> examine soapbar 1 -> move soapbar 1 to sinkbasin 1 -> examine soapbar 1 -> move soapbar 1 to toilet 1 -> examine toilet 1 -> go to countertop 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> move soapbar 1 to countertop 1 -> go to toilet 1 -> inventory -> move soapbar 1 to toilet 1
```

#### 4. `put a clean plate in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0`: success, 35 turns, revisit=0.657
- `LexiFlux`: failure, 50 turns, revisit=0.660

`beta0` actual actions:

```text
go to cabinet 1 -> go to diningtable 1 -> go to countertop 1 -> take plate 2 from countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> take plate 3 from countertop 1 -> examine plate 3 -> move plate 3 to countertop 1 -> examine countertop 1 -> take plate 3 from countertop 1 -> examine plate 3 -> move plate 3 to countertop 1 -> examine countertop 1 -> take plate 3 from countertop 1 -> examine plate 3 -> move plate 3 to sinkbasin 1 -> examine countertop 1 -> move plate 3 to countertop 1 -> examine countertop 1 -> inventory -> inventory -> take plate 3 from countertop 1 -> move plate 3 to countertop 1 -> examine plate 3 -> inventory -> examine plate 3 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> take plate 3 from countertop 1 -> go to sinkbasin 1 -> clean plate 3 with sinkbasin 1 -> go to countertop 1 -> move plate 3 to countertop 1
```

`LexiFlux` actual actions:

```text
go to diningtable 1 -> examine plate 2 -> take plate 2 from diningtable 1 -> move plate 2 to countertop 1 -> go to countertop 1 -> examine countertop 1 -> move plate 2 to countertop 1 -> examine countertop 1 -> take plate 3 from countertop 1 -> inventory -> move plate 3 to countertop 1 -> inventory -> take plate 2 from countertop 1 -> go to countertop 2 -> examine plate 2 -> move plate 2 to countertop 2 -> examine countertop 2 -> inventory -> inventory -> take plate 2 from countertop 2 -> go to countertop 1 -> move plate 2 to countertop 1 -> inventory -> take plate 3 from countertop 1 -> go to countertop 1 -> go to diningtable 1 -> go to countertop 1 -> move plate 3 to countertop 1 -> inventory -> take plate 2 from countertop 1 -> examine plate 2 -> move plate 2 to countertop 1 -> inventory -> take plate 2 from countertop 1 -> go to countertop 1 -> move plate 2 to countertop 1 -> inventory -> look at plate 2 on countertop 1 -> inventory -> take plate 2 from countertop 1 -> move plate 2 to countertop 1 -> inventory -> go to countertop 2 -> take plate 1 from countertop 1 -> go to countertop 1 -> go to countertop 2 -> examine plate 3 on countertop 2 -> go to countertop 1 -> go to countertop 2 -> go to diningtable 1
```

#### 5. `put a clean fork in countertop.`

- task family: `clean`
- first differing action: turn 1
- `beta0`: success, 38 turns, revisit=0.447
- `LexiFlux`: failure, 50 turns, revisit=0.720

`beta0` actual actions:

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> inventory -> examine cabinet 1 -> go to fridge 1 -> go to sinkbasin 1 -> examine cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to drawer 1 -> go to cabinet 1 -> go to drawer 1 -> inventory -> go to cabinet 1 -> take dishsponge 1 from cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 10 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to diningtable 1 -> inventory -> examine dishsponge 1 -> move dishsponge 1 to diningtable 1 -> take fork 1 from diningtable 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to diningtable 1 -> examine diningtable 1 -> go to sinkbasin 1 -> clean fork 1 with sinkbasin 1 -> go to countertop 1 -> examine fork 1 -> move fork 1 to countertop 1
```

`LexiFlux` actual actions:

```text
go to diningtable 1 -> take fork 1 from diningtable 1 -> go to countertop 1 -> move fork 1 to countertop 1 -> inventory -> inventory -> take fork 1 from countertop 1 -> inventory -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> inventory -> inventory -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> inventory fork 1 -> inventory -> go to countertop 1 -> inventory -> check inventory -> go to diningtable 1 -> take fork 2 from diningtable 1 -> go to countertop 1 -> move fork 2 to countertop 1 -> take fork 2 from countertop 1 -> move fork 2 to sinkbasin 1 -> move fork 2 to countertop 1 -> take fork 2 from countertop 1 -> move fork 2 to countertop 1 -> inventory -> take fork 2 from countertop 1 -> inventory -> move fork 2 to countertop 1 -> inventory -> inventory -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> move fork 1 to countertop 1 -> take fork 1 from countertop 1 -> examine fork 1 -> move fork 1 to countertop 1 -> take fork 2 from countertop 1 -> move fork 2 to countertop 1 -> take fork 2 from countertop 1 -> move fork 2 to countertop 1 -> examine countertop 1 -> take fork 2 from countertop 1
```

#### 6. `cool some tomato and put it in microwave.`

- task family: `cool`
- first differing action: turn 1
- `beta0`: success, 40 turns, revisit=0.575
- `LexiFlux`: failure, 50 turns, revisit=0.560

`beta0` actual actions:

```text
go to countertop 1 -> take tomato 1 from countertop 1 -> go to fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> move tomato 1 to microwave 1 -> move tomato 1 to fridge 1 -> examine tomato 1 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> go to microwave 1 -> move tomato 1 to microwave 1 -> close microwave 1 -> examine microwave 1 -> open microwave 1 -> go to fridge 1 -> go to fridge 1 -> close microwave 1 -> go to cabinet 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> take tomato 2 from countertop 1 -> examine countertop 1 -> go to microwave 1 -> heat tomato 2 with microwave 1 -> go to fridge 1 -> cool tomato 2 with fridge 1 -> go to fridge 1 -> go to microwave 1 -> move tomato 2 to microwave 1
```

`LexiFlux` actual actions:

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 3 -> open cabinet 3 -> go to fridge 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> examine fridge 1 -> examine tomato 1 -> go to fridge 1 -> go to drawer 1 -> examine drawer 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> inventory -> examine tomato 1 -> go to microwave 1 -> heat tomato 1 with microwave 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to fridge 1 -> go to microwave 1 -> heat tomato 1 with microwave 1 -> open microwave 1 -> go to countertop 1 -> move tomato 2 to microwave 1 -> move tomato 1 to microwave 1 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> move tomato 1 to countertop 1 -> go to fridge 1 -> go to microwave 1 -> close microwave 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to microwave 1 -> open microwave 1 -> move tomato 1 to microwave 1
```
