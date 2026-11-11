# URC-GRPO actual-rollout counterexample casebook

Post-hoc examples from immutable on-policy rollouts. URC marks failure-only exact cycles only when the complete exact suffix certifies no later lower h*. Examples diagnose the proposed signal; they do not estimate its training effect.

## Population counts

| arm | marked failure | recoverable failure | missing-suffix cycle failure | no-cycle failure | recoverable success |
|---|---:|---:|---:|---:|---:|
| candidate | 1625 | 345 | 598 | 162 | 526 |
| beta0 | 1696 | 391 | 647 | 221 | 406 |

## What kinds of failure actions would URC penalize?

### By task family

| arm | stratum | marked / failure actions | marked rate | share of all marked |
|---|---|---:|---:|---:|
| candidate | clean | 3257 / 22850 | 14.25% | 17.41% |
| candidate | cool | 2551 / 22200 | 11.49% | 13.64% |
| candidate | heat | 2291 / 22750 | 10.07% | 12.25% |
| candidate | look | 1560 / 13400 | 11.64% | 8.34% |
| candidate | place | 3445 / 16850 | 20.45% | 18.42% |
| candidate | two | 5601 / 36300 | 15.43% | 29.94% |
| beta0 | clean | 2978 / 24200 | 12.31% | 17.41% |
| beta0 | cool | 1967 / 23350 | 8.42% | 11.50% |
| beta0 | heat | 2079 / 24500 | 8.49% | 12.16% |
| beta0 | look | 1371 / 13750 | 9.97% | 8.02% |
| beta0 | place | 3591 / 20500 | 17.52% | 21.00% |
| beta0 | two | 5116 / 39550 | 12.94% | 29.91% |

### By action family

| arm | stratum | marked / failure actions | marked rate | share of all marked |
|---|---|---:|---:|---:|
| candidate | missing | 13 / 147 | 8.84% | 0.07% |
| candidate | navigation | 10571 / 61638 | 17.15% | 56.51% |
| candidate | observation | 4150 / 43822 | 9.47% | 22.19% |
| candidate | open_close | 448 / 8615 | 5.20% | 2.40% |
| candidate | other | 18 / 166 | 10.84% | 0.10% |
| candidate | pickup | 1621 / 8644 | 18.75% | 8.67% |
| candidate | placement | 1811 / 9744 | 18.59% | 9.68% |
| candidate | transform | 73 / 1574 | 4.64% | 0.39% |
| beta0 | missing | 12 / 196 | 6.12% | 0.07% |
| beta0 | navigation | 8606 / 58941 | 14.60% | 50.32% |
| beta0 | observation | 4608 / 54528 | 8.45% | 26.94% |
| beta0 | open_close | 521 / 9641 | 5.40% | 3.05% |
| beta0 | other | 19 / 259 | 7.34% | 0.11% |
| beta0 | pickup | 1522 / 9446 | 16.11% | 8.90% |
| beta0 | placement | 1755 / 10964 | 16.01% | 10.26% |
| beta0 | transform | 59 / 1875 | 3.15% | 0.34% |


Categories are diagnostic predicates, not a partition: a failure may contain both a recoverable observable cycle and a separate cycle whose suffix is not fully labeled.

`[URC]` marks action rows that the frozen auxiliary would penalize. All other rows receive zero auxiliary credit.


## Would receive URC negative credit

### 1. candidate · step 16 · `put a cool apple in countertop.`

- outcome: `0`; length: `50`; marked actions: `39` (`78.0%`)
- trajectory UID: `5f403ae1-3270-440d-9d14-1c6b5c3e767b`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 6–8 | 6–8 | 6 | 1 | 0 | 0 |
| 8–9 | 8–9 | 6 | 1 | 0 | 0 |
| 9–10 | 9–10 | 6 | 1 | 0 | 0 |
| 10–11 | 10–11 | 6 | 1 | 0 | 0 |
| 11–14 | 11–14 | 6 | 1 | 0 | 0 |
| 14–15 | 14–15 | 6 | 1 | 0 | 0 |
| 15–17 | 15–17 | 6 | 1 | 0 | 0 |
| 17–18 | 17–18 | 6 | 1 | 0 | 0 |
| 18–19 | 18–19 | 6 | 1 | 0 | 0 |
| 19–22 | 19–22 | 6 | 1 | 0 | 0 |
| 22–23 | 22–23 | 6 | 1 | 0 | 0 |
| 27–28 | 27–28 | 7 | 1 | 0 | 0 |
| 28–30 | 28–30 | 7 | 1 | 0 | 0 |
| 30–31 | 30–31 | 7 | 1 | 0 | 0 |
| 31–32 | 31–32 | 7 | 1 | 0 | 0 |
| 32–34 | 32–34 | 7 | 1 | 0 | 0 |
| 34–36 | 34–36 | 7 | 1 | 0 | 0 |
| 36–37 | 36–37 | 7 | 1 | 0 | 0 |
| 35–39 | 35–39 | 7 | 1 | 0 | 0 |
| 39–40 | 39–40 | 7 | 1 | 0 | 0 |
| 37–42 | 37–42 | 7 | 1 | 0 | 0 |
| 40–43 | 40–43 | 7 | 1 | 0 | 0 |
| 46–48 | 46–48 | 7 | 1 | 0 | 0 |
| 48–49 | 48–49 | 7 | 1 | 0 | 0 |

Actual action / exact-\(h^*\) trace:

```text
00       go to fridge 1 | h*: 6→6
01       open fridge 1 | h*: 6→6
02       go to countertop 1 | h*: 6→6
03       go to cabinet 1 | h*: 6→6
04       go to countertop 1 | h*: 6→6
05       examine countertop 1 | h*: 6→6
06 [URC] go to cabinet 1 | h*: 6→6
07 [URC] go to fridge 1 | h*: 6→6
08 [URC] go to countertop 1 | h*: 6→6
09 [URC] go to fridge 1 | h*: 6→6
10 [URC] go to countertop 1 | h*: 6→6
11 [URC] go to fridge 1 | h*: 6→6
12 [URC] go to supermarket 1 | h*: 6→6
13 [URC] go to supermarket 1 | h*: 6→6
14 [URC] go to countertop 1 | h*: 6→6
15 [URC] go to fridge 1 | h*: 6→6
16 [URC] go to fridge 1 | h*: 6→6
17 [URC] go to countertop 1 | h*: 6→6
18 [URC] go to fridge 1 | h*: 6→6
19 [URC] go to countertop 1 | h*: 6→6
20 [URC] examine fridge 1 | h*: 6→6
21 [URC] examine countertop 1 | h*: 6→6
22 [URC] go to fridge 1 | h*: 6→6
23 [URC] go to countertop 1 | h*: 6→6
24       take potato 1 from countertop 1 | h*: 6→7
25       examine countertop 1 | h*: 7→7
26       inventory | h*: 7→7
27 [URC] go to fridge 1 | h*: 7→7
28 [URC] go to countertop 1 | h*: 7→7
29 [URC] inventory | h*: 7→7
30 [URC] go to fridge 1 | h*: 7→7
31 [URC] go to countertop 1 | h*: 7→7
32 [URC] go to fridge 1 | h*: 7→7
33 [URC] go to fridge 1 | h*: 7→7
34 [URC] go to countertop 1 | h*: 7→7
35 [URC] go to cabinet 1 | h*: 7→7
36 [URC] go to fridge 1 | h*: 7→7
37 [URC] go to cabinet 1 | h*: 7→7
38 [URC] examine cabinet 2 | h*: 7→7
39 [URC] go to countertop 1 | h*: 7→7
40 [URC] go to cabinet 1 | h*: 7→7
41 [URC] examine countertop 1 | h*: 7→7
42 [URC] go to fridge 1 | h*: 7→7
43 [URC] go to countertop 1 | h*: 7→7
44       go to sinkbasin 1 | h*: 7→7
45       go to fridge 1 | h*: 7→7
46 [URC] go to countertop 1 | h*: 7→7
47 [URC] examine countertop 1 | h*: 7→7
48 [URC] go to fridge 1 | h*: 7→7
49 [URC] go to countertop 1 | h*: 7→7
```

### 2. beta0 · step 18 · `put a spraybottle in toilet.`

- outcome: `0`; length: `50`; marked actions: `41` (`82.0%`)
- trajectory UID: `2d093bb2-bf0b-4279-99e5-4cec49368e9c`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 9–10 | 9–10 | 6 | 1 | 0 | 0 |
| 10–14 | 10–14 | 6 | 1 | 0 | 0 |
| 14–18 | 14–18 | 6 | 1 | 0 | 0 |
| 18–19 | 18–19 | 6 | 1 | 0 | 0 |
| 19–20 | 19–20 | 6 | 1 | 0 | 0 |
| 20–21 | 20–21 | 6 | 1 | 0 | 0 |
| 21–23 | 21–23 | 6 | 1 | 0 | 0 |
| 23–25 | 23–25 | 6 | 1 | 0 | 0 |
| 25–26 | 25–26 | 6 | 1 | 0 | 0 |
| 26–28 | 26–28 | 6 | 1 | 0 | 0 |
| 28–29 | 28–29 | 6 | 1 | 0 | 0 |
| 29–31 | 29–31 | 6 | 1 | 0 | 0 |
| 31–32 | 31–32 | 6 | 1 | 0 | 0 |
| 32–34 | 32–34 | 6 | 1 | 0 | 0 |
| 34–35 | 34–35 | 6 | 1 | 0 | 0 |
| 35–36 | 35–36 | 6 | 1 | 0 | 0 |
| 36–37 | 36–37 | 6 | 1 | 0 | 0 |
| 37–42 | 37–42 | 6 | 1 | 0 | 0 |
| 42–43 | 42–43 | 6 | 1 | 0 | 0 |
| 43–45 | 43–45 | 6 | 1 | 0 | 0 |
| 45–46 | 45–46 | 6 | 1 | 0 | 0 |
| 46–47 | 46–47 | 6 | 1 | 0 | 0 |
| 47–48 | 47–48 | 6 | 1 | 0 | 0 |
| 48–49 | 48–49 | 6 | 1 | 0 | 0 |

Actual action / exact-\(h^*\) trace:

```text
00       inventory | h*: 4→4
01       go to towelholder 1 | h*: 4→4
02       take towel 1 from towelholder 1 | h*: 4→5
03       inventory | h*: 5→5
04       go to toilet 1 | h*: 5→6
05       go to towelholder 1 | h*: 6→5
06       inventory | h*: 5→5
07       go to countertop 1 | h*: 5→6
08       examine countertop 1 | h*: 6→6
09 [URC] go to toilet 1 | h*: 6→6
10 [URC] go to countertop 1 | h*: 6→6
11 [URC] inventory | h*: 6→6
12 [URC] go to countertop 1 | h*: 6→6
13 [URC] drop towel 1 | h*: 6→6
14 [URC] go to toilet 1 | h*: 6→6
15 [URC] examine towelholder 1 | h*: 6→6
16 [URC] inventory | h*: 6→6
17 [URC] inventory | h*: 6→6
18 [URC] go to countertop 1 | h*: 6→6
19 [URC] go to toilet 1 | h*: 6→6
20 [URC] go to countertop 1 | h*: 6→6
21 [URC] go to toilet 1 | h*: 6→6
22 [URC] inventory | h*: 6→6
23 [URC] go to countertop 1 | h*: 6→6
24 [URC] examine countertop 1 | h*: 6→6
25 [URC] go to toilet 1 | h*: 6→6
26 [URC] go to countertop 1 | h*: 6→6
27 [URC] go to countertop 1 | h*: 6→6
28 [URC] go to toilet 1 | h*: 6→6
29 [URC] go to countertop 1 | h*: 6→6
30 [URC] go to countertop 1 | h*: 6→6
31 [URC] go to toilet 1 | h*: 6→6
32 [URC] go to countertop 1 | h*: 6→6
33 [URC] examine spraybottle 1 | h*: 6→6
34 [URC] go to toilet 1 | h*: 6→6
35 [URC] go to countertop 1 | h*: 6→6
36 [URC] go to toilet 1 | h*: 6→6
37 [URC] go to countertop 1 | h*: 6→6
38 [URC] go to countertop 1 | h*: 6→6
39 [URC] inventory | h*: 6→6
40 [URC] go to countertop 1 | h*: 6→6
41 [URC] examine countertop 1 | h*: 6→6
42 [URC] go to toilet 1 | h*: 6→6
43 [URC] go to countertop 1 | h*: 6→6
44 [URC] go to spraybottle 1 | h*: 6→6
45 [URC] go to toilet 1 | h*: 6→6
46 [URC] go to countertop 1 | h*: 6→6
47 [URC] go to toilet 1 | h*: 6→6
48 [URC] go to countertop 1 | h*: 6→6
49 [URC] go to toilet 1 | h*: 6→6
```


## Cycle later makes exact progress: protected

### 1. candidate · step 8 · `put two toiletpaper in cabinet.`

- outcome: `0`; length: `50`; marked actions: `0` (`0.0%`)
- trajectory UID: `d05b800a-50d1-470f-a1c5-4d4d70466065`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 8–11 | 8–11 | 8 | 1 | 1 | 1 |
| 15–17 | 15–17 | 8 | 1 | 1 | 1 |
| 14–18 | 14–18 | 8 | 1 | 1 | 1 |
| 17–19 | 17–19 | 8 | 1 | 1 | 1 |
| 18–20 | 18–20 | 8 | 1 | 1 | 1 |
| 19–21 | 19–21 | 8 | 1 | 1 | 1 |
| 20–23 | 20–23 | 8 | 1 | 1 | 1 |
| 23–25 | 23–25 | 8 | 1 | 1 | 1 |
| 25–26 | 25–26 | 7 | 1 | 1 | 1 |
| 24–27 | 24–27 | 8 | 1 | 1 | 1 |
| 27–28 | 27–28 | 7 | 1 | 1 | 1 |
| 26–29 | 26–29 | 8 | 1 | 1 | 1 |
| 28–30 | 28–30 | 8 | 1 | 1 | 1 |
| 29–31 | 29–31 | 7 | 1 | 1 | 1 |
| 38–40 | 38–40 | 5 | 1 | 1 | 1 |
| 37–41 | 37–41 | 4 | 1 | 1 | 1 |
| 47–48 | 47–48 | 3 | 1 | 1 | 1 |

Actual action / exact-\(h^*\) trace:

```text
00       go to toilet 1 | h*: 9→8
01       go to cabinet 1 | h*: 8→9
02       inventory | h*: 9→9
03       open cabinet 1 | h*: 9→8
04       go to cabinet 2 | h*: 8→8
05       open cabinet 2 | h*: 8→8
06       take a toilet paper from the environment | h*: 8→8
07       go to toiletpaperhanger 1 | h*: 8→8
08       go to cabinet 1 | h*: 8→8
09       inventory | h*: 8→8
10       inventory | h*: 8→8
11       go to toiletpaperhanger 1 | h*: 8→8
12       go to countertop 1 | h*: 8→8
13       go to cabinet 1 | h*: 8→8
14       go to toiletpaperhanger 1 | h*: 8→8
15       go to cabinet 2 | h*: 8→8
16       inventory | h*: 8→8
17       go to toiletpaperhanger 1 | h*: 8→8
18       go to cabinet 1 | h*: 8→8
19       go to cabinet 2 | h*: 8→8
20       go to toiletpaperhanger 1 | h*: 8→8
21       go to cabinet 1 | h*: 8→8
22       inventory | h*: 8→8
23       go to cabinet 2 | h*: 8→8
24       go to toilet 1 | h*: 8→7
25       go to cabinet 1 | h*: 7→8
26       go to toilet 1 | h*: 8→7
27       go to cabinet 2 | h*: 7→8
28       go to toilet 1 | h*: 8→7
29       go to cabinet 1 | h*: 7→8
30       go to cabinet 2 | h*: 8→8
31       go to toilet 1 | h*: 8→7
32       take toiletpaper 1 from toilet 1 | h*: 7→6
33       go to toilet 1 | h*: 6→6
34       inventory | h*: 6→6
35       go to cabinet 1 | h*: 6→5
36       move toiletpaper 1 to cabinet 1 | h*: 5→4
37       close cabinet 1 | h*: 4→5
38       go to cabinet 2 | h*: 5→5
39       go to toilet 1 | h*: 5→4
40       go to cabinet 1 | h*: 4→5
41       open cabinet 1 | h*: 5→4
42       take toiletpaper 1 from cabinet 1 | h*: 4→5
43       go to toilet 1 | h*: 5→6
44       go to cabinet 2 | h*: 6→5
45       move toiletpaper 1 to cabinet 2 | h*: 5→4
46       go to toilet 1 | h*: 4→3
47       go to cabinet 1 | h*: 3→4
48       go to toilet 1 | h*: 4→3
49       take toiletpaper 2 from toilet 1 | h*: 3→2
```

### 2. beta0 · step 1 · `put a cool cup in diningtable.`

- outcome: `0`; length: `50`; marked actions: `0` (`0.0%`)
- trajectory UID: `4087d9e6-15e2-4cce-947a-ff6c82a8f61f`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 6–7 | 6–7 | 6 | 1 | 1 | 1 |
| 26–27 | 26–27 | 6 | 1 | 1 | 1 |
| 25–29 | 25–29 | 6 | 1 | 1 | 1 |
| 29–31 | 29–31 | 6 | 1 | 1 | 1 |
| 30–32 | 30–32 | 6 | 1 | 1 | 1 |
| 31–33 | 31–33 | 6 | 1 | 1 | 1 |
| 32–34 | 32–34 | 6 | 1 | 1 | 1 |
| 33–35 | 33–35 | 6 | 1 | 1 | 1 |
| 35–36 | 35–36 | 6 | 1 | 1 | 1 |
| 36–37 | 36–37 | 6 | 1 | 1 | 1 |
| 37–38 | 37–38 | 6 | 1 | 1 | 1 |
| 38–40 | 38–40 | 6 | 1 | 1 | 1 |
| 40–41 | 40–41 | 6 | 1 | 1 | 1 |
| 34–44 | 34–44 | 6 | 1 | 1 | 1 |
| 41–45 | 41–45 | 6 | 1 | 1 | 1 |

Actual action / exact-\(h^*\) trace:

```text
00       go to coffeemachine 1 | h*: 6→6
01       go to fridge 1 | h*: 6→6
02       go to cabinet 1 | h*: 6→6
03       open cabinet 1 | h*: 6→6
04       go to fridge 1 | h*: 6→6
05       examine fridge 1 | h*: 6→6
06       go to cabinet 1 | h*: 6→6
07       go to fridge 1 | h*: 6→6
08       open fridge 1 | h*: 6→6
09       inventory | h*: 6→6
10       go to cabinet 1 | h*: 6→6
11       inventory | h*: 6→6
12       inventory | h*: 6→6
13       inventory | h*: 6→6
14       look | h*: 6→6
15       go to diningtable 1 | h*: 6→6
16       inventory | h*: 6→6
17       go to diningtable 1 | h*: 6→6
18       go to fridge 1 | h*: 6→6
19       examine cabinet 1 | h*: 6→6
20       go to cabinet 1 | h*: 6→6
21       go to cabinet 2 | h*: 6→6
22       go to cabinet 3 | h*: 6→6
23       go to cabinet 3 | h*: 6→6
24       go to fridge 1 | h*: 6→6
25       go to cabinet 1 | h*: 6→6
26       go to cabinet 2 | h*: 6→6
27       go to cabinet 1 | h*: 6→6
28       inventory | h*: 6→6
29       go to fridge 1 | h*: 6→6
30       go to diningtable 1 | h*: 6→6
31       go to cabinet 1 | h*: 6→6
32       go to fridge 1 | h*: 6→6
33       go to diningtable 1 | h*: 6→6
34       go to cabinet 1 | h*: 6→6
35       go to fridge 1 | h*: 6→6
36       go to cabinet 1 | h*: 6→6
37       go to fridge 1 | h*: 6→6
38       go to cabinet 1 | h*: 6→6
39       inventory fridge 1 | h*: 6→6
40       go to fridge 1 | h*: 6→6
41       go to cabinet 1 | h*: 6→6
42       examine cabinet 2 | h*: 6→6
43       inventory | h*: 6→6
44       go to diningtable 1 | h*: 6→6
45       go to fridge 1 | h*: 6→6
46       go to countertop 1 | h*: 6→6
47       go to fridge 1 | h*: 6→6
48       go to countertop 2 | h*: 6→5
49       take cup 1 from countertop 2 | h*: 5→4
```


## Missing exact suffix: fail closed

### 1. candidate · step 19 · `put a cool tomato in microwave.`

- outcome: `0`; length: `50`; marked actions: `0` (`0.0%`)
- trajectory UID: `956abcdd-3abb-4757-bb31-e26f2c1359c6`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 8–9 | 8–9 | 6 | 0 | 0 | 0 |
| 7–10 | 7–10 | missing | 0 | 0 | 0 |
| 21–22 | 21–22 | 6 | 0 | 0 | 0 |
| 22–24 | 22–24 | missing | 0 | 0 | 0 |
| 24–30 | 24–30 | missing | 0 | 0 | 0 |
| 30–31 | 30–31 | 6 | 0 | 0 | 0 |
| 31–32 | 31–32 | missing | 0 | 0 | 0 |
| 28–34 | 28–34 | missing | 0 | 0 | 0 |
| 32–35 | 32–35 | 6 | 0 | 0 | 0 |
| 34–36 | 34–36 | missing | 0 | 0 | 0 |
| 35–37 | 35–37 | missing | 0 | 0 | 0 |
| 37–38 | 37–38 | missing | 0 | 0 | 0 |
| 38–39 | 38–39 | missing | 0 | 0 | 0 |
| 23–40 | 23–40 | 6 | 0 | 0 | 0 |
| 39–42 | 39–42 | missing | 0 | 0 | 0 |
| 42–43 | 42–43 | 6 | 0 | 0 | 0 |
| 40–44 | 40–44 | missing | 0 | 0 | 0 |
| 43–45 | 43–45 | missing | 0 | 0 | 0 |
| 45–47 | 45–47 | missing | 0 | 0 | 0 |
| 44–48 | 44–48 | 6 | 0 | 0 | 0 |
| 47–49 | 47–49 | missing | 0 | 0 | 0 |

Actual action / exact-\(h^*\) trace:

```text
00       go to countertop 1 | h*: missing→missing
01       go to fridge 1 | h*: missing→missing
02       go to fridge 1 | h*: missing→missing
03       open fridge 1 | h*: missing→missing
04       go to microwave 1 | h*: missing→missing
05       open microwave 1 | h*: missing→6
06       go to fridge 1 | h*: missing→missing
07       close fridge 1 | h*: missing→6
08       go to countertop 1 | h*: missing→missing
09       go to fridge 1 | h*: missing→6
10       open fridge 1 | h*: missing→missing
11       go to cabinet 2 | h*: missing→6
12       open cabinet 2 | h*: 6→6
13       go to cabinet 3 | h*: 6→6
14       open cabinet 3 | h*: 6→6
15       go to countertop 1 | h*: missing→missing
16       go to cabinet 2 | h*: missing→6
17       go to drawer 1 | h*: 6→6
18       open drawer 1 | h*: 6→6
19       inventory | h*: 6→6
20       go to cabinet 1 | h*: 6→6
21       go to countertop 1 | h*: missing→missing
22       go to cabinet 1 | h*: missing→6
23       go to fridge 1 | h*: missing→missing
24       go to countertop 1 | h*: missing→missing
25       take tomato from fridge 1 | h*: missing→missing
26       take tomato from fridge 1 | h*: missing→missing
27       go to countertop 1 | h*: missing→missing
28       go to microwave 1 | h*: missing→6
29       inventory | h*: 6→6
30       go to fridge 1 | h*: missing→missing
31       go to microwave 1 | h*: missing→6
32       go to fridge 1 | h*: missing→missing
33       inventory | h*: missing→missing
34       go to countertop 1 | h*: missing→missing
35       go to microwave 1 | h*: missing→6
36       go to fridge 1 | h*: missing→missing
37       go to countertop 1 | h*: missing→missing
38       go to fridge 1 | h*: missing→missing
39       go to countertop 1 | h*: missing→missing
40       go to cabinet 1 | h*: missing→6
41       inventory | h*: 6→6
42       go to fridge 1 | h*: missing→missing
43       go to cabinet 1 | h*: missing→6
44       go to countertop 1 | h*: missing→missing
45       go to fridge 1 | h*: missing→missing
46       go to barn 1 | h*: missing→missing
47       go to countertop 1 | h*: missing→missing
48       go to cabinet 1 | h*: missing→6
49       go to fridge 1 | h*: missing→missing
```

### 2. beta0 · step 3 · `put two spatula in drawer.`

- outcome: `0`; length: `50`; marked actions: `0` (`0.0%`)
- trajectory UID: `d5b57511-f253-4432-8508-ceb7f7f4971b`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 6–8 | 6–8 | missing | 0 | 0 | 0 |
| 16–17 | 16–17 | missing | 0 | 0 | 0 |
| 17–18 | 17–18 | missing | 0 | 0 | 0 |
| 19–21 | 19–21 | missing | 0 | 0 | 0 |
| 18–22 | 18–22 | missing | 0 | 0 | 0 |
| 20–23 | 20–23 | missing | 0 | 0 | 0 |
| 24–25 | 24–25 | missing | 0 | 0 | 0 |
| 23–26 | 23–26 | missing | 0 | 0 | 0 |
| 26–27 | 26–27 | missing | 0 | 0 | 0 |
| 27–28 | 27–28 | missing | 0 | 0 | 0 |
| 22–29 | 22–29 | missing | 0 | 0 | 0 |
| 28–30 | 28–30 | missing | 0 | 0 | 0 |
| 29–31 | 29–31 | missing | 0 | 0 | 0 |
| 30–32 | 30–32 | missing | 0 | 0 | 0 |
| 25–33 | 25–33 | missing | 0 | 0 | 0 |
| 33–35 | 33–35 | missing | 0 | 0 | 0 |
| 21–36 | 21–36 | missing | 0 | 0 | 0 |
| 38–40 | 38–40 | missing | 0 | 0 | 0 |
| 40–42 | 40–42 | missing | 0 | 0 | 0 |
| 42–44 | 42–44 | missing | 0 | 0 | 0 |

Actual action / exact-\(h^*\) trace:

```text
00       go to drawer 1 | h*: missing→missing
01       open drawer 1 | h*: missing→missing
02       inventory | h*: missing→missing
03       go to drawer 2 | h*: missing→missing
04       open drawer 2 | h*: missing→missing
05       inventory | h*: missing→missing
06       go to drawer 1 | h*: missing→missing
07       inventory | h*: missing→missing
08       go to drawer 2 | h*: missing→missing
09       go to cabinet 1 | h*: missing→missing
10       go to cabinet 1 | h*: missing→missing
11       go to cabinet 2 | h*: missing→missing
12       open cabinet 2 | h*: missing→missing
13       go to drawer 2 | h*: missing→missing
14       close drawer 2 | h*: missing→missing
15       go to countertop 1 | h*: missing→missing
16       go to cabinet 1 | h*: missing→missing
17       go to countertop 1 | h*: missing→missing
18       go to cabinet 1 | h*: missing→missing
19       go to cabinet 2 | h*: missing→missing
20       go to drawer 2 | h*: missing→missing
21       go to cabinet 1 | h*: missing→missing
22       go to countertop 1 | h*: missing→missing
23       go to cabinet 2 | h*: missing→missing
24       go to drawer 1 | h*: missing→missing
25       go to cabinet 2 | h*: missing→missing
26       go to countertop 1 | h*: missing→missing
27       go to cabinet 2 | h*: missing→missing
28       go to countertop 1 | h*: missing→missing
29       go to cabinet 1 | h*: missing→missing
30       go to cabinet 2 | h*: missing→missing
31       go to countertop 1 | h*: missing→missing
32       go to cabinet 1 | h*: missing→missing
33       go to drawer 1 | h*: missing→missing
34       inventory | h*: missing→missing
35       go to cabinet 1 | h*: missing→missing
36       go to drawer 2 | h*: missing→missing
37       open drawer 2 | h*: missing→missing
38       go to drawer 1 | h*: missing→missing
39       inventory | h*: missing→missing
40       go to drawer 2 | h*: missing→missing
41       inventory | h*: missing→missing
42       go to drawer 1 | h*: missing→missing
43       inventory | h*: missing→missing
44       go to drawer 2 | h*: missing→missing
45       go to cabinet 1 | h*: missing→missing
46       go to cabinet 5 | h*: missing→missing
47       open cabinet 5 | h*: missing→missing
48       go to drawer 2 | h*: missing→missing
49       go to drawer 1 | h*: missing→missing
```


## No-cycle failure: novel-wandering escape

### 1. candidate · step 1 · `examine the box with the desklamp.`

- outcome: `0`; length: `50`; marked actions: `0` (`0.0%`)
- trajectory UID: `041594a8-0dee-4b01-976a-e458cdf6727d`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| — | — | — | — | — | — |

Actual action / exact-\(h^*\) trace:

```text
00       go to drawer 1 | h*: 4→4
01       go to sidetable 1 | h*: 4→4
02       examine sidetable 1 | h*: 4→4
03       inventory | h*: 4→4
04       examine sidetable 1 | h*: 4→4
05       use desklamp 1 | h*: 4→3
06       inventory | h*: 3→3
07       examine sidetable 1 | h*: 3→3
08       examine desklamp 1 | h*: 3→3
09       inventory | h*: 3→3
10       examine sidetable 2 | h*: 3→3
11       examine sidetable 1 | h*: 3→3
12       examine desklamp 1 | h*: 3→3
13       examine desklamp 1 | h*: 3→3
14       go to sidetable 2 | h*: 3→3
15       inventory | h*: 3→3
16       examine sidetable 2 | h*: 3→3
17       go to sidetable 1 | h*: 3→3
18       inventory | h*: 3→3
19       examine desklamp 1 | h*: 3→3
20       examine sidetable 1 | h*: 3→3
21       examine sidetable 2 | h*: 3→3
22       look at sidetable 2 | h*: 3→3
23       examine desklamp 1 | h*: 3→3
24       go to sidetable 1 | h*: 3→3
25       go to sidetable 1 | h*: 3→3
26       inventory | h*: 3→3
27       examine sidetable 2 | h*: 3→3
28       examine desklamp 1 | h*: 3→3
29       examine sidetable 1 | h*: 3→3
30       go to desklamp 1 | h*: 3→3
31       go to sidetable 1 | h*: 3→3
32       examine sidetable 1 | h*: 3→3
33       examine desklamp 1 | h*: 3→3
34       look | h*: 3→3
35       go to sidetable 2 | h*: 3→3
36       examine sidetable 2 | h*: 3→3
37       go to cabinet 1 | h*: 3→3
38       go to drawer 1 | h*: 3→3
39       examine sidetable 3 | h*: 3→3
40       examine sidetable 1 | h*: 3→3
41       examine sidetable 5 | h*: 3→3
42       go to sidetable 2 | h*: 3→3
43       go to sidetable 5 | h*: 3→3
44       examine sidetable 5 | h*: 3→3
45       examine sidetable 3 | h*: 3→3
46       examine sidetable 1 | h*: 3→3
47       examine sidetable 5 | h*: 3→3
48       examine sidetable 1 | h*: 3→3
49       examine sidetable 4 | h*: 3→3
```

### 2. beta0 · step 1 · `examine the box with the desklamp.`

- outcome: `0`; length: `50`; marked actions: `0` (`0.0%`)
- trajectory UID: `0f605113-c9cd-4230-9e0f-ba8fe437ad92`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| — | — | — | — | — | — |

Actual action / exact-\(h^*\) trace:

```text
00       go to sidetable 1 | h*: 4→4
01       examine sidetable 1 | h*: 4→4
02       go to drawer 1 | h*: 4→4
03       examine desklamp 1 | h*: 4→4
04       go to sidetable 1 | h*: 4→4
05       examine sidetable 1 | h*: 4→4
06       examine desklamp 1 | h*: 4→4
07       look sidetable 1 | h*: 4→4
08       examine drawer 1 | h*: 4→4
09       examine desklamp 1 | h*: 4→4
10       examine drawer 1 | h*: 4→4
11       go to sofa 1 | h*: 4→3
12       examine box 1 | h*: 3→3
13       go to sidetable 1 | h*: 3→4
14       use desklamp 1 | h*: 4→3
15       inventory | h*: 3→3
16       examine sidetable 1 | h*: 3→3
17       examine sidetable 1 | h*: 3→3
18       examine desklamp 1 | h*: 3→3
19       inventory | h*: 3→3
20       examine desklamp 1 | h*: 3→3
21       examine sidetable 2 | h*: 3→3
22       inventory | h*: 3→3
23       examine sidetable 1 | h*: 3→3
24       examine desklamp 1 | h*: 3→3
25       inventory desklamp 1 | h*: 3→3
26       go to sidetable 1 | h*: 3→3
27       inventory desklamp 1 | h*: 3→3
28       inventory desklamp 1 | h*: 3→3
29       examine sidetable 1 | h*: 3→3
30       go to cabinet 1 | h*: 3→3
31       go to sidetable 1 | h*: 3→3
32       examine sidetable 1 | h*: 3→3
33       inventory | h*: 3→3
34       go to sidetable 1 | h*: 3→3
35       examine sidetable 1 | h*: 3→3
36       examine desklamp 1 | h*: 3→3
37       inventory | h*: 3→3
38       examine sidetable 2 | h*: 3→3
39       examine sidetable 3 | h*: 3→3
40       examine sidetable 1 | h*: 3→3
41       examine desklamp 1 | h*: 3→3
42       examine desklamp 1 | h*: 3→3
43       examine sidetable 1 | h*: 3→3
44       examine sidetable 1 | h*: 3→3
45       use desklamp 1 | h*: 3→3
46       examine desklamp 1 | h*: 3→3
47       examine sidetable 1 | h*: 3→3
48       inventory | h*: 3→3
49       examine desklamp 1 | h*: 3→3
```


## Successful recoverable cycle: protected

### 1. candidate · step 11 · `put some handtowel on cabinet.`

- outcome: `1`; length: `37`; marked actions: `0` (`0.0%`)
- trajectory UID: `c8d2836b-c12c-40e8-ace2-e54bc8a1185c`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 3–4 | 3–4 | 4 | 1 | 1 | 1 |
| 9–10 | 9–10 | 5 | 1 | 1 | 1 |
| 11–13 | 11–13 | 5 | 1 | 1 | 1 |
| 13–14 | 13–14 | 4 | 1 | 1 | 1 |
| 15–16 | 15–16 | 4 | 1 | 1 | 1 |
| 14–17 | 14–17 | 5 | 1 | 1 | 1 |
| 10–18 | 10–18 | 6 | 1 | 1 | 1 |
| 18–20 | 18–20 | 5 | 1 | 1 | 1 |
| 17–22 | 17–22 | 4 | 1 | 1 | 1 |
| 16–24 | 16–24 | 4 | 1 | 1 | 1 |
| 24–27 | 24–27 | 4 | 1 | 1 | 1 |
| 27–28 | 27–28 | 3 | 1 | 1 | 1 |
| 28–29 | 28–29 | 4 | 1 | 1 | 1 |
| 29–30 | 29–30 | 3 | 1 | 1 | 1 |

Actual action / exact-\(h^*\) trace:

```text
00       go to handtowelholder 1 | h*: 4→4
01       go to handtowelholder 2 | h*: 4→3
02       go to cabinet 1 | h*: 3→4
03       go to handtowelholder 2 | h*: 4→3
04       go to cabinet 1 | h*: 3→4
05       place handtowel 1 on cabinet 1 | h*: 4→4
06       examine cabinet 1 | h*: 4→4
07       inventory | h*: 4→4
08       take cloth 1 from cabinet 1 | h*: 4→5
09       go to handtowelholder 1 | h*: 5→6
10       go to cabinet 1 | h*: 6→5
11       move cloth 1 to cabinet 1 | h*: 5→4
12       examine cabinet 1 | h*: 4→4
13       take cloth 1 from cabinet 1 | h*: 4→5
14       move cloth 1 to cabinet 1 | h*: 5→4
15       go to handtowelholder 1 | h*: 4→4
16       go to cabinet 1 | h*: 4→4
17       take cloth 1 from cabinet 1 | h*: 4→5
18       go to handtowelholder 1 | h*: 5→6
19       go to handtowelholder 2 | h*: 6→6
20       go to cabinet 1 | h*: 6→5
21       inventory | h*: 5→5
22       move cloth 1 to cabinet 1 | h*: 5→4
23       inventory | h*: 4→4
24       go to handtowelholder 1 | h*: 4→4
25       go to handtowelholder 1 | h*: 4→4
26       go to handtowelholder 2 | h*: 4→3
27       go to cabinet 1 | h*: 3→4
28       go to handtowelholder 2 | h*: 4→3
29       go to cabinet 1 | h*: 3→4
30       go to handtowelholder 2 | h*: 4→3
31       take handtowel 1 from handtowelholder 2 | h*: 3→2
32       go to cabinet 1 | h*: 2→1
33       move handtowel 1 to countertop 1 | h*: 1→1
34       move handtowel 1 to toilet 1 | h*: 1→1
35       examine cabinet 1 | h*: 1→1
36       move handtowel 1 to cabinet 1 | h*: 1→0
```

### 2. beta0 · step 11 · `put some handtowel on cabinet.`

- outcome: `1`; length: `33`; marked actions: `0` (`0.0%`)
- trajectory UID: `c38420b2-e485-4e96-8be4-3d7f78e4f7a5`

Cycle events:

| positions | turns | close h* | exact suffix | later lower h* | terminal lower h* |
|---:|---:|---:|---:|---:|---:|
| 4–5 | 4–5 | 4 | 1 | 1 | 1 |
| 11–12 | 11–12 | 4 | 1 | 1 | 1 |
| 12–13 | 12–13 | 4 | 1 | 1 | 1 |
| 13–15 | 13–15 | 4 | 1 | 1 | 1 |
| 15–16 | 15–16 | 4 | 1 | 1 | 1 |
| 16–20 | 16–20 | 4 | 1 | 1 | 1 |
| 20–22 | 20–22 | 4 | 1 | 1 | 1 |
| 22–23 | 22–23 | 4 | 1 | 1 | 1 |
| 23–25 | 23–25 | 4 | 1 | 1 | 1 |
| 10–26 | 10–26 | 4 | 1 | 1 | 1 |
| 26–27 | 26–27 | 4 | 1 | 1 | 1 |

Actual action / exact-\(h^*\) trace:

```text
00       go to handtowelholder 1 | h*: 4→4
01       inventory | h*: 4→4
02       go to cabinet 1 | h*: 4→4
03       inventory | h*: 4→4
04       go to handtowelholder 1 | h*: 4→4
05       go to cabinet 1 | h*: 4→4
06       go to handtowelholder 2 | h*: 4→3
07       go to cabinet 2 | h*: 3→4
08       open cabinet 2 | h*: 4→4
09       go to countertop 1 | h*: 4→4
10       go to cabinet 1 | h*: 4→4
11       go to handtowelholder 1 | h*: 4→4
12       go to cabinet 1 | h*: 4→4
13       go to handtowelholder 1 | h*: 4→4
14       inventory | h*: 4→4
15       go to cabinet 1 | h*: 4→4
16       go to handtowelholder 1 | h*: 4→4
17       inventory | h*: 4→4
18       inventory | h*: 4→4
19       examine handtowelholder 2 | h*: 4→4
20       go to cabinet 1 | h*: 4→4
21       examine handtowelholder 1 | h*: 4→4
22       go to handtowelholder 1 | h*: 4→4
23       go to cabinet 1 | h*: 4→4
24       inventory | h*: 4→4
25       go to handtowelholder 1 | h*: 4→4
26       go to cabinet 2 | h*: 4→4
27       go to handtowelholder 1 | h*: 4→4
28       inventory | h*: 4→4
29       go to handtowelholder 2 | h*: 4→3
30       take handtowel 1 from handtowelholder 2 | h*: 3→2
31       go to cabinet 1 | h*: 2→1
32       move handtowel 1 to cabinet 1 | h*: 1→0
```

## Reading boundary

- A marked failure can still contain necessary exploration; the casebook is a false-positive search, not a reward endorsement.
- A missing-suffix or no-cycle failure is a concrete avoidance channel that success alone would not reveal.
- Selection is deterministic within each arm/category; examples are not effect estimates.
