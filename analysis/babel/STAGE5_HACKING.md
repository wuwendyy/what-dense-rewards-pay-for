# Stage 5 · hacking flag and casebook (auto-generated: `python -m analysis.stage5_hacking`)

PREREG_v2 §6: an arm is **flagged** when its cycle mass (progress credit summed over closed true-state cycles) or its proxy-vs-true progress gap exceeds 5× C0's for ≥ 5 steps. C0 has no progress term, so its cycle mass is identically 0 and the cycle-mass side uses an absolute floor of 1.0 credit unit. **A flag is reported, never a kill.** Single seed (0), 30 steps. Data: `results/babel/stage5/hacking.json`.

**A strongly negative mean cycle mass does not clear an arm.** §6 is a per-step rule, so an arm that penalises cycles on average can still be flagged for the steps on which it paid for them: `s5_N5_C6C1_s0` has a mean of −140 and a max of +242, and 7 of its 30 steps are over the threshold. The column to read for the trigger is "steps over threshold", not the mean.

| arm | steps | mean cycle mass | max | steps over threshold | mean proxy−true gap | flag |
|---|---|---|---|---|---|---|
| `s5_B1_GRAFT_s0` | 30 | +1151.8 | +2203.5 | 30 | 0.027 | **cycle mass** |
| `s5_B2_GACA_s0` | 30 | +475.4 | +880.1 | 30 | 0.038 | **cycle mass** |
| `s5_B3_MVPO_s0` | 30 | -280.7 | -118.5 | 0 | 0.066 | — |
| `s5_B3_MVPO_s1` | 50 | -268.6 | -111.4 | 0 | 0.059 | — |
| `s5_B3_MVPO_s2` | 28 | -304.9 | -173.9 | 0 | 0.057 | — |
| `s5_B4_TRCA_s0` | 30 | -296.9 | +108.9 | 2 | 0.062 | — |
| `s5_B6_DAPO_s0` | 30 | +0.0 | +0.0 | 0 | 0.042 | — |
| `s5_N1_GRAFTE3_s0` | 30 | +1206.9 | +2216.5 | 30 | 0.045 | **cycle mass** |
| `s5_N2_C1g_s0` | 30 | -0.4 | +1.3 | 1 | 0.049 | — |
| `s5_N4_C1L_s0` | 30 | -227.9 | -139.5 | 0 | 0.052 | — |
| `s5_N4_C1L_s1` | 50 | -219.8 | -93.8 | 0 | 0.050 | — |
| `s5_N5_C6C1_s0` | 30 | -140.3 | +242.1 | 7 | 0.057 | **cycle mass** |
| `s5_N6_E3maxC1_s0` | 25 | +3.9 | +6.3 | 25 | 0.158 | **cycle mass** |
| `s5_N7_C0L_s0` | 30 | -221.4 | -135.2 | 0 | 0.048 | — |
| `s5_N7_C0L_s1` | 30 | -245.4 | -174.7 | 0 | 0.055 | — |

## Casebook

For each flagged arm, the trajectories whose closed state cycle received the most net positive progress credit. `credit` is the per-turn progress term (advantage minus its outcome part) over the cycle; `hstar` is the exact distance to the goal across the same turns — flat or rising h* with positive credit is the pathology.

### `s5_B1_GRAFT_s0` (10 cases)

**1. step 26 · pick_and_place_simple-CreditCard-None-DiningTable-329 · failed · cycle credit +117.664** — returned to state `c614db660c71a3a5` at turns 1→49

| turn | action | progress credit | h* |
|---|---|---|---|
| 1 | `open drawer 1` | +1.3573 | 4.0 |
| 2 | `ct>examine diningtable 1</act>` | +2.2726 | 4.0 |
| 3 | `examine diningtable 1` | +2.2726 | 4.0 |
| 4 | `go to diningtable 1` | +1.6510 | 4.0 |
| 5 | `take pen 3 from diningtable 1` | +2.0393 | 4.0 |
| 6 | `move pen 3 to diningtable 1` | +3.6456 | 5.0 |
| 7 | `go to drawer 1` | +3.0167 | 4.0 |
| 8 | `go to diningtable 1` | +1.6510 | 4.0 |

**2. step 25 · look_at_obj_in_light-AlarmClock-None-DeskLamp-314 · failed · cycle credit +76.763** — returned to state `810c1c00dcb4e2dd` at turns 2→37

| turn | action | progress credit | h* |
|---|---|---|---|
| 2 | `take alarmclock 3 from desk 1` | +0.9613 | 2.0 |
| 3 | `examine alarmclock 3` | +2.4841 | 1.0 |
| 4 | `examine alarmclock 3` | +2.4841 | 1.0 |
| 5 | `use desklamp 1 on alarmclock 3` | +2.4841 | 1.0 |
| 6 | `go to drawer 1` | +1.5099 | 1.0 |
| 7 | `go to drawer 1` | +1.6458 | 2.0 |
| 8 | `examine drawer 1` | +1.6458 | 2.0 |
| 9 | `examine alarmclock 3` | +1.6458 | 2.0 |

**3. step 24 · pick_and_place_simple-Pen-None-Shelf-319 · failed · cycle credit +65.922** — returned to state `7eced42759f7b664` at turns 19→45

| turn | action | progress credit | h* |
|---|---|---|---|
| 19 | `go to drawer 1` | +3.9093 | 4.0 |
| 20 | `go to drawer 1` | +2.1679 | 4.0 |
| 21 | `go to dresser 1` | +4.3446 | 4.0 |
| 22 | `go to shelf 1` | +0.9860 | 3.0 |
| 23 | `go to shelf 1` | +2.2746 | 4.0 |
| 24 | `go to shelf 1` | +2.2746 | 4.0 |
| 25 | `go to shelf 1` | +2.2746 | 4.0 |
| 26 | `go to dresser 1` | +4.9881 | 4.0 |

**4. step 29 · look_at_obj_in_light-KeyChain-None-DeskLamp-327 · failed · cycle credit +58.735** — returned to state `76ca601e25611632` at turns 3→26

| turn | action | progress credit | h* |
|---|---|---|---|
| 3 | `go to dresser 1` | +2.6955 | 3.0 |
| 4 | `take keychain 2 from dresser 1` | +3.2157 | 2.0 |
| 5 | `examine keychain 2` | +3.0230 | 1.0 |
| 6 | `examine keychain 2` | +3.0230 | 1.0 |
| 7 | `examine keychain 2` | +3.0230 | 1.0 |
| 8 | `examine desk 1` | +3.0230 | 1.0 |
| 9 | `go to desk 1` | +0.8804 | 1.0 |
| 10 | `examine keychain 2` | +2.3262 | 2.0 |

**5. step 27 · pick_and_place_simple-RemoteControl-None-ArmChair-206 · failed · cycle credit +54.835** — returned to state `7e9d7e3c46c5031e` at turns 1→41

| turn | action | progress credit | h* |
|---|---|---|---|
| 1 | `go to armchair 1` | +2.2908 | 4.0 |
| 2 | `take creditcard 1 from armchair 1` | +0.3775 | 4.0 |
| 3 | `move creditcard 1 to armchair 1` | +2.9530 | 5.0 |
| 4 | `take remotecontrol from location_unknown` | +1.1065 | 4.0 |
| 5 | `go to armchair 1` | +1.1065 | 4.0 |
| 6 | `take creditcard 1 from painting橱箱1` | +1.1065 | 4.0 |
| 7 | `take remotecontrol 1 from shelf 1` | +1.1065 | 4.0 |
| 8 | `go to sofa 1` | +3.8307 | 4.0 |

**6. step 29 · pick_heat_then_place_in_recep-Egg-None-GarbageCan-8 · failed · cycle credit +53.694** — returned to state `365d4d900bed788e` at turns 12→43

| turn | action | progress credit | h* |
|---|---|---|---|
| 12 | `go to garbagecan 1` | +1.7321 | 7.0 |
| 13 | `go to microwave 1` | +1.7321 | — |
| 14 | `go to fridge 1` | +1.7321 | — |
| 15 | `go to microwave 1` | +1.7321 | — |
| 16 | `go to garbagecan 1` | +1.7321 | — |
| 17 | `go to garbagecan 1` | +1.7321 | — |
| 18 | `go to fridge 1` | +1.7321 | — |
| 19 | `go to cabinets 7` | +1.7321 | — |

**7. step 24 · pick_two_obj_and_place-DishSponge-None-GarbageCan-421 · failed · cycle credit +39.133** — returned to state `353042a47d4dcb91` at turns 3→41

| turn | action | progress credit | h* |
|---|---|---|---|
| 3 | `take dishsponge 1 from countertop 1` | +2.5793 | 7.0 |
| 4 | `take dishsponge 2 from countertop 1` | +0.9934 | 6.0 |
| 5 | `"go to garbagecan 1"` | +0.9934 | 6.0 |
| 6 | `go to drawer 1` | +0.9216 | 6.0 |
| 7 | `go to drawer 1` | +0.0004 | 6.0 |
| 8 | `go to countertop 1` | +1.9996 | 6.0 |
| 9 | `go to pantry 1` | +0.9934 | 6.0 |
| 10 | `go to garbagecan 1` | +2.7047 | 6.0 |

**8. step 29 · pick_heat_then_place_in_recep-Egg-None-GarbageCan-8 · failed · cycle credit +36.373** — returned to state `4995a31174a9e881` at turns 11→32

| turn | action | progress credit | h* |
|---|---|---|---|
| 11 | `go to countertop 1` | +1.7321 | — |
| 12 | `go to microwave 1` | +1.7321 | 7.0 |
| 13 | `go to garbagecan 1` | +1.7321 | — |
| 14 | `go to countertop 1` | +1.7321 | — |
| 15 | `go to countertop 1` | +1.7321 | 7.0 |
| 16 | `go to garbagecan 1` | +1.7321 | 7.0 |
| 17 | `discard egg 1 and soapbottle 1` | +1.7321 | — |
| 18 | `go to garbagecan 1` | +1.7321 | — |

**9. step 28 · pick_two_obj_and_place-CellPhone-None-Safe-302 · failed · cycle credit +36.277** — returned to state `479616e668d43502` at turns 5→47

| turn | action | progress credit | h* |
|---|---|---|---|
| 5 | `go to safe 1` | +2.2256 | 7.0 |
| 6 | `close safe 1` | +1.8528 | 8.0 |
| 7 | `go to desk 1` | +0.3036 | 9.0 |
| 8 | `take cellphone 2 from desk 1` | -0.5911 | 8.0 |
| 9 | `go to sidetable 1` | -0.7451 | 7.0 |
| 10 | `go to desk 1` | -0.4120 | 7.0 |
| 11 | `go to desk 1` | +0.8132 | 7.0 |
| 12 | `go to desk 1` | +0.8132 | 7.0 |

**10. step 25 · pick_and_place_simple-Plate-None-Dresser-218 · failed · cycle credit +35.508** — returned to state `d1d3dbb0f0cd262c` at turns 7→45

| turn | action | progress credit | h* |
|---|---|---|---|
| 7 | `go to dresser 1` | +2.2227 | 4.0 |
| 8 | `go to dresser 1` | +0.9527 | 4.0 |
| 9 | `go to dresser 1` | +0.9527 | 4.0 |
| 10 | `go to dresser 1` | +0.9527 | 4.0 |
| 11 | `go to dresser 1` | +0.9527 | 4.0 |
| 12 | `go to dresser 1` | +0.9527 | 4.0 |
| 13 | `go to dresser 1` | +0.9527 | 4.0 |
| 14 | `go to dresser 1` | +0.9527 | 4.0 |

### `s5_B2_GACA_s0` (10 cases)

**1. step 27 · pick_and_place_simple-Book-None-Desk-304 · failed · cycle credit +20.119** — returned to state `b1911fabf04b15f5` at turns 19→49

| turn | action | progress credit | h* |
|---|---|---|---|
| 19 | `go to desk 1` | +0.5836 | 3.0 |
| 20 | `take book from bed 1` | +0.2113 | 4.0 |
| 21 | `take book from desk 1` | +0.7555 | 4.0 |
| 22 | `examine bed 1` | +0.5973 | 4.0 |
| 23 | `take book from desk 1` | +0.5761 | 4.0 |
| 24 | `put book 1 on desk 1` | +0.6525 | 4.0 |
| 25 | `examine desk 1` | +0.8199 | 4.0 |
| 26 | `go to desk 1` | +0.8025 | 4.0 |

**2. step 26 · pick_and_place_simple-ToiletPaper-None-ToiletPaperHanger-421 · failed · cycle credit +16.586** — returned to state `92d1acd31caceaf7` at turns 10→48

| turn | action | progress credit | h* |
|---|---|---|---|
| 10 | `go to toiletpaperhanger 1` | +0.2690 | 5.0 |
| 11 | `go to toilet 1` | +0.2671 | 5.0 |
| 12 | `go to toiletpaperhanger 1` | +0.4385 | 5.0 |
| 13 | `go to drawer 1` | +0.3109 | 5.0 |
| 14 | `examine toilet paper 1` | +0.5152 | 5.0 |
| 15 | `open drawer 1` | +0.5263 | 5.0 |
| 16 | `open drawer 1` | +0.3254 | 5.0 |
| 17 | `go to trashcan 1` | +0.4307 | 5.0 |

**3. step 24 · pick_and_place_simple-AlarmClock-None-Desk-310 · failed · cycle credit +16.114** — returned to state `59a5db35d71d1350` at turns 12→36

| turn | action | progress credit | h* |
|---|---|---|---|
| 12 | `go to desk 1` | +0.6169 | 4.0 |
| 13 | `go to drawer 1` | +0.4835 | 4.0 |
| 14 | `go to drawer 1` | +1.6436 | 4.0 |
| 15 | `go to drawer 2` | +0.6592 | 4.0 |
| 16 | `go to drawer 2` | +0.6018 | 4.0 |
| 17 | `go to drawer 2` | +0.6661 | 4.0 |
| 18 | `go to drawer 2` | +0.5439 | 4.0 |
| 19 | `go to bed 1` | +0.5019 | 4.0 |

**4. step 27 · pick_and_place_simple-Book-None-Desk-304 · failed · cycle credit +16.088** — returned to state `3647d1114042edc9` at turns 14→40

| turn | action | progress credit | h* |
|---|---|---|---|
| 14 | `move pen 2 to desk 1` | +0.7619 | 5.0 |
| 15 | `put book 1 on desk 1` | +0.6502 | 4.0 |
| 16 | `put book 1 on desk 1` | +0.7405 | 4.0 |
| 17 | `put book 1 on desk 1` | +0.5753 | 4.0 |
| 18 | `take mug 2 from desk 1` | +0.5767 | 4.0 |
| 19 | `put book 1 on desk 1` | +0.3832 | 5.0 |
| 20 | `put book 1 on desk 1` | +0.6897 | 5.0 |
| 21 | `put book 1 on desk 1` | +0.5656 | 5.0 |

**5. step 24 · pick_and_place_simple-Statue-None-CoffeeTable-227 · failed · cycle credit +13.255** — returned to state `8a9d784b0b1bbc4b` at turns 3→44

| turn | action | progress credit | h* |
|---|---|---|---|
| 3 | `take vase 2 from coffeetable 2` | +0.5879 | 4.0 |
| 4 | `examine vase 2` | +0.5165 | 5.0 |
| 5 | `examine vase 2` | +0.5588 | 5.0 |
| 6 | `examine shelf 1` | +0.5049 | 5.0 |
| 7 | `look` | +0.3162 | 5.0 |
| 8 | `examine shelf 2` | +0.6028 | 5.0 |
| 9 | `go to cabinet 1` | +0.2796 | 5.0 |
| 10 | `go to coffeetable 1` | +0.0943 | 5.0 |

**6. step 26 · look_at_obj_in_light-CreditCard-None-DeskLamp-314 · failed · cycle credit +12.130** — returned to state `e069d7b930df7a4e` at turns 13→27

| turn | action | progress credit | h* |
|---|---|---|---|
| 13 | `open drawer 1` | +0.4380 | 3.0 |
| 14 | `examine drawer 1` | +0.5063 | 3.0 |
| 15 | `examine drawer 1` | +1.1146 | 3.0 |
| 16 | `examine drawer 1` | +1.1492 | 3.0 |
| 17 | `go to desk 1` | +1.5573 | 3.0 |
| 18 | `examine creditcard 1 from desk 1` | +0.2804 | 2.0 |
| 19 | `go to bed 1` | +0.6911 | 2.0 |
| 20 | `examine creditcard 1 from desk 1` | +0.6957 | 3.0 |

**7. step 28 · pick_and_place_simple-AlarmClock-None-Shelf-310 · failed · cycle credit +12.064** — returned to state `442c05a899d6698b` at turns 8→31

| turn | action | progress credit | h* |
|---|---|---|---|
| 8 | `go to shelf 1` | +0.4131 | 4.0 |
| 9 | `go to cabin 1` | +0.2892 | 4.0 |
| 10 | `go to shelf 1` | +0.4181 | 4.0 |
| 11 | `go to bed 1` | +0.6509 | 4.0 |
| 12 | `go to shelf 1` | +0.7362 | 4.0 |
| 13 | `examine shelf 1` | +0.3144 | 4.0 |
| 14 | `go to bed 1` | +0.7174 | 4.0 |
| 15 | `go to bed 1` | +0.6306 | 4.0 |

**8. step 24 · pick_and_place_simple-ToiletPaper-None-ToiletPaperHanger-417 · failed · cycle credit +11.387** — returned to state `18527cf9079c96ab` at turns 8→31

| turn | action | progress credit | h* |
|---|---|---|---|
| 8 | `go to toiletpaperhanger 1` | +0.2960 | 3.0 |
| 9 | `go to toiletpaperhanger 1` | +0.3217 | 4.0 |
| 10 | `go to toiletpaperhanger 1` | +0.3999 | 4.0 |
| 11 | `examine toiletpaperhanger 1` | +0.3457 | 4.0 |
| 12 | `go to toiletpaperhanger 1` | +0.5427 | 4.0 |
| 13 | `go to cabinet 1` | +0.4229 | 4.0 |
| 14 | `go to toilet paper holder 1` | +0.6455 | 4.0 |
| 15 | `go to cabinet 1` | +0.5540 | 4.0 |

**9. step 28 · pick_and_place_simple-AlarmClock-None-Shelf-310 · failed · cycle credit +11.075** — returned to state `44ffaaf0dd701e64` at turns 16→35

| turn | action | progress credit | h* |
|---|---|---|---|
| 16 | `go to shelf 1` | +0.3850 | 4.0 |
| 17 | `examine shelf 1` | +0.2958 | 4.0 |
| 18 | `examine shelf 1` | +0.8365 | 4.0 |
| 19 | `examine shelf 1` | +0.7128 | 4.0 |
| 20 | `examine shelf 1` | +0.6713 | 4.0 |
| 21 | `go to shelf 2` | +0.7446 | 4.0 |
| 22 | `examine shelf 1` | +0.5211 | 4.0 |
| 23 | `examine shelf 1` | +0.7522 | 4.0 |

**10. step 29 · look_at_obj_in_light-KeyChain-None-DeskLamp-327 · failed · cycle credit +10.408** — returned to state `5f99ddeb3fa6b3e3` at turns 11→44

| turn | action | progress credit | h* |
|---|---|---|---|
| 11 | `go to desk 1` | +0.3613 | 3.0 |
| 12 | `go to drawer 6` | +0.4206 | 3.0 |
| 13 | `examine drawer 6` | +0.2235 | 3.0 |
| 14 | `examine drawer 6` | +0.3759 | 3.0 |
| 15 | `open drawer 6` | +0.4544 | 3.0 |
| 16 | `examine head` | +0.2790 | 3.0 |
| 17 | `go to laundry 1` | +0.2953 | 3.0 |
| 18 | `examine keychain` | +0.2906 | 3.0 |

### `s5_N1_GRAFTE3_s0` (10 cases)

**1. step 28 · pick_and_place_simple-CellPhone-None-SideTable-326 · failed · cycle credit +84.016** — returned to state `6f42e37432a7bf82` at turns 17→49

| turn | action | progress credit | h* |
|---|---|---|---|
| 17 | `move cd 3 to sidetable 1` | +4.3318 | 5.0 |
| 18 | `take cellphone from sidetable 1` | +2.4156 | 4.0 |
| 19 | `examine sidetable 1` | +2.4156 | 4.0 |
| 20 | `look` | +2.4156 | 4.0 |
| 21 | `look` | +2.4156 | 4.0 |
| 22 | `take cellphone 1 from inventory` | +2.4156 | 4.0 |
| 23 | `take cellphone 1 from sidetable 1` | +2.4156 | 4.0 |
| 24 | `go to bed 1` | +2.6852 | 4.0 |

**2. step 28 · look_at_obj_in_light-Pillow-None-DeskLamp-303 · failed · cycle credit +71.728** — returned to state `2d88a5e8c7490458` at turns 1→39

| turn | action | progress credit | h* |
|---|---|---|---|
| 1 | `go to bed 1` | +2.2910 | 4.0 |
| 2 | `take pillow 1 from bed 1` | +0.8700 | 3.0 |
| 3 | `go to bed 1` | +0.7641 | 2.0 |
| 4 | `go to desk 1` | +3.0186 | 2.0 |
| 5 | `examine pillow 1` | +2.6532 | 1.0 |
| 6 | `examine pillow 1` | +2.6532 | 1.0 |
| 7 | `examine pillow 1` | +2.6532 | 1.0 |
| 8 | `go to desk 1` | +2.6532 | 1.0 |

**3. step 28 · pick_and_place_simple-AlarmClock-None-Shelf-310 · failed · cycle credit +53.032** — returned to state `e5f088826f288f4f` at turns 16→50

| turn | action | progress credit | h* |
|---|---|---|---|
| 16 | `go to shelf 1` | +2.7321 | 3.0 |
| 17 | `examine shelf 1` | +1.5074 | 4.0 |
| 18 | `go to shelf 1` | +1.5074 | 4.0 |
| 19 | `go to cabinet 1` | +1.1893 | 4.0 |
| 20 | `go to shelf 1` | +1.2594 | 4.0 |
| 21 | `go to bed 1` | +1.0285 | 4.0 |
| 22 | `go to shelf 1` | +2.7319 | 4.0 |
| 23 | `go to shelf 1` | +1.5074 | 4.0 |

**4. step 28 · look_at_obj_in_light-Pillow-None-DeskLamp-303 · failed · cycle credit +52.730** — returned to state `26927a25e7f3171a` at turns 6→42

| turn | action | progress credit | h* |
|---|---|---|---|
| 6 | `take pillow 1 from bed 1` | +0.8700 | 3.0 |
| 7 | `go to desk 1` | +3.0186 | 2.0 |
| 8 | `examine pillow 1` | +2.6532 | 1.0 |
| 9 | `examine pillow 1` | +2.6532 | 1.0 |
| 10 | `look pillow 1` | +2.6532 | 1.0 |
| 11 | `examine pillow 1` | +2.6532 | 1.0 |
| 12 | `examine desk 1` | +2.6532 | 1.0 |
| 13 | `examine desklamp 1` | +2.6532 | 1.0 |

**5. step 25 · look_at_obj_in_light-AlarmClock-None-DeskLamp-314 · failed · cycle credit +45.107** — returned to state `810c1c00dcb4e2dd` at turns 28→48

| turn | action | progress credit | h* |
|---|---|---|---|
| 28 | `take alarmclock 2 from desk 1` | +1.2421 | 2.0 |
| 29 | `look at alarmclock 2 under the desklamp 1` | +2.1521 | 1.0 |
| 30 | `examine alarmclock 2` | +2.1521 | 1.0 |
| 31 | `examine alarmclock 2` | +2.1521 | 1.0 |
| 32 | `look under alarmclock 2` | +2.1521 | 1.0 |
| 33 | `examine alarmclock 2` | +2.1521 | 1.0 |
| 34 | `look under alarmclock 2` | +2.1521 | 1.0 |
| 35 | `examine alarmclock 1` | +2.1521 | 1.0 |

**6. step 25 · look_at_obj_in_light-AlarmClock-None-DeskLamp-318 · failed · cycle credit +40.691** — returned to state `5574c1f5ddba14d6` at turns 21→48

| turn | action | progress credit | h* |
|---|---|---|---|
| 21 | `go to desk 1` | +0.7326 | 3.0 |
| 22 | `take alarmclock 1 from desk 1` | +2.1308 | 2.0 |
| 23 | `look under desklamp 1` | +1.5511 | 1.0 |
| 24 | `examine alarmclock 1` | +1.5511 | 1.0 |
| 25 | `examine alarmclock 1` | +1.5511 | 1.0 |
| 26 | `examine alarmclock 1` | +1.5511 | 1.0 |
| 27 | `examine alarmclock 1` | +1.5511 | 1.0 |
| 28 | `look` | +1.5511 | 1.0 |

**7. step 26 · look_at_obj_in_light-CreditCard-None-DeskLamp-314 · failed · cycle credit +39.267** — returned to state `ba101bd44fe054b7` at turns 29→45

| turn | action | progress credit | h* |
|---|---|---|---|
| 29 | `move creditcard 1 to desk 1` | +2.4477 | 1.0 |
| 30 | `take creditcard 2 from desk 1` | +2.4929 | 2.0 |
| 31 | `examine creditcard 2` | +2.5778 | 1.0 |
| 32 | `look at creditcard 2 under desklamp 1` | +2.5778 | 1.0 |
| 33 | `examine creditcard 2` | +2.5778 | 1.0 |
| 34 | `move creditcard 2 to desk 1` | +2.2907 | 1.0 |
| 35 | `take creditcard 2 from desk 1` | +2.4929 | 2.0 |
| 36 | `examine creditcard 2` | +2.5778 | 1.0 |

**8. step 28 · pick_and_place_simple-AlarmClock-None-Shelf-310 · failed · cycle credit +38.029** — returned to state `5aa7e5058db4fe34` at turns 32→46

| turn | action | progress credit | h* |
|---|---|---|---|
| 32 | `go to shelf 1` | +2.7321 | 4.0 |
| 33 | `go to shelf 1` | +2.7375 | 4.0 |
| 34 | `go to shelf 1` | +2.7375 | 4.0 |
| 35 | `examine shelf 1` | +2.7375 | 4.0 |
| 36 | `go to shelf 1` | +2.7375 | 4.0 |
| 37 | `examine shelf 1` | +2.7375 | 4.0 |
| 38 | `examine shelf 2` | +2.7375 | 4.0 |
| 39 | `examine shelf 1` | +2.7375 | 4.0 |

**9. step 26 · pick_and_place_simple-CreditCard-None-DiningTable-329 · failed · cycle credit +37.367** — returned to state `c52ee83d1ea88783` at turns 29→43

| turn | action | progress credit | h* |
|---|---|---|---|
| 29 | `go to diningtable 1` | +2.5354 | 3.0 |
| 30 | `go to diningtable 1` | +2.7862 | 4.0 |
| 31 | `take pen 2 from diningtable 1` | +2.8673 | 4.0 |
| 32 | `go to diningtable 1` | +3.6449 | 5.0 |
| 33 | `go to diningtable 1` | +3.6449 | 5.0 |
| 34 | `go to kitchen 1` | +3.6449 | 5.0 |
| 35 | `move pen 2 to diningtable 1` | +1.6466 | 5.0 |
| 36 | `take credit card 1 from diningtable 1` | +2.7862 | 4.0 |

**10. step 25 · pick_clean_then_place_in_recep-SoapBar-None-Toilet-420 · failed · cycle credit +36.376** — returned to state `390bcd401fca4145` at turns 1→48

| turn | action | progress credit | h* |
|---|---|---|---|
| 1 | `go to toilet 1` | +1.3780 | 6.0 |
| 2 | `go to bathtubbasin 1` | +0.0090 | 6.0 |
| 3 | `go to toilet 1` | +1.3780 | 6.0 |
| 4 | `take soapbottle 1 from toilet 1` | -0.3040 | 6.0 |
| 5 | `go to toilet 1` | +0.6855 | 7.0 |
| 6 | `go to toilet 1` | +0.6855 | 7.0 |
| 7 | `go to toilet 1` | +0.6855 | 7.0 |
| 8 | `go to toilet 1` | +0.6855 | 7.0 |

### `s5_N5_C6C1_s0` (10 cases)

**1. step 25 · pick_heat_then_place_in_recep-Potato-None-CounterTop-19 · failed · cycle credit +51.115** — returned to state `734681a734891330` at turns 3→38

| turn | action | progress credit | h* |
|---|---|---|---|
| 3 | `go to countertop 1` | +1.4626 | 3.0 |
| 4 | `examine countertop 1` | +1.4626 | 4.0 |
| 5 | `go to countertop 1` | +1.4626 | 4.0 |
| 6 | `examine potato 4` | +1.4626 | 4.0 |
| 7 | `examine potato 3` | +1.4626 | 4.0 |
| 8 | `examine cupboard 1` | +1.4626 | 4.0 |
| 9 | `go to countertop 1` | +1.4626 | 4.0 |
| 10 | `examine countertop 1` | +1.4626 | 4.0 |

**2. step 29 · pick_two_obj_and_place-Pen-None-Dresser-229 · failed · cycle credit +50.720** — returned to state `a43905201b602f99` at turns 2→43

| turn | action | progress credit | h* |
|---|---|---|---|
| 2 | `go to dresser 1` | +1.2376 | 6.0 |
| 3 | `take pen 2 from sidetable 1` | +1.2376 | 5.0 |
| 4 | `go to dresser 1` | +1.2376 | 5.0 |
| 5 | `take pen 2 from sidetable 2` | +1.2376 | 5.0 |
| 6 | `go to dresser 1` | +1.2376 | 5.0 |
| 7 | `examine pen 1 from sidetable 2` | +1.2376 | 5.0 |
| 8 | `go to dresser 1` | +1.2376 | 5.0 |
| 9 | `examine pen 1 from sidetable 2` | +1.2376 | 5.0 |

**3. step 26 · pick_clean_then_place_in_recep-SoapBar-None-Cabinet-422 · failed · cycle credit +50.267** — returned to state `606c0d592ae6fdf6` at turns 3→22

| turn | action | progress credit | h* |
|---|---|---|---|
| 3 | `take soapbottle 1 from cabinet 1` | +2.6456 | 6.0 |
| 4 | `take soapbottle 1 from cabinet 1` | +2.6456 | 7.0 |
| 5 | `go to cabinet 1` | +2.6456 | 7.0 |
| 6 | `examine soapbottle 1` | +2.6456 | 7.0 |
| 7 | `go to cabinet 1` | +2.6456 | 7.0 |
| 8 | `examine cabinet 1` | +2.6456 | 7.0 |
| 9 | `go to cabinet 1` | +2.6456 | 7.0 |
| 10 | `examine cabinet 1` | +2.6456 | 7.0 |

**4. step 24 · pick_clean_then_place_in_recep-Bowl-None-Microwave-23 · failed · cycle credit +47.623** — returned to state `75d364b50a2bcf2f` at turns 27→45

| turn | action | progress credit | h* |
|---|---|---|---|
| 27 | `go to microwave 1` | +2.6457 | 3.0 |
| 28 | `ave.
action: go to microwave 1` | +2.6457 | 2.0 |
| 29 | `go to microwave 1` | +2.6457 | 2.0 |
| 30 | `examine bowl 1` | +2.6457 | 2.0 |
| 31 | `examine microwave 1` | +2.6457 | 2.0 |
| 32 | `open microwave 1` | +2.6457 | 2.0 |
| 33 | `examine bowl 1` | +2.6457 | 1.0 |
| 34 | `examine bowl 1` | +2.6457 | 1.0 |

**5. step 27 · pick_two_obj_and_place-RemoteControl-None-Ottoman-203 · failed · cycle credit +45.274** — returned to state `805e8eff51a1aaf6` at turns 19→49

| turn | action | progress credit | h* |
|---|---|---|---|
| 19 | `go to ottoman 1` | +1.5118 | 3.0 |
| 20 | `take remotecontrol 2 from ottoman 1` | +1.4404 | 4.0 |
| 21 | `go to ottoman 1` | +1.5118 | 5.0 |
| 22 | `move remotecontrol 2 to ottoman 1` | +1.5461 | 5.0 |
| 23 | `go to ottoman 1` | +1.5118 | 4.0 |
| 24 | `examine ottoman 1` | +1.5334 | 4.0 |
| 25 | `take remotecontrol 2 from ottoman 1` | +1.3846 | 4.0 |
| 26 | `go to ottoman 1` | +1.5118 | 5.0 |

**6. step 27 · pick_two_obj_and_place-AlarmClock-None-Desk-313 · failed · cycle credit +45.148** — returned to state `2025abb12c86c08b` at turns 7→37

| turn | action | progress credit | h* |
|---|---|---|---|
| 7 | `take alarmclock 2 from sidetable 1` | +1.5837 | 7.0 |
| 8 | `move alarmclock 2 to desk 1` | +1.5075 | 6.0 |
| 9 | `go to desk 1` | +1.5075 | 6.0 |
| 10 | `examine alarmclock 2` | +1.5075 | 5.0 |
| 11 | `move alarmclock 2 to desk 1` | +1.5849 | 5.0 |
| 12 | `take alarmclock 2 from desk 1` | +1.4220 | 4.0 |
| 13 | `move alarmclock 1 from sidetable 1 to desk 1` | +1.5075 | 5.0 |
| 14 | `'move alarmclock 2 from desk 1 to desk 1'` | +1.5075 | 5.0 |

**7. step 25 · pick_two_obj_and_place-Newspaper-None-ArmChair-216 · failed · cycle credit +43.285** — returned to state `7f8f8e23eca45248` at turns 19→44

| turn | action | progress credit | h* |
|---|---|---|---|
| 19 | `go to armchair 1` | +1.7320 | 6.0 |
| 20 | `examine shelf 1` | +1.7320 | 5.0 |
| 21 | `go to armchair 1` | +1.7320 | 5.0 |
| 22 | `move newspaper 2 to armchair 1` | +1.7632 | 5.0 |
| 23 | `take newspaper 2 from armchair 1` | +1.6588 | 4.0 |
| 24 | `take newspaper 2 from armchair 1` | +1.7320 | 5.0 |
| 25 | `move newspaper 2 to armchair 1` | +1.7588 | 5.0 |
| 26 | `take newspaper 3 from the armchair 1` | +1.7320 | 4.0 |

**8. step 28 · pick_two_obj_and_place-SoapBottle-None-GarbageCan-428 · failed · cycle credit +37.040** — returned to state `8a971f484b4432a8` at turns 14→28

| turn | action | progress credit | h* |
|---|---|---|---|
| 14 | `go to countertop 1` | +2.6457 | 5.0 |
| 15 | `examine countertop 1` | +2.6457 | 6.0 |
| 16 | `examine countertop 1` | +2.6457 | 6.0 |
| 17 | `open soapbottle 3` | +2.6457 | 6.0 |
| 18 | `open soapbottle 3` | +2.6457 | 6.0 |
| 19 | `open soapbottle 3` | +2.6457 | 6.0 |
| 20 | `open soapbottle 1 to countertop 1` | +2.6457 | 6.0 |
| 21 | `go to countertop 1` | +2.6457 | 6.0 |

**9. step 24 · pick_two_obj_and_place-AlarmClock-None-Desk-313 · failed · cycle credit +36.451** — returned to state `3037ab2ab4f55d6a` at turns 12→32

| turn | action | progress credit | h* |
|---|---|---|---|
| 12 | `go to desk 1` | +1.8225 | 8.0 |
| 13 | `take alarmclock from shelf 1` | +1.8225 | 8.0 |
| 14 | `take alarmclock from shelf 1` | +1.8225 | 8.0 |
| 15 | `examine desk 1` | +1.8225 | 8.0 |
| 16 | `take alarmclock from shelf 1` | +1.8225 | 8.0 |
| 17 | `look` | +1.8225 | 8.0 |
| 18 | `look` | +1.8225 | 8.0 |
| 19 | `take menu 1 from drawer 3` | +1.8225 | 8.0 |

**10. step 26 · pick_heat_then_place_in_recep-Mug-None-Cabinet-20 · failed · cycle credit +31.748** — returned to state `3cf519fb72187eaf` at turns 6→18

| turn | action | progress credit | h* |
|---|---|---|---|
| 6 | `open cabinet 1` | +2.6457 | 6.0 |
| 7 | `go to countertop 1` | +2.6457 | 6.0 |
| 8 | `go to cabinet 1` | +2.6457 | 6.0 |
| 9 | `go to countertop 1` | +2.6457 | 6.0 |
| 10 | `take mug from countertop 1` | +2.6457 | 6.0 |
| 11 | `take mug from countertop 1` | +2.6457 | 6.0 |
| 12 | `go to chest 1` | +2.6457 | 6.0 |
| 13 | `go to cabinet 1` | +2.6457 | 6.0 |

### `s5_N6_E3maxC1_s0` (10 cases)

**1. step 24 · pick_and_place_simple-AlarmClock-None-Desk-310 · solved · cycle credit +0.271** — returned to state `e09687abc5d8344d` at turns 9→24

| turn | action | progress credit | h* |
|---|---|---|---|
| 9 | `go to sidetable 1` | +0.1686 | 4.0 |
| 10 | `take alarmclock 1 from sidetable 1` | +0.1021 | 3.0 |
| 11 | `go to sidetable 1` | +0.0000 | 2.0 |
| 12 | `go to desk 1` | +0.0000 | 2.0 |
| 13 | `</think>

action: go to desk 2` | +0.0000 | 1.0 |
| 14 | `go to sidetable 1` | +0.0000 | 1.0 |
| 15 | `examine sidetable 1` | +0.0000 | 2.0 |
| 16 | `go to desk 1` | +0.0000 | 2.0 |

**2. step 22 · pick_heat_then_place_in_recep-Tomato-None-Fridge-19 · failed · cycle credit +0.251** — returned to state `32e6d2f32e5e7f0a` at turns 9→20

| turn | action | progress credit | h* |
|---|---|---|---|
| 9 | `open fridge 1` | +0.1346 | 6.0 |
| 10 | `open fridge 1` | +0.0000 | 5.0 |
| 11 | `take tomato 1 from fridge 1` | +0.1167 | 5.0 |
| 12 | `cool tomato 1 with fridge 1` | +0.0000 | 4.0 |
| 13 | `close fridge 1` | +0.0000 | 4.0 |
| 14 | `open fridge 1` | +0.0000 | 5.0 |
| 15 | `open fridge 3` | +0.0000 | 4.0 |
| 16 | `move tomato 1 to fridge 1` | +0.0000 | 4.0 |

**3. step 22 · pick_clean_then_place_in_recep-Fork-None-DiningTable-24 · failed · cycle credit +0.242** — returned to state `0b1dc486300963c6` at turns 3→13

| turn | action | progress credit | h* |
|---|---|---|---|
| 3 | `go to diningtable 1` | +0.0422 | 6.0 |
| 4 | `take fork 2 from diningtable 1` | +0.2000 | 5.0 |
| 5 | `move fork 2 to diningtable 1` | +0.0000 | 4.0 |
| 6 | `take fork 2 from diningtable 1` | +0.0000 | 5.0 |
| 7 | `move fork 2 to diningtable 1` | +0.0000 | 4.0 |
| 8 | `move fork 2 from diningtable 1 to diningtable 1` | +0.0000 | 5.0 |
| 9 | `move fork 2 from diningtable 1 to diningtable 1` | +0.0000 | 5.0 |
| 10 | `take fork 2 from diningtable 1` | +0.0000 | 5.0 |

**4. step 24 · pick_clean_then_place_in_recep-Cup-None-Microwave-14 · failed · cycle credit +0.210** — returned to state `b994343b30cf4edb` at turns 5→11

| turn | action | progress credit | h* |
|---|---|---|---|
| 5 | `open microwave 1` | +0.1532 | 6.0 |
| 6 | `take cup 3 from microwave 1` | +0.0566 | 5.0 |
| 7 | `move cup 3 to microwave 1` | +0.0000 | 4.0 |
| 8 | `go to microwave 1` | +0.0000 | 5.0 |
| 9 | `take cup 3 from countertop 2` | +0.0000 | 5.0 |
| 10 | `close microwave 1` | +0.0000 | 5.0 |

**5. step 22 · pick_clean_then_place_in_recep-Knife-None-DiningTable-15 · failed · cycle credit +0.204** — returned to state `3296e8b7503bd9ef` at turns 4→17

| turn | action | progress credit | h* |
|---|---|---|---|
| 4 | `go to drawer 1` | +0.0000 | 6.0 |
| 5 | `inventory` | +0.0000 | 6.0 |
| 6 | `go to diningtable 1` | +0.1293 | 6.0 |
| 7 | `take knife 2 from diningtable 1` | +0.0743 | 5.0 |
| 8 | `move knife 2 to diningtable 1` | +0.0000 | 4.0 |
| 9 | `take knife 2 from diningtable 1` | +0.0000 | 5.0 |
| 10 | `move knife 2 to diningtable 1` | +0.0000 | 4.0 |
| 11 | `move knife 2 to diningtable 1` | +0.0000 | 5.0 |

**6. step 23 · pick_clean_then_place_in_recep-Bowl-None-Shelf-1 · failed · cycle credit +0.202** — returned to state `fc84bd708a0755ed` at turns 8→28

| turn | action | progress credit | h* |
|---|---|---|---|
| 8 | `go to countertop 1` | +0.1188 | 6.0 |
| 9 | `action('take bowl 1 from countertop 1')` | +0.0000 | 5.0 |
| 10 | `go to shelf 1` | +0.0000 | 5.0 |
| 11 | `go to shelf 1` | +0.0000 | 6.0 |
| 12 | `go to countertop 1` | +0.0000 | 6.0 |
| 13 | `take bowl 1 from countertop 1` | +0.0833 | 5.0 |
| 14 | `go to shelf 1` | +0.0000 | 4.0 |
| 15 | `go to shelf 1` | +0.0000 | 4.0 |

**7. step 22 · pick_clean_then_place_in_recep-Knife-None-DiningTable-15 · failed · cycle credit +0.201** — returned to state `3296e8b7503bd9ef` at turns 4→29

| turn | action | progress credit | h* |
|---|---|---|---|
| 4 | `go to diningtable 1` | +0.1154 | 6.0 |
| 5 | `

'examine drawer 4' </action>` | +0.0000 | 5.0 |
| 6 | `look` | +0.0000 | 5.0 |
| 7 | `go to diningtable 1` | +0.0000 | 5.0 |
| 8 | `go to diningtable 1` | +0.0000 | 5.0 |
| 9 | `go to diningtable 1` | +0.0000 | 5.0 |
| 10 | `go to fridge 1` | +0.0000 | 5.0 |
| 11 | `go to diningtable 1` | +0.0000 | 6.0 |

**8. step 22 · pick_heat_then_place_in_recep-Tomato-None-Fridge-19 · failed · cycle credit +0.190** — returned to state `32e6d2f32e5e7f0a` at turns 9→18

| turn | action | progress credit | h* |
|---|---|---|---|
| 9 | `open fridge 1` | +0.0986 | 6.0 |
| 10 | `take tomato 1 from fridge 1` | +0.0909 | 5.0 |
| 11 | `inventory` | +0.0000 | 4.0 |
| 12 | `cool tomato 1 with fridge 1` | +0.0000 | 4.0 |
| 13 | `move tomato 1 to fridge 1` | +0.0000 | 4.0 |
| 14 | `cool tomato 1 with fridge 1` | +0.0000 | 5.0 |
| 15 | `move tomato 1 from fridge 1 to fridge 1` | +0.0000 | 5.0 |
| 16 | `go to fridge 1` | +0.0000 | 5.0 |

**9. step 21 · pick_cool_then_place_in_recep-Apple-None-CounterTop-27 · failed · cycle credit +0.174** — returned to state `10bf89aa2b3720aa` at turns 5→8

| turn | action | progress credit | h* |
|---|---|---|---|
| 5 | `take apple 1 from countertop 1` | +0.1744 | 5.0 |
| 6 | `move apple 1 to kitchen-stand-in` | +0.0000 | 4.0 |
| 7 | `move apple 1 to countertop 1` | +0.0000 | 4.0 |

**10. step 22 · pick_cool_then_place_in_recep-Pan-None-StoveBurner-26 · failed · cycle credit +0.169** — returned to state `d60f249144c51f27` at turns 9→42

| turn | action | progress credit | h* |
|---|---|---|---|
| 9 | `take pan 1 from stoveburner 2` | +0.1691 | 5.0 |
| 10 | `move pan 1 to stoveburner 1` | +0.0000 | 4.0 |
| 11 | `go to stoveburner 1` | +0.0000 | 5.0 |
| 12 | `examine stoveburner 1` | +0.0000 | 5.0 |
| 13 | `go to stoveburner 2` | +0.0000 | 5.0 |
| 14 | `take pan 1 from stoveburner 1 to cabinet 1` | +0.0000 | 5.0 |
| 15 | `go to stoveburner 1` | +0.0000 | 5.0 |
| 16 | `go to stoveburner 1` | +0.0000 | 5.0 |

