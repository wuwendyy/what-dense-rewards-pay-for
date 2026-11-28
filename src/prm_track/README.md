# src/prm_track/ — 组员方向的代码

需要额外训练一个打分模型的方法（PRIME、SPA-RL、Turn-PPO 等）放在这里，包括 PRM / critic 的模型、训练 hook 和单元测试。
不改主线已有方法的行为；`cd src && python -m pytest -q tests` 必须全部通过。说明见 `shared/specs/teammate/03_SETTINGS.md`。
