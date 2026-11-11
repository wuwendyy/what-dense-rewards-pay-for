# Sealed ALFWorld valid_unseen paired endpoint

Both arm-completion markers were required before either validation artifact was opened. All 134 frozen gamefiles are paired exactly.

## Primary outcome

| candidate | control | delta | gamefile CI95 | task-cluster CI95 | discordant C/T | McNemar p | NI | superiority |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 56/134=0.4179 | 47/134=0.3507 | +0.0672 | [-0.0075,+0.1418] | [+0.0000,+0.1356] | 17/8 | 0.1078 | True | False |

Noninferiority requires point estimate >= 0 and the one-sided 95% paired-game lower bound above `-2.5 pp`. Superiority requires the two-sided paired-game 95% lower bound > 0.

## Per-task outcome

| task | n | candidate | control | delta |
|---|---:|---:|---:|---:|
| clean | 31 | 0.2903 | 0.2903 | +0.0000 |
| cool | 21 | 0.4286 | 0.3810 | +0.0476 |
| heat | 13 | 0.5385 | 0.4615 | +0.0769 |
| look | 18 | 0.3889 | 0.1667 | +0.2222 |
| place | 34 | 0.6176 | 0.5000 | +0.1176 |
| two | 17 | 0.1765 | 0.2353 | -0.0588 |

## Behavior diagnostics

| arm | length | protocol valid | admissible | repeated action | observation revisit |
|---|---:|---:|---:|---:|---:|
| candidate | 35.45 | 0.9979 | 0.8985 | 0.5237 | 0.0000 |
| control | 38.87 | 0.9974 | 0.8647 | 0.5867 | 0.0000 |

## Discordant games

- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-AlarmClock-None-DeskLamp-308/trial_T20190908_222917_366542/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-AlarmClock-None-DeskLamp-308/trial_T20190908_222933_607649/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-CD-None-DeskLamp-308/trial_T20190908_141958_463362/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-CD-None-DeskLamp-308/trial_T20190908_142046_281296/game.tw-pddl` (look): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-SaltShaker-None-Cabinet-10/trial_T20190906_191445_723170/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-SaltShaker-None-Cabinet-10/trial_T20190906_191501_563086/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-Vase-None-Safe-219/trial_T20190908_205204_244321/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Egg-None-Microwave-10/trial_T20190909_120712_273910/game.tw-pddl` (clean): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Pan-None-CounterTop-10/trial_T20190908_032543_712058/game.tw-pddl` (clean): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Plate-None-CounterTop-10/trial_T20190908_213356_017769/game.tw-pddl` (clean): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-SoapBar-None-Cabinet-424/trial_T20190908_215019_162873/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-SoapBar-None-CounterTop-424/trial_T20190907_074045_109439/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Spatula-None-Drawer-10/trial_T20190907_080825_222432/game.tw-pddl` (clean): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Lettuce-None-CounterTop-10/trial_T20190909_123133_763972/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Lettuce-None-CounterTop-10/trial_T20190909_174807_646433/game.tw-pddl` (cool): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Mug-None-Cabinet-10/trial_T20190909_121710_650938/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_183853_958104/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Pan-None-CounterTop-10/trial_T20190908_114545_244903/game.tw-pddl` (cool): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Potato-None-Microwave-10/trial_T20190907_033228_194678/game.tw-pddl` (cool): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Tomato-None-Microwave-10/trial_T20190909_102710_795182/game.tw-pddl` (cool): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Apple-None-GarbageCan-10/trial_T20190908_145143_820541/game.tw-pddl` (heat): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Cup-None-Cabinet-10/trial_T20190907_083429_887065/game.tw-pddl` (place): candidate=0, control=1
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Mug-None-Cabinet-10/trial_T20190909_021100_341887/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Mug-None-Cabinet-10/trial_T20190909_021247_306737/game.tw-pddl` (place): candidate=1, control=0
- `/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_two_obj_and_place-KeyChain-None-Safe-219/trial_T20190909_012027_782483/game.tw-pddl` (two): candidate=0, control=1

## Limitations

- one training seed; intervals condition on fixed checkpoints
- audit_action_valid is protocol-format validity, not environment admissibility
- exact latent-state hashes are absent from frozen validation rows; observation revisit is only a prompt-observation proxy
