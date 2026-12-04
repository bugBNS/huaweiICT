# 仿真场景数据（B-02）

## 地图

- 30 m × 20 m，四个货架块；中间横向主通道和纵向交叉通道。
- 场景 JSON 由 `schemas.models.MapScenario` 校验，坐标模式固定 `GROUND_METRIC`，单位米。
- 生成器：`sim/scenario/generator.py`；同 seed 输出完全相同。

## 生成

```bash
python -m sim.scenario.generator --count 100 --out data/scenarios
```

默认按 7:1.5:1.5 分 train/val/test；同一 seed 不会跨 split 复用。场景包含：

- 叉车：主通道从 x=2.5 到 x=27.5，速度 1.5–2.2 m/s；
- 行人：纵向通道横穿，速度 1.0–1.5 m/s；
- 货架矩形、等待线、反应时间、行为脚本；
- `risk_rule_version=risk-v0.1`。

## 验收

- 同 seed 同输出：`tests/scenarios/test_scenario_reproducibility.py`；
- 起点/终点不在货架内；
- 轨迹不穿障碍：`tests/unit/test_dynamics.py`；
- 100 场景样例可重新生成，不提交大文件。

## 边界

这是合成场景，不代表真实仓库的人流/叉车行为；用于算法链路和反事实对比，不用于宣称真实事故率。
