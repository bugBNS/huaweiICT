# 反事实策略与排序（B-05 / B-06）

## 策略

`KEEP`、`F_SLOW_75`、`F_SLOW_50`、`F_STOP`、`P_YIELD`、`DETOUR`，同一初始状态、同一 dt/seed 独立仿真。

## 排序

- 硬约束：`scene_risk_index <= risk_cap`（默认 0.45）；
- 可行策略内按 `risk + 0.15 × delay_s` 最小化；
- 无安全可行策略时返回 `no_feasible_strategy=true`、`recommended_strategy=null`；
- 输出固定 `simulation_advice=true`，文案明确“需人工确认，不直接控制真实设备”。

## 验收

- 6 个策略可比较；
- 高风险策略不会在硬约束下被推荐；
- 无可行解明确返回；
- `tests/scenarios/test_strategy_comparison.py`、`tests/unit/test_optimizer.py`。

## 边界

这是仿真推演，不替代现场安全规程；策略结果不构成真实设备控制指令。
