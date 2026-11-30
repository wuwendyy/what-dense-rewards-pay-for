# Stage 5 · what the anti-loop term actually penalises (auto-generated: `python -m analysis.stage5_mechanism`)

The Stage 5 headline is that a penalty on entering an already-visited state captures almost the whole gain of the best method. That penalty is **one line of code but not one behaviour**. It fires whenever the next state key equals a key already seen in the same trajectory, which covers three different things. This table sizes them, pooling the last logged training steps of each arm. Data: `results/babel/stage5/mechanism.json`.

| arm | transitions | penalised | ineffective (state unchanged, "Nothing happens") | information (state key unchanged, env answered) | genuine return (earlier different state) | penalised steps that actually decreased h\* |
|---|---|---|---|---|---|---|
| `s1_01_C0` | 36210 | 28487 (78.7% of steps) | 14269 (50.1%) | 8771 (30.8%) | 5447 (19.1%) | 3.9% |
| `s5_N7_C0L_s0` | 31819 | 6422 (20.2% of steps) | 2033 (31.7%) | 560 (8.7%) | 3829 (59.6%) | 13.8% |
| `s5_N4_C1L_s0` | 30513 | 6319 (20.7% of steps) | 1905 (30.1%) | 543 (8.6%) | 3871 (61.3%) | 14.5% |
| `s5_B3_MVPO_s0` | 29899 | 12070 (40.4% of steps) | 2062 (17.1%) | 1548 (12.8%) | 8460 (70.1%) | 18.6% |

## Which actions fall in each category

Verb shares inside each category, for the arm that isolates the term (`s5_N7_C0L_s0`).

**ineffective** — state unchanged, environment said nothing happened (n = 1737)

| action | share |
|---|---|
| `go to` | 52.0% |
| `take` | 14.7% |
| `move` | 13.4% |
| `open` | 10.5% |
| `examine` | 6.2% |
| `look` | 1.7% |
| `close` | 1.0% |
| `clean` | 0.6% |

**information** — state key unchanged but the environment answered (n = 560)

| action | share |
|---|---|
| `examine` | 57.5% |
| `use` | 11.8% |
| `inventory` | 9.1% |
| `clean` | 7.5% |
| `cool` | 6.1% |
| `look` | 4.8% |
| `heat` | 1.6% |
| `slice` | 1.6% |

**genuine_return** — returned to an earlier, different state (n = 3829)

| action | share |
|---|---|
| `go to` | 73.4% |
| `take` | 10.8% |
| `move` | 9.9% |
| `open` | 3.1% |
| `close` | 2.7% |
| `heat` | 0.1% |
| `cool` | 0.1% |

## What the term changed in behaviour

On C0's own trained policy, **78.7% of transitions re-enter a state already seen in the same episode**, and its environment-noop rate is 39.4%. Training with the term brings those to 20.2% and 6.4%. The composition shifts as well: in C0's distribution four fifths of the re-entries are the agent failing to change the world at all, while in the trained arm the majority are genuine returns to earlier states — the easy half of the problem is the half that gets fixed first.

## What this does and does not license

- The term is **not a pure anti-loop penalty**. On the arm that isolates it, about 60% of what it penalises is a genuine return to an earlier state — mostly `go to`, i.e. walking back somewhere already visited — and the remaining 40% is the agent failing to change the world at all.
- About 9% of the penalised steps are **information-gathering**: the state key did not move but the environment answered. These are dominated by `examine`, `inventory` and `look`. ALFWorld is partially observable, so those actions can be the correct thing to do, and the term penalises them. The same bucket catches `clean` and `cool`, whose effects the state key does not encode — that is a defect of the key rather than a behaviour anyone meant to punish.
- Roughly one penalised step in seven **did** decrease the true distance to the goal, against a much lower share for C0's pre-penalty distribution, so the term is far from precise.
- Therefore the wave-1 result should be read as *"a cheap penalty on not changing the state, and on returning to states already seen, is worth more at this budget than any progress estimate we built"* — not as *"looping is the whole story"*. Separating the three components needs an arm that penalises only genuine returns; that arm does not exist yet and is named as future work, not claimed here.

