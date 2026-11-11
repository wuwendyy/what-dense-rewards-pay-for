# Seed1 sealed valid_unseen：全部 discordant 实际 Action Trace

这不是 development best-case。只有 candidate/control 两臂都完成、
`SEALED_COMPLETED` marker 同时存在并通过固定 134-game manifest
校验后，脚本才打开任一 rollout。

## 总结

- frozen games：`134`
- candidate-only success：`17`
- control-only success：`8`
- candidate-only 成功轨迹平均长度：`21.94`
- control-only 成功轨迹平均长度：`28.25`
- candidate-only by task：`{'clean': 3, 'cool': 4, 'heat': 1, 'look': 4, 'place': 5}`
- control-only by task：`{'clean': 3, 'cool': 3, 'place': 1, 'two': 1}`

完整 endpoint 统计见 [sealed paired report](./LEXIFLUX_SEED1_SEALED_VALID_UNSEEN_PAIR.md)。这里把 25 个 discordant game 全部展开，避免只看分数。

证据边界：单一 training seed；按 discordant outcome 条件化只能描述
candidate 做对/做错了什么，不能把某个 surface action 当作因果中介。

## Candidate 赢、control 失败（17）

### 1. `put a hot mug in cabinet.`

- task family：`place`
- first different action：turn `4`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Mug-None-Cabinet-10/trial_T20190909_021247_306737/game.tw-pddl`

`candidate`: success, 6 turns, admissible=1.000, repeat=0.000

```text
go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to microwave 1 -> heat mug 1 with microwave 1 -> go to cabinet 1 -> move mug 1 to cabinet 1
```

`control`: failure, 50 turns, admissible=0.820, repeat=0.620

```text
go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> go to microwave 1 -> go to countertop 1 -> examine mug 1 -> go to microwave 1 -> go to cabinet 1 -> go to countertop 1 -> move mug 1 to microwave 1 -> go to cabinet 1 -> go to countertop 1 -> move mug 1 to cabinet 1 -> inventory -> go to cabinet 1 -> move mug 1 to cabinet 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 1 -> take mug 1 from cabinet 1 -> examine mug 1 -> go to cabinet 2 -> open cabinet 2 -> go to coffeemachine 1 -> move mug 1 to coffeemachine 1 -> go to cabinet 2 -> go to coffeemachine 1 -> take mug 1 from coffeemachine 1 -> examine mug 1 -> go to cabinet 1 -> move mug 1 to cabinet 1 -> examine shelf 1 in cabinet 1 -> examine shelf 1 in cabinet 1 -> go to shelf 2 in cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> examine mug 1 from countertop 1 -> take mug 1 from countertop 1 -> go to cabinet 1 -> examine cabinet 1 -> move mug 1 to cabinet 1 -> go to microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 1
```

### 2. `heat some apple and put it in garbagecan.`

- task family：`heat`
- first different action：turn `6`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Apple-None-GarbageCan-10/trial_T20190908_145143_820541/game.tw-pddl`

`candidate`: success, 8 turns, admissible=1.000, repeat=0.000

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take apple 1 from countertop 1 -> go to microwave 1 -> heat apple 1 with microwave 1 -> go to garbagecan 1 -> move apple 1 to garbagecan 1
```

`control`: failure, 50 turns, admissible=0.920, repeat=0.760

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take apple 1 from countertop 1 -> go to microwave 1 -> open microwave 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> heat apple 1 with microwave 1 -> go to fridge 1 -> go to garbagecan 1 -> examine apple 1 -> move apple 1 to microwave 1 -> examine apple 1 -> move apple 1 to garbagecan 1 -> examine apple 1 -> inventory -> go to microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1
```

### 3. `examine the alarmclock with the desklamp.`

- task family：`look`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-AlarmClock-None-DeskLamp-308/trial_T20190908_222933_607649/game.tw-pddl`

`candidate`: success, 8 turns, admissible=1.000, repeat=0.250

```text
go to desk 1 -> go to desk 2 -> take alarmclock 1 from desk 2 -> examine alarmclock 1 -> examine desk 2 -> examine alarmclock 1 -> go to desk 1 -> use desklamp 1
```

`control`: failure, 50 turns, admissible=0.580, repeat=0.700

```text
go to desk 1 -> go to desk 1 -> examine desk 1 -> examine desklamp 1 -> take desklamp 1 from desk 1 -> inventory -> examine desklamp 1 -> examine alarmclock 1 -> take alarmclock 1 from desk 1 -> look desk 1 -> examine desk 1 -> use desklamp 1 -> examine desk 1 -> inventory desk 1 -> examine desklamp 1 -> examine desk 1 -> examine desklamp 1 -> take bowl 1 from desk 1 -> examine bowl 1 -> examine desk 1 -> examine desk 1 -> examine desklamp 1 -> examine bowl 1 -> examine desk 1 -> examine desklamp 1 -> examine bowl 1 -> move bowl 1 to desk 1 -> examine desk 1 -> examine desklamp 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> examine desklamp 1 -> examine desk 1 -> inventory -> use desklamp 1 -> examine desk 1 -> examine desk 1 -> take desklamp 1 from desk 1 -> examine desk 1 -> use desklamp 1 -> examine desk 1 -> examine desklamp 1 -> take laptop 2 from desk 1 -> examine desklamp 1 -> recent observation of 'nothing -> examine desk 1 -> examine desklamp 1 -> use desklamp 1 -> examine desklamp 1
```

### 4. `cool some mug and put it in cabinet.`

- task family：`cool`
- first different action：turn `1`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Mug-None-Cabinet-10/trial_T20190909_121710_650938/game.tw-pddl`

`candidate`: success, 11 turns, admissible=1.000, repeat=0.364

```text
go to countertop 1 -> take mug 2 from countertop 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> cool mug 2 with fridge 1 -> go to cabinet 1 -> move mug 2 to cabinet 1
```

`control`: failure, 50 turns, admissible=0.920, repeat=0.760

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> take mug 2 from countertop 1 -> go to fridge 1 -> cool mug 2 with sinkbasin 1 -> go to cabinet 1 -> move mug 2 to cabinet 1 -> go to fridge 1 -> take apple 1 from fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> examine mug 2 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 2 -> go to fridge 1 -> close fridge 1
```

### 5. `put a cool mug in coffeemachine.`

- task family：`cool`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Mug-None-CoffeeMachine-10/trial_T20190907_183853_958104/game.tw-pddl`

`candidate`: success, 11 turns, admissible=1.000, repeat=0.364

```text
go to countertop 1 -> take mug 2 from countertop 1 -> move mug 2 to coffeemachine 1 -> inventory -> inventory -> inventory -> take mug 2 from coffeemachine 1 -> go to fridge 1 -> cool mug 2 with fridge 1 -> go to countertop 1 -> move mug 2 to coffeemachine 1
```

`control`: failure, 50 turns, admissible=0.800, repeat=0.580

```text
go to countertop 1 -> examine mug 2 from countertop 1 -> take mug 2 from countertop 1 -> move mug 2 to coffeemachine 1 -> examine coffeemachine 1 -> examine coffeemachine 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> examine coffeemachine 1 -> go to coffeemachine 1 -> examine coffeemachine 1 -> look at coffeemachine 1 -> inventory -> take mug 2 from coffeemachine 1 -> examine coffeemachine 1 -> go to countertop 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to drawer 1 -> go to cabinet 1 -> go to countertop 1 -> go to drawer 1 -> go to cabinet 2 -> open cabinet 2 -> go to drawer 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> move mug 2 to countertop 1 -> move mug 2 to coffeemachine 1 -> move mug 2 to cabinet 3 -> examine cabinet 3 -> take mug 2 from cabinet 3 -> move mug 2 to coffeemachine 1 -> examine coffeemachine 1 -> go to coffeemachine 1 -> go to countertop 1 -> go to cabinet 1 -> examine mug 2 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> examine mug 2 -> go to fridge 1 -> go to cabinet 1
```

### 6. `clean some spatula and put it in drawer.`

- task family：`clean`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Spatula-None-Drawer-10/trial_T20190907_080825_222432/game.tw-pddl`

`candidate`: success, 12 turns, admissible=0.917, repeat=0.167

```text
go to countertop 1 -> go to cabinet 1 -> take spatula from cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 2 -> take spatula 1 from countertop 2 -> go to sinkbasin 1 -> clean spatula 1 with sinkbasin 1 -> go to drawer 1 -> open drawer 1 -> move spatula 1 to drawer 1
```

`control`: failure, 50 turns, admissible=0.980, repeat=0.860

```text
go to countertop 1 -> examine countertop 2 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to stoveburner 1 -> go to cabinet 1 -> go to countertop 1 -> go to stoveburner 1 -> go to cabinet 1 -> go to countertop 1 -> go to stoveburner 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to stoveburner 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to stoveburner 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to stoveburner 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to stoveburner 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to drawer 1 -> open drawer 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1
```

### 7. `put a hot mug in cabinet.`

- task family：`place`
- first different action：turn `3`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Mug-None-Cabinet-10/trial_T20190909_021100_341887/game.tw-pddl`

`candidate`: success, 15 turns, admissible=0.867, repeat=0.200

```text
go to coffeemachine 1 -> take mug 3 from coffeemachine 1 -> go to cabinet 1 -> move mug 3 to countertop 1 -> go to cabinet 2 -> open cabinet 2 -> here. if it is still not found -> go to coffeemachine 1 -> go to fridge 1 -> go to coffeemachine 1 -> examine mug 3 -> go to microwave 1 -> heat mug 3 with microwave 1 -> go to cabinet 1 -> move mug 3 to cabinet 1
```

`control`: failure, 50 turns, admissible=0.920, repeat=0.540

```text
go to coffeemachine 1 -> take mug 3 from coffeemachine 1 -> go to microwave 1 -> open microwave 1 -> go to coffeemachine 1 -> go to fridge 1 -> cool mug 3 with fridge 1 -> go to cabinet 1 -> move mug 3 to cabinet 1 -> examine cabinet 1 -> take mug 3 from cabinet 1 -> examine cabinet 1 -> move mug 3 to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> take mug 1 from cabinet 2 -> put mug 1 in cabinet 1 -> close cabinet 2 -> examine cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> move mug 1 to cabinet 1 -> examine cabinet 1 -> take mug 1 from cabinet 1 -> examine cabinet 1 -> move mug 1 to cabinet 1 -> go to cabinet 2 -> go to microwave 1 -> go to cabinet 1 -> go to microwave 2 -> go to microwave 2 -> go to cabinet 1 -> go to countertop 1 -> take mug 3 from countertop 1 -> go to cabinet 1 -> inventory -> move mug 3 to cabinet 1 -> examine cabinet 1 -> inventory -> take mug 3 from cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> inventory -> move mug 3 to cabinet 2 -> close cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to coffeemachine 1
```

### 8. `cool some potato and put it in microwave.`

- task family：`cool`
- first different action：turn `3`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Potato-None-Microwave-10/trial_T20190907_033228_194678/game.tw-pddl`

`candidate`: success, 17 turns, admissible=0.941, repeat=0.471

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 2 -> take potato 1 from countertop 2 -> go to fridge 1 -> cool potato 1 with fridge 1 -> go to microwave 1 -> move potato 1 to microwave 1
```

`control`: failure, 50 turns, admissible=0.840, repeat=0.620

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to shelf 1 -> go to countertop 1 -> go to fridge 1 -> go to shelf 1 -> take creditcard 3 from shelf 1
take peppershaker 1 from shelf 1
go to drawer 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to shelf 1 -> take creditcard 3 from shelf 1
take peppershaker 1 from shelf 1
go to drawer 1 -> go to fridge 1 -> go to fridge 1 -> go to countertop 1 -> go to sinkbasin 1 -> take potato 2 from sinkbasin 1 -> clean potato 2 with sinkbasin 1 -> go to fridge 1 -> cool potato 2 with microwave 1 -> go to fridge 1 -> examine potato 2 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to countertop 1 -> move potato 2 to microwave 1 -> go to fridge 1 -> examine fridge 1 -> go to countertop 1 -> move potato 2 to countertop 1 -> take potato 2 to fridge 1 -> go to fridge 1 -> go to countertop 1 -> take potato 2 from countertop 1 -> go to fridge 1 -> cool potato 2 with fridge 1
```

### 9. `cool some lettuce and put it in countertop.`

- task family：`cool`
- first different action：turn `3`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Lettuce-None-CounterTop-10/trial_T20190909_123133_763972/game.tw-pddl`

`candidate`: success, 18 turns, admissible=1.000, repeat=0.500

```text
go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to drawer 1 -> open drawer 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 2 -> take lettuce 1 from countertop 2 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> go to countertop 2 -> move lettuce 1 to countertop 2
```

`control`: failure, 50 turns, admissible=0.840, repeat=0.780

```text
go to fridge 1 -> open fridge 1 -> close fridge 1 -> inventory -> go to fridge 1 -> open fridge 1 -> inventory -> go to fridge 2 -> go to fridge 2 -> go to fridge 2 -> go to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to fridge 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to fridge 2 -> go to fridge 1 -> go to countertop 1 -> go to shelf 1 -> examine shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to shelf 2 -> go to shelf 1 -> go to fridge 1 -> go to shelf 2 -> go to countertop 1 -> go to fridge 1 -> go to shelf 1 -> inventory -> go to shelf 2 -> go to fridge 1 -> go to shelf 1 -> go to shelf 1
```

### 10. `put some saltshaker on cabinet.`

- task family：`place`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-SaltShaker-None-Cabinet-10/trial_T20190906_191445_723170/game.tw-pddl`

`candidate`: success, 18 turns, admissible=0.944, repeat=0.444

```text
go to countertop 1 -> go to countertop 2 -> go to cabinet 1 -> d, cellphone, creditcard, dish -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 3 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 3 -> go to countertop 1 -> go to shelf 1 -> take saltshaker 1 from shelf 1 -> go to cabinet 1 -> move saltshaker 1 to cabinet 1
```

`control`: failure, 50 turns, admissible=0.920, repeat=0.660

```text
go to countertop 1 -> go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to countertop 1 -> examine coffeemachine 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to countertop 1 -> go to cabinet 4 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to cabinet 1 -> take soapbottle 1 from cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> examine cabinet 2 -> go to cabinet 1 -> go to fridge 1 -> examine fridge 1 -> go to countertop 1 -> go to cabinet 1 -> inventory -> go to countertop 2 -> go to cabinet 3 -> examine cabinet 1 -> examine cabinet 1 -> examine cabinet 3 -> go to countertop 1
```

### 11. `examine the cd with the desklamp.`

- task family：`look`
- first different action：turn `4`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-CD-None-DeskLamp-308/trial_T20190908_142046_281296/game.tw-pddl`

`candidate`: success, 20 turns, admissible=0.600, repeat=0.550

```text
go to desk 1 -> examine cd 2 with desklamp 1 -> take cd 2 from desk 1 -> examine cd 2 with desklamp 1 -> inventory -> examine desklamp 1 -> inventory -> go to desk 1 -> examine cd 2 -> examine desklamp 1 -> examine shelf 1 -> examine desk 1 -> examine desklamp 1 -> inventory -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> examine cd 2 -> inventory -> use desklamp 1
```

`control`: failure, 50 turns, admissible=0.760, repeat=0.840

```text
go to desk 1 -> examine cd 2 with desklamp 1 -> take cd 2 from desk 1 -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> move cd 2 to desk 1 -> examine desk 1 -> examine desklamp 1 -> inventory -> take cd 2 from desk 1 -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> move cd 2 to desk 1 -> examine desk 1 -> examine desklamp 1 -> take cd 2 from desk 1 -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> move cd 2 to desk 1 -> examine desk 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> inventory -> examine desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> move cd 2 to desk 1 -> examine desk 1 -> examine desklamp 1 -> take cd 2 from desk 1 -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> move cd 2 to desk 1 -> examine desk 1 -> take cd 2 from desk 1 -> examine cd 2 -> examine desk 1 -> examine desklamp 1 -> move cd 2 to desk 1 -> examine desk 1
```

### 12. `examine the cd with the desklamp.`

- task family：`look`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-CD-None-DeskLamp-308/trial_T20190908_141958_463362/game.tw-pddl`

`candidate`: success, 24 turns, admissible=0.917, repeat=0.583

```text
go to desk 1 -> go to desk 2 -> take cd 3 from desk 2 -> examine cd 3 -> examine desk 2 -> examine desk 2 -> examine cd 3 -> inventory -> inventory -> examine desk 2 -> move cd 3 to desk 2 -> examine cd 3 -> inventory desk 2 -> take cd 3 from desk 2 -> examine cd 3 -> inventory -> examine desk 2 -> examine cd 3 -> inventory -> go to shelf 1 -> go to desk 1 -> examine cd 3 -> examine cd 3 -> use desklamp 1
```

`control`: failure, 50 turns, admissible=0.580, repeat=0.840

```text
go to desk 1 -> examine desklamp 1 -> go to desk 1 -> examine desk 1 -> examine desklamp 1 -> take pencil 1 from desk 1 -> examine desk 1 -> examine desklamp 1 -> inventory -> inventory -> examine desk 1 -> examine desklamp 1 -> inventory -> examine pencil 1 -> examine desklamp 1 -> examine desklamp 1 -> inventory -> examine pencil 1 -> examine desk 1 -> examine desklamp 1 -> inventory desk 1 -> move pencil 1 to desk 1 -> examine desklamp 1 -> inventory desk 1 -> examine desk 1 -> examine desklamp 1 -> take pencil 1 from desk 1 -> examine desk 1 -> examine desklamp 1 -> move pencil 1 to desk 1 -> inventory desk 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> examine desklamp 1 -> take pencil 1 from desk 1 -> examine desk 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> examine desklamp 1
```

### 13. `put some saltshaker on cabinet.`

- task family：`place`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-SaltShaker-None-Cabinet-10/trial_T20190906_191501_563086/game.tw-pddl`

`candidate`: success, 31 turns, admissible=0.968, repeat=0.581

```text
go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> take saltshaker from cabinet 2 -> examine cabinet 1 -> go to cabinet 2 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 3 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> inventory -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to countertop 2 -> take saltshaker 2 from countertop 2 -> go to cabinet 1 -> move saltshaker 2 to cabinet 1
```

`control`: failure, 50 turns, admissible=0.960, repeat=0.860

```text
go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> go to cabinet 3 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1
```

### 14. `clean some soapbar and put it in cabinet.`

- task family：`clean`
- first different action：turn `1`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-SoapBar-None-Cabinet-424/trial_T20190908_215019_162873/game.tw-pddl`

`candidate`: success, 40 turns, admissible=1.000, repeat=0.725

```text
go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> take soapbottle 1 from countertop 1 -> go to cabinet 1 -> open cabinet 1 -> move soapbottle 1 to cabinet 1 -> go to sinkbasin 1 -> inventory -> go to countertop 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to toilet 1 -> take soapbar 1 from toilet 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to cabinet 1 -> move soapbar 1 to cabinet 1
```

`control`: failure, 50 turns, admissible=0.900, repeat=0.760

```text
go to sinkbasin 1 -> examine sinkbasin 1 -> go to countertop 1 -> go to sinkbasin 2 -> go to countertop 1 -> go to sinkbasin 2 -> go to cabinet 1 -> open cabinet 1 -> go to sinkbasin 1 -> examine sinkbasin 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to sinkbasin 1 -> go to countertop 1 -> take soapbottle 1 from countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine soapbottle 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine soapbottle 1 -> go to sinkbasin 1 -> go to countertop 1 -> examine countertop 1 -> go to sinkbasin 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 2 -> go to sinkbasin 1 -> go to countertop 1 -> examine countertop 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to countertop 1 -> go to sinkbasin 1 -> go to countertop 1 -> go to countertop 1 -> go to sinkbasin 1 -> inventory -> go to sinkbasin 2 -> go to cabinet 1
```

### 15. `examine the alarmclock with the desklamp.`

- task family：`look`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/look_at_obj_in_light-AlarmClock-None-DeskLamp-308/trial_T20190908_222917_366542/game.tw-pddl`

`candidate`: success, 43 turns, admissible=0.674, repeat=0.581

```text
go to desk 1 -> examine desk 1 -> go to desk 2 -> examine alarmclock 1 from desk 2 -> inventory -> go to desk 1 -> take desklamp 1 from desk 1 -> examine desklamp 1 -> look at desk 1 -> go to desk 2 -> examine alarmclock 1 from desk 2 -> take alarmclock 1 from desk 2 -> move alarmclock 1 to desk 2 -> examine alarmclock 1 -> inventory desk 2 -> go to desk 2 -> inventory desk 2 -> inventory alarmclock 1 from desk 2 -> examine alarmclock 1 from desk 2 -> take alarmclock 1 from desk 2 -> examine alarmclock 1 -> examine desk 2 -> go to drawer 1 -> open drawer 1 -> go to desk 1 -> go to bed 1 -> go to desk 1 -> examine alarmclock 1 -> examine desklamp 1 -> inventory -> examine alarmclock 1 -> inventory -> examine desklamp 1 -> go to desk 2 -> examine alarmclock 1 -> examine desk 2 -> move alarmclock 1 to desk 2 -> examine desk 2 -> examine alarmclock 1 -> take alarmclock 1 from desk 2 -> go to desk 1 -> examine alarmclock 1 -> use desklamp 1
```

`control`: failure, 50 turns, admissible=0.520, repeat=0.760

```text
go to desk 1 -> go to desk 2 -> examine alarmclock 1 from desk 2 -> examine desklamp 1 from desk 2 -> examine desklamp 1 from desk 2 -> go to desk 1 -> examine desklamp 1 from desk 1 -> inventory -> take bowl 1 from desk 1 -> examine desklamp 1 -> examine desklamp 1 -> go to desk 1 -> examine bowl 1 -> examine desk 1 -> examine desklamp 1 -> examine bowl 1 -> examine desklamp 1 -> go to desk 1 -> examine desk 1 -> examine desk 1 -> examine desklamp 1 -> examine bowl 1 -> examine desklamp 1 -> examine alarmclock 1 -> examine desk 1 -> examine desklamp 1 -> examine desk 1 -> examine desklamp 1 -> examine desk 1 -> use desklamp 1 -> examine desklamp 1 -> examine desk 1 -> examine desklamp 1 -> examine desk 1 -> examine desklamp 1 -> examine desk 1 -> examine desklamp 1 -> inventory -> examine bowl 1 -> examine desklamp 1 -> inventory -> examine desk 1 -> examine desklamp 1 -> inventory -> examine bowl 1 -> examine desk 1 -> examine desklamp 1 -> examine desklamp 1 -> go to desk 1 -> examine bowl 1
```

### 16. `put a vase in safe.`

- task family：`place`
- first different action：turn `1`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_and_place_simple-Vase-None-Safe-219/trial_T20190908_205204_244321/game.tw-pddl`

`candidate`: success, 45 turns, admissible=0.889, repeat=0.489

```text
look at sidetable 1 -> go to shelf 1 -> go to drawer 1 -> open drawer 1 -> go to sidetable 1 -> go to safe 1 -> open safe 1 -> go to sidetable 1 -> go to shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to shelf 3 -> inventory -> go to dresser 1 -> go to sofa 1 -> go to cabinet 1 -> open cabinet 1 -> go to sofa 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to dresser 1 -> go to shelf 1 -> go to dresser 1 -> go to shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to shelf 3 -> go to dresser 1 -> go to shelf 1 -> go to sidetable 1 -> go to dresser 1 -> go to shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to shelf 3 -> inventory -> examine shelf 3 -> go to shelf 2 -> go to shelf 1 -> go to shelf 10 -> take vase 1 from shelf 10 -> go to safe 1 -> move vase 1 to safe 1
```

`control`: failure, 50 turns, admissible=0.760, repeat=0.560

```text
go to shelf 1 -> go to shelf 2 -> go to shelf 3 -> go to shelf 2 -> go to dresser 1 -> examine dresser 1 -> go to safe 1 -> open safe 1 -> go to dresser 1 -> go to shelf 1 -> examine dresser 1 -> examine shelf 1 -> go to cabinet 1 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 1 -> examine shelf 1 -> examine cabinet 1 -> open cabinet 1 -> go to shelf 1 -> go to cabinet 1 -> go to shelf 2 -> examine shelf 2 -> go to cabinet 1 -> go to shelf 1 -> go to cabinet 2 -> go to cabinet 3 -> open cabinet 3 -> go to cabinet 4 -> go to cabinet 4 -> go to shelf 1 -> go to shelf 2 -> examine shelf 3 -> go to shelf 4 -> go to shelf 5 -> go to shelf 6 -> go to shelf 1 -> go to shelf 2 -> examine shelf 2 -> go to shelf 3 -> go to armchair 1 -> go to shelf 1 -> go to dresser 1 -> examine dresser 1 -> go to shelf 1 -> examine dresser 1 -> go to shelf 1 -> examine shelf 2 -> examine shelf 1 -> go to safe 1
```

### 17. `put a clean soapbar in countertop.`

- task family：`clean`
- first different action：turn `1`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-SoapBar-None-CounterTop-424/trial_T20190907_074045_109439/game.tw-pddl`

`candidate`: success, 46 turns, admissible=0.978, repeat=0.783

```text
go to cabinet 1 -> open cabinet 1 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> inventory -> take soapbar 1 from countertop 1 -> inventory -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> inventory -> move soapbar 1 to countertop 1 -> inventory -> inventory -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> inventory -> take soapbar 1 from countertop 1 -> inventory -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> inventory -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> examine countertop 1 -> move soapbar 1 to sinkbasin 1 -> go to sinkbasin 1 -> clean soapbar 1 with sinkbasin 1 -> go to countertop 1 -> move soapbar 1 to countertop 1
```

`control`: failure, 50 turns, admissible=0.920, repeat=0.740

```text
go to sinkbasin 1 -> go to cabinet 1 -> open cabinet 1 -> go to cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to countertop 1 -> take soapbar 1 from countertop 1 -> move soapbar 1 to countertop 1 -> examine countertop 1 -> put soapbar 1 on countertop 1 -> examine countertop 1 -> take soapbar 1 from countertop 1 -> examine soapbar 1 -> move soapbar 1 to countertop 1 -> examine countertop 1 -> examine countertop 1 -> take soapbar 1 from countertop 1 -> put soapbar 1 in/on countertop 1 -> examine countertop 1 -> examine soapbar 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> examine soapbar 1 -> move soapbar 1 to countertop 1 -> examine countertop 1 -> examine countertop 1 -> take soapbar 1 from countertop 1 -> put soapbar 1 in/on countertop 1 -> examine countertop 1 -> examine soapbar 1 -> move soapbar 1 to countertop 1 -> examine countertop 1 -> examine countertop 1 -> take soapbar 1 from countertop 1 -> examine countertop 1 -> examine soapbar 1 -> move soapbar 1 to countertop 1 -> take soapbar 1 from countertop 1 -> examine soapbar 1 -> inventory -> move soapbar 1 to countertop 1 -> examine countertop 1 -> inventory -> examine countertop 1 -> take soapbar 1 from countertop 1
```

## Control 赢、candidate 失败（8）

### 1. `put a cool lettuce in countertop.`

- task family：`cool`
- first different action：turn `1`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Lettuce-None-CounterTop-10/trial_T20190909_174807_646433/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=0.800, repeat=0.580

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> take lettuce 1 from countertop 1 -> take spatula 1 from countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> take lettuce from fridge 1 -> go to countertop 1 -> examine lettuce 1 on countertop 1 -> take lettuce 1 from countertop 1 -> move lettuce 1 to countertop 2 -> examine countertop 1 -> examine lettuce 1 -> move lettuce 1 to countertop 1 -> take lettuce 1 from countertop 1 -> inventory lettuce 1 -> inventory -> go to countertop 2 -> move lettuce 1 to countertop 2 -> inventory -> inventory -> inventory -> go to fridge 1 -> go to fridge 2 -> go to cabinet 1 -> go to fridge 3 -> go to fridge 3 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> go to shelf 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1
```

`control`: success, 6 turns, admissible=1.000, repeat=0.167

```text
go to countertop 1 -> take lettuce 1 from countertop 1 -> go to fridge 1 -> cool lettuce 1 with fridge 1 -> go to countertop 1 -> move lettuce 1 to countertop 1
```

### 2. `put a clean egg in microwave.`

- task family：`clean`
- first different action：turn `4`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Egg-None-Microwave-10/trial_T20190909_120712_273910/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=0.920, repeat=0.640

```text
go to fridge 1 -> open fridge 1 -> take egg 1 from fridge 1 -> go to microwave 1 -> open microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> move egg 1 to countertop 1 -> take egg 1 from countertop 1 to microwave 1 -> go to microwave 1 -> go to countertop 1 -> take egg 1 from countertop 1 -> examine egg 1 -> examine egg 1 -> go to microwave 1 -> heat egg 1 with microwave 1 -> inventory -> examine egg 1 -> move egg 1 to countertop 1 -> move egg 1 to microwave 1 -> look at microwave 1 -> take egg 1 from microwave 1 -> look at microwave 1 -> examine microwave 1 -> close microwave 1 -> inventory -> examine egg 1
```

`control`: success, 8 turns, admissible=1.000, repeat=0.000

```text
go to fridge 1 -> open fridge 1 -> take egg 1 from fridge 1 -> go to sinkbasin 1 -> clean egg 1 with sinkbasin 1 -> go to microwave 1 -> open microwave 1 -> move egg 1 to microwave 1
```

### 3. `put two keychain in safe.`

- task family：`two`
- first different action：turn `3`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_two_obj_and_place-KeyChain-None-Safe-219/trial_T20190909_012027_782483/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=0.900, repeat=0.600

```text
go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> open cabinet 2 -> go to drawer 1 -> go to safe 1 -> open safe 1 -> go to drawer 1 -> inventory -> go to dresser 1 -> take keychain 2 from dresser 1 -> go to safe 1 -> move keychain 2 to safe 1 -> inventory -> take keychain 2 from safe 1 -> move keychain 2 to safe 1 -> take keychain 1 from safe 1 -> take keychain 2 from safe 1 -> move keychain 2 to safe 1 -> go to safe 1 -> inventory -> take keychain 2 from safe 1 -> move keychain 2 to safe 1 -> take keychain 2 from safe 1 -> close safe 1 -> open safe 1 -> move keychain 2 to safe 1 -> go to dresser 1 -> take keychain 1 from dresser 1 -> go to dresser 1 -> examine dresser 1 -> go to cabinet 1 -> open cabinet 1 -> go to dresser 1 -> examine dresser 1 -> go to cabinet 1 -> go to drawer 1 -> move keychain 1 to drawer 1 -> go to drawer 2 -> go to dresser 1 -> go to safe 1 -> go to drawer 2 -> open drawer 2 -> go to safe 1 -> take keychain 2 from safe 1 -> go to safe 2 -> go to safe 2 -> inventory -> move keychain 2 to safe 1 -> inventory
```

`control`: success, 24 turns, admissible=0.875, repeat=0.333

```text
go to drawer 1 -> open drawer 1 -> go to drawer 2 -> open drawer 2 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> go to drawer 4 -> open drawer 4 -> go to drawer 1 -> go to safe 1 -> go to drawer 4 -> take keychain 3 from drawer 4 -> go to safe 1 -> open safe 1 -> move keychain 3 to safe 1 -> go to dresser 1 -> take keychain 2 from dresser 1 -> move keychain 2 to safe 1 -> examine safe 1 -> examine keychain 2 -> go to dresser 1 -> go to safe 1 -> move keychain 2 to safe 1
```

### 4. `put a clean plate in countertop.`

- task family：`clean`
- first different action：turn `4`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Plate-None-CounterTop-10/trial_T20190908_213356_017769/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=0.820, repeat=0.580

```text
go to cabinet 1 -> take plate 1 from cabinet 1 -> go to countertop 1 -> examine plate 1 -> move plate 1 to countertop 1 -> take plate 1 from countertop 1 -> move plate 1 to countertop 1 -> take dishsponge 1 from countertop 1 -> go to countertop 1 -> go to sinkbasin 1 -> clean dishsponge 1 with sinkbasin 1 -> go to countertop 1 -> move dishsponge 1 to countertop 1 -> take plate 1 from countertop 1 -> examine plate 1 -> move plate 1 to countertop 1 -> take plate 1 from countertop 1 -> move plate 1 to countertop 1 -> take plate 1 from countertop 1 -> move plate 1 to countertop 2 -> examine plate 1 -> move plate 1 to countertop 1 -> inventory -> take plate 1 from countertop 1 -> inventory -> move plate 1 to countertop 2 -> move plate 1 to countertop 1 -> inventory -> take plate 1 from countertop 1 -> examine plate 1 -> move plate 1 to countertop 2 -> move plate 1 to countertop 1 -> look at countertop 1 -> look at countertop 1 -> inventory -> inventory -> go to countertop 1 -> go to countertop 2 -> inventory -> inventory -> take plate 3 from countertop 2 -> examine countertop 1 -> move plate 3 to countertop 1 -> examine plate 3 -> move plate 3 to countertop 2 -> examine countertop 2 -> take plate 3 from countertop 2 -> move plate 3 to countertop 2 -> inventory -> go to fridge 1
```

`control`: success, 32 turns, admissible=0.750, repeat=0.719

```text
go to cabinet 1 -> take plate 1 from cabinet 1 -> go to countertop 1 -> move plate 1 to countertop 1 -> inventory -> go to sinkbasin 1 -> inventory -> inventory -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to cabinet 1 -> go to countertop 1 -> take plate 1 from countertop 1 -> inventory -> go to sinkbasin 1 -> move plate 1 to countertop 1 -> move plate 1 to countertop 1 -> clean plate 1 with sinkbasin 1 -> move plate 1 to countertop 1 -> inventory -> inventory -> clean plate 1 with sinkbasin 1 -> move plate 1 to countertop 1 -> inventory -> examine plate 1 -> examine plate 1 -> clean plate 1 with sinkbasin 1 -> move plate 1 to countertop 1 -> inventory -> go to countertop 1 -> move plate 1 to countertop 1
```

### 5. `put a cool tomato in microwave.`

- task family：`cool`
- first different action：turn `11`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Tomato-None-Microwave-10/trial_T20190909_102710_795182/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=1.000, repeat=0.800

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to microwave 1 -> open microwave 1 -> move tomato 1 to microwave 1 -> close microwave 1 -> examine microwave 1 -> examine microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1 -> go to fridge 1 -> go to countertop 1
```

`control`: success, 33 turns, admissible=0.939, repeat=0.515

```text
go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to countertop 1 -> take tomato 1 from countertop 1 -> go to microwave 1 -> open microwave 1 -> move tomato 1 to microwave 1 -> close microwave 1 -> examine microwave 1 -> open microwave 1 -> close microwave 1 -> go to fridge 1 -> go to microwave 1 -> open microwave 1 -> take tomato 1 from microwave 1 -> heat tomato 1 with microwave 1 -> heat tomato 1 with microwave 1 -> move tomato 1 to fridge 1 -> heat tomato 1 with microwave 1 -> heat tomato 1 with microwave 1 -> go to fridge 1 -> go to countertop 1 -> examine tomato 1 -> go to microwave 1 -> heat tomato 1 with microwave 1 -> take tomato 1 out of microwave 1 -> heat tomato 1 with microwave 1 -> heat tomato 1 with microwave 1 -> go to fridge 1 -> cool tomato 1 with fridge 1 -> go to microwave 1 -> move tomato 1 to microwave 1
```

### 6. `cool some pan and put it in countertop.`

- task family：`cool`
- first different action：turn `3`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_cool_then_place_in_recep-Pan-None-CounterTop-10/trial_T20190908_114545_244903/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=0.940, repeat=0.600

```text
go to countertop 1 -> go to cabinet 1 -> go to countertop 2 -> go to stoveburner 1 -> take pot 1 from stoveburner 1 -> go to countertop 1 -> move pot 1 to countertop 1 -> go to stoveburner 1 -> examine stoveburner 1 -> go to fridge 1 -> go to cabinet 1 -> go to microwave 1 -> open microwave 1 -> go to microwave 1 -> go to cabinet 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to drawer 1 -> open drawer 1 -> go to cabinet 1 -> go to drawer 1 -> go to countertop 1 -> go to stoveburner 1 -> go to stoveburner 3 -> go to stoveburner 2 -> take pan 1 from stoveburner 2 -> go to fridge 1 -> go to countertop 1 -> move pan 1 to countertop 1 -> go to fridge 1 -> go to fridge 1 -> go to microwave 1 -> go to stoveburner 1 -> go to fridge 1 -> go to microwave 1 -> go to stoveburner 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to drawer 1 -> go to stoveburner 1 -> go to fridge 1 -> go to drawer 1 -> go to drawer 2 -> go to drawer 3 -> open drawer 3 -> go to stoveburner 1
```

`control`: success, 34 turns, admissible=0.765, repeat=0.500

```text
go to countertop 1 -> go to cabinet 1 -> go to stoveburner 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to stoveburner 1 -> take pot 1 from stoveburner 3 -> examine pot 1 -> go to stoveburner 1 -> go to stoveburner 2 -> examine pot 1 -> examine stoveburner 1 -> move pot 1 to countertop 1 -> examine stoveburner 2 -> move pot 1 to sinkbasin 1 -> move pot 1 to countertop 1 -> move pot 1 to countertop 1 -> move pot 1 to countertop 1 -> move pot 1 to countertop 1 -> examine pot 1 -> go to fridge 1 -> cool pot 1 with fridge 1 -> go to countertop 1 -> go to stoveburner 1 -> move pot 1 to stoveburner 1 -> go to fridge 1 -> go to stoveburner 2 -> take pan 1 from stoveburner 2 -> go to countertop 1 -> go to fridge 1 -> cool pan 1 with fridge 1 -> go to countertop 1 -> move pan 1 to countertop 1
```

### 7. `put a clean pan in countertop.`

- task family：`clean`
- first different action：turn `1`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_clean_then_place_in_recep-Pan-None-CounterTop-10/trial_T20190908_032543_712058/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=0.620, repeat=0.660

```text
go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 2 -> open cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to stoveburner 1 -> take pan 1 from stoveburner 1 -> go to countertop 1 -> move pan 1 to countertop 1 -> examine countertop 1 -> take pan 1 from countertop 1 -> examine countertop 1 -> go to cabinet 1 -> move pan 1 to countertop 1 -> look at pan 1 -> look at pan 1 -> move pan 1 to countertop 1 -> look at pan 1 -> move pan 1 to countertop 1 -> look at pan 1 -> examine pan 1 -> go to countertop 1 -> move pan 1 to sinkbasin 1 -> move pan 1 to sinkbasin 1 -> go to countertop 1 -> move pan 1 to countertop 1 -> look at countertop 1 -> take pan 1 from countertop 1 -> examine pan 1 -> move pan 1 to countertop 1 -> go to countertop 1 -> examine pan 1 -> inventory -> go to countertop 1 -> take pan 1 from countertop 1 -> move pan 1 to countertop 1 -> look at countertop 1 -> look at sinkbasin 1 -> inventory -> go to countertop 1 -> go to countertop 2 -> go to fridge 1 -> go to countertop 1 -> take pan 1 from countertop 1 -> move pan 1 to sinkbasin 1 -> move pan 1 to countertop 1
```

`control`: success, 40 turns, admissible=0.950, repeat=0.625

```text
go to countertop 1 -> examine pan 1 -> go to sinkbasin 1 -> go to fridge 1 -> open fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> open cabinet 2 -> go to shelf 1 -> go to fridge 1 -> go to cabinet 1 -> examine cabinet 1 -> go to drawer 1 -> go to fridge 1 -> go to cabinet 1 -> go to drawer 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to fridge 1 -> go to cabinet 1 -> inventory -> go to fridge 1 -> go to cabinet 1 -> go to drawer 1 -> go to cabinet 2 -> go to fridge 1 -> go to cabinet 1 -> go to cabinet 2 -> go to cabinet 2 -> go to fridge 1 -> go to countertop 1 -> take pan 1 from countertop 1 -> go to sinkbasin 1 -> clean pan 1 with sinkbasin 1 -> go to countertop 1 -> move pan 1 to countertop 1
```

### 8. `put a hot cup in cabinet.`

- task family：`place`
- first different action：turn `2`
- frozen game：`/mnt/bn/themis/yiyang/opd_exp/sdar/data/alfworld/json_2.1.1/valid_unseen/pick_heat_then_place_in_recep-Cup-None-Cabinet-10/trial_T20190907_083429_887065/game.tw-pddl`

`candidate`: failure, 50 turns, admissible=0.840, repeat=0.640

```text
go to coffeemachine 1 -> take mug 3 from countertop 1 -> examine microwave 1 -> go to coffeemachine 1 -> go to cabinet 1 -> go to coffeemachine 1 -> go to countertop 1 -> look at mug 3 -> go to countertop 1 -> look at countertop 2 -> go to cabinet 1 -> move mug 3 to cabinet 1 -> go to microwave 1 -> open microwave 1 -> take mug 1 from microwave 1 -> go to cabinet 1 -> move mug 1 to cabinet 1 -> take mug 1 from cabinet 1 -> go to shelf 1 -> go to cabinet 1 -> move mug 1 to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to cabinet 1 -> go to countertop 1 -> go to cabinet 1 -> go to coffeemachine 1 -> go to cabinet 1 -> go to countertop 1 -> go to fridge 1 -> go to microwave 1 -> go to countertop 1 -> go to shelf 1 -> go to microwave 1 -> go to cabinet 1 -> go to countertop 1 -> go to microwave 1 -> go to countertop 1 -> go to microwave 1 -> go to fridge 1 -> go to countertop 1 -> go to cabinet 1 -> go to microwave 1 -> go to cabinet 1 -> d a hot cup, i will need to go -> go to fridge 1 -> go to cabinet 1 -> go to coffeemachine 1 -> go to cabinet 2 -> look at countertop 1
```

`control`: success, 49 turns, admissible=0.898, repeat=0.510

```text
go to coffeemachine 1 -> go to countertop 1 -> take mug 3 from countertop 1 -> go to microwave 1 -> open microwave 1 -> go to cabinet 1 -> move mug 3 to cabinet 1 -> go to microwave 1 -> go to cabinet 1 -> examine cabinet 1 -> take mug 3 from cabinet 1 -> move mug 3 to cabinet 1 -> go to coffeemachine 1 -> go to cabinet 1 -> examine cabinet 1 -> go to coffeemachine 1 -> go to cabinet 2 -> open cabinet 2 -> go to countertop 1 -> go to sinkbasin 1 -> take cup 3 from sinkbasin 1 -> go to cabinet 1 -> move cup 3 to cabinet 1 -> examine cabinet 1 -> go to microwave 1 -> go to cabinet 1 -> go to microwave 1 -> take mug 1 from microwave 1 -> go to cabinet 1 -> move mug 1 to cabinet 1 -> take cup 3 from cabinet 1 -> move cup 3 to cabinet 2 -> inventory -> go to cabinet 1 -> inventory -> move cup 3 to cabinet 1 -> examine cabinet 1 -> inventory -> take cup 3 from cabinet 1 -> go to cabinet 2 -> go to cabinet 3 -> move cup 1 to cabinet 2 -> go to countertop 1 -> examine microwave 1 -> go to fridge 1 -> go to microwave 1 -> heat cup 3 with microwave 1 -> go to cabinet 1 -> move cup 3 to cabinet 1
```
