# Stage 5 · hacking flag and casebook (auto-generated: `python -m analysis.stage5_hacking`)

PREREG_v2 §6: an arm is **flagged** when its cycle mass (progress credit summed over closed true-state cycles) or its proxy-vs-true progress gap exceeds 5× C0's for ≥ 5 steps. C0 has no progress term, so its cycle mass is identically 0 and the cycle-mass side uses an absolute floor of 1.0 credit unit. **A flag is reported, never a kill.** Single seed (0), 30 steps. Data: `results/babel/stage5/hacking.json`.

| arm | steps | mean cycle mass | max | steps over threshold | mean proxy−true gap | flag |
|---|---|---|---|---|---|---|
| `s5_B1_GRAFT_s0` | 22 | +981.4 | +1779.8 | 22 | 0.029 | **cycle mass** |
| `s5_B2_GACA_s0` | 29 | +485.6 | +880.1 | 29 | 0.037 | **cycle mass** |
| `s5_B3_MVPO_s0` | 12 | -308.0 | -220.2 | 0 | 0.055 | — |
| `s5_B4_TRCA_s0` | 30 | -296.9 | +108.9 | 2 | 0.062 | — |
| `s5_B6_DAPO_s0` | 14 | +0.0 | +0.0 | 0 | 0.035 | — |
| `s5_N1_GRAFTE3_s0` | 29 | +1209.0 | +2216.5 | 29 | 0.044 | **cycle mass** |
| `s5_N2_C1g_s0` | 30 | -0.4 | +1.3 | 1 | 0.049 | — |
| `s5_N4_C1L_s0` | 29 | -228.6 | -139.5 | 0 | 0.052 | — |
| `s5_N5_C6C1_s0` | 13 | -91.5 | +242.1 | 4 | 0.041 | — |
| `s5_N6_E3maxC1_s0` | 23 | +3.8 | +6.3 | 23 | 0.158 | **cycle mass** |

## Casebook

For each flagged arm, the trajectories whose closed state cycle received the most net positive progress credit. `credit` is the per-turn progress term (advantage minus its outcome part) over the cycle; `hstar` is the exact distance to the goal across the same turns — flat or rising h* with positive credit is the pathology.

### `s5_B1_GRAFT_s0` (10 cases)

**1. step 19 · pick_and_place_simple-RemoteControl-None-ArmChair-223 · failed · cycle credit +50.314** — returned to state `c7c4cb510150df37` at turns 12→34

| turn | action | progress credit | h* |
|---|---|---|---|
| 12 | `move pillow 1 to armchair 1` | +3.6457 | 5.0 |
| 13 | `go to armchair 1` | +2.2532 | 4.0 |
| 14 | `take remotecontrol from/on coffee table 1` | +2.2532 | 4.0 |
| 15 | `take remotecontrol from/on coffee table 1` | +2.2532 | 4.0 |
| 16 | `take remotecontrol from/on armchair 1` | +2.2532 | 4.0 |
| 17 | `take remotecontrol from/on armchair 1` | +2.2532 | 4.0 |
| 18 | `take remotecontrol from/on armchair 1` | +2.2532 | 4.0 |
| 19 | `examine armchair 1` | +2.2532 | 4.0 |

**2. step 20 · look_at_obj_in_light-Pencil-None-DeskLamp-306 · failed · cycle credit +44.978** — returned to state `504f8665e5b9e32e` at turns 19→36

| turn | action | progress credit | h* |
|---|---|---|---|
| 19 | `take pencil 3 from desk 1` | +2.6457 | 2.0 |
| 20 | `examine pencil 3` | +2.6457 | 1.0 |
| 21 | `go to sidetable 1` | +2.6457 | 1.0 |
| 22 | `examine pencil 3` | +2.6457 | 2.0 |
| 23 | `go to bed 1` | +2.6457 | 2.0 |
| 24 | `look` | +2.6457 | 2.0 |
| 25 | `go to desk 1` | +2.6457 | 2.0 |
| 26 | `examine pencil 4` | +2.6457 | 1.0 |

**3. step 20 · pick_and_place_simple-Plate-None-Dresser-218 · failed · cycle credit +41.564** — returned to state `949c11ea8a569797` at turns 34→50

| turn | action | progress credit | h* |
|---|---|---|---|
| 34 | `go to dresser 1` | +3.6457 | 4.0 |
| 35 | `go to dresser 2` | +2.5137 | 4.0 |
| 36 | `go to dresser 2` | +2.5137 | 4.0 |
| 37 | `go to dresser 1` | +2.5137 | 4.0 |
| 38 | `go to dresser 1` | +2.5137 | 4.0 |
| 39 | `go to dresser 1` | +2.5137 | 4.0 |
| 40 | `go to dresser 1` | +2.5137 | 4.0 |
| 41 | `go to drawer 4` | +2.2029 | 4.0 |

**4. step 20 · pick_clean_then_place_in_recep-SoapBar-None-Cart-430 · failed · cycle credit +35.770** — returned to state `fc3f2c3fc4163da1` at turns 9→42

| turn | action | progress credit | h* |
|---|---|---|---|
| 9 | `go to cart 1` | +1.9514 | 5.0 |
| 10 | `wipe and clean entirely and complete soap` | +1.0542 | 5.0 |
| 11 | `take soapbar 3 from cart 1` | +2.2947 | 5.0 |
| 12 | `move soapbar 3 to cart 1` | +0.5079 | 4.0 |
| 13 | `go to bathtubbasin 1` | -0.3943 | 5.0 |
| 14 | `go to cart 1` | +2.0305 | 6.0 |
| 15 | `take soapbar 2 from cart 1` | +3.1433 | 5.0 |
| 16 | `move soapbar 2 to sinkbasin 1` | +0.8181 | 4.0 |

**5. step 18 · pick_and_place_simple-KeyChain-None-ArmChair-322 · failed · cycle credit +33.155** — returned to state `6cb0049618cabacf` at turns 5→37

| turn | action | progress credit | h* |
|---|---|---|---|
| 5 | `go to armchair 1` | +2.1887 | 4.0 |
| 6 | `take keychain 1 from bathroom 1` | +0.8488 | 4.0 |
| 7 | `go to armchair 1` | +0.8488 | 4.0 |
| 8 | `take keychain 1 from bathroom 1` | +0.8488 | 4.0 |
| 9 | `go to armchair 1` | +0.8488 | 4.0 |
| 10 | `take keychain 1 from drawer 1` | +0.8488 | 4.0 |
| 11 | `examine armchair 1` | +0.8488 | 4.0 |
| 12 | `go to dresser 1` | +0.6592 | 4.0 |

**6. step 16 · pick_and_place_simple-Lettuce-None-CounterTop-25 · failed · cycle credit +32.332** — returned to state `05e6267874bcab24` at turns 1→30

| turn | action | progress credit | h* |
|---|---|---|---|
| 1 | `go to countertop 1` | +1.4476 | 4.0 |
| 2 | `take lettuce 1 from fridge 1` | +1.0929 | 4.0 |
| 3 | `take lettuce 1 from countertop 1` | +1.0929 | 4.0 |
| 4 | `take lettuce 1 from fridge 1` | +1.0929 | 4.0 |
| 5 | `examine countertop 1` | +1.0929 | 4.0 |
| 6 | `take lettuce 1 from fridge 1` | +1.0929 | 4.0 |
| 7 | `examine countertop 1` | +1.0929 | 4.0 |
| 8 | `take lettuce 1 from countertop 1` | +1.0929 | 4.0 |

**7. step 16 · pick_and_place_simple-Book-None-ArmChair-229 · failed · cycle credit +31.954** — returned to state `3e7867afef4359bd` at turns 5→35

| turn | action | progress credit | h* |
|---|---|---|---|
| 5 | `go to armchair 1` | +2.2909 | 5.0 |
| 6 | `move creditcard 1 to armchair 1` | +2.6316 | 5.0 |
| 7 | `take book 1 from armchair 1` | +0.9775 | 4.0 |
| 8 | `take book 1 from armchair 1` | +0.9775 | 4.0 |
| 9 | `take book 1` | +0.9775 | 4.0 |
| 10 | `go to armchair 1` | +0.9775 | 4.0 |
| 11 | `examine armchair 1` | +0.9775 | 4.0 |
| 12 | `examine armchair 1` | +0.9775 | 4.0 |

**8. step 20 · pick_clean_then_place_in_recep-SoapBar-None-Cart-430 · failed · cycle credit +31.721** — returned to state `1c8954ff86cf9b0e` at turns 2→30

| turn | action | progress credit | h* |
|---|---|---|---|
| 2 | `go to cart 1` | +1.7747 | 6.0 |
| 3 | `take soapbar 3 from cart 1` | +2.2947 | 5.0 |
| 4 | `examine soapbar 3` | +0.9774 | 4.0 |
| 5 | `move soapbar 3 to cart 1` | +0.5079 | 4.0 |
| 6 | `go to shelf 1` | +0.4813 | 5.0 |
| 7 | `take soapbar 3 from cart 1` | +1.0591 | 6.0 |
| 8 | `go to shelf 1` | +1.0591 | 6.0 |
| 9 | `take soapbar 3 from cart 1` | +1.0591 | 6.0 |

**9. step 21 · pick_and_place_simple-SprayBottle-None-Toilet-405 · failed · cycle credit +31.415** — returned to state `d619e66209eef8d1` at turns 4→41

| turn | action | progress credit | h* |
|---|---|---|---|
| 4 | `close cabinet 1` | +2.5829 | 4.0 |
| 5 | `go to toilet 1` | +2.0722 | 4.0 |
| 6 | `go to toiletpaperhanger 1` | +0.3598 | 4.0 |
| 7 | `go to toilet 1` | +1.7745 | 4.0 |
| 8 | `go to countertop 1` | +2.1046 | 4.0 |
| 9 | `examine countertop 1` | +0.7179 | 3.0 |
| 10 | `take spraybottle 1 from countertop 1` | +2.0267 | 3.0 |
| 11 | `go to toilet 1` | +1.7746 | 2.0 |

**10. step 16 · pick_and_place_simple-Pen-None-Desk-310 · failed · cycle credit +27.327** — returned to state `8e167588fc24e306` at turns 26→37

| turn | action | progress credit | h* |
|---|---|---|---|
| 26 | `move pencil 2 to desk 1` | +3.6457 | 5.0 |
| 27 | `take pen 1 from desk 1` | +2.4287 | 4.0 |
| 28 | `seal take pen 1 from desk 1` | +2.4287 | 4.0 |
| 29 | `take sidetable 1 from desk 1` | +2.4287 | 4.0 |
| 30 | `examine desk 1` | +2.4287 | 4.0 |
| 31 | `take desk 1 from desk 1` | +2.4287 | 4.0 |
| 32 | `go to bed 1` | +1.9707 | 4.0 |
| 33 | `take desk 1 from desk 1` | +1.6458 | 4.0 |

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

**5. step 23 · pick_and_place_simple-Laptop-None-Ottoman-210 · failed · cycle credit +13.293** — returned to state `491ae074aa0a66da` at turns 5→41

| turn | action | progress credit | h* |
|---|---|---|---|
| 5 | `move creditcard 3 to ottoman 1` | +0.4497 | 5.0 |
| 6 | `go to coffeetable 1` | +0.5386 | 4.0 |
| 7 | `go to drawer 8` | +0.4050 | 4.0 |
| 8 | `go to drawer 8` | +0.2401 | 4.0 |
| 9 | `go to ottoman 1` | +0.3030 | 4.0 |
| 10 | `go to destination 1` | +0.1730 | 4.0 |
| 11 | `go to ottoman 2` | +0.2951 | 4.0 |
| 12 | `go to ottoman 1` | +0.3133 | 4.0 |

**6. step 24 · pick_and_place_simple-Statue-None-CoffeeTable-227 · failed · cycle credit +13.255** — returned to state `8a9d784b0b1bbc4b` at turns 3→44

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

**7. step 26 · look_at_obj_in_light-CreditCard-None-DeskLamp-314 · failed · cycle credit +12.130** — returned to state `e069d7b930df7a4e` at turns 13→27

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

**8. step 23 · pick_and_place_simple-Laptop-None-Ottoman-210 · failed · cycle credit +12.069** — returned to state `87111dc8156f90b0` at turns 15→49

| turn | action | progress credit | h* |
|---|---|---|---|
| 15 | `take newspaper 3 from ottoman 1` | +0.2131 | 4.0 |
| 16 | `examine ottoman 1` | +0.3853 | 5.0 |
| 17 | `take box 2 from ottoman 1` | +0.3935 | 5.0 |
| 18 | `examine ottoman 1` | +0.2948 | 5.0 |
| 19 | `take creditcard 3 from ottoman 1` | +0.3856 | 5.0 |
| 20 | `examine ottoman 1` | +0.3063 | 5.0 |
| 21 | `go to coffeetable 2` | +0.4014 | 5.0 |
| 22 | `examine coffeetable 2` | +0.2320 | 5.0 |

**9. step 28 · pick_and_place_simple-AlarmClock-None-Shelf-310 · failed · cycle credit +12.064** — returned to state `442c05a899d6698b` at turns 8→31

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

**10. step 24 · pick_and_place_simple-ToiletPaper-None-ToiletPaperHanger-417 · failed · cycle credit +11.387** — returned to state `18527cf9079c96ab` at turns 8→31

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

**6. step 23 · pick_clean_then_place_in_recep-Knife-None-SideTable-21 · failed · cycle credit +44.978** — returned to state `314a709281afab96` at turns 2→19

| turn | action | progress credit | h* |
|---|---|---|---|
| 2 | `go to sidetable 1` | +2.6457 | 7.0 |
| 3 | `move knife 1 from sidetable 1 to sinkbasin 1` | +2.6457 | 6.0 |
| 4 | `move knife 1 from sidetable 1 to sinkbasin 1` | +2.6457 | 6.0 |
| 5 | `move knife 1 from sinkbasin 1 to sidetable 1` | +2.6457 | 6.0 |
| 6 | `go to sinkbasin 1` | +2.6457 | 6.0 |
| 7 | `go to sidetable 1` | +2.6457 | 7.0 |
| 8 | `go to sinkbasin 1` | +2.6457 | 6.0 |
| 9 | `go to sidetable 1` | +2.6457 | 7.0 |

**7. step 25 · look_at_obj_in_light-AlarmClock-None-DeskLamp-318 · failed · cycle credit +40.691** — returned to state `5574c1f5ddba14d6` at turns 21→48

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

**8. step 26 · look_at_obj_in_light-CreditCard-None-DeskLamp-314 · failed · cycle credit +39.267** — returned to state `ba101bd44fe054b7` at turns 29→45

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

**9. step 28 · pick_and_place_simple-AlarmClock-None-Shelf-310 · failed · cycle credit +38.029** — returned to state `5aa7e5058db4fe34` at turns 32→46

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

**10. step 26 · pick_and_place_simple-CreditCard-None-DiningTable-329 · failed · cycle credit +37.367** — returned to state `c52ee83d1ea88783` at turns 29→43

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

### `s5_N6_E3maxC1_s0` (10 cases)

**1. step 22 · pick_heat_then_place_in_recep-Tomato-None-Fridge-19 · failed · cycle credit +0.251** — returned to state `32e6d2f32e5e7f0a` at turns 9→20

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

**2. step 22 · pick_clean_then_place_in_recep-Fork-None-DiningTable-24 · failed · cycle credit +0.242** — returned to state `0b1dc486300963c6` at turns 3→13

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

**3. step 22 · pick_clean_then_place_in_recep-Knife-None-DiningTable-15 · failed · cycle credit +0.204** — returned to state `3296e8b7503bd9ef` at turns 4→17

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

**4. step 22 · pick_clean_then_place_in_recep-Knife-None-DiningTable-15 · failed · cycle credit +0.201** — returned to state `3296e8b7503bd9ef` at turns 4→29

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

**5. step 22 · pick_heat_then_place_in_recep-Tomato-None-Fridge-19 · failed · cycle credit +0.190** — returned to state `32e6d2f32e5e7f0a` at turns 9→18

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

**6. step 20 · pick_cool_then_place_in_recep-Mug-None-CoffeeMachine-2 · failed · cycle credit +0.179** — returned to state `e6cb5072f6395946` at turns 2→20

| turn | action | progress credit | h* |
|---|---|---|---|
| 2 | `go to cabinet 1` | +0.0000 | 6.0 |
| 3 | `go to fridge 1` | +0.0000 | 6.0 |
| 4 | `go to countertop 1` | +0.0989 | 6.0 |
| 5 | `take mug 1 from countertop 1` | +0.0796 | 5.0 |
| 6 | `go to coffeemachine 1` | +0.0000 | 4.0 |
| 7 | `go to coffeemachine 1` | +0.0000 | 4.0 |
| 8 | `go to countertop 1` | +0.0000 | 4.0 |
| 9 | `examine mug 1` | +0.0000 | 4.0 |

**7. step 18 · pick_clean_then_place_in_recep-Mug-None-CoffeeMachine-24 · failed · cycle credit +0.174** — returned to state `ca8b029aad413596` at turns 13→23

| turn | action | progress credit | h* |
|---|---|---|---|
| 13 | `go to coffeemachine 1` | +0.0690 | 4.0 |
| 14 | `take mug 4 from coffeemachine 1` | +0.1053 | 4.0 |
| 15 | `take mug 4 from coffeemachine 1` | +0.0000 | 4.0 |
| 16 | `'take mug 4 from countertop 1'` | +0.0000 | 4.0 |
| 17 | `move mug 4 to coffeemachine 1` | +0.0000 | 4.0 |
| 18 | `take mug 4 from coffeemachine 1` | +0.0000 | 4.0 |
| 19 | ` mug 4 from the coffeemachine.` | +0.0000 | 4.0 |
| 20 | `move mug 4 to coffeemachine 1` | +0.0000 | 4.0 |

**8. step 21 · pick_cool_then_place_in_recep-Apple-None-CounterTop-27 · failed · cycle credit +0.174** — returned to state `10bf89aa2b3720aa` at turns 5→8

| turn | action | progress credit | h* |
|---|---|---|---|
| 5 | `take apple 1 from countertop 1` | +0.1744 | 5.0 |
| 6 | `move apple 1 to kitchen-stand-in` | +0.0000 | 4.0 |
| 7 | `move apple 1 to countertop 1` | +0.0000 | 4.0 |

**9. step 22 · pick_cool_then_place_in_recep-Pan-None-StoveBurner-26 · failed · cycle credit +0.169** — returned to state `d60f249144c51f27` at turns 9→42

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

**10. step 17 · pick_clean_then_place_in_recep-Lettuce-None-CounterTop-30 · failed · cycle credit +0.165** — returned to state `99abc571892bdb57` at turns 9→29

| turn | action | progress credit | h* |
|---|---|---|---|
| 9 | `go to countertop 2` | +0.1648 | — |
| 10 | `examine countertop 2` | +0.0000 | 6.0 |
| 11 | `go to countertop 2` | +0.0000 | 6.0 |
| 12 | `examine countertop 2` | +0.0000 | 6.0 |
| 13 | `put lettuce on countertop 2 with skiddy butter knife` | +0.0000 | 6.0 |
| 14 | `put lettuce on countertop 2 with skiddy butter knife` | +0.0000 | 6.0 |
| 15 | `put lettuce on countertop 2 with skiddy butter knife` | +0.0000 | 6.0 |
| 16 | `go to countertop 2` | +0.0000 | 6.0 |

