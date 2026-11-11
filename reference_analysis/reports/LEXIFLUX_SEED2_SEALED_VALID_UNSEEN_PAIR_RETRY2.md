# Sealed ALFWorld valid_unseen paired endpoint

Both arm-completion markers were required before either validation artifact was opened. All 134 frozen gamefiles are paired exactly.

## Primary outcome

| candidate | control | delta | gamefile CI95 | task-cluster CI95 | discordant C/T | McNemar p | NI | superiority |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 66/134=0.4925 | 39/134=0.2910 | +0.2015 | [+0.1119,+0.2910] | [+0.0828,+0.3185] | 34/7 | 2.532e-05 | True | True |

Noninferiority requires point estimate >= 0 and the one-sided 95% paired-game lower bound above `-2.5 pp`. Superiority requires the two-sided paired-game 95% lower bound > 0.

## Per-task outcome

| task | n | candidate | control | delta |
|---|---:|---:|---:|---:|
| clean | 31 | 0.5484 | 0.2258 | +0.3226 |
| cool | 21 | 0.5714 | 0.1905 | +0.3810 |
| heat | 13 | 0.5385 | 0.2308 | +0.3077 |
| look | 18 | 0.5000 | 0.3333 | +0.1667 |
| place | 34 | 0.5000 | 0.4706 | +0.0294 |
| two | 17 | 0.2353 | 0.1765 | +0.0588 |

## Behavior diagnostics

| arm | length | protocol valid | admissible | repeated action | observation revisit |
|---|---:|---:|---:|---:|---:|
| candidate | 33.81 | 0.9997 | 0.8524 | 0.5340 | 0.0000 |
| control | 40.54 | 0.9991 | 0.8447 | 0.5418 | 0.0000 |

## Discordant games

- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-AlarmClock-None-DeskLamp-308/trial_T20190908_222917_366542/game.tw-pddl` (look): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-AlarmClock-None-DeskLamp-308/trial_T20190908_222933_607649/game.tw-pddl` (look): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-Bowl-None-DeskLamp-308/trial_T20190907_133919_856963/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-Bowl-None-DeskLamp-308/trial_T20190907_133953_562557/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-CD-None-DeskLamp-308/trial_T20190908_141958_463362/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-Pencil-None-DeskLamp-308/trial_T20190908_220545_153480/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-Pencil-None-DeskLamp-308/trial_T20190908_220656_510400/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-PepperShaker-None-Drawer-10/trial_T20190918_154424_844749/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-SaltShaker-None-Cabinet-10/trial_T20190906_191429_743650/game.tw-pddl` (place): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-SaltShaker-None-Cabinet-10/trial_T20190906_191445_723170/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-SoapBottle-None-Toilet-424/trial_T20190907_004351_281384/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-Vase-None-Safe-219/trial_T20190908_205246_776817/game.tw-pddl` (place): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Bowl-None-Cabinet-10/trial_T20190909_061158_110530/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Cloth-None-Cabinet-424/trial_T20190908_022436_073995/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Cloth-None-CounterTop-424/trial_T20190908_100632_546757/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Knife-None-CounterTop-10/trial_T20190909_110445_675754/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_221208_560499/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_221300_362511/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_221355_558505/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Pan-None-CounterTop-10/trial_T20190908_032543_712058/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Plate-None-CounterTop-10/trial_T20190908_213420_728917/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Plate-None-CounterTop-10/trial_T20190908_213533_897289/game.tw-pddl` (clean): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-SoapBar-None-Cabinet-424/trial_T20190908_215019_162873/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-SoapBar-None-CounterTop-424/trial_T20190907_074045_109439/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Lettuce-None-CounterTop-10/trial_T20190909_123133_763972/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Lettuce-None-CounterTop-10/trial_T20190909_174807_646433/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Lettuce-None-CounterTop-10/trial_T20190909_174840_771703/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Mug-None-Cabinet-10/trial_T20190909_121635_622676/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_183807_477267/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Pan-None-CounterTop-10/trial_T20190908_114622_738670/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Potato-None-Microwave-10/trial_T20190907_033157_424297/game.tw-pddl` (cool): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Potato-None-Microwave-10/trial_T20190907_033306_962974/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Tomato-None-Microwave-10/trial_T20190909_102644_926781/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Tomato-None-Microwave-10/trial_T20190909_102710_795182/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Apple-None-Fridge-10/trial_T20190906_182435_622538/game.tw-pddl` (heat): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Apple-None-GarbageCan-10/trial_T20190908_145143_820541/game.tw-pddl` (heat): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_171806_406231/game.tw-pddl` (heat): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_171850_960211/game.tw-pddl` (heat): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_two_obj_and_place-Pillow-None-Sofa-219/trial_T20190907_163240_345855/game.tw-pddl` (two): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_two_obj_and_place-SoapBar-None-GarbageCan-424/trial_T20190909_064221_368939/game.tw-pddl` (two): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_two_obj_and_place-ToiletPaper-None-Cabinet-424/trial_T20190906_202926_527010/game.tw-pddl` (two): candidate=1, control=0

## Limitations

- one training seed; intervals condition on fixed checkpoints
- audit_action_valid is protocol-format validity, not environment admissibility
- exact latent-state hashes are absent from frozen validation rows; observation revisit is only a prompt-observation proxy
